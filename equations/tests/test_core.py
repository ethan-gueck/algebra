import pytest

from core import formula
from equations.solver import literal, side, solve


def test_balance_keeps_both_sides_equal():
    assert formula.balance_add(5, 5, -3) == (2, 2)
    assert formula.balance_multiply(4, 4, 0.5) == (2, 2)
    assert formula.balance_add(1, 2, 3) == (4, 5)  # an untrue equation stays untrue


def test_linear_solution_and_literal_height():
    assert formula.linear_solution(3, 4, 10) == 2           # the card: 3x + 4 = 10
    assert formula.linear_solution(1.8, 32, 50) == 10       # F = 9/5 C + 32 with F = 50
    assert formula.literal_height(12, 4) == 6               # A = ½bh: h = 2A / b


def test_one_solution_with_check_and_balance():
    s = solve(3, 4, 0, 10)
    assert (s.equation, s.collected, s.isolated) == ("3x + 4 = 10", "3x + 4 = 10", "3x = 6")
    assert s.kind == "one" and s.x == 2 and s.check == [10, 10]
    assert s.balance == [[10, 10], [10, 10], [6, 6], [2, 2]]
    both = solve(5, -2, 2, 7)
    assert (both.equation, both.collected, both.isolated, both.x) == ("5x - 2 = 2x + 7", "3x - 2 = 7", "3x = 9", 3)
    assert all(left == right for left, right in both.balance)


@pytest.mark.parametrize("coefficients, kind", [((2, 0, 2, 0), "identity"), ((1, 0, 1, 5), "contradiction"), ((-2, 3, 1, -9), "one")])
def test_kind(coefficients, kind):
    s = solve(*coefficients)
    assert s.kind == kind and (s.x is None) == (kind != "one")


def test_side_text():
    assert [side(1, 0), side(-1, 3), side(0, -4), side(2.5, -1), side(0, 0)] == ["x", "-x + 3", "-4", "2.5x - 1", "0"]


def test_window_frames_the_crossing():
    s = solve(-2, 3, 1, -9)
    assert s.window.x_min <= s.x <= s.window.x_max and s.window.y_min <= -2 * s.x + 3 <= s.window.y_max


def test_literal():
    assert literal(12, 4) == {"area": 12, "base": 4, "height": 6, "check": 12}
    with pytest.raises(ValueError):
        literal(12, 0)
