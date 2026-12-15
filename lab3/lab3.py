"""CLI и интерактивное меню ЛР3. Запуск: python lab3/lab3.py."""

import argparse
import json
from pathlib import Path
import sys

from fuzzy import FuzzyError, Model, OPERATORS, rank, read_json, run_batch


ROOT = Path(__file__).resolve().parent
DEFAULT_CONFIG = ROOT / "configs" / "base.json"
DEFAULT_INPUT = ROOT / "data" / "incidents.json"


def table(headers, rows):
    cells = [[str(cell).replace("|", "\\|").replace("\n", " ") for cell in row]
             for row in [headers] + list(rows)]
    return "\n".join(["| " + " | ".join(cells[0]) + " |",
                      "| " + " | ".join("---" for _ in headers) + " |"] +
                     ["| " + " | ".join(row) + " |" for row in cells[1:]])


def format_result(result):
    incident = result["incident"]
    lines = [f"Инцидент: {incident['id']}",
             f"Impact = {incident['impact']:.3f}; Urgency = {incident['urgency']:.3f}",
             f"Операции: {result['operators']}", "Фаззификация:"]
    for variable, terms in result["memberships"].items():
        for term, value in terms.items():
            lines.append(f"  {variable}.{term} = {value:.3f}")
    lines.append("Правила (активно, если alpha > 0 до округления):")

    def show_tree(tree, depth=1):
        lines.append("  " * depth + f"{tree['condition']} = {tree['value']:.3f}")
        for child in tree["children"]:
            show_tree(child, depth + 1)

    for rule in result["rules"]:
        status = "активно" if rule["alpha"] > 0 else "неактивно"
        lines.append(f"{rule['id']}: {status}; alpha = {rule['alpha']:.3f}; z = {rule['priority']:.3f}")
        show_tree(rule["tree"])
        lines.append(f"  alpha*z = {rule['weighted']:.3f}; alpha*z^2 = {rule['weighted_square']:.3f}")
        lines.append(f"  Нормированный вес = {rule['weight']:.3f}; вклад WA = {rule['wa_contribution']:.3f}; "
                     f"вклад в RMS^2 = {rule['rms_square_contribution']:.3f}")
    lines.extend([f"Сумма alpha = {result['alpha_sum']:.3f}",
                  f"Сумма alpha*z = {result['weighted_sum']:.3f}",
                  f"Сумма alpha*z^2 = {result['weighted_square_sum']:.3f}",
                  f"Priority (WA) = {result['wa']:.3f}",
                  f"Priority (RMS) = {result['rms']:.3f}"])
    return "\n".join(lines)


def format_rankings(results):
    sections = []
    for method in ("wa", "rms"):
        rows = [(i, r["incident"]["id"], f"{r['incident']['impact']:.3f}",
                 f"{r['incident']['urgency']:.3f}", f"{r['wa']:.3f}", f"{r['rms']:.3f}")
                for i, r in enumerate(rank(results, method), 1)]
        sections.append(f"Рейтинг по {method.upper()} (при равенстве — порядок входных данных):\n" +
                        table(["Место", "ID", "Impact", "Urgency", "WA", "RMS"], rows))
    return "\n\n".join(sections)


def render_batch(results, summary=False):
    detail = [] if summary else [format_result(r) for r in results]
    return "\n\n".join(detail + [format_rankings(results)]) + "\n"


def model_from_path(path, operators=None):
    config = read_json(path)
    # Сначала проверяем исходный файл: переопределение не скрывает ошибки.
    model = Model.from_dict(config)
    if operators is not None:
        config["operators"] = operators
        model = Model.from_dict(config)
    return model


def interactive():
    print("ЛР3. Приоритезация IT-инцидентов. Нечёткий вывод Сугено.")
    while True:
        try:
            print("\n1 — десять инцидентов; 2 — свой инцидент; 3 — JSON-файлы; 4 — эксперименты и отчёт; 0 — выход")
            choice = input("Режим> ").strip()
            if choice == "0":
                return 0
            if choice == "4":
                from experiments import generate_report
                output = input("Папка отчёта [lab3/reports]> ").strip()
                destination = Path(output) if output else ROOT / "reports"
                path = generate_report(DEFAULT_CONFIG, DEFAULT_INPUT, destination)
                print(f"Отчёт сохранён: {path}")
                continue
            if choice not in ("1", "2", "3"):
                print("Выберите пункт от 0 до 4.")
                continue
            config_path, input_path = DEFAULT_CONFIG, DEFAULT_INPUT
            if choice == "3":
                config_path = Path(input("Путь к конфигурации> ").strip())
                input_path = Path(input("Путь к инцидентам> ").strip())
            operators = input("Операции minmax/product [из конфигурации]> ").strip() or None
            if operators is not None and operators not in OPERATORS:
                raise FuzzyError("Допустимы операции minmax или product.")
            model = model_from_path(config_path, operators)
            if choice == "2":
                try:
                    impact = float(input("Impact [0..100]> "))
                    urgency = float(input("Urgency [0..10]> "))
                except ValueError:
                    raise FuzzyError("Impact и Urgency должны быть числами.") from None
                data = {"incidents": [{"id": "MANUAL", "impact": impact, "urgency": urgency}]}
            else:
                data = read_json(input_path)
            print(render_batch(run_batch(model, data)), end="")
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        except (FuzzyError, OSError) as error:
            print(f"Ошибка: {error}")


def main(argv=None):
    parser = argparse.ArgumentParser(description="ЛР3. Нечёткая приоритезация IT-инцидентов.")
    sub = parser.add_subparsers(dest="command")
    for command, help_text in (("run", "Обработать JSON с инцидентами"),
                               ("eval", "Рассчитать один инцидент")):
        cmd = sub.add_parser(command, help=help_text)
        cmd.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
        cmd.add_argument("--operators", choices=OPERATORS)
        cmd.add_argument("--output", type=Path)
        cmd.add_argument("--json", action="store_true", help="Полная точность и дерево расчёта в JSON")
        cmd.add_argument("--summary", action="store_true", help="Только итоговые рейтинги")
        if command == "run":
            cmd.add_argument("--input", type=Path, default=DEFAULT_INPUT)
        else:
            cmd.add_argument("--impact", type=float, required=True)
            cmd.add_argument("--urgency", type=float, required=True)
            cmd.add_argument("--id", default="MANUAL")
    report = sub.add_parser("report", help="Три эксперимента, графики и полный отчёт")
    report.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    report.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    report.add_argument("--output", type=Path, default=ROOT / "reports")
    args = parser.parse_args(argv)
    if args.command is None:
        return interactive()
    try:
        if args.command == "report":
            from experiments import generate_report
            path = generate_report(args.config, args.input, args.output)
            print(f"Отчёт сохранён: {path}")
            return 0
        model = model_from_path(args.config, args.operators)
        data = read_json(args.input) if args.command == "run" else {"incidents": [
            {"id": args.id, "impact": args.impact, "urgency": args.urgency}]}
        results = run_batch(model, data)
        if args.json:
            payload = {"results": results,
                       "rankings": {m: [r["incident"]["id"] for r in rank(results, m)] for m in ("wa", "rms")}}
            text = json.dumps(payload, ensure_ascii=False, indent=2, allow_nan=False) + "\n"
        else:
            text = render_batch(results, args.summary)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(text, encoding="utf-8")
            print(f"Результаты сохранены: {args.output}")
        else:
            print(text, end="")
        return 0
    except (FuzzyError, OSError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
