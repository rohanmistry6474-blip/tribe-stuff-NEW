"""Resource definitions plus the map operations on them (spawning, harvesting,
searching). This used to be a UI class; it is now plain game logic and the
renderer reads `sprite`/`colour` from here."""
from __future__ import annotations

import random
from dataclasses import dataclass
from enum import Enum
from typing import Dict, FrozenSet, List, Optional, TYPE_CHECKING

from world.coords import Pos
from world.tiles import Colour, TileType

if TYPE_CHECKING:
    from world.board import Board


class ResourceType(Enum):
    BLUE_FRUIT = 10
    RED_FRUIT = 11
    PINK_FRUIT = 12


@dataclass(frozen=True)
class ResourceDef:
    name: str
    sprite: str                    # key inside the "resources" asset category
    colour: Colour                 # fallback colour if the sprite is missing
    star_value: int                # stars gained when harvested (tweak freely)
    terrains: FrozenSet[TileType]  # terrain this resource may spawn on


RESOURCE_DEFS: Dict[ResourceType, ResourceDef] = {
    ResourceType.BLUE_FRUIT: ResourceDef(
        "Blue fruit", "blue_fruit", (70, 120, 255), 2,
        frozenset({TileType.GRASS, TileType.WATER})),
    ResourceType.RED_FRUIT: ResourceDef(
        "Red fruit", "red_fruit", (230, 60, 60), 1, frozenset({TileType.GRASS})),
    ResourceType.PINK_FRUIT: ResourceDef(
        "Pink fruit", "pink_fruit", (240, 120, 200), 1, frozenset({TileType.GRASS})),
}


# --------------------------------------------------------------------------
# map operations
# --------------------------------------------------------------------------
def spawn_resources(board: "Board", rng: random.Random, chance: float = 0.25) -> int:
    """Give each eligible tile a `chance` of a resource that suits its terrain.
    Village tiles never get one. Returns how many were spawned."""
    spawned = 0
    for pos in board.positions():
        if board.village_at(pos) is not None:
            continue
        if rng.random() >= chance:
            continue
        terrain = board.terrain_at(pos)
        options = [r for r, d in RESOURCE_DEFS.items() if terrain in d.terrains]
        if options:
            board.set_resource(pos, rng.choice(options))
            spawned += 1
    return spawned


def harvest(board: "Board", pos: Pos) -> Optional[ResourceType]:
    """Remove the resource on `pos` and return it (None if nothing was there)."""
    return board.take_resource(pos)


def find_resources(board: "Board", centre: Pos, radius: int) -> List[Pos]:
    """Positions within `radius` of `centre` that still hold a resource
    (handy for bot AI)."""
    return [p for p in board.neighbours(centre, radius, include_self=True)
            if board.resource_at(p) is not None]
