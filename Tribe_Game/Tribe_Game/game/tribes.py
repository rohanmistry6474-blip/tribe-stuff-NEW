"""Tribe definitions. Add a tribe here and it flows through selection screen,
capital placement and the bot's opposing-tribe choice."""
from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Dict, Optional

from world.villages import VillageType


@dataclass(frozen=True)
class Tribe:
    name: str
    capital: VillageType
    blurb: str          # text shown in the selection screen's info box


TRIBES: Dict[str, Tribe] = {
    "Himba": Tribe("Himba", VillageType.HIMBA_CAPITAL, "Himba: Attacker Unit"),
    "Tuareg": Tribe("Tuareg", VillageType.TUAREG_CAPITAL, "TUAREG: Harvest node"),
}
DEFAULT_TRIBE = "Himba"


def pick_opponent(player_tribe: Tribe, rng: Optional[random.Random] = None) -> Tribe:
    others = [t for t in TRIBES.values() if t is not player_tribe]
    return rng.choice(others) if rng else others[0]
