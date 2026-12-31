"""Central image store. Everything the game loads is listed in MANIFEST, so
adding a sprite is one line. Paths are relative to the Interface_assets folder
next to main.py, so the game works from any working directory."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Optional, Tuple

import pygame

from core.constants import HEIGHT

ASSET_ROOT = Path(__file__).resolve().parent.parent / "Interface_assets"


@dataclass(frozen=True)
class AssetSpec:
    category: str
    key: str
    path: str                              # relative to ASSET_ROOT
    size: Optional[Tuple[int, int]] = None  # scaled to this on load


MANIFEST: Tuple[AssetSpec, ...] = (
    # main menu
    AssetSpec("main_menu", "map", "main menu/MAIN_MENU_UI_MAP.png", (1000, 650)),
    AssetSpec("main_menu", "desc_map", "main menu/MAIN_MENU_UI_MAP.png", (750, 500)),
    AssetSpec("main_menu", "colour_bar", "main menu/Rainbow_bar.png", (500, HEIGHT)),
    # new game screens
    AssetSpec("new_game", "Himba_island", "New_game/HIMBA_Island.png", (500, 500)),
    AssetSpec("new_game", "Tuareg_island", "New_game/Tuareg_Island.png", (500, 500)),
    AssetSpec("new_game", "easy_level", "New_game/easy_level.png", (700, 400)),
    AssetSpec("new_game", "medium_level", "New_game/medium_level.png", (700, 400)),
    AssetSpec("new_game", "hard_level", "New_game/hard_level.png", (700, 400)),
    # tiles
    AssetSpec("tiles", "grass_tile", "map_gen/grass.png", (200, 200)),
    AssetSpec("tiles", "water_tile", "map_gen/water.png", (200, 200)),
    AssetSpec("tiles", "mountain_tile", "map_gen/mountain.png", (200, 200)),
    AssetSpec("tiles", "hive_tile", "map_gen/hive.png", (200, 200)),
    # resources
    AssetSpec("resources", "red_fruit", "map_gen/red_fruit.png", (100, 100)),
    AssetSpec("resources", "blue_fruit", "map_gen/blue_fruit.png", (100, 100)),
    AssetSpec("resources", "pink_fruit", "map_gen/pink_fruit.png", (100, 100)),
    # villages
    AssetSpec("villages", "normal_village", "map_gen/village.png", (200, 200)),
    AssetSpec("villages", "red_village", "map_gen/red_village.png", (200, 200)),
    AssetSpec("villages", "blue_village", "map_gen/blue_village.png", (200, 200)),
)


class AssetStore:
    def __init__(self, manifest: Tuple[AssetSpec, ...] = MANIFEST):
        self._manifest = manifest
        self._images: Dict[str, Dict[str, pygame.Surface]] = {}
        self.loaded = False

    def load_all(self) -> None:
        """Call once, after the display exists (convert_alpha needs it)."""
        for spec in self._manifest:
            image = self._load(spec)
            if image is not None:
                self._images.setdefault(spec.category, {})[spec.key] = image
        self.loaded = True

    def get(self, category: str, key: str) -> Optional[pygame.Surface]:
        return self._images.get(category, {}).get(key)

    @staticmethod
    def _load(spec: AssetSpec) -> Optional[pygame.Surface]:
        path = ASSET_ROOT / spec.path
        try:
            image = pygame.image.load(str(path)).convert_alpha()
        except (FileNotFoundError, pygame.error) as error:
            print(f"[assets] could not load {path}: {error}")
            return None
        if spec.size:
            image = pygame.transform.scale(image, spec.size)
        return image


assets = AssetStore()
