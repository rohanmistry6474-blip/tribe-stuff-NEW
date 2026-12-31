"""Everything a player (human or bot) can *do* is an Action object.

An action validates itself against the game and then executes. The UI and the
bots both go through `GameState.perform(action)`, so the rules are enforced in
exactly one place. To add a new move (spawn a unit, capture a village...) write
a new Action subclass - no UI code needs to change to make it legal.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, TYPE_CHECKING

from game.player import Player
from world.coords import Pos
from world.resources import RESOURCE_DEFS, harvest

if TYPE_CHECKING:
    from game.game_state import GameState


@dataclass
class ActionResult:
    ok: bool
    message: str = ""


class Action:
    def __init__(self, player: Player):
        self.player = player

    def validate(self, game: "GameState") -> Optional[str]:
        """Return an error message, or None if the action is legal."""
        if game.current_player is not self.player:
            return "It is not your turn."
        return None

    def execute(self, game: "GameState") -> ActionResult:
        raise NotImplementedError


class HarvestAction(Action):
    def __init__(self, player: Player, pos: Pos):
        super().__init__(player)
        self.pos = pos

    def validate(self, game: "GameState") -> Optional[str]:
        error = super().validate(game)
        if error:
            return error
        if not game.board.in_bounds(self.pos):
            return "Select a tile on the map first."
        if game.board.resource_at(self.pos) is None:
            return "There is nothing to harvest on this tile."
        # Future rule hook: require the tile to be inside this player's territory.
        return None

    def execute(self, game: "GameState") -> ActionResult:
        resource = harvest(game.board, self.pos)
        definition = RESOURCE_DEFS[resource]
        self.player.stars += definition.star_value
        return ActionResult(True, f"Harvested {definition.name}: +{definition.star_value} stars")
