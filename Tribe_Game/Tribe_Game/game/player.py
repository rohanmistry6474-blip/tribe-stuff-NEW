from __future__ import annotations

from dataclasses import dataclass, field
from typing import List

from game.rules import STARS_PER_CITY, STARTING_STARS
from game.tribes import Tribe
from world.coords import Pos


@dataclass(eq=False)          # identity comparison, so a Player can be a dict key
class Player:
    name: str
    tribe: Tribe
    is_human: bool
    capital: Pos
    stars: int = STARTING_STARS
    cities: List[Pos] = field(default_factory=list)

    def __post_init__(self) -> None:
        if not self.cities:
            self.cities = [self.capital]

    @property
    def income(self) -> int:
        return len(self.cities) * STARS_PER_CITY
