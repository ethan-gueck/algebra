"""|x − a| = r, < r, ≤ r, > r or ≥ r: the solution set on the number line, and a test point x₀.

core/formula.py holds the mathematics as written: A1.11 absolute_value() (|x|), abs_equation()
(x = a ± r), abs_less_than() (a − r < x < a + r), abs_greater_than() (x < a − r or x > a + r) and
triangle_inequality(). This module calls those and adds what the page needs around them: the
r < 0 and r = 0 cases, the solution set as intervals and as text, whether x₀ satisfies the
statement, and a plot window for y = |x − a| against y = r.
The JavaScript mirror (html/static/absolute_value_math.js) is kept identical by tests/test_js_parity.py.
"""

from __future__ import annotations

import math
from dataclasses import asdict, dataclass

from general.plotting import Viewport, nice_step

from core import formula

RELATIONS = {"eq": "=", "lt": "<", "le": "≤", "gt": ">", "ge": "≥"}


def _clean(value: float) -> float:
    """Round away float noise (e.g. 1.9999999999 -> 2.0, -0.0 -> 0.0)."""
    rounded = round(value, 10)
    return 0.0 if rounded == 0 else rounded


def fmt(value: float) -> str:
    """Compact human-readable number: 2.0 -> '2', 0.3333333 -> '0.3333'."""
    return f"{_clean(value):.4g}"


def inside(a: float) -> str:
    """|x − a| as text: '|x|', '|x - 3|', '|x + 2|'."""
    a = _clean(a)
    return "|x|" if a == 0 else f"|x {'-' if a > 0 else '+'} {fmt(abs(a))}|"


def solution_set(a: float, r: float, relation: str) -> tuple[str, list, str, str]:
    """(case, intervals [lo, hi, lo closed, hi closed] with None for ±∞, interval notation, inequality text)."""
    lo, hi = (_clean(e) for e in formula.abs_equation(a, r))
    everything = ("all", [[None, None, False, False]], "(−∞, ∞)", "every real x")
    nothing = ("empty", [], "∅", "no solution")
    if r < 0:
        return nothing if relation in ("eq", "lt", "le") else everything
    if r == 0:
        if relation in ("eq", "le"):
            return "point", [[lo, lo, True, True]], f"{{{fmt(lo)}}}", f"x = {fmt(lo)}"
        if relation == "lt":
            return nothing
        if relation == "gt":
            return "rays", [[None, lo, False, False], [lo, None, False, False]], f"(−∞, {fmt(lo)}) ∪ ({fmt(lo)}, ∞)", f"x ≠ {fmt(lo)}"
        return everything
    if relation == "eq":
        return "points", [[lo, lo, True, True], [hi, hi, True, True]], f"{{{fmt(lo)}, {fmt(hi)}}}", f"x = {fmt(lo)} or x = {fmt(hi)}"
    if relation in ("lt", "le"):
        closed = relation == "le"
        brackets = "[]" if closed else "()"
        sign = "≤" if closed else "<"
        return "between", [[lo, hi, closed, closed]], f"{brackets[0]}{fmt(lo)}, {fmt(hi)}{brackets[1]}", f"{fmt(lo)} {sign} x {sign} {fmt(hi)}"
    closed = relation == "ge"
    ends = ("]", "[") if closed else (")", "(")
    less, more = ("≤", "≥") if closed else ("<", ">")
    return ("rays", [[None, lo, False, closed], [hi, None, closed, False]],
            f"(−∞, {fmt(lo)}{ends[0]} ∪ {ends[1]}{fmt(hi)}, ∞)", f"x {less} {fmt(lo)} or x {more} {fmt(hi)}")


def satisfies(x0: float, a: float, r: float, relation: str) -> bool:
    """Does x₀ make |x₀ − a| (relation) r true?"""
    on_edge = math.isclose(formula.absolute_value(x0 - a), r, abs_tol=1e-9)
    if relation == "eq":
        return on_edge
    if relation in ("lt", "le"):
        return formula.abs_less_than(x0, a, r) or (relation == "le" and on_edge)
    return formula.abs_greater_than(x0, a, r) or (relation == "ge" and on_edge)


def _snap_outward(lo: float, hi: float, step: float) -> tuple[float, float]:
    return math.floor(lo / step) * step, math.ceil(hi / step) * step


def plot_window(points: list[list[float]]) -> Viewport:
    """A square-ish viewport around the center, the crossings, x₀ and the origin."""
    xs, ys = [p[0] for p in points] + [0.0], [p[1] for p in points] + [0.0]
    lo_x, hi_x, lo_y, hi_y = min(xs), max(xs), min(ys), max(ys)
    span = max(hi_x - lo_x, hi_y - lo_y, 4.0) * 1.3
    cx, cy = (lo_x + hi_x) / 2, (lo_y + hi_y) / 2
    step = nice_step(span)
    x_min, x_max = _snap_outward(cx - span / 2, cx + span / 2, step)
    y_min, y_max = _snap_outward(cy - span / 2, cy + span / 2, step)
    return Viewport(x_min, x_max, y_min, y_max, step, step)


@dataclass(frozen=True)
class AbsoluteSolution:
    """Everything the page needs, computed once."""

    a: float
    r: float
    x0: float
    relation: str
    statement: str  # e.g. "|x - 3| ≤ 2"
    endpoints: list  # a − r and a + r
    case: str  # "empty", "all", "point", "points", "between" or "rays"
    intervals: list
    interval_text: str
    set_text: str
    distance: float  # |x₀ − a|
    satisfied: bool
    triangle: list  # |x₀ + (−a)| and |x₀| + |−a|: the first never exceeds the second
    triangle_holds: bool
    window: Viewport

    def to_dict(self) -> dict:
        data = asdict(self)
        data["window"] = self.window.to_dict()
        return data


def solve(a: float, r: float, x0: float, relation: str = "le") -> AbsoluteSolution:
    """|x − a| (relation) r: split into two linear cases about the center a, and test x₀."""
    if relation not in RELATIONS:
        raise ValueError(f"Unknown relation {relation!r}: use one of {', '.join(RELATIONS)}.")
    case, intervals, interval_text, set_text = solution_set(a, r, relation)
    lo, hi = (_clean(e) for e in formula.abs_equation(a, r))
    distance = _clean(formula.absolute_value(x0 - a))
    triangle = [distance, _clean(formula.absolute_value(x0) + formula.absolute_value(-a))]
    near = [[a, 0], [x0, distance]] + ([[lo, r], [hi, r]] if r >= 0 else [[a, r]])
    return AbsoluteSolution(
        a=a, r=r, x0=x0, relation=relation, statement=f"{inside(a)} {RELATIONS[relation]} {fmt(r)}",
        endpoints=[lo, hi], case=case, intervals=intervals, interval_text=interval_text, set_text=set_text,
        distance=distance, satisfied=satisfies(x0, a, r, relation), triangle=triangle,
        triangle_holds=formula.triangle_inequality(x0, -a), window=plot_window(near),
    )
