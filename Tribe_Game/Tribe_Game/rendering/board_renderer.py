"""Draws a Board through a Camera. Sprite names/colours come from the
definitions in `world`, so adding a tile/village/resource type needs no change here."""
from __future__ import annotations

from typing import Optional

import pygame

from rendering.camera import Camera
from rendering.sprites import SpriteCache
from world.board import Board
from world.coords import Pos
from world.resources import RESOURCE_DEFS
from world.tiles import TILE_DEFS
from world.villages import VILLAGE_DEFS


class BoardRenderer:
    GRID_COLOUR = "blue"
    SELECT_COLOUR = "yellow"

    def __init__(self, sprites: Optional[SpriteCache] = None):
        self.sprites = sprites or SpriteCache()

    def draw(self, screen: pygame.Surface, board: Board, camera: Camera,
             selected_tile: Optional[Pos] = None) -> None:
        row0, row1, col0, col1 = camera.visible_range(board.width, board.height)
        for row in range(row0, row1 + 1):          # only tiles that are on screen
            for column in range(col0, col1 + 1):
                pos = (row, column)
                self._draw_cell(screen, board, pos, camera.tile_rect(pos))
        if selected_tile is not None:
            pygame.draw.rect(screen, self.SELECT_COLOUR, camera.tile_rect(selected_tile), 3)

    def _draw_cell(self, screen, board: Board, pos: Pos, rect: pygame.Rect) -> None:
        size = rect.width

        tile = TILE_DEFS[board.terrain_at(pos)]
        sprite = self.sprites.get("tiles", tile.sprite, size)
        if sprite:
            screen.blit(sprite, rect.topleft)
        else:
            pygame.draw.rect(screen, tile.colour, rect)

        village_type = board.village_at(pos)
        if village_type is not None:
            village = VILLAGE_DEFS[village_type]
            sprite = self.sprites.get("villages", village.sprite, size)
            if sprite:
                screen.blit(sprite, rect.topleft)
            else:
                pygame.draw.rect(screen, village.colour, rect.inflate(-size // 3, -size // 3))

        resource_type = board.resource_at(pos)
        if resource_type is not None:
            resource = RESOURCE_DEFS[resource_type]
            sprite = self.sprites.get("resources", resource.sprite, size)
            if sprite:
                screen.blit(sprite, rect.topleft)
            else:
                pygame.draw.circle(screen, resource.colour, rect.center, max(2, size // 6))

        pygame.draw.rect(screen, self.GRID_COLOUR, rect, 1)
