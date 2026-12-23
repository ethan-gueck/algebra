"""What this topic publishes to the static API (see general/api).

Frontend usage once deployed:
    PP.call("absolute_value/absolute_value", "solve", 3, 2, 4, "le")   // |x − 3| ≤ 2: 1 ≤ x ≤ 5, and x₀ = 4 satisfies it
    PP.call("absolute_value/absolute_value", "solve", 0, 5, 7, "gt")   // |x| > 5: x < −5 or x > 5
    PP.embed("#el", "absolute_value/absolute_value", { a: 3, r: 2, x0: 4 })
"""

from general.api import JSModule, Page, Topic

from core import formula

from . import solver
from .html.absolute_value_page import DEFAULT, MATH_SCRIPTS, build_absolute_value_html


def _build_page(output_path, theme=None):
    return build_absolute_value_html(output_path=output_path, theme=theme)


TOPIC = Topic(
    title="Absolute Value Equations & Inequalities",
    description="|x − a| = r, < r or > r as distance from the center a: two points, one interval (and) or two rays (or), the r < 0 cases, and the triangle inequality.",
    cards=("A1.11",),  # flashcard: Absolute Value Equations & Inequalities
    modules=(
        JSModule(
            name="absolute_value",
            global_name="AbsoluteValueMath",
            scripts=MATH_SCRIPTS,
            functions={
                "solve": solver.solve,
                "absolute_value": formula.absolute_value,
                "abs_equation": formula.abs_equation,
                "abs_less_than": formula.abs_less_than,
                "abs_greater_than": formula.abs_greater_than,
                "triangle_inequality": formula.triangle_inequality,
            },
        ),
    ),
    pages=(
        Page(
            name="absolute_value",
            title="Absolute Value Equations & Inequalities",
            description="Interactive walkthrough of an absolute-value equation or inequality: y = |x − a| against y = r, the solution set in interval notation, and whether a test point x₀ satisfies it.",
            build=_build_page,
            params=tuple(DEFAULT),
            example=dict(DEFAULT),
        ),
    ),
)
