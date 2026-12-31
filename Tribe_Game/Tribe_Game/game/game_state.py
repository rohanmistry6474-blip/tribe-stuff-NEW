"""GameState ties together the board, the players and the turn order. It is
the single object the UI talks to."""
from __future__ import annotations

import random
from typing import Dict, List, Optional, Union

from game.actions import Action, ActionResult
from game.bot import BotController
from game.player import Player
from game.rules import DEFAULT_DIFFICULTY
from game.tribes import DEFAULT_TRIBE, TRIBES, Tribe, pick_opponent
from game.turns import TurnManager
from world.board import Board
from world.generation import Biome, MapGenerator


class GameState:
    def __init__(
        self,
        board: Board,
        players: List[Player],
        bots: Dict[Player, BotController],
        biome: Biome,
        seed: int,
    ):
        self.board = board
        self.players = players
        self.bots = bots
        self.biome = biome
        self.seed = seed

        self.turns = TurnManager(players)
        self.turns.events.on("turn_started", self._on_turn_started)
        self.turns.start()

    # ---- construction -------------------------------------------------------
    @classmethod
    def new_game(
        cls,
        player_tribe: Union[str, Tribe] = DEFAULT_TRIBE,
        bot_difficulty: str = DEFAULT_DIFFICULTY,
        seed: Optional[int] = None,
        biome: Union[Biome, str, None] = None,
        generator: Optional[MapGenerator] = None,
    ) -> "GameState":
        human_tribe = TRIBES[player_tribe] if isinstance(player_tribe, str) else player_tribe
        bot_tribe = pick_opponent(human_tribe)

        generator = generator or MapGenerator()
        result = generator.generate(human_tribe.capital, bot_tribe.capital,
                                    seed=seed, biome=biome)

        human = Player("You", human_tribe, True, result.player_capital)
        bot = Player("Bot", bot_tribe, False, result.bot_capital)
        return cls(result.board, [human, bot], {bot: BotController(bot_difficulty)},
                   result.biome, result.seed)

    # ---- queries ------------------------------------------------------------
    @property
    def current_player(self) -> Player:
        return self.turns.current_player

    @property
    def human_player(self) -> Player:
        return next(p for p in self.players if p.is_human)

    @property
    def is_human_turn(self) -> bool:
        return self.current_player.is_human

    # ---- doing things -------------------------------------------------------
    def perform(self, action: Action) -> ActionResult:
        error = action.validate(self)
        if error:
            return ActionResult(False, error)
        return action.execute(self)

    def can_perform(self, action: Action) -> bool:
        return action.validate(self) is None

    def end_turn(self) -> ActionResult:
        """End the human's turn, then let every bot play until it is a human's turn again."""
        if not self.is_human_turn:
            return ActionResult(False, "It is not your turn.")
        human = self.current_player
        stars_before = human.stars

        self.turns.end_turn()
        self._run_bot_turns()

        gained = human.stars - stars_before
        return ActionResult(True, f"Turn {self.turns.round_number} - income +{gained} stars")

    # ---- internals ----------------------------------------------------------
    def _run_bot_turns(self) -> None:
        for _ in range(len(self.players)):          # safety cap: never loop forever
            player = self.current_player
            if player.is_human:
                return
            self.bots[player].take_turn(self, player)
            self.turns.end_turn()

    def _on_turn_started(self, player: Player, round_number: int) -> None:
        if round_number > 1:                         # no income before the first move
            player.stars += player.income
