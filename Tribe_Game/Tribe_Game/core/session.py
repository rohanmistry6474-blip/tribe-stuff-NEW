"""Data that outlives a single screen: the choices made in the menus and the
game currently being played."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from game.game_state import GameState


@dataclass
class GameSetup:
    """Choices collected by the menu screens before a game starts."""
    player_tribe: Optional[str] = None
    bot_difficulty: Optional[str] = None

    def reset(self) -> None:
        self.player_tribe = None
        self.bot_difficulty = None


@dataclass
class Session:
    setup: GameSetup = field(default_factory=GameSetup)
    game: Optional["GameState"] = None
