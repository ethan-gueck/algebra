"""Maps induction elements onto the generic stage roles of general.themes."""

from general.themes import Theme, get_theme

ROLES = {
    "domino": "primary",  # a case P(m) that holds
    "base": "highlight",  # the base case(s), pushed first
    "false": "warning",  # a case P(m) that fails
    "ground": "guide",  # the line the dominoes stand on
    "mark": "point",  # the ✓ / ✗ above each domino
}


def palette(theme: str | Theme | None = None) -> dict[str, str]:
    """Element -> CSS colour for the given theme."""
    stage = get_theme(theme).stage
    return {element: stage[role] for element, role in ROLES.items()}
