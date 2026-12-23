"""A2.22 Mathematical Induction: a base case and a step P(k) ⇒ P(k + 1) knock over every domino from n₀ on.

    solver.py    the page's calculations, built on core/formula.py (A2.22)
    html/        interactive page built on solver.py + general.web / general.styles
    style.py     maps this topic's elements onto general theme roles
    api.py       what this topic publishes to the static API (PP.use / PP.embed)
"""

from .solver import solve

__all__ = ["solve"]
