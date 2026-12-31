import unittest

from game.actions import HarvestAction
from game.game_state import GameState
from game.rules import STARTING_STARS


class TurnSystem(unittest.TestCase):
    def setUp(self):
        self.game = GameState.new_game("Himba", "Easy", seed=7)
        self.human = self.game.human_player
        self.bot = next(p for p in self.game.players if not p.is_human)

    def test_game_starts_on_human_turn_one(self):
        self.assertTrue(self.game.is_human_turn)
        self.assertEqual(self.game.turns.round_number, 1)
        self.assertEqual(self.human.stars, STARTING_STARS)
        self.assertNotEqual(self.human.tribe, self.bot.tribe)

    def test_harvest_gives_stars_and_removes_resource(self):
        pos = next(iter(self.game.board.resources()))
        result = self.game.perform(HarvestAction(self.human, pos))
        self.assertTrue(result.ok, result.message)
        self.assertGreater(self.human.stars, STARTING_STARS)
        self.assertIsNone(self.game.board.resource_at(pos))
        self.assertFalse(self.game.perform(HarvestAction(self.human, pos)).ok)

    def test_cannot_harvest_empty_tile(self):
        empty = next(p for p in self.game.board.positions() if self.game.board.resource_at(p) is None)
        self.assertFalse(self.game.perform(HarvestAction(self.human, empty)).ok)

    def test_end_turn_cycles_through_bot_and_pays_income(self):
        before = self.human.stars
        self.assertTrue(self.game.end_turn().ok)
        self.assertTrue(self.game.is_human_turn)
        self.assertEqual(self.game.turns.round_number, 2)
        self.assertEqual(self.human.stars, before + self.human.income)

    def test_bot_cannot_act_on_human_turn(self):
        pos = next(iter(self.game.board.resources()))
        self.assertFalse(self.game.perform(HarvestAction(self.bot, pos)).ok)
        self.assertIsNotNone(self.game.board.resource_at(pos))


if __name__ == "__main__":
    unittest.main()
