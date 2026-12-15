"""Независимый числовой эталон, свойства модели и ошибки входа."""

import copy
from decimal import Decimal, localcontext
from fractions import Fraction
import math
from pathlib import Path
import random
import tempfile
import unittest

from fuzzy import (Condition, FuzzyError, Membership, Model, infer, rank,
                   read_json, run_batch, validate_incidents)
from experiments import configurations


ROOT = Path(__file__).resolve().parent


def base():
    return read_json(ROOT / "configs/base.json")


def event(impact=30, urgency=7, rid="TEST"):
    return {"id": rid, "impact": impact, "urgency": urgency}


def oracle(impact, urgency, operators):
    """Прямой расчёт базовых семи правил в Decimal, без кода исследуемой модели."""
    with localcontext() as ctx:
        ctx.prec = 55
        d = lambda x: Decimal(str(x))
        def sigmoid(x, a, c):
            return 1 / (1 + (-d(a) * (d(x) - d(c))).exp())
        il, im, ih = (sigmoid(impact, '-0.12', 25),
                      (-(d(impact) - 50) ** 2 / (2 * 18 ** 2)).exp(), sigmoid(impact, '.12', 75))
        ul, um, uh = (sigmoid(urgency, '-1.2', 3),
                      1 / (1 + ((d(urgency) - 5) / 2) ** 4), sigmoid(urgency, '1.2', 7))
        if operators == "minmax":
            weights = [min(il, ul), min(il, um), min(im, ul), min(im, um),
                       max(min(il, uh), min(ih, ul)), max(min(im, uh), min(ih, um)), min(ih, uh)]
        else:
            a, b, c, e = il * uh, ih * ul, im * uh, ih * um
            weights = [il * ul, il * um, im * ul, im * um, a + b - a * b, c + e - c * e, ih * uh]
        z = [0, 25, 30, 50, 57, 82, 100]
        total = sum(weights)
        wa = sum(w * v for w, v in zip(weights, z)) / total
        rms = (sum(w * v ** 2 for w, v in zip(weights, z)) / total).sqrt()
        return float(wa), float(rms), [float(w) for w in weights]


class MembershipTests(unittest.TestCase):
    def test_centers_and_half_width(self):
        constant = Membership.from_dict({"type": "sigmoid", "a": 0, "c": -1e308})
        self.assertEqual(constant(1e308), .5)
        for a in (-1.2, 1.2):
            fn = Membership.from_dict({"type": "sigmoid", "a": a, "c": 3})
            self.assertEqual(fn(3), .5)
            self.assertEqual(fn(4) > fn(2), a > 0)
        fn = Membership.from_dict({"type": "gaussian", "c": 50, "sigma": 18})
        self.assertEqual(fn(50), 1)
        self.assertAlmostEqual(fn(68), math.exp(-.5), places=15)
        self.assertEqual(fn(32), fn(68))
        fn = Membership.from_dict({"type": "bell", "a": 2, "b": 2, "c": 5})
        self.assertEqual(fn(5), 1)
        self.assertEqual(fn(3), .5)
        self.assertEqual(fn(7), .5)

    def test_stable_extreme_parameters(self):
        for params in ({"type": "sigmoid", "a": 1e308, "c": 0},
                       {"type": "sigmoid", "a": -1e308, "c": 0},
                       {"type": "gaussian", "c": 0, "sigma": 1e-300},
                       {"type": "bell", "a": 1, "b": 1e308, "c": 0}):
            fn = Membership.from_dict(params)
            for x in (-100, 0, 1, 100):
                with self.subTest(params=params, x=x):
                    self.assertTrue(0 <= fn(x) <= 1)

    def test_invalid_parameters(self):
        cases = [None, {}, {"type": []}, {"type": "triangle"},
                 {"type": "gaussian", "sigma": 0, "c": 0},
                 {"type": "gaussian", "sigma": -1, "c": 0},
                 {"type": "bell", "a": -1, "b": 2, "c": 0},
                 {"type": "bell", "a": 1, "b": 0, "c": 0}]
        for value in (True, "2", None, math.inf, math.nan, 10 ** 1000):
            cases.append({"type": "gaussian", "sigma": value, "c": 0})
        for case in cases:
            with self.subTest(case=case), self.assertRaises(FuzzyError):
                Membership.from_dict(case)


