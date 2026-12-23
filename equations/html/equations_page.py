"""Interactive page: ax + b = cx + d solved by doing the same operation to both sides, and A = ½bh solved for h."""

from __future__ import annotations

from pathlib import Path

from general.styles import WIDGET
from general.themes import Theme
from general.web import CodeFile, render_page, write_page

from ..solver import literal, solve
from ..style import ROLES

HTML_DIR = Path(__file__).resolve().parent
STATIC = HTML_DIR / "static"
TEMPLATE = HTML_DIR / "templates" / "equations.html"
DEFAULT_OUTPUT = HTML_DIR.parent / "output" / "equations.html"

MATH_SCRIPTS = (STATIC / "equations_math.js",)
BUNDLE = WIDGET.extend(css=[STATIC / "equations.css"], js=[*MATH_SCRIPTS, STATIC / "equations.js"])
# The "View the code" popup shows only the concept: this page's functions from core/formula.py.
FORMULA = HTML_DIR.parent.parent / "core" / "formula.py"  # the Algebra track's mathematics, one section per neuron
MATH = ("balance_add", "balance_multiply", "linear_solution", "literal_height")
# The animation's toggles, in the gear menu in the corner of the stage.
SHOW = (("grid", "Grid"), ("labels", "Labels"), ("drop", "Drop to the x-axis"))
CODE = (CodeFile(FORMULA, "The balance principle, the linear solution and a literal equation in Python, as they read.", only=MATH),)
DEFAULT = dict(a=3, b=4, c=0, d=10, area=12, base=4)  # the card's example 3x + 4 = 10, and a triangle of area 12, base 4


def build_equations_html(
    params: dict | None = None,
    output_path: str | Path | None = DEFAULT_OUTPUT,
    *,
    theme: str | Theme | None = None,
    title: str = "Solving Linear & Literal Equations",
) -> Path | str:
    """Build the page with a, b, c, d (and A, b for the literal equation) preloaded; ``output_path=None`` returns the HTML."""
    params = {**DEFAULT, **(params or {})}
    config = {
        "initial": params,
        "solution": solve(params["a"], params["b"], params["c"], params["d"]).to_dict(),
        "literal": literal(params["area"], params["base"]),
        "roles": ROLES,
    }
    document = render_page(TEMPLATE, title=title, config=config, theme=theme, bundle=BUNDLE, code=CODE, show=SHOW)
    return document if output_path is None else write_page(document, output_path)
