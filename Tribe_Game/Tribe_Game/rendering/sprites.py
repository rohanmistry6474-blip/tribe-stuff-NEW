"""Scaled-sprite cache: each (sprite, size) is scaled once instead of every
tile, every frame."""
from __future__ import annotations

from typing import Dict, Optional, Tuple

import pygame

from core.assets import AssetStore, assets


class SpriteCache:
    def __init__(self, store: AssetStore = assets, max_entries: int = 512):
        self.store = store
        self.max_entries = max_entries
        self._cache: Dict[Tuple[str, str, int], pygame.Surface] = {}

    def get(self, category: str, key: str, size: int) -> Optional[pygame.Surface]:
        cache_key = (category, key, size)
        sprite = self._cache.get(cache_key)
        if sprite is None:
            source = self.store.get(category, key)
            if source is None:
                return None
            sprite = pygame.transform.scale(source, (size, size))
            if len(self._cache) >= self.max_entries:
                self._cache.clear()
            self._cache[cache_key] = sprite
        return sprite

    def clear(self) -> None:
        self._cache.clear()
