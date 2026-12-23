"""Interactive page: |x − a| = r, < r, ≤ r, > r or ≥ r solved on the number line, with a test point x₀."""

from __future__ import annotations

from pathlib import Path

from general.styles import WIDGET
from general.themes import Theme
from general.web import CodeFile, render_page, write_page

from ..solver import solve
from ..style import ROLES

HTML_DIR = Path(__file__).resolve().parent
STATIC = HTML_DIR / "static"
TEMPLATE = HTML_DIR / "templates" / "absolute_value.html"
DEFAULT_OUTPUT = HTML_DIR.parent / "output" / "absolute_value.html"

MATH_SCRIPTS = (STATIC / "absolute_value_math.js",)
BUNDLE = WIDGET.extend(css=[STATIC / "absolute_value.css"], js=[*MATH_SCRIPTS, STATIC / "absolute_value.js"])
# The "View the code" popup shows only the concept: this page's functions from core/formula.py.
FORMULA = HTML_DIR.parent.parent / "core" / "formula.py"  # the Algebra track's mathematics, one section per neuron
MATH = ("absolute_value", "abs_equation", "abs_less_than", "abs_greater_than", "triangle_inequality")
# The animation's toggles, in the gear menu in the corner of the stage.
SHOW = (("grid", "Grid"), ("labels", "Labels"), ("probe", "Test point x₀"))
CODE = (CodeFile(FORMULA, "Absolute value, its equation and inequalities, and the triangle inequality in Python, as they read.", only=MATH),)
DEFAULT = dict(a=3, r=2, x0=4)
DEFAULT_RELATION = "le"  # the card's example: |x − 3| ≤ 2 ⇒ 1 ≤ x ≤ 5


def build_absolute_value_html(
    params: dict | None = None,
    relation: str = DEFAULT_RELATION,
    output_path: str | Path | None = DEFAULT_OUTPUT,
    *,
    theme: str | Theme | None = None,
    title: str = "Absolute Value Equations & Inequalities",
) -> Path | str:
    """Build the page with a, r, x₀ and the relation preloaded; ``output_path=None`` returns the HTML."""
    params = {**DEFAULT, **(params or {})}
    config = {"initial": {**params, "relation": relation}, "solution": solve(**params, relation=relation).to_dict(), "roles": ROLES}
    document = render_page(TEMPLATE, title=title, config=config, theme=theme, bundle=BUNDLE, code=CODE, show=SHOW)
    return document if output_path is None else write_page(document, output_path)
