"""Interactive page: a statement P(n) proved by induction, its base case and step shown as falling dominoes."""

from __future__ import annotations

from pathlib import Path

from general.styles import WIDGET
from general.themes import Theme
from general.web import CodeFile, render_page, write_page

from ..solver import solve
from ..style import ROLES

HTML_DIR = Path(__file__).resolve().parent
STATIC = HTML_DIR / "static"
TEMPLATE = HTML_DIR / "templates" / "induction.html"
DEFAULT_OUTPUT = HTML_DIR.parent / "output" / "induction.html"

MATH_SCRIPTS = (STATIC / "induction_math.js",)
BUNDLE = WIDGET.extend(css=[STATIC / "induction.css"], js=[*MATH_SCRIPTS, STATIC / "induction.js"])
# The "View the code" popup shows only the concept: this page's functions from core/formula.py.
FORMULA = HTML_DIR.parent.parent / "core" / "formula.py"  # the Algebra track's mathematics, one section per neuron
MATH = ("base_case", "inductive_step", "strong_inductive_step", "induction", "sum_of_first_n")
# The animation's toggles, in the gear menu in the corner of the stage.
SHOW = (("labels", "Labels"), ("marks", "✓ / ✗ marks"))
CODE = (CodeFile(FORMULA, "The base case, the inductive step (ordinary and strong) and the chain in Python, as they read.", only=MATH),)
DEFAULT = dict(n=10)
DEFAULT_STATEMENT = "sum"  # the card's example: 1 + 2 + ⋯ + n = n(n + 1) / 2


def build_induction_html(
    params: dict | None = None,
    statement: str = DEFAULT_STATEMENT,
    output_path: str | Path | None = DEFAULT_OUTPUT,
    *,
    theme: str | Theme | None = None,
    title: str = "Mathematical Induction",
) -> Path | str:
    """Build the page with n and the statement preloaded; ``output_path=None`` returns the HTML."""
    params = {**DEFAULT, **(params or {})}
    config = {"initial": {**params, "statement": statement}, "solution": solve(**params, statement=statement).to_dict(), "roles": ROLES}
    document = render_page(TEMPLATE, title=title, config=config, theme=theme, bundle=BUNDLE, code=CODE, show=SHOW)
    return document if output_path is None else write_page(document, output_path)
