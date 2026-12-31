"""Turn order. Knows *whose* turn it is and which round we are in, and
announces changes through events; it knows nothing about the board."""
from __future__ import annotations

from typing import List, Sequence

from game.events import EventEmitter
from game.player import Player


class TurnManager:
    """Events emitted:  'turn_started'(player, round_number)
                        'turn_ended'(player, round_number)"""

    def __init__(self, players: Sequence[Player]):
        if not players:
            raise ValueError("TurnManager needs at least one player")
        self.players: List[Player] = list(players)
        self.events = EventEmitter()
        self.round_number = 1
        self._index = 0

    @property
    def current_player(self) -> Player:
        return self.players[self._index]

    def start(self) -> None:
        """Begin the game (call after subscribers are attached)."""
        self.events.emit("turn_started", player=self.current_player,
                         round_number=self.round_number)

    def end_turn(self) -> Player:
        """Finish the current player's turn and start the next one's."""
        self.events.emit("turn_ended", player=self.current_player,
                         round_number=self.round_number)
        self._index = (self._index + 1) % len(self.players)
        if self._index == 0:
            self.round_number += 1
        self.events.emit("turn_started", player=self.current_player,
                         round_number=self.round_number)
        return self.current_player
