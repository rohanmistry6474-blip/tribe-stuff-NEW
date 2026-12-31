"""Terrain generation steps. Each step edits the board in place and takes the
RNG explicitly so a seed reproduces the exact same map."""
from __future__ import annotations

import random
from typing import AbstractSet, TYPE_CHECKING

from world.coords import Pos
from world.generation.biomes import Biome
from world.tiles import TileType

if TYPE_CHECKING:
    from world.board import Board

MAX_POCKET_PASSES = 32


def place_water_pockets(
    board: "Board", rng: random.Random, biome: Biome, protected: AbstractSet[Pos] = frozenset()
) -> int:
    """Flood a few clumps of grass. A pocket is never centred near a village,
    and `protected` cells (the capitals' start zones) are never flooded."""
    # Villages never move during this step, so work out the legal centres once.
    centres = [
        pos for pos in board.positions()
        if pos not in protected
        and board.is_open_grass(pos)
        and not any(board.village_at(p) is not None
                    for p in board.neighbours(pos, biome.water_range, include_self=True))
    ]

    pockets = 0
    for _ in range(MAX_POCKET_PASSES):
        if pockets >= biome.max_water_pockets or not centres:
            break
        before = pockets
        rng.shuffle(centres)
        for centre in centres:
            if pockets >= biome.max_water_pockets:
                break
            if not board.is_open_grass(centre):       # flooded by an earlier pocket
                continue
            flooded = False
            for pos in board.neighbours(centre, biome.water_range, include_self=True):
                if pos in protected or not board.is_open_grass(pos):
                    continue
                if rng.random() < biome.water_coefficient:
                    board.set_terrain(pos, TileType.WATER)
                    flooded = True
            if flooded:
                board.set_terrain(centre, TileType.WATER)
                pockets += 1
        if pockets == before:                          # nothing left that can flood
            break
    return pockets


def scatter_terrain(
    board: "Board", rng: random.Random, biome: Biome, protected: AbstractSet[Pos] = frozenset()
) -> None:
    """Fill the remaining open grass using the biome's weights.

    Neighbour rules make the result look natural:
      * water attracts more water (shorelines / lakes grow)
      * mountains cluster into ranges
      * hives never touch each other
    """
    for pos in board.positions():  # row-major, so earlier cells are already final
        if pos in protected or not board.is_open_grass(pos):
            continue

        weights = dict(biome.weights)
        around = [board.terrain_at(n) for n in board.neighbours(pos, 1)]

        water_count = around.count(TileType.WATER)
        if water_count and TileType.WATER in weights:
            weights[TileType.WATER] = max(
                0, weights[TileType.WATER] + biome.water_neighbour_bonus * water_count)

        mountain_count = around.count(TileType.MOUNTAIN)
        if mountain_count and TileType.MOUNTAIN in weights:
            weights[TileType.MOUNTAIN] += (
                min(mountain_count, biome.mountain_cluster_cap) * biome.mountain_cluster_bonus)

        if TileType.HIVE in weights and TileType.HIVE in around:
            weights[TileType.HIVE] = 0

        choice = rng.choices(list(weights), weights=list(weights.values()), k=1)[0]
        board.set_terrain(pos, choice)
