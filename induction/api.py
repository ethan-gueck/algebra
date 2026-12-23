"""What this topic publishes to the static API (see general/api).

Frontend usage once deployed:
    PP.call("induction/induction", "solve", 10, "sum")      // 1 + ⋯ + n = n(n + 1) / 2: base and every step hold, all 10 fall
    PP.call("induction/induction", "solve", 41, "euler")    // n² − n + 41 is prime: the step fails at k = 40
    PP.embed("#el", "induction/induction", { n: 10 })
"""

from general.api import JSModule, Page, Topic

from core import formula

from . import solver
from .html.induction_page import DEFAULT, MATH_SCRIPTS, build_induction_html


def _build_page(output_path, theme=None):
    return build_induction_html(output_path=output_path, theme=theme)


TOPIC = Topic(
    title="Mathematical Induction",
    description="A base case P(n₀) and a step P(k) ⇒ P(k + 1) prove P(n) for every n ≥ n₀: sums, an inequality, divisibility, strong induction on Fibonacci, and two traps where the base or the step fails.",
    cards=("A2.22",),  # flashcard: Mathematical Induction
    modules=(
        JSModule(
            name="induction",
            global_name="InductionMath",
            scripts=MATH_SCRIPTS,
            functions={
                "solve": solver.solve,
                "holds": solver.holds,
                "base_case": formula.base_case,
                "inductive_step": formula.inductive_step,
                "strong_inductive_step": formula.strong_inductive_step,
                "induction": formula.induction,
                "sum_of_first_n": formula.sum_of_first_n,
            },
        ),
    ),
    pages=(
        Page(
            name="induction",
            title="Mathematical Induction",
            description="Interactive proof by induction: the base case, the inductive step's algebra, every checked case, and a row of dominoes that falls as far as the statement holds.",
            build=_build_page,
            params=tuple(DEFAULT),
            example=dict(DEFAULT),
        ),
    ),
)