class InferenceTests(unittest.TestCase):
    def test_decimal_oracle_grid_and_random(self):
        rng = random.Random(1203)
        points = [(i, u) for i in (0, 25, 30, 50, 75, 100) for u in (0, 3, 5, 7, 10)]
        points += [(rng.uniform(0, 100), rng.uniform(0, 10)) for _ in range(200)]
        points += [(r["impact"], r["urgency"]) for r in read_json(ROOT / "data/incidents.json")["incidents"]]
        for operators in ("minmax", "product"):
            config = base()
            config["operators"] = operators
            model = Model.from_dict(config)
            for impact, urgency in points:
                with self.subTest(operators=operators, impact=impact, urgency=urgency):
                    actual = infer(model, event(impact, urgency))
                    wa, rms, alphas = oracle(impact, urgency, operators)
                    self.assertAlmostEqual(actual["wa"], wa, places=11)
                    self.assertAlmostEqual(actual["rms"], rms, places=11)
                    for trace, alpha in zip(actual["rules"], alphas):
                        self.assertAlmostEqual(trace["alpha"], alpha, places=14)
                    self.assertLessEqual(actual["wa"], actual["rms"] + 1e-12)
                    self.assertTrue(0 <= actual["wa"] <= 100)
                    self.assertTrue(0 <= actual["rms"] <= 100)

    def test_compound_rules_have_one_weight(self):
        config = base()
        for variable, center in (("impact", 50), ("urgency", 5)):
            config["memberships"][variable] = {
                term: {"type": "sigmoid", "a": 1, "c": center} for term in ("Low", "Medium", "High")}
        for operators in ("minmax", "product"):
            config["operators"] = operators
            result = infer(Model.from_dict(config), event(50, 5))
            self.assertEqual(len(result["rules"]), 7)
            if operators == "minmax":
                self.assertEqual([r["alpha"] for r in result["rules"]], [.5] * 7)
                self.assertAlmostEqual(result["wa"], float(Fraction(344, 7)), places=12)
            else:
                self.assertEqual([r["alpha"] for r in result["rules"]], [.25] * 4 + [.4375, .4375, .25])
                self.assertAlmostEqual(result["wa"], float(Fraction(1793, 34)), places=12)
                self.assertNotAlmostEqual(result["wa"], 120.75 / 2.25)

    def test_nested_conditions(self):
        leaf = lambda t: {"variable": "impact", "term": t}
        condition = Condition.from_dict({"and": [leaf("Low"), {"or": [leaf("Medium"), leaf("High")]}]})
        values = {"impact": {"Low": .4, "Medium": .3, "High": .7}}
        trace = condition.evaluate(values, "product")
        self.assertAlmostEqual(trace["value"], .4 * (.3 + .7 - .3 * .7))
        self.assertEqual(len(trace["children"][1]["children"]), 2)

    def test_contributions_and_constant_conclusions(self):
        for z in (0, 36, 100):
            config = base()
            for rule in config["rules"]:
                rule["priority"] = z
            result = infer(Model.from_dict(config), event())
            self.assertAlmostEqual(result["wa"], z, places=12)
            self.assertAlmostEqual(result["rms"], z, places=12)
            self.assertAlmostEqual(sum(r["weight"] for r in result["rules"]), 1)
            self.assertAlmostEqual(sum(r["wa_contribution"] for r in result["rules"]), result["wa"])
            self.assertAlmostEqual(sum(r["rms_square_contribution"] for r in result["rules"]), result["rms"] ** 2)
            for impact, urgency in ((0, 0), (100, 10), (2.38, 7.91), (44.92, 6.04)):
                boundary = infer(Model.from_dict(config), event(impact, urgency))
                self.assertEqual(boundary["wa"], float(z))
                self.assertEqual(boundary["rms"], float(z))

    def test_zero_activation_refuses_result(self):
        config = base()
        for variable in config["memberships"]:
            for term in config["memberships"][variable]:
                config["memberships"][variable][term] = {"type": "gaussian", "c": 1e200, "sigma": 1e-100}
        with self.assertRaisesRegex(FuzzyError, "нет активных правил"):
            infer(Model.from_dict(config), event())

    def test_tiny_weights_preserve_priority(self):
        # exp(-740) — субнормальный положительный float. Отношение весов всё ещё определено.
        config = base()
        for variable in config["memberships"]:
            for term in config["memberships"][variable]:
                config["memberships"][variable][term] = {"type": "sigmoid", "a": 1, "c": 740}
        config["rules"] = [{"id": "TINY", "if": {"variable": "impact", "term": "Low"}, "priority": .001}]
        result = infer(Model.from_dict(config), event(0, 0))
        self.assertGreater(result["alpha_sum"], 0)
        self.assertAlmostEqual(result["wa"], .001)
        self.assertAlmostEqual(result["rms"], .001)

    def test_stable_ranking_before_display_rounding(self):
        rows = [{"incident": {"id": "A"}, "wa": 1.0001, "rms": 3},
                {"incident": {"id": "B"}, "wa": 1.0002, "rms": 3}]
        self.assertEqual([r["incident"]["id"] for r in rank(rows)], ["B", "A"])
        self.assertEqual([r["incident"]["id"] for r in rank(rows, "rms")], ["A", "B"])

    def test_experiment_isolation_and_half_width(self):
        config = base()
        original = copy.deepcopy(config)
        variants = configurations(config)
        self.assertEqual(config, original)
        self.assertEqual(variants["product"]["memberships"], config["memberships"])
        self.assertEqual(variants["alternative"]["rules"], config["rules"])
        changed = [(v, t) for v, terms in config["memberships"].items() for t, fn in terms.items()
                   if fn != variants["sensitivity"]["memberships"][v][t]]
        self.assertEqual(len(changed), 3)
        for name in ("baseline", "alternative"):
            fn = Model.from_dict(variants[name]).memberships["impact"]["Medium"]
            self.assertAlmostEqual(fn(50 + 18 * math.sqrt(2 * math.log(2))), .5)


