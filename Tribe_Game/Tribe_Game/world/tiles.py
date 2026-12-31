"""Terrain definitions. Pure data - to add a terrain, add an enum member,
a TileDef entry, and (optionally) a sprite to core/assets.py."""
from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Dict, Tuple

Colour = Tuple[int, int, int]


class TileType(Enum):
    GRASS = 1
    WATER = 2
    MOUNTAIN = 3
    HIVE = 4


@dataclass(frozen=True)
class TileDef:
    name: str                 # shown in the UI
    sprite: str               # key inside the "tiles" asset category
    colour: Colour            # flat colour used if the sprite is missing
    walkable: bool = True     # used by map validation (and later by units)


TILE_DEFS: Dict[TileType, TileDef] = {
    TileType.GRASS: TileDef("Grass", "grass_tile", (86, 160, 72)),
    TileType.WATER: TileDef("Water", "water_tile", (52, 110, 190), walkable=False),
    TileType.MOUNTAIN: TileDef("Mountain", "mountain_tile", (120, 120, 120)),
    TileType.HIVE: TileDef("Hive", "hive_tile", (214, 168, 40)),
}


def is_walkable(tile: TileType) -> bool:
    return TILE_DEFS[tile].walkable
