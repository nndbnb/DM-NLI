"""Нечёткая модель Сугено нулевого порядка. Только стандартная библиотека."""

from dataclasses import dataclass
import json
import math
from pathlib import Path


class FuzzyError(ValueError):
    """Ошибка данных, конфигурации или невозможность вычислить приоритет."""


TERMS = ("Low", "Medium", "High")
DOMAINS = {"impact": (0.0, 100.0), "urgency": (0.0, 10.0)}
OPERATORS = ("minmax", "product")


def number(value, label, lower=None, upper=None):
    # bool является подклассом int, но не допустимым измерением.
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise FuzzyError(f"{label}: требуется число.")
    try:
        value = float(value)
    except (ValueError, OverflowError):
        raise FuzzyError(f"{label}: число не представимо в формате float.") from None
    if not math.isfinite(value):
        raise FuzzyError(f"{label}: требуется конечное число, без NaN и Infinity.")
    if lower is not None and value < lower or upper is not None and value > upper:
        raise FuzzyError(f"{label}: значение вне диапазона [{lower}; {upper}].")
    return value


def keys(value, required, label, optional=()):
    if not isinstance(value, dict):
        raise FuzzyError(f"{label}: требуется объект JSON.")
    missing = set(required) - value.keys()
    extra = value.keys() - set(required) - set(optional)
    if missing or extra:
        raise FuzzyError(f"{label}: отсутствуют поля {sorted(missing)}; неизвестные поля {sorted(extra)}.")


def read_json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise FuzzyError(f"JSON: повторное поле {key!r}.")
            result[key] = value
        return result

    def invalid_constant(value):
        raise FuzzyError(f"JSON: недопустимое число {value}.")

    try:
        return json.loads(Path(path).read_text(encoding="utf-8-sig"),
                          object_pairs_hook=unique, parse_constant=invalid_constant)
    except (OSError, UnicodeError, json.JSONDecodeError, RecursionError) as error:
        raise FuzzyError(f"Не удалось прочитать JSON {path}: {error}") from None


@dataclass(frozen=True)
class Membership:
    kind: str
    c: float
    a: float = 0.0
    b: float = 0.0
    sigma: float = 0.0

    @classmethod
    def from_dict(cls, data, label="Функция принадлежности"):
        if not isinstance(data, dict) or not isinstance(data.get("type"), str):
            raise FuzzyError(f"{label}: укажите строковый type.")
        kind = data["type"]
        fields = {"sigmoid": ("a", "c"), "gaussian": ("c", "sigma"),
                  "bell": ("a", "b", "c")}
        if kind not in fields:
            raise FuzzyError(f"{label}: неизвестный тип {kind!r}.")
        keys(data, ("type",) + fields[kind], label)
        params = {key: number(data[key], f"{label}.{key}") for key in fields[kind]}
        if kind == "gaussian" and params["sigma"] <= 0:
            raise FuzzyError(f"{label}: sigma должна быть положительной.")
        if kind == "bell" and (params["a"] <= 0 or params["b"] <= 0):
            raise FuzzyError(f"{label}: a и b должны быть положительными.")
        return cls(kind, **params)

    def __call__(self, x):
        x = number(x, "Аргумент функции")
        if self.kind == "sigmoid":
            if self.a == 0:
                return 0.5
            t = self.a * (x - self.c)
            # exp вызывается только для неположительного аргумента.
            e = math.exp(-abs(t))
            value = 1 / (1 + e) if t >= 0 else e / (1 + e)
        elif self.kind == "gaussian":
            t = (x - self.c) / self.sigma
            value = math.exp(-0.5 * t * t)
        else:
            distance = abs(x - self.c)
            if distance == 0:
                value = 1.0
            else:
                # Логарифмическая форма исключает переполнение степени.
                t = (math.log(distance) - math.log(self.a)) * self.b * 2
                e = math.exp(-abs(t))
                value = e / (1 + e) if t >= 0 else 1 / (1 + e)
        if not math.isfinite(value) or not 0 <= value <= 1:
            raise FuzzyError("Функция вернула значение вне [0; 1].")
        return value


