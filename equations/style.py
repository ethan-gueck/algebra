"""Maps linear-equation elements onto the generic stage roles of general.themes."""

from general.themes import Theme, get_theme

ROLES = {
    "left": "primary",  # the left side, y = ax + b
    "right": "secondary",  # the right side, y = cx + d
    "drop": "guide",  # the dashed drop from the crossing to the x-axis
    "solution": "highlight",  # the solution x on the x-axis
    "meet": "point",  # where the two sides are equal
}


def palette(theme: str | Theme | None = None) -> dict[str, str]:
    """Element -> CSS colour for the given theme."""
    stage = get_theme(theme).stage
    return {element: stage[role] for element, role in ROLES.items()}
