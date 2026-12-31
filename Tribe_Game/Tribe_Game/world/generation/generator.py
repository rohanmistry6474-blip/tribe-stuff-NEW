"""MapGenerator: runs the generation steps in order and validates the result.

Pipeline:  capitals -> villages -> water pockets -> terrain scatter
           -> validate / retry (-> repair) -> resources
"""
from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Dict, List, Optional, Set, Tuple, Union

from world.board import Board
from world.coords import Pos
from world.generation.biomes import BIOMES, Biome
from world.generation.terrain import place_water_pockets, scatter_terrain
from world.generation.validation import repair_connectivity, stranded_sites
from world.resources import spawn_resources
from world.villages import VillageType, place_capitals, place_villages


@dataclass(frozen=True)
class GenerationSettings:
    width: int = 16
    height: int = 16
    village_count: int = 8
    village_spacing: int = 2          # villages end up more than this far apart
    capital_min_distance: int = 6
    capital_safe_radius: int = 1      # tiles around a capital that stay plain grass
    resource_chance: float = 0.25
    max_attempts: int = 20            # regenerate this many times before repairing
    require_connected: bool = True    # every capital/village reachable on foot


@dataclass
class MapResult:
    board: Board
    player_capital: Pos
    bot_capital: Pos
    biome: Biome
    seed: int
    attempts: int
    repaired: bool = False


class MapGenerator:
    def __init__(
        self,
        settings: Optional[GenerationSettings] = None,
        biomes: Optional[Dict[str, Biome]] = None,
    ):
        self.settings = settings or GenerationSettings()
        self.biomes = biomes or BIOMES

    def generate(
        self,
        player_capital: VillageType,
        bot_capital: VillageType,
        seed: Optional[int] = None,
        biome: Union[Biome, str, None] = None,
        player_quadrant: Optional[str] = None,
    ) -> MapResult:
        seed = random.randrange(2 ** 32) if seed is None else seed
        rng = random.Random(seed)
        biome = self._resolve_biome(biome, rng)

        best = None                      # attempt with the fewest cut-off sites
        for attempt in range(1, self.settings.max_attempts + 1):
            board, player_pos, bot_pos, sites = self._build(
                rng, biome, player_capital, bot_capital, player_quadrant)
            stranded = stranded_sites(board, player_pos, sites)
            if not stranded or not self.settings.require_connected:
                spawn_resources(board, rng, self.settings.resource_chance)
                return MapResult(board, player_pos, bot_pos, biome, seed, attempt)
            if best is None or len(stranded) < best[0]:
                best = (len(stranded), board, player_pos, bot_pos, sites)

        # No attempt was fully connected: take the best one and carve land
        # bridges only where they are needed.
        _, board, player_pos, bot_pos, sites = best
        repair_connectivity(board, player_pos, sites)
        spawn_resources(board, rng, self.settings.resource_chance)
        return MapResult(board, player_pos, bot_pos, biome, seed,
                         self.settings.max_attempts, repaired=True)

    # ------------------------------------------------------------------
    def _resolve_biome(self, biome: Union[Biome, str, None], rng: random.Random) -> Biome:
        if biome is None:
            return rng.choice(list(self.biomes.values()))
        if isinstance(biome, Biome):
            return biome
        return self.biomes[biome]

    def _build(
        self, rng: random.Random, biome: Biome,
        player_capital: VillageType, bot_capital: VillageType,
        player_quadrant: Optional[str],
    ) -> Tuple[Board, Pos, Pos, List[Pos]]:
        s = self.settings
        board = Board(s.width, s.height)

        player_pos, bot_pos = place_capitals(
            board, rng, player_capital, bot_capital,
            min_distance=s.capital_min_distance, player_quadrant=player_quadrant)
        villages = place_villages(board, rng, s.village_count, s.village_spacing)

        protected: Set[Pos] = set()
        for capital in (player_pos, bot_pos):
            protected.update(board.neighbours(capital, s.capital_safe_radius, include_self=True))

        place_water_pockets(board, rng, biome, protected)
        scatter_terrain(board, rng, biome, protected)
        return board, player_pos, bot_pos, [bot_pos] + villages
