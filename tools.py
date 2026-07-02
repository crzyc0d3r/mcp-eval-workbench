"""A tiny MCP-style tool server in two variants.

The tools are identical in behavior; the ONLY difference between the
variants is docstring quality. "sparse" ships the terse, hint-free
descriptions that make tool selection and argument preparation hard
for a model. "documented" ships descriptions with an explicit Args
spec (allowed unit codes, ISO date format). The evaluation shows how
much of an MCP app's quality lives in those strings.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from typing import Callable

KM_PER_MI = 1.609344
LB_PER_KG = 2.20462


def unit_convert(value: float, unit_from: str, unit_to: str) -> float:
    table = {
        ("km", "mi"): lambda v: v / KM_PER_MI,
        ("mi", "km"): lambda v: v * KM_PER_MI,
        ("kg", "lb"): lambda v: v * LB_PER_KG,
        ("lb", "kg"): lambda v: v / LB_PER_KG,
    }
    key = (unit_from, unit_to)
    if key not in table:
        raise ValueError(f"unsupported conversion {unit_from!r} -> {unit_to!r}")
    return round(table[key](float(value)), 4)


def date_diff(start: str, end: str) -> int:
    return abs((date.fromisoformat(end) - date.fromisoformat(start)).days)


@dataclass
class Tool:
    name: str
    description: str
    params: list[str]
    func: Callable

    def call(self, args: dict):
        try:
            return self.func(**{k: args[k] for k in self.params})
        except Exception as exc:  # bad names, bad formats, bad values
            return f"TOOL ERROR: {exc}"


SPARSE = [
    Tool("unit_convert", "convert.", ["value", "unit_from", "unit_to"],
         unit_convert),
    Tool("date_diff", "dates.", ["start", "end"], date_diff),
]

DOCUMENTED = [
    Tool(
        "unit_convert",
        "Convert a numeric measurement between length or mass units, "
        "for example kilometers to miles or pounds to kilograms.\n"
        "Args:\n"
        "  value (float): the quantity to convert.\n"
        "  unit_from (str): source unit code, one of km, mi, kg, lb "
        "(kilometers, miles, kilograms, pounds).\n"
        "  unit_to (str): target unit code, same allowed codes.",
        ["value", "unit_from", "unit_to"],
        unit_convert,
    ),
    Tool(
        "date_diff",
        "Compute the number of whole days between two calendar dates.\n"
        "Args:\n"
        "  start (str): first date in ISO format YYYY-MM-DD.\n"
        "  end (str): second date in ISO format YYYY-MM-DD.",
        ["start", "end"],
        date_diff,
    ),
]

VARIANTS = {"sparse": SPARSE, "documented": DOCUMENTED}
