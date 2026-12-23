import pytest

from core import formula
from induction.solver import STATEMENTS, holds, solve


def gauss(n):
    return sum(range(1, n + 1)) == formula.sum_of_first_n(n)


def test_sum_of_first_n_is_the_card_example():
    assert [formula.sum_of_first_n(n) for n in (1, 2, 10, 100)] == [1, 3, 55, 5050]


def test_base_case_and_step():
    assert formula.base_case(gauss, 1)
    assert all(formula.inductive_step(gauss, k) for k in range(1, 50))
    assert formula.induction(gauss, 1, 50)


def test_implication_is_false_only_from_true_to_false():
    below_3 = lambda n: n < 3  # noqa: E731
    assert formula.inductive_step(below_3, 1)          # true ⇒ true
    assert not formula.inductive_step(below_3, 2)      # true ⇒ false: the step fails
    assert formula.inductive_step(below_3, 5)          # false ⇒ false holds trivially
    assert not formula.induction(below_3, 1, 5)


def test_strong_step_assumes_every_earlier_case():
    fib = lambda n: holds("fibonacci", n)  # noqa: E731
    assert all(formula.strong_inductive_step(fib, 1, k) for k in range(2, 40))
    assert not formula.strong_inductive_step(lambda n: n != 4, 1, 3)


@pytest.mark.parametrize("key", [k for k, s in STATEMENTS.items() if s["provable"]])
def test_true_statements_hold_for_every_checked_n(key):
    s = solve(STATEMENTS[key]["max_n"], key)
    assert s.verdict == "proved" and s.chain and s.first_false is None and s.fallen == s.n - s.n0 + 1


def test_euler_step_fails_at_40():
    assert solve(40, "euler").chain and solve(40, "euler").verdict == "step fails"
    s = solve(42, "euler")
    assert s.broken_at == 40 and s.first_false == 41 and s.fallen == 40 and not s.chain
    assert s.rows[40][1] == 41 ** 2


def test_parity_base_fails_though_every_step_holds():
    s = solve(8, "parity")
    assert not s.base_holds and s.step_holds and s.fallen == 0 and s.verdict == "base fails"


def test_fibonacci_uses_two_bases_and_strong_steps():
    s = solve(12, "fibonacci")
    assert s.strong and s.bases == [[1, True], [2, True]] and s.steps[0][0] == 2 and s.rows[11][1:3] == [144, 4096]


@pytest.mark.parametrize("n, statement", [(0, "sum"), (41, "sum"), (27, "divisible"), (2.5, "sum"), (5, "nope")])
def test_bad_input(n, statement):
    with pytest.raises(ValueError):
        solve(n, statement)