class ValidationTests(unittest.TestCase):
    def test_bad_incidents(self):
        cases = [None, [], {}, {"incidents": []}, {"incidents": "bad"}]
        for change in ({"id": []}, {"id": ""}, {"id": True}, {"impact": -1}, {"impact": 101},
                       {"urgency": -1}, {"urgency": 11}, {"impact": True}, {"impact": "30"},
                       {"urgency": math.nan}, {"impact": math.inf}, {"impact": 10 ** 1000},
                       {"total_users": 100}, {"total_users": 0, "affected_users": 0},
                       {"total_users": 10, "affected_users": 11},
                       {"total_users": 100, "affected_users": 5},
                       {"total_users": True, "affected_users": 1}, {"unknown": 5}):
            row = event()
            row.update(change)
            cases.append({"incidents": [row]})
        cases += [{"incidents": [event(), event()]}, {"incidents": [{"id": "X", "impact": 30}]}]
        for case in cases:
            with self.subTest(case=case), self.assertRaises(FuzzyError):
                validate_incidents(case)

    def test_valid_boundary_and_user_counts(self):
        data = read_json(ROOT / "data/incidents.json")
        self.assertEqual(len(run_batch(Model.from_dict(base()), data)), 10)
        validate_incidents({"incidents": [event(0, 0, "A"), event(100, 10, "B")]})

    def test_bad_configurations(self):
        cases = [None, {}, {"operators": "unknown"}, {"rules": []}, {"memberships": []}]
        for change in cases[2:]:
            config = base()
            config.update(change)
            cases.append(config)
        # Отдельно проверяем формы, которые не должны приводить к TypeError/KeyError.
        for condition in ({"variable": [], "term": "Low"}, {"variable": "impact", "term": []},
                          {"and": []}, {"or": [None, None]}, {"xor": []}, {}):
            config = base()
            config["rules"][0]["if"] = condition
            cases.append(config)
        config = base()
        config["rules"][1]["id"] = "R1"
        cases.append(config)
        config = base()
        config["rules"][0]["priority"] = 101
        cases.append(config)
        for case in cases:
            with self.subTest(case=case), self.assertRaises(FuzzyError):
                Model.from_dict(case)

    def test_bad_json_and_duplicate_keys(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "bad.json"
            for value in ('{', '{"a":1,"a":2}', '{"a": NaN}', '{"a": Infinity}'):
                path.write_text(value, encoding="utf-8")
                with self.subTest(value=value), self.assertRaises(FuzzyError):
                    read_json(path)
        with self.assertRaises(FuzzyError):
            read_json(ROOT / "missing.json")


if __name__ == "__main__":
    unittest.main(verbosity=2)