@dataclass(frozen=True)
class Condition:
    op: str
    variable: str = ""
    term: str = ""
    children: tuple = ()

    @classmethod
    def from_dict(cls, data, depth=0):
        if depth > 16:
            raise FuzzyError("Условие правила: более 16 уровней вложенности.")
        if not isinstance(data, dict):
            raise FuzzyError("Условие правила должно быть объектом.")
        if "variable" in data:
            keys(data, ("variable", "term"), "Элементарное условие")
            if (not isinstance(data["variable"], str) or data["variable"] not in DOMAINS
                    or data["term"] not in TERMS):
                raise FuzzyError("Неизвестная переменная или терм в условии правила.")
            return cls("term", data["variable"], data["term"])
        if len(data) != 1 or next(iter(data)) not in ("and", "or"):
            raise FuzzyError("Составное условие должно содержать and или or.")
        op, parts = next(iter(data.items()))
        if not isinstance(parts, list) or not 2 <= len(parts) <= 16:
            raise FuzzyError("and/or должны содержать от 2 до 16 условий.")
        return cls(op, children=tuple(cls.from_dict(part, depth + 1) for part in parts))

    def text(self):
        if self.op == "term":
            return f"{self.variable}.{self.term}"
        return "(" + (" И " if self.op == "and" else " ИЛИ ").join(c.text() for c in self.children) + ")"

    def evaluate(self, memberships, operators):
        if self.op == "term":
            value = memberships[self.variable][self.term]
            return {"condition": self.text(), "value": value, "children": []}
        children = [c.evaluate(memberships, operators) for c in self.children]
        values = [c["value"] for c in children]
        value = values[0]
        for other in values[1:]:
            if self.op == "and":
                value = min(value, other) if operators == "minmax" else value * other
            else:
                value = max(value, other) if operators == "minmax" else value + (1 - value) * other
        return {"condition": self.text(), "value": value, "children": children}


@dataclass(frozen=True)
class Rule:
    id: str
    condition: Condition
    priority: float


@dataclass(frozen=True)
class Model:
    operators: str
    memberships: dict
    rules: tuple

    @classmethod
    def from_dict(cls, data):
        keys(data, ("operators", "memberships", "rules"), "Конфигурация")
        if data["operators"] not in OPERATORS:
            raise FuzzyError("operators: допустимы minmax и product.")
        keys(data["memberships"], DOMAINS, "memberships")
        memberships = {}
        for variable in DOMAINS:
            terms = data["memberships"][variable]
            keys(terms, TERMS, f"memberships.{variable}")
            memberships[variable] = {term: Membership.from_dict(terms[term], f"{variable}.{term}")
                                     for term in TERMS}
        rules = data["rules"]
        if not isinstance(rules, list) or not 1 <= len(rules) <= 1000:
            raise FuzzyError("rules: требуется от 1 до 1000 правил.")
        parsed, ids = [], set()
        for index, rule in enumerate(rules, 1):
            keys(rule, ("id", "if", "priority"), f"Правило {index}")
            rid = rule["id"]
            if not isinstance(rid, str) or not rid.strip() or rid in ids:
                raise FuzzyError(f"Правило {index}: нужен уникальный непустой строковый id.")
            ids.add(rid)
            parsed.append(Rule(rid, Condition.from_dict(rule["if"]),
                               number(rule["priority"], f"{rid}.priority", 0, 100)))
        return cls(data["operators"], memberships, tuple(parsed))


