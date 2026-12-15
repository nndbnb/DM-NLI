"""Проверки настоящих консольных запусков и воспроизведения отчёта."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from fuzzy import Model, read_json, run_batch
from lab3 import render_batch


ROOT = Path(__file__).resolve().parent
PROGRAM = ROOT / "lab3.py"


def cli(*args, stdin=None, cwd=None):
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    return subprocess.run([sys.executable, str(PROGRAM), *map(str, args)],
                          input=stdin, text=True, encoding="utf-8", capture_output=True,
                          timeout=45, cwd=cwd, env=env)


class CliTests(unittest.TestCase):
    def test_default_batch_any_working_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            process = cli("run", "--summary", cwd=tmp)
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertIn("INC-010", process.stdout)
        self.assertIn("98.447", process.stdout)
        self.assertIn("Рейтинг по RMS", process.stdout)

    def test_json_trace_and_operator_override(self):
        process = cli("eval", "--impact", 50, "--urgency", 5, "--operators", "product", "--json")
        self.assertEqual(process.returncode, 0, process.stderr)
        result = json.loads(process.stdout)["results"][0]
        self.assertEqual(result["operators"], "product")
        self.assertEqual(len(result["rules"]), 7)
        r5 = result["rules"][4]
        self.assertEqual(len(r5["tree"]["children"]), 2)
        self.assertEqual(len(r5["tree"]["children"][0]["children"]), 2)

    def test_bad_numeric_arguments(self):
        for value in ("nan", "inf", "-1", "101", "text"):
            with self.subTest(value=value):
                process = cli("eval", "--impact", value, "--urgency", 5)
                self.assertEqual(process.returncode, 2)
                self.assertNotIn("Traceback", process.stderr)
                self.assertNotIn("Priority (WA)", process.stdout)

    def test_invalid_file_does_not_write_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            path, output = Path(tmp) / "bad.json", Path(tmp) / "result.txt"
            # Ошибка во втором инциденте: первый тоже не выводится как успешный пакет.
            path.write_text('{"incidents":[{"id":"A","impact":30,"urgency":7},'
                            '{"id":"B","impact":true,"urgency":5}]}', encoding="utf-8")
            process = cli("run", "--input", path, "--output", output)
            self.assertEqual(process.returncode, 2)
            self.assertFalse(output.exists())
            self.assertNotIn("Traceback", process.stderr)

    def test_missing_file(self):
        process = cli("run", "--input", ROOT / "absent.json")
        self.assertEqual(process.returncode, 2)
        self.assertNotIn("Traceback", process.stderr)

    def test_save_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp) / "nested" / "result.json"
            process = cli("run", "--json", "--output", output)
            self.assertEqual(process.returncode, 0, process.stderr)
            payload = json.loads(output.read_text(encoding="utf-8"))
            self.assertEqual(len(payload["results"]), 10)

    def test_menu_manual_and_recovery_from_error(self):
        process = cli(stdin="2\n\n101\n5\n2\nproduct\n30\n7\n0\n")
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertIn("Ошибка:", process.stdout)
        self.assertIn("Инцидент: MANUAL", process.stdout)
        self.assertIn("Операции: product", process.stdout)

    def test_menu_batch_and_eof(self):
        process = cli(stdin="1\n\n")
        self.assertEqual(process.returncode, 0, process.stderr)
        self.assertIn("INC-010", process.stdout)
        process = cli(stdin="")
        self.assertEqual(process.returncode, 0)

    def test_no_rules_activated(self):
        config = read_json(ROOT / "configs/base.json")
        for terms in config["memberships"].values():
            for term in terms:
                terms[term] = {"type": "gaussian", "c": 1e100, "sigma": 1e-100}
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "zero.json"
            path.write_text(json.dumps(config), encoding="utf-8")
            process = cli("eval", "--config", path, "--impact", 30, "--urgency", 7)
        self.assertEqual(process.returncode, 2)
        self.assertIn("нет активных правил", process.stderr)
        self.assertNotIn("Priority (WA)", process.stdout)

    def test_saved_reports_match_current_code(self):
        # Проверяем все сохранённые выводы, а не только наличие файлов.
        data = read_json(ROOT / "reports/incidents.json")
        for name in ("baseline", "product", "alternative", "sensitivity"):
            with self.subTest(name=name):
                model = Model.from_dict(read_json(ROOT / f"reports/configs/{name}.json"))
                actual = run_batch(model, data)
                self.assertEqual(actual, read_json(ROOT / f"reports/{name}.json"))
                text = (ROOT / f"reports/{name}.txt").read_text(encoding="utf-8")
                self.assertEqual(render_batch(actual), text)
                self.assertIn(text.rstrip(), (ROOT / "reports/report.md").read_text(encoding="utf-8"))

    def test_generate_report(self):
        try:
            import matplotlib  # noqa: F401
        except ImportError:
            self.skipTest("Графики требуют установки lab3/requirements.txt")
        with tempfile.TemporaryDirectory() as tmp:
            process = cli("report", "--output", tmp)
            self.assertEqual(process.returncode, 0, process.stderr)
            self.assertEqual((Path(tmp) / "report.md").read_bytes(),
                             (ROOT / "reports/report.md").read_bytes())
            for name in ("memberships", "alternative", "sensitivity", "priorities"):
                self.assertGreater((Path(tmp) / f"{name}.png").stat().st_size, 1000)


if __name__ == "__main__":
    unittest.main(verbosity=2)
