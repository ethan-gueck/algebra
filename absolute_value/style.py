"""Maps absolute-value elements onto the generic stage roles of general.themes."""

from general.themes import Theme, get_theme

ROLES = {
    "graph": "primary",  # y = |x − a|, the V
    "level": "guide",  # the horizontal line y = r
    "solution": "highlight",  # the solution set, shaded on the x-axis
    "center": "secondary",  # the center a and the radius r on each side of it
    "probe": "warning",  # the test point x₀ and its distance |x₀ − a|
    "meet": "point",  # where the V meets y = r: x = a ± r
}


def palette(theme: str | Theme | None = None) -> dict[str, str]:
    """Element -> CSS colour for the given theme."""
    stage = get_theme(theme).stage
    return {element: stage[role] for element, role in ROLES.items()}
