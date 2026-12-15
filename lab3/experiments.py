"""Воспроизводимые эксперименты и отчёт ЛР3; графики через matplotlib."""

import copy
import json
import math
from pathlib import Path

from fuzzy import FuzzyError, Model, rank, read_json, run_batch, validate_incidents
from lab3 import render_batch, table


SCENARIOS = {
    "baseline": "Базовая модель: минимум/максимум",
    "product": "Эксперимент 1: произведение/вероятностная сумма",
    "alternative": "Эксперимент 2: другой тип Impact.Medium",
    "sensitivity": "Эксперимент 3: изменение трёх функций",
}


def configurations(config):
    Model.from_dict(config)
    baseline = copy.deepcopy(config)
    baseline["operators"] = "minmax"
    product = copy.deepcopy(baseline)
    product["operators"] = "product"
    alternative = copy.deepcopy(baseline)
    medium = alternative["memberships"]["impact"]["Medium"]
    factor = math.sqrt(2 * math.log(2))
    if medium["type"] == "gaussian":
        medium = {"type": "bell", "a": medium["sigma"] * factor, "b": 2, "c": medium["c"]}
    elif medium["type"] == "bell":
        medium = {"type": "gaussian", "sigma": medium["a"] / factor, "c": medium["c"]}
    else:
        raise FuzzyError("Для эксперимента с одинаковой шириной Impact.Medium должна быть gaussian или bell.")
    alternative["memberships"]["impact"]["Medium"] = medium
    sensitivity = copy.deepcopy(baseline)
    sensitivity["memberships"]["impact"]["Low"]["c"] += 2
    medium = sensitivity["memberships"]["impact"]["Medium"]
    medium["sigma" if medium["type"] == "gaussian" else "a"] *= 1.1
    sensitivity["memberships"]["urgency"]["High"]["c"] -= 0.3
    result = dict(zip(SCENARIOS, (baseline, product, alternative, sensitivity)))
    for variant in result.values():
        Model.from_dict(variant)
    return result


def plots(configs, results, output):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        raise FuzzyError("Для графиков установите зависимости: python -m pip install -r lab3/requirements.txt") from None

    models = {name: Model.from_dict(config) for name, config in configs.items()}
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10})
    colors = {"Low": "#2463a5", "Medium": "#dd8b13", "High": "#27834c"}
    fig, axes = plt.subplots(1, 2, figsize=(12, 4), constrained_layout=True)
    for ax, (variable, upper) in zip(axes, (("impact", 100), ("urgency", 10))):
        xs = [upper * i / 600 for i in range(601)]
        for term, fn in models["baseline"].memberships[variable].items():
            ax.plot(xs, [fn(x) for x in xs], label=term, color=colors[term])
        ax.set(xlabel="Impact, %" if variable == "impact" else "Urgency", ylabel="Степень принадлежности",
               title=variable.capitalize(), ylim=(-0.02, 1.05))
        ax.grid(alpha=0.25)
        ax.legend()
    fig.savefig(output / "memberships.png", dpi=160)
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(8, 4), constrained_layout=True)
    xs = [100 * i / 600 for i in range(601)]
    for name, style in (("baseline", "-"), ("alternative", "--")):
        fn = models[name].memberships["impact"]["Medium"]
        ax.plot(xs, [fn(x) for x in xs], style, label=fn.kind)
    ax.set(xlabel="Impact, %", ylabel="Степень принадлежности", title="Эксперимент 2: одинаковые центр и FWHM")
    ax.grid(alpha=0.25)
    ax.legend()
    fig.savefig(output / "alternative.png", dpi=160)
    plt.close(fig)

    changed = (("impact", "Low", 100), ("impact", "Medium", 100), ("urgency", "High", 10))
    fig, axes = plt.subplots(1, 3, figsize=(14, 4), constrained_layout=True)
    for ax, (variable, term, upper) in zip(axes, changed):
        xs = [upper * i / 600 for i in range(601)]
        for name, label, style in (("baseline", "До", "-"), ("sensitivity", "После", "--")):
            fn = models[name].memberships[variable][term]
            ax.plot(xs, [fn(x) for x in xs], style, label=label)
        ax.set(xlabel=variable, ylabel="Степень принадлежности", title=f"{variable}.{term}")
        ax.grid(alpha=0.25)
        ax.legend()
    fig.savefig(output / "sensitivity.png", dpi=160)
    plt.close(fig)

    fig, axes = plt.subplots(2, 1, figsize=(12, 8), constrained_layout=True)
    for ax, method in zip(axes, ("wa", "rms")):
        for name, batch in results.items():
            ax.plot(range(1, len(batch) + 1), [r[method] for r in batch], marker="o", label=name)
        ax.set(xlabel="Инцидент", ylabel=f"Priority ({method.upper()})", ylim=(0, 105))
        ax.set_xticks(range(1, len(results["baseline"]) + 1),
                      [r["incident"]["id"] for r in results["baseline"]], rotation=30)
        ax.grid(alpha=0.25)
        ax.legend(ncol=2)
    fig.savefig(output / "priorities.png", dpi=160)
    plt.close(fig)


