"""Biome presets. Add a new biome by adding one entry to BIOMES."""
from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Mapping

from world.tiles import TileType


@dataclass(frozen=True)
class Biome:
    name: str
    weights: Mapping[TileType, int]   # base chance of each terrain for a free cell
    water_coefficient: float          # how much of a water pocket's area floods
    max_water_pockets: int
    water_range: int                  # radius of a water pocket
    water_neighbour_bonus: int = 3    # extra water weight per neighbouring water tile
    mountain_cluster_bonus: int = 2   # extra mountain weight per neighbouring mountain
    mountain_cluster_cap: int = 3     # ...counting at most this many neighbours


BIOMES: Dict[str, Biome] = {
    "drylands": Biome(
        "drylands",
        {TileType.GRASS: 85, TileType.WATER: 10, TileType.MOUNTAIN: 3, TileType.HIVE: 2},
        water_coefficient=0.15, max_water_pockets=3, water_range=1,
    ),
    "lakes": Biome(
        "lakes",
        {TileType.GRASS: 65, TileType.WATER: 30, TileType.MOUNTAIN: 3, TileType.HIVE: 2},
        water_coefficient=0.45, max_water_pockets=4, water_range=2,
        water_neighbour_bonus=6,
    ),
    "wetlands": Biome(
        "wetlands",
        {TileType.GRASS: 35, TileType.WATER: 60, TileType.MOUNTAIN: 2, TileType.HIVE: 3},
        water_coefficient=0.85, max_water_pockets=6, water_range=3,
    ),
}
