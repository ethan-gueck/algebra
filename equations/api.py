"""What this topic publishes to the static API (see general/api).

Frontend usage once deployed:
    PP.call("equations/equations", "solve", 3, 4, 0, 10)     // 3x + 4 = 10: x = 2
    PP.call("equations/equations", "literal", 12, 4)        // A = ½bh with A = 12, b = 4: h = 6
    PP.embed("#el", "equations/equations", { a: 3, b: 4, c: 0, d: 10, area: 12, base: 4 })
"""

from general.api import JSModule, Page, Topic

from core import formula

from . import solver
from .html.equations_page import DEFAULT, MATH_SCRIPTS, build_equations_html


def _build_page(output_path, theme=None):
    return build_equations_html(output_path=output_path, theme=theme)


TOPIC = Topic(
    title="Solving Linear & Literal Equations",
    description="ax + b = cx + d solved by doing the same operation to both sides: one solution, an identity or a contradiction, checked by substitution; and the literal equation A = ½bh solved for h.",
    cards=("A1.10",),  # flashcard: Solving Linear & Literal Equations
    modules=(
        JSModule(
            name="equations",
            global_name="EquationsMath",
            scripts=MATH_SCRIPTS,
            functions={
                "solve": solver.solve,
                "literal": solver.literal,
                "balance_add": formula.balance_add,
                "balance_multiply": formula.balance_multiply,
                "linear_solution": formula.linear_solution,
                "literal_height": formula.literal_height,
            },
        ),
    ),
    pages=(
        Page(
            name="equations",
            title="Solving Linear & Literal Equations",
            description="Interactive walkthrough of a linear equation solved by balancing, graphed as the crossing of its two sides, and a literal equation solved for one letter.",
            build=_build_page,
            params=tuple(DEFAULT),
            example=dict(DEFAULT),
        ),
    ),
)
