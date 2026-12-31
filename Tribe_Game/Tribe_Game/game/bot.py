"""Bot players. Right now a bot simply passes its turn - this is the single
place to grow the AI (use `find_resources`, `HarvestAction`, future unit
actions... exactly like a human would, via `game.perform`)."""
from __future__ import annotations

from typing import TYPE_CHECKING

from game.player import Player
from game.rules import DEFAULT_DIFFICULTY

if TYPE_CHECKING:
    from game.game_state import GameState


class BotController:
    def __init__(self, difficulty: str = DEFAULT_DIFFICULTY):
        self.difficulty = difficulty

    def take_turn(self, game: "GameState", player: Player) -> None:
        """Play one full turn for `player`. Return when finished; the game ends
        the turn afterwards."""
        return None
