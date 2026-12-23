"""A statement P(n) checked the way induction proves it: the base case, then each step P(k) ⇒ P(k + 1).

core/formula.py holds the mathematics as written: A2.22 base_case(), inductive_step(),
strong_inductive_step(), induction() and the card's example sum_of_first_n(). This module adds
what the page needs around them: a set of statements (true ones with a proof, and two traps where
the base case or the step fails), each case's two sides, which dominoes fall, and the
viewport for the row of dominoes.
A computer can only check finitely many cases; the proof is the algebra of the inductive step,
which the page shows for each true statement.
The JavaScript mirror (html/static/induction_math.js) is kept identical by tests/test_js_parity.py.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass

from general.plotting import Viewport

from core import formula


def _fibonacci(n: int) -> int:
    a, b = 1, 1  # F₁ = F₂ = 1
    for _ in range(n - 1):
        a, b = b, a + b
    return a


def _is_prime(m: int) -> bool:
    if m < 2:
        return False
    d = 2
    while d * d <= m:
        if m % d == 0:
            return False
        d += 1
    return True


# Each statement: P(n) as text, the first integer n₀, the base cases, whether the step is strong,
# the largest n the page checks, its two sides and how they compare, and whether it is true for every n ≥ n₀.
STATEMENTS = {
    "sum": dict(claim="1 + 2 + ⋯ + n = n(n + 1) / 2", n0=1, bases=[1], strong=False, max_n=40, compare="=", provable=True,
                lhs=lambda n: sum(range(1, n + 1)), rhs=formula.sum_of_first_n),
    "odd": dict(claim="1 + 3 + ⋯ + (2n − 1) = n²", n0=1, bases=[1], strong=False, max_n=40, compare="=", provable=True,
                lhs=lambda n: sum(2 * i - 1 for i in range(1, n + 1)), rhs=lambda n: n ** 2),
    "squares": dict(claim="1² + 2² + ⋯ + n² = n(n + 1)(2n + 1) / 6", n0=1, bases=[1], strong=False, max_n=40, compare="=", provable=True,
                    lhs=lambda n: sum(i * i for i in range(1, n + 1)), rhs=lambda n: n * (n + 1) * (2 * n + 1) // 6),
    "geometric": dict(claim="1 + 2 + 4 + ⋯ + 2ⁿ⁻¹ = 2ⁿ − 1", n0=1, bases=[1], strong=False, max_n=40, compare="=", provable=True,
                      lhs=lambda n: sum(2 ** (i - 1) for i in range(1, n + 1)), rhs=lambda n: 2 ** n - 1),
    "power": dict(claim="2ⁿ > n", n0=1, bases=[1], strong=False, max_n=40, compare=">", provable=True,
                  lhs=lambda n: 2 ** n, rhs=lambda n: n),
    "divisible": dict(claim="3 divides 4ⁿ − 1", n0=1, bases=[1], strong=False, max_n=26, compare="divisible", provable=True,
                      lhs=lambda n: 4 ** n - 1, rhs=lambda n: 3),
    "fibonacci": dict(claim="Fₙ < 2ⁿ (Fibonacci: F₁ = F₂ = 1, Fₙ₊₁ = Fₙ + Fₙ₋₁)", n0=1, bases=[1, 2], strong=True, max_n=40, compare="<", provable=True,
                      lhs=_fibonacci, rhs=lambda n: 2 ** n),
    "euler": dict(claim="n² − n + 41 is prime", n0=1, bases=[1], strong=False, max_n=45, compare="prime", provable=False,
                  lhs=lambda n: n * n - n + 41, rhs=lambda n: None),
    "parity": dict(claim="n² + n is odd", n0=1, bases=[1], strong=False, max_n=40, compare="odd", provable=False,
                   lhs=lambda n: n * n + n, rhs=lambda n: None),
}


def holds(key: str, n: int) -> bool:
    """P(n) for the statement ``key``."""
    s = STATEMENTS[key]
    left, right = s["lhs"](n), s["rhs"](n)
    return {
        "=": lambda: left == right,
        ">": lambda: left > right,
        "<": lambda: left < right,
        "divisible": lambda: left % right == 0,
        "prime": lambda: _is_prime(left),
        "odd": lambda: left % 2 == 1,
    }[s["compare"]]()


@dataclass(frozen=True)
class InductionSolution:
    """Everything the page needs, computed once."""

    statement: str
    claim: str
    n0: int
    n: int
    strong: bool
    provable: bool
    rows: list  # [m, left side, right side, P(m)] for n₀ ≤ m ≤ n
    bases: list  # [m, P(m)] for each base case
    base_holds: bool
    steps: list  # [k, P(k), P(k + 1), the step P(k) ⇒ P(k + 1)] (strong: P(n₀), …, P(k) ⇒ P(k + 1))
    step_holds: bool
    broken_at: int | None  # the first k whose step fails: P(k) true, P(k + 1) false
    first_false: int | None  # the first m with P(m) false
    chain: bool  # base case and every checked step: all n₀ … n follow
    fallen: int  # how many dominoes fall, counted from n₀
    verdict: str  # "proved", "base fails" or "step fails"
    window: Viewport

    def to_dict(self) -> dict:
        data = asdict(self)
        data["window"] = self.window.to_dict()
        return data


def solve(n: int, statement: str = "sum") -> InductionSolution:
    """Check P(n₀), …, P(n) and every step between them for the chosen statement."""
    if statement not in STATEMENTS:
        raise ValueError(f"Unknown statement {statement!r}: use one of {', '.join(STATEMENTS)}.")
    s = STATEMENTS[statement]
    n0 = s["n0"]
    if n != int(n) or not n0 <= n <= s["max_n"]:
        raise ValueError(f"n must be a whole number from {n0} to {s['max_n']}.")
    n = int(n)
    P = lambda m: holds(statement, m)  # noqa: E731
    rows = [[m, s["lhs"](m), s["rhs"](m), P(m)] for m in range(n0, n + 1)]
    bases = [[m, formula.base_case(P, m)] for m in s["bases"] if m <= n]
    base_holds = all(ok for _, ok in bases)
    first_step = s["bases"][-1]
    if s["strong"]:
        steps = [[k, P(k), P(k + 1), formula.strong_inductive_step(P, n0, k)] for k in range(first_step, n)]
    else:
        steps = [[k, P(k), P(k + 1), formula.inductive_step(P, k)] for k in range(first_step, n)]
    step_holds = all(ok for *_, ok in steps)
    broken_at = next((k for k, *_, ok in steps if not ok), None)
    first_false = next((m for m, *_, ok in rows if not ok), None)
    chain = formula.induction(P, n0, n) if not s["strong"] else base_holds and step_holds
    fallen = 0 if not base_holds else (n - n0 + 1 if first_false is None else first_false - n0)
    verdict = "base fails" if not base_holds else "step fails" if not s["provable"] else "proved"
    return InductionSolution(
        statement=statement, claim=s["claim"], n0=n0, n=n, strong=s["strong"], provable=s["provable"], rows=rows,
        bases=bases, base_holds=base_holds, steps=steps, step_holds=step_holds, broken_at=broken_at,
        first_false=first_false, chain=chain, fallen=fallen, verdict=verdict,
        window=Viewport(n0 - 1, n + 1, -1.5, 3.5, 1, 1),
    )
