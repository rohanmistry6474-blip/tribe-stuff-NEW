"""A clickable picture with pixel-accurate hit testing (transparent areas do
not count) and a coloured highlight when selected. The mask and tint are built
once, not every frame."""
from __future__ import annotations

from typing import Any, Optional, Tuple

import pygame

from core.assets import assets


class ImageChoice:
    def __init__(self, value: Any, category: str, key: str,
                 pos: Tuple[int, int], tint):
        self.value = value
        self.category = category
        self.key = key
        self.pos = pos
        self.tint = pygame.Color(tint)

        self._surface: Optional[pygame.Surface] = None
        self._mask: Optional[pygame.mask.Mask] = None
        self._tint_surface: Optional[pygame.Surface] = None
        self.rect = pygame.Rect(pos, (0, 0))

    def _sync(self) -> None:
        surface = assets.get(self.category, self.key)
        if surface is self._surface:
            return
        self._surface = surface
        if surface is None:
            self._mask = self._tint_surface = None
            self.rect = pygame.Rect(self.pos, (0, 0))
            return
        self.rect = surface.get_rect(topleft=self.pos)
        self._mask = pygame.mask.from_surface(surface, threshold=1)
        self._tint_surface = self._mask.to_surface(
            setcolor=self.tint, unsetcolor=(0, 0, 0, 0)).convert_alpha()

    def hit(self, point) -> bool:
        self._sync()
        if self._mask is None or not self.rect.collidepoint(point):
            return False
        return bool(self._mask.get_at((point[0] - self.rect.x, point[1] - self.rect.y)))

    def draw(self, screen, selected: bool = False) -> None:
        self._sync()
        if self._surface is None:
            return
        screen.blit(self._surface, self.pos)
        if selected and self._tint_surface is not None:
            screen.blit(self._tint_surface, self.pos)
