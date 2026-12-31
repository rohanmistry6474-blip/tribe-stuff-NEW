"""Virtual 1280x720 canvas that is letter-boxed into a resizable window, plus
the maths to convert mouse positions back into canvas coordinates."""
from __future__ import annotations

from typing import Tuple

import pygame

MOUSE_EVENTS = (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP, pygame.MOUSEMOTION)


class VirtualDisplay:
    def __init__(self, size: Tuple[int, int]):
        self.size = size
        self.surface = pygame.Surface(size)

    def layout(self, window_size: Tuple[int, int]):
        win_w, win_h = window_size
        virt_w, virt_h = self.size
        scale = min(win_w / virt_w, win_h / virt_h)     # the limiting side wins
        new_w, new_h = int(virt_w * scale), int(virt_h * scale)
        return scale, (win_w - new_w) // 2, (win_h - new_h) // 2, new_w, new_h

    def to_virtual(self, pos, window_size) -> Tuple[int, int]:
        scale, off_x, off_y, _, _ = self.layout(window_size)
        if scale <= 0:                                   # minimised window
            return pos
        return int((pos[0] - off_x) / scale), int((pos[1] - off_y) / scale)

    def translate_event(self, event, window_size):
        if event.type in MOUSE_EVENTS and hasattr(event, "pos"):
            event.pos = self.to_virtual(event.pos, window_size)
        return event

    def present(self, window: pygame.Surface) -> None:
        _, off_x, off_y, new_w, new_h = self.layout(window.get_size())
        window.fill("black")
        if new_w > 0 and new_h > 0:
            window.blit(pygame.transform.smoothscale(self.surface, (new_w, new_h)),
                        (off_x, off_y))
