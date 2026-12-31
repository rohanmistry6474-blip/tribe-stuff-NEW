"""Fonts are created lazily so importing this module never needs pygame.init()."""
from __future__ import annotations

from typing import Dict

import pygame

FONT_SIZES = {0: 28, 1: 36, 2: 48, 3: 56}     # grade -> point size
_cache: Dict[int, pygame.font.Font] = {}


def get_font(grade: int = 1) -> pygame.font.Font:
    if grade not in FONT_SIZES:
        raise ValueError(f"unknown font grade {grade}; use one of {sorted(FONT_SIZES)}")
    if not pygame.font.get_init():
        pygame.font.init()
    if grade not in _cache:
        _cache[grade] = pygame.font.SysFont(None, FONT_SIZES[grade])
    return _cache[grade]
