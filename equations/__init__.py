"""A1.10 Solving Linear & Literal Equations: ax + b = cx + d solved by balancing both sides, and A = ½bh solved for h.

    solver.py    the page's calculations, built on core/formula.py (A1.10)
    html/        interactive page built on solver.py + general.web / general.styles
    style.py     maps this topic's elements onto general theme roles
    api.py       what this topic publishes to the static API (PP.use / PP.embed)
"""

from .solver import solve

__all__ = ["solve"]