def generate_report(config_path, input_path, output):
    config, data = read_json(config_path), read_json(input_path)
    incidents = validate_incidents(data)
    configs = configurations(config)
    results = {name: run_batch(Model.from_dict(variant), data) for name, variant in configs.items()}
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    plots(configs, results, output)
    snapshots = output / "configs"
    snapshots.mkdir(exist_ok=True)

    def save_json(path, value):
        path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8")

    save_json(output / "incidents.json", data)
    for name, variant in configs.items():
        save_json(snapshots / f"{name}.json", variant)
        save_json(output / f"{name}.json", results[name])
        (output / f"{name}.txt").write_text(render_batch(results[name]), encoding="utf-8")

    lines = ["# Лабораторная работа №3. Нечёткая приоритезация IT-инцидентов", "",
             "Казанов Амир, Б24-507. Общая конфигурация из методички; N=12 в списке группы не используется как параметр модели.", "",
             "## Цель и модель", "",
             "Сугено нулевого порядка: каждое правило выдаёт константу z. Входы: Impact ∈ [0;100], "
             "Urgency ∈ [0;10]; выход Priority ∈ [0;100]. Для каждого входа используются термы Low, Medium, High.", "",
             f"В исследуемой конфигурации {len(configs['baseline']['rules'])} правил. "
             "В конфигурации методички R5 и R6 содержат по две конъюнктивные ветви, объединённые ИЛИ; "
             "у каждого такого правила один итоговый вес.", "",
             table(["Правило", "Условие", "Заключение z"],
                   [(r.id, r.condition.text(), f"{r.priority:.3f}")
                    for r in Model.from_dict(configs["baseline"]).rules]), "",
             "WA = Σ(alpha·z)/Σalpha. RMS = sqrt(Σ(alpha·z²)/Σalpha). WA — стандартный выход Сугено; "
             "RMS дополнительно вычисляется по требованию методички. При неотрицательных z выполняется RMS ≥ WA: "
             "RMS² − WA² — взвешенная дисперсия заключений. Вклад RMS в протоколе — вклад в RMS²; "
             "после их суммирования извлекается один квадратный корень.", "",
             "Все расчёты выполняются без промежуточного округления. В тексте три знака после запятой; "
             "в JSON сохранены значения float. Активность и сортировка определяются до округления. "
             "Для базовых гладких функций все семь правил могут быть активны, даже если отображается 0.000. "
             "При отсутствии активных правил выводится отказ от расчёта. При равных приоритетах сохраняется входной порядок.", "",
             "## Исходные данные и обоснования", "",
             "Далее приведены учебные предположения о сервисах, а не измеренные показатели реальной организации. "
             "Impact = affected_users / total_users · 100%. Срочность выбирается независимо от масштаба.", "",
             table(["ID", "Инцидент", "Всего", "Затронуто", "Impact", "Urgency", "Обоснование"],
                   [(r["id"], r.get("description", "—"), r.get("total_users", "—"), r.get("affected_users", "—"),
                     f"{r['impact']:.3f}", f"{r['urgency']:.3f}", r.get("justification", "Не задано пользователем"))
                    for r in incidents]), "", "## Функции принадлежности", "",
             table(["Переменная", "Терм", "Тип", "Параметры"],
                   [(v, t, fn["type"], ", ".join(f"{k}={value}" for k, value in fn.items() if k != "type"))
                    for v, terms in configs["baseline"]["memberships"].items() for t, fn in terms.items()]), "",
             "![Базовые функции принадлежности](memberships.png)", "", "## Сравнение результатов", ""]
    headers = ["ID"] + [f"{name} {method.upper()}" for name in results for method in ("wa", "rms")]
    rows = [(r["id"],) + tuple(f"{results[name][i][method]:.3f}" for name in results for method in ("wa", "rms"))
            for i, r in enumerate(incidents)]
    lines += [table(headers, rows), "", "![Приоритеты во всех экспериментах](priorities.png)", "",
              "## Эксперимент 1. Выбор операций", "",
              "Сравниваются min/max и произведение/вероятностная сумма на одинаковых данных. "
              "Произведение не превосходит минимума, а вероятностная сумма не меньше максимума. "
              "Однако ветви R5/R6 при смене пары сначала получают другие значения И; поэтому итоговую "
              "активацию этих правил нельзя предсказать только по свойству ИЛИ. "
              "WA и RMS зависят от относительных, нормированных весов, поэтому общий знак изменения приоритета не фиксирован.", "",
              "Таблица изменений степеней активации (product − baseline):", "",
              table(["ID"] + [r.id for r in Model.from_dict(configs["baseline"]).rules],
                    [(incidents[i]["id"],) + tuple(f"{after['alpha'] - before['alpha']:+.3f}"
                     for before, after in zip(results["baseline"][i]["rules"], results["product"][i]["rules"]))
                     for i in range(len(incidents))]), "",
              "## Эксперимент 2. Тип функции", "",
              "Меняется только Impact.Medium: gaussian ↔ bell. Центр сохраняется. "
              "Для гауссовой функции FWHM = 2·sigma·sqrt(2·ln 2), для bell — 2·a. "
              "Поэтому a = sigma·sqrt(2·ln 2); при исходной gaussian sigma=18 получаем a≈21.193, b=2. "
              "Совпадение центра и ширины на половине высоты не означает совпадения формы: "
              "bell с b=2 имеет более плоскую вершину и более тяжёлые дальние хвосты. "
              "Изменяются веса правил с Impact.Medium (R3, R4, R6), затем нормировка меняет доли всех правил.", "",
              "Параметры альтернативы: `" + json.dumps(configs["alternative"]["memberships"]["impact"]["Medium"], ensure_ascii=False) + "`.", "",
              "![Замена типа функции](alternative.png)", "",
              "## Эксперимент 3. Чувствительность", "",
              "Одновременно изменены три функции: Impact.Low.c на +2 п.п.; ширина Impact.Medium на +10%; "
              "Urgency.High.c на −0.3. Все остальные параметры и данные сохранены. "
              "Убывающий Low сдвигается вправо: принадлежность Low на тех же входах увеличивается; Medium становится шире; "
              "High по срочности начинает активироваться раньше. Из-за нормировки направление изменения "
              "итогового приоритета определяется всей базой правил. Это учебный анализ настроек, не оценка статистической значимости.", "",
              "![Три изменённые функции](sensitivity.png)", "", "## Изменения приоритетов и порядка обработки", ""]
    for name in ("product", "alternative", "sensitivity"):
        lines += [f"### {SCENARIOS[name]}", ""]
        changes = []
        for method in ("wa", "rms"):
            old_rank = {r["incident"]["id"]: i for i, r in enumerate(rank(results["baseline"], method), 1)}
            new_rank = {r["incident"]["id"]: i for i, r in enumerate(rank(results[name], method), 1)}
            maximum = max(abs(a[method] - b[method]) for a, b in zip(results[name], results["baseline"]))
            moved = sum(old_rank[key] != new_rank[key] for key in old_rank)
            lines += [f"{method.upper()}: максимальное абсолютное изменение {maximum:.3f}; "
                      f"изменили место {moved} из {len(incidents)} инцидентов.", ""]
            for before, after in zip(results["baseline"], results[name]):
                rid = before["incident"]["id"]
                changes.append((rid, method.upper(), f"{before[method]:.3f}", f"{after[method]:.3f}",
                                f"{after[method] - before[method]:+.3f}", old_rank[rid], new_rank[rid]))
        lines += [table(["ID", "Метод", "До", "После", "Разница", "Место до", "Место после"], changes), ""]
    lines += ["Изменение места означает другой порядок работы при последовательной обработке заявок. "
              "Даже при небольшом изменении численного приоритета близкие инциденты могут поменяться местами. "
              "Если в данном наборе порядок сохранился, это не доказывает устойчивость на любых входах. "
              "Эксперимент с тремя настройками оценивает их совместный эффект и не выделяет вклад каждой отдельно.", "",
              "## Воспроизведение", "", "Из корня репозитория:", "",
              "```bash\npython -m pip install -r lab3/requirements.txt\n"
              "python lab3/lab3.py report --output lab3/reports\n"
              "python -m unittest discover -s lab3 -p 'test_*.py' -v\n```", "",
              "Для повторного расчёта отдельного опыта используйте снимок его конфигурации, например:", "",
              "```bash\npython lab3/lab3.py run --config lab3/reports/configs/product.json "
              "--input lab3/reports/incidents.json\n```", "",
              "В папке отчёта находятся снимок входных данных, четыре конфигурации, четыре JSON-протокола "
              "с полной точностью и четыре текстовых протокола. Полный текстовый вывод также включён ниже.", "",
              "## Полные протоколы", ""]
    for name in results:
        lines += [f"### {SCENARIOS[name]}", "", "```text", render_batch(results[name]).rstrip(), "```", ""]
    path = output / "report.md"
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
