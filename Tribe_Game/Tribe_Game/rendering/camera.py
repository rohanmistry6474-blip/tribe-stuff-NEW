"""Pan / zoom / tile-picking. Purely a view transform: it does not know about
selection or game rules - a click on the map is returned to the caller."""
from __future__ import annotations

from typing import Optional, Tuple

import pygame

from core.constants import BASE_TILE_SIZE, HEIGHT, WIDTH
from world.coords import Pos


class Camera:
    def __init__(self, view_size: Tuple[int, int] = (WIDTH, HEIGHT)):
        self.view_width, self.view_height = view_size   # the virtual canvas, NOT the window
        self.tile_size = BASE_TILE_SIZE
        self.x_offset = 10
        self.y_offset = 10
        self.margin = 500          # how far past the map edge you may scroll

        self.zoom = 1.0
        self.max_zoom = 1.5
        self.min_zoom = 0.20
        self.zoom_step = 1.2

        self._dragging = False
        self._drag_moved = False
        self._last_mouse = (0, 0)

    # ---- coordinate helpers -----------------------------------------------
    def tile_rect(self, pos: Pos) -> pygame.Rect:
        row, column = pos
        return pygame.Rect(int(self.x_offset + column * self.tile_size),
                           int(self.y_offset + row * self.tile_size),
                           self.tile_size, self.tile_size)

    def tile_at(self, point, board_width: int, board_height: int) -> Optional[Pos]:
        column = int((point[0] - self.x_offset) // self.tile_size)
        row = int((point[1] - self.y_offset) // self.tile_size)
        if 0 <= row < board_height and 0 <= column < board_width:
            return (row, column)
        return None

    def visible_range(self, board_width: int, board_height: int):
        """Inclusive (row0, row1, col0, col1) of tiles touching the view."""
        ts = self.tile_size
        col0 = max(0, int((-self.x_offset) // ts))
        col1 = min(board_width - 1, int((self.view_width - 1 - self.x_offset) // ts))
        row0 = max(0, int((-self.y_offset) // ts))
        row1 = min(board_height - 1, int((self.view_height - 1 - self.y_offset) // ts))
        return row0, row1, col0, col1

    def center_on_tile(self, pos: Pos, board_width: int, board_height: int) -> None:
        row, column = pos
        self.x_offset = self.view_width / 2 - (column + 0.5) * self.tile_size
        self.y_offset = self.view_height / 2 - (row + 0.5) * self.tile_size
        self.keep_board_view(board_width, board_height)

    # ---- clamping & zoom ----------------------------------------------------
    @staticmethod
    def _clamp_axis(offset: float, view: int, map_length: int, margin: int) -> float:
        low, high = view - map_length - margin, margin
        if low > high:
            low, high = high, low
        return max(low, min(offset, high))

    def keep_board_view(self, board_width: int, board_height: int) -> None:
        self.x_offset = self._clamp_axis(
            self.x_offset, self.view_width, board_width * self.tile_size, self.margin)
        self.y_offset = self._clamp_axis(
            self.y_offset, self.view_height, board_height * self.tile_size, self.margin)

    def _set_zoom(self, new_zoom: float) -> None:
        """Zoom around the middle of the view."""
        centre_x, centre_y = self.view_width / 2, self.view_height / 2
        tile_x = (centre_x - self.x_offset) / self.tile_size
        tile_y = (centre_y - self.y_offset) / self.tile_size
        self.zoom = max(self.min_zoom, min(self.max_zoom, new_zoom))
        self.tile_size = max(1, int(BASE_TILE_SIZE * self.zoom))
        self.x_offset = centre_x - tile_x * self.tile_size
        self.y_offset = centre_y - tile_y * self.tile_size

    # ---- input --------------------------------------------------------------
    def handle_event(self, event, board_width: int, board_height: int) -> Optional[Pos]:
        """Pan with left-drag, zoom with A / L, reset zoom with R.
        Returns the tile that was clicked (a click is a press+release without
        dragging), otherwise None."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_a:
                self._set_zoom(self.zoom * self.zoom_step)
            elif event.key == pygame.K_l:
                self._set_zoom(self.zoom / self.zoom_step)
            elif event.key == pygame.K_r:
                self._set_zoom(1.0)
            else:
                return None
            self.keep_board_view(board_width, board_height)

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self._dragging = True
            self._drag_moved = False
            self._last_mouse = event.pos

        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            was_dragging, self._dragging = self._dragging, False
            if was_dragging and not self._drag_moved:
                return self.tile_at(event.pos, board_width, board_height)

        elif event.type == pygame.MOUSEMOTION and self._dragging:
            dx = event.pos[0] - self._last_mouse[0]
            dy = event.pos[1] - self._last_mouse[1]
            if abs(dx) > 3 or abs(dy) > 3:
                self._drag_moved = True
            self.x_offset += dx
            self.y_offset += dy
            self.keep_board_view(board_width, board_height)
            self._last_mouse = event.pos
        return None
