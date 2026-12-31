"""Village definitions and the map operations that place them."""
from __future__ import annotations

import random
from dataclasses import dataclass
from enum import Enum
from typing import Dict, List, Optional, Tuple, TYPE_CHECKING

from world.coords import OPPOSITE_QUADRANT, Pos, chebyshev
from world.tiles import Colour, TileType

if TYPE_CHECKING:  # avoids a circular import (Board stores VillageType)
    from world.board import Board


class VillageType(Enum):
    NORMAL = 5
    HIMBA_CAPITAL = 8
    TUAREG_CAPITAL = 9


@dataclass(frozen=True)
class VillageDef:
    name: str
    sprite: str            # key inside the "villages" asset category
    colour: Colour         # fallback colour if the sprite is missing
    is_capital: bool = False


VILLAGE_DEFS: Dict[VillageType, VillageDef] = {
    VillageType.NORMAL: VillageDef("Village", "normal_village", (200, 170, 110)),
    VillageType.HIMBA_CAPITAL: VillageDef("Himba capital", "blue_village", (60, 90, 220), True),
    VillageType.TUAREG_CAPITAL: VillageDef("Tuareg capital", "red_village", (220, 60, 60), True),
}


# --------------------------------------------------------------------------
# map operations
# --------------------------------------------------------------------------
def place_capitals(
    board: "Board",
    rng: random.Random,
    player_capital: VillageType,
    bot_capital: VillageType,
    min_distance: int = 6,
    player_quadrant: Optional[str] = None,
) -> Tuple[Pos, Pos]:
    """Put the two capitals in opposite quadrants, never on the board edge and
    at least `min_distance` apart. Returns (player_position, bot_position)."""
    quadrants = board.quadrants()
    player_quadrant = player_quadrant or rng.choice(list(quadrants))
    bot_quadrant = OPPOSITE_QUADRANT[player_quadrant]

    player_cells = [p for p in quadrants[player_quadrant] if not board.on_edge(p)]
    bot_cells = [p for p in quadrants[bot_quadrant] if not board.on_edge(p)]

    pairs = [(p, b) for p in player_cells for b in bot_cells if chebyshev(p, b) >= min_distance]
    if not pairs:  # tiny boards: fall back to the most distant pair available
        pairs = [max(((p, b) for p in player_cells for b in bot_cells),
                     key=lambda pair: chebyshev(*pair))]
    player_pos, bot_pos = rng.choice(pairs)

    board.set_village(player_pos, player_capital)
    board.set_village(bot_pos, bot_capital)
    return player_pos, bot_pos


def place_villages(
    board: "Board", rng: random.Random, count: int = 8, spacing: int = 2
) -> List[Pos]:
    """Scatter neutral villages on interior grass, keeping every village (and
    capital) more than `spacing` tiles from every other one."""
    candidates = [
        pos for pos in board.positions()
        if not board.on_edge(pos) and board.is_open_grass(pos)
    ]
    rng.shuffle(candidates)

    placed: List[Pos] = []
    for pos in candidates:
        if len(placed) >= count:
            break
        if any(board.village_at(n) is not None for n in board.neighbours(pos, spacing)):
            continue
        board.set_village(pos, VillageType.NORMAL)
        placed.append(pos)
    return placed
