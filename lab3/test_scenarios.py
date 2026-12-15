"""Исполнение демонстрационных сценариев прямо из Markdown."""

from pathlib import Path
import re
import shlex
import unittest

from test_cli import cli


def scenarios():
    document = (Path(__file__).resolve().parent / "scenarios.md").read_text(encoding="utf-8")
    result = []
    for section in re.split(r"(?m)^## ", document)[1:]:
        args = re.findall(r"(?ms)^```args\n(.*?)\n```", section)
        expected = re.findall(r"(?ms)^```expected\n(.*?)\n```", section)
        if not args and not expected:
            continue
        if len(args) != 1 or len(expected) != 1:
            raise ValueError("Неверные блоки сценария")
        result.append((section.splitlines()[0], shlex.split(args[0]), expected[0],
                       2 if "exit=2" in section else 0))
    if len(result) < 12:
        raise ValueError("Ожидалось не менее 12 сценариев")
    return result


class ScenarioTests(unittest.TestCase):
    pass


def make_test(args, expected, code):
    def test(self):
        process = cli(*args)
        self.assertEqual(process.returncode, code, process.stderr)
        combined = process.stdout + process.stderr
        for line in expected.splitlines():
            self.assertIn(line, combined)
        self.assertNotIn("Traceback", combined)
        if code:
            self.assertNotIn("Priority (WA)", process.stdout)
    return test


for index, (title, args, expected, code) in enumerate(scenarios(), 1):
    test = make_test(args, expected, code)
    test.__doc__ = title
    setattr(ScenarioTests, f"test_scenario_{index:02}", test)


if __name__ == "__main__":
    unittest.main(verbosity=2)
