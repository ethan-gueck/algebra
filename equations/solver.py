"""A linear equation ax + b = cx + d solved by balancing, and a literal equation A = ½bh solved for h.

core/formula.py holds the mathematics as written: A1.10 balance_add() and balance_multiply()
(the same operation on both sides), linear_solution() (x = (c − b) / a) and literal_height()
(h = 2A / b). This module calls those and adds what the page needs around them: each step's
equation as text, the identity / contradiction cases, the check by substitution, and a plot
window for the two sides y = ax + b and y = cx + d.
The JavaScript mirror (html/static/equations_math.js) is kept identical by tests/test_js_parity.py.
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass

from general.plotting import Viewport, nice_step

from core import formula


def _clean(value: float) -> float:
    """Round away float noise (e.g. 1.9999999999 -> 2.0, -0.0 -> 0.0)."""
    rounded = round(value, 10)
    return 0.0 if rounded == 0 else rounded


def fmt(value: float) -> str:
    """Compact human-readable number: 2.0 -> '2', 0.3333333 -> '0.3333'."""
    return f"{_clean(value):.4g}"


def side(m: float, k: float) -> str:
    """One side mx + k as text: '3x + 4', '-x', '10', '0'."""
    m, k = _clean(m), _clean(k)
    if m == 0:
        return fmt(k)
    text = {1: "", -1: "-"}.get(m, fmt(m)) + "x"
    return text if k == 0 else f"{text} {'-' if k < 0 else '+'} {fmt(abs(k))}"


def _snap_outward(lo: float, hi: float, step: float) -> tuple[float, float]:
    return math.floor(lo / step) * step, math.ceil(hi / step) * step


def plot_window(points: list[list[float]]) -> Viewport:
    """A square-ish viewport around the intercepts, the origin and the crossing (when it is near)."""
    xs, ys = [p[0] for p in points] + [0.0], [p[1] for p in points] + [0.0]
    lo_x, hi_x, lo_y, hi_y = min(xs), max(xs), min(ys), max(ys)
    span = max(hi_x - lo_x, hi_y - lo_y, 4.0) * 1.3
    cx, cy = (lo_x + hi_x) / 2, (lo_y + hi_y) / 2
    step = nice_step(span)
    x_min, x_max = _snap_outward(cx - span / 2, cx + span / 2, step)
    y_min, y_max = _snap_outward(cy - span / 2, cy + span / 2, step)
    return Viewport(x_min, x_max, y_min, y_max, step, step)


@dataclass(frozen=True)
class EquationSolution:
    """Everything the page needs, computed once."""

    a: float
    b: float
    c: float
    d: float
    equation: str
    collected: str  # after subtracting cx from both sides: (a − c)x + b = d
    isolated: str  # after subtracting b from both sides: (a − c)x = d − b
    coefficient: float  # a − c
    constant: float  # d − b
    kind: str  # "one", "identity" or "contradiction"
    x: float | None
    check: list | None  # [left side, right side] at the solution
    balance: list | None  # both sides after each operation, at the solution: they stay equal
    window: Viewport

    def to_dict(self) -> dict:
        data = asdict(self)
        data["window"] = self.window.to_dict()
        return data


def solve(a: float, b: float, c: float, d: float) -> EquationSolution:
    """ax + b = cx + d: collect x on the left, constants on the right, divide by the coefficient."""
    coefficient, constant = _clean(a - c), _clean(d - b)
    x = check = balance = None
    if coefficient == 0:
        kind = "identity" if constant == 0 else "contradiction"
    else:
        kind = "one"
        x = _clean(formula.linear_solution(coefficient, b, d))
        left, right = a * x + b, c * x + d
        check = [_clean(left), _clean(right)]
        # Both sides at the solution, through each balanced operation: − cx, − b, × 1 / (a − c).
        steps = [(left, right)]
        steps.append(formula.balance_add(*steps[-1], -c * x))
        steps.append(formula.balance_add(*steps[-1], -b))
        steps.append(formula.balance_multiply(*steps[-1], 1 / coefficient))
        balance = [[_clean(l), _clean(r)] for l, r in steps]
    near = [[0, b], [0, d]] + ([[x, a * x + b]] if x is not None and abs(x) <= 50 and abs(a * x + b) <= 50 else [])
    return EquationSolution(
        a=a, b=b, c=c, d=d, equation=f"{side(a, b)} = {side(c, d)}", collected=f"{side(coefficient, b)} = {fmt(d)}",
        isolated=f"{side(coefficient, 0)} = {fmt(constant)}", coefficient=coefficient, constant=constant,
        kind=kind, x=x, check=check, balance=balance, window=plot_window(near),
    )


def literal(area: float, base: float) -> dict:
    """A = ½bh solved for h: h = 2A / b, then checked by putting h back into ½bh."""
    if base == 0:
        raise ValueError("The base b must not be 0: h = 2A / b would divide by 0.")
    h = _clean(formula.literal_height(area, base))
    return {"area": area, "base": base, "height": h, "check": _clean(0.5 * base * h)}