def validate_incidents(data):
    keys(data, ("incidents",), "Входные данные")
    rows = data["incidents"]
    if not isinstance(rows, list) or not rows:
        raise FuzzyError("incidents: нужен непустой список.")
    incidents, ids = [], set()
    for index, row in enumerate(rows, 1):
        keys(row, ("id", "impact", "urgency"), f"Инцидент {index}",
             ("description", "total_users", "affected_users", "justification"))
        rid = row["id"]
        if not isinstance(rid, str) or not rid.strip() or rid in ids:
            raise FuzzyError(f"Инцидент {index}: нужен уникальный непустой строковый id.")
        ids.add(rid)
        item = {"id": rid}
        for variable, (lower, upper) in DOMAINS.items():
            item[variable] = number(row[variable], f"{rid}.{variable}", lower, upper)
        for field in ("description", "justification"):
            if field in row:
                if not isinstance(row[field], str):
                    raise FuzzyError(f"{rid}.{field}: требуется строка.")
                item[field] = row[field]
        if "total_users" in row or "affected_users" in row:
            if not all(field in row for field in ("total_users", "affected_users")):
                raise FuzzyError(f"{rid}: total_users и affected_users указываются вместе.")
            for field in ("total_users", "affected_users"):
                value = row[field]
                if isinstance(value, bool) or not isinstance(value, int):
                    raise FuzzyError(f"{rid}.{field}: требуется целое число.")
                number(value, f"{rid}.{field}", 1 if field == "total_users" else 0)
                item[field] = value
            if item["affected_users"] > item["total_users"]:
                raise FuzzyError(f"{rid}: затронутых пользователей больше общего числа.")
            expected = item["affected_users"] / item["total_users"] * 100
            if not math.isclose(expected, item["impact"], rel_tol=1e-12, abs_tol=1e-12):
                raise FuzzyError(f"{rid}: impact не соответствует доле пользователей ({expected}).")
        incidents.append(item)
    return incidents


def infer(model, incident):
    incident = validate_incidents({"incidents": [incident]})[0]
    memberships = {variable: {term: fn(incident[variable]) for term, fn in terms.items()}
                   for variable, terms in model.memberships.items()}
    traces = []
    for rule in model.rules:
        tree = rule.condition.evaluate(memberships, model.operators)
        alpha, z = tree["value"], rule.priority
        traces.append({"id": rule.id, "tree": tree, "alpha": alpha, "priority": z,
                       "weighted": alpha * z, "weighted_square": alpha * z * z})
    maximum = max(t["alpha"] for t in traces)
    if maximum == 0:
        raise FuzzyError(f"{incident['id']}: нет активных правил; недостаточно данных модели для приоритета.")
    # Масштабирование весов сохраняет результат даже при субнормальных alpha.
    scaled_sum = math.fsum(t["alpha"] / maximum for t in traces)
    for trace in traces:
        trace["weight"] = (trace["alpha"] / maximum) / scaled_sum
        trace["wa_contribution"] = trace["weight"] * trace["priority"]
        trace["rms_square_contribution"] = trace["weight"] * trace["priority"] ** 2
    wa = math.fsum(t["wa_contribution"] for t in traces)
    rms = math.sqrt(math.fsum(t["rms_square_contribution"] for t in traces))
    # Защита финального диапазона от погрешности float (например, 100+1e-14).
    active = [t["priority"] for t in traces if t["alpha"] > 0]
    lower, upper = min(active), max(active)
    wa = min(upper, max(lower, wa))
    rms = min(upper, max(lower, rms))
    return {"incident": incident, "operators": model.operators, "memberships": memberships,
            "rules": traces, "alpha_sum": math.fsum(t["alpha"] for t in traces),
            "weighted_sum": math.fsum(t["weighted"] for t in traces),
            "weighted_square_sum": math.fsum(t["weighted_square"] for t in traces),
            "wa": wa, "rms": rms}


def run_batch(model, data):
    incidents = validate_incidents(data)
    return [infer(model, incident) for incident in incidents]


def rank(results, method="wa"):
    if method not in ("wa", "rms"):
        raise FuzzyError("Метод сортировки: wa или rms.")
    # sorted стабилен: при равенстве сохраняется порядок входного списка.
    return sorted(results, key=lambda result: -result[method])
