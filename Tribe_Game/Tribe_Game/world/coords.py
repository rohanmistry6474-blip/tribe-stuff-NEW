"""Small coordinate helpers shared by the whole world package."""
from __future__ import annotations

from typing import Tuple

Pos = Tuple[int, int]  # (row, column)

OPPOSITE_QUADRANT = {
    "top left": "bottom right",
    "bottom right": "top left",
    "top right": "bottom left",
    "bottom left": "top right",
}


def chebyshev(a: Pos, b: Pos) -> int:
    """Distance where diagonal steps count as 1 (matches 8-way movement)."""
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))
