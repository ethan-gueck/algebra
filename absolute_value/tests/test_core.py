import pytest

from absolute_value.solver import inside, solve
from core import formula


def test_absolute_value_is_a_distance():
    assert [formula.absolute_value(x) for x in (3, -3, 0, -0.5)] == [3, 3, 0, 0.5]


def test_equation_and_inequalities():
    assert formula.abs_equation(3, 2) == (1, 5)
    assert formula.abs_less_than(4, 3, 2) and not formula.abs_less_than(5, 3, 2)      # 5 is on the edge
    assert formula.abs_greater_than(6, 3, 2) and formula.abs_greater_than(0, 3, 2) and not formula.abs_greater_than(3, 3, 2)
    assert formula.abs_less_than(10.02, 10, 0.05)                                      # the bolt is within tolerance


def test_triangle_inequality():
    assert formula.triangle_inequality(3, 4) and formula.triangle_inequality(3, -4) and formula.triangle_inequality(-2.5, 0)


@pytest.mark.parametrize("a, r, relation, interval_text, set_text", [
    (3, 2, "le", "[1, 5]", "1 ≤ x ≤ 5"),                   # the card's example
    (3, 2, "lt", "(1, 5)", "1 < x < 5"),
    (1, 4, "eq", "{-3, 5}", "x = -3 or x = 5"),
    (0, 5, "gt", "(−∞, -5) ∪ (5, ∞)", "x < -5 or x > 5"),
    (0, 5, "ge", "(−∞, -5] ∪ [5, ∞)", "x ≤ -5 or x ≥ 5"),
    (-2, -3, "eq", "∅", "no solution"),
    (-2, -3, "lt", "∅", "no solution"),
    (1, -2, "ge", "(−∞, ∞)", "every real x"),
    (2, 0, "eq", "{2}", "x = 2"),
    (2, 0, "le", "{2}", "x = 2"),
    (2, 0, "lt", "∅", "no solution"),
    (2, 0, "gt", "(−∞, 2) ∪ (2, ∞)", "x ≠ 2"),
    (2, 0, "ge", "(−∞, ∞)", "every real x"),
])
def test_solution_sets(a, r, relation, interval_text, set_text):
    s = solve(a, r, 0, relation)
    assert (s.interval_text, s.set_text) == (interval_text, set_text)


@pytest.mark.parametrize("x0, relation, satisfied", [
    (4, "le", True), (5, "le", True), (5, "lt", False), (1, "eq", True), (4, "eq", False),
    (6, "gt", True), (5, "gt", False), (5, "ge", True), (3, "ge", False),
])
def test_test_point(x0, relation, satisfied):
    assert solve(3, 2, x0, relation).satisfied is satisfied


def test_negative_radius_and_float_edges():
    assert not solve(-2, -3, -2, "eq").satisfied and solve(1, -2, 1, "gt").satisfied
    assert solve(10, 0.05, 10.05, "le").satisfied and not solve(10, 0.05, 10.05, "lt").satisfied


def test_statement_text_and_triangle():
    assert [inside(3), inside(-2), inside(0)] == ["|x - 3|", "|x + 2|", "|x|"]
    s = solve(3, 2, 4, "le")
    assert s.statement == "|x - 3| ≤ 2" and s.distance == 1 and s.triangle == [1, 7] and s.triangle_holds


def test_window_frames_center_edges_and_probe():
    s = solve(1, 4, -3, "eq")
    for x, y in [[s.a, 0], [s.x0, s.distance], [-3, 4], [5, 4]]:
        assert s.window.x_min <= x <= s.window.x_max and s.window.y_min <= y <= s.window.y_max


def test_unknown_relation():
    with pytest.raises(ValueError):
        solve(0, 1, 0, "ne")
