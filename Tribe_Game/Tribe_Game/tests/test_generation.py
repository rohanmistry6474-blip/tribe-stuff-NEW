import unittest

from world.coords import OPPOSITE_QUADRANT, chebyshev
from world.generation import BIOMES, Biome, GenerationSettings, MapGenerator
from world.generation.validation import stranded_sites
from world.resources import RESOURCE_DEFS
from world.tiles import TileType
from world.villages import VillageType

HIMBA, TUAREG = VillageType.HIMBA_CAPITAL, VillageType.TUAREG_CAPITAL
SEEDS = range(60)


def sites_of(result):
    return [result.player_capital, result.bot_capital] + [
        pos for pos, v in result.board.villages().items() if v is VillageType.NORMAL]


class MapInvariants(unittest.TestCase):
    def check_map(self, result, settings=GenerationSettings()):
        board = result.board
        capitals = [result.player_capital, result.bot_capital]
        villages = board.villages()

        for pos in villages:                                   # nothing settled on an edge
            self.assertFalse(board.on_edge(pos), pos)
            self.assertIs(board.terrain_at(pos), TileType.GRASS, pos)
        self.assertIs(board.village_at(result.player_capital), HIMBA)
        self.assertIs(board.village_at(result.bot_capital), TUAREG)

        spots = list(villages)                                 # spacing incl. capitals
        for i, a in enumerate(spots):
            for b in spots[i + 1:]:
                self.assertGreater(chebyshev(a, b), settings.village_spacing, (a, b))

        self.assertGreaterEqual(chebyshev(*capitals), settings.capital_min_distance)
        for cap in capitals:                                   # safe start zone
            for n in board.neighbours(cap, settings.capital_safe_radius):
                self.assertIs(board.terrain_at(n), TileType.GRASS, (cap, n))

        for pos in board.positions():                          # hives never touch
            if board.terrain_at(pos) is TileType.HIVE:
                for n in board.neighbours(pos):
                    self.assertIsNot(board.terrain_at(n), TileType.HIVE, (pos, n))

        self.assertEqual(stranded_sites(board, result.player_capital, sites_of(result)), [])

        for pos, res in board.resources().items():             # resources fit their terrain
            self.assertIn(board.terrain_at(pos), RESOURCE_DEFS[res].terrains)
            self.assertIsNone(board.village_at(pos))

    def test_every_biome_many_seeds(self):
        gen = MapGenerator()
        for name in BIOMES:
            for seed in SEEDS:
                result = gen.generate(HIMBA, TUAREG, seed=seed, biome=name)
                with self.subTest(biome=name, seed=seed):
                    self.check_map(result)
                    self.assertGreaterEqual(len(result.board.villages()), 6)

    def test_capitals_in_opposite_quadrants(self):
        gen = MapGenerator()
        for seed in SEEDS:
            result = gen.generate(HIMBA, TUAREG, seed=seed)
            quads = result.board.quadrants()
            mine = next(q for q, cells in quads.items() if result.player_capital in cells)
            theirs = next(q for q, cells in quads.items() if result.bot_capital in cells)
            self.assertEqual(OPPOSITE_QUADRANT[mine], theirs)

    def test_same_seed_same_map(self):
        gen = MapGenerator()
        a = gen.generate(HIMBA, TUAREG, seed=42)
        b = gen.generate(HIMBA, TUAREG, seed=42)
        self.assertEqual([[a.board.terrain_at((r, c)) for c in range(16)] for r in range(16)],
                         [[b.board.terrain_at((r, c)) for c in range(16)] for r in range(16)])
        self.assertEqual(a.board.resources(), b.board.resources())
        self.assertEqual(a.board.villages(), b.board.villages())

    def test_repair_connects_a_flooded_map(self):
        flood = Biome("flood", {TileType.WATER: 100}, water_coefficient=1.0,
                      max_water_pockets=0, water_range=1)
        gen = MapGenerator(GenerationSettings(max_attempts=2))
        result = gen.generate(HIMBA, TUAREG, seed=5, biome=flood)
        self.assertTrue(result.repaired)
        self.assertEqual(stranded_sites(result.board, result.player_capital, sites_of(result)), [])


if __name__ == "__main__":
    unittest.main()
