"""In-game heads-up display: status bar, End Turn / Menu buttons and the
selected-tile panel with the Harvest button.

The HUD only *reads* the game and *reports* what was clicked (HudCommand);
the gameplay state decides what to do about it."""
from __future__ import annotations

from typing import List, Optional

import pygame

from core.constants import HEIGHT, WIDTH
from core.fonts import get_font
from ui.button import Button
from world.coords import Pos
from world.resources import RESOURCE_DEFS
from world.tiles import TILE_DEFS
from world.villages import VILLAGE_DEFS


class HudCommand:
    END_TURN = "end_turn"
    HARVEST = "harvest"
    MENU = "menu"


class GameHUD:
    STATUS_BAR = pygame.Rect(0, 0, WIDTH, 50)
    PANEL = pygame.Rect(0, 50, WIDTH, 150)

    def __init__(self):
        self.font = get_font(1)
        self.menu_button = Button(WIDTH - 130, 5, 120, 40, "red", "Menu", "white",
                                  action=HudCommand.MENU)
        self.end_turn_button = Button(WIDTH - 230, HEIGHT - 70, 210, 50, "seagreen4",
                                      "End Turn", "white", action=HudCommand.END_TURN)
        self.harvest_button = Button(20, 145, 300, 45, "red", "Harvest", "white",
                                     action=HudCommand.HARVEST)

        self._status_bg = pygame.Surface(self.STATUS_BAR.size, pygame.SRCALPHA)
        self._status_bg.fill((0, 0, 0, 170))
        self._panel_bg = pygame.Surface(self.PANEL.size, pygame.SRCALPHA)
        self._panel_bg.fill((255, 255, 255, 160))

    # ---- input ----------------------------------------------------------------
    def handle_event(self, event, game, selected_tile: Optional[Pos]) -> Optional[str]:
        if self.menu_button.is_clicked(event):
            return self.menu_button.action
        if game.is_human_turn and self.end_turn_button.is_clicked(event):
            return self.end_turn_button.action
        if selected_tile is not None and self.harvest_button.is_clicked(event):
            return self.harvest_button.action
        return None

    def blocks_pointer(self, event, panel_visible: bool) -> bool:
        """True for a click that lands on the HUD, so it must not reach the map."""
        if event.type != pygame.MOUSEBUTTONDOWN or event.button != 1:
            return False
        if self.STATUS_BAR.collidepoint(event.pos) or self.end_turn_button.rect.collidepoint(event.pos):
            return True
        return panel_visible and self.PANEL.collidepoint(event.pos)

    # ---- drawing --------------------------------------------------------------
    def draw(self, screen, game, selected_tile: Optional[Pos] = None,
             can_harvest: bool = False, message: str = "") -> None:
        self._draw_status_bar(screen, game)
        if selected_tile is not None:
            self._draw_panel(screen, game, selected_tile, can_harvest)
        self._draw_end_turn(screen, game)
        if message:
            self._draw_message(screen, message)

    def _draw_status_bar(self, screen, game) -> None:
        human = game.human_player
        whose = "Your turn" if game.is_human_turn else "Bot's turn"
        text = (f"Turn {game.turns.round_number}   |   {whose}   |   "
                f"Stars: {human.stars} (+{human.income}/turn)   |   Map: {game.biome.name.title()}")
        screen.blit(self._status_bg, self.STATUS_BAR.topleft)
        screen.blit(self.font.render(text, True, "white"), (15, 13))
        self.menu_button.draw(screen)

    def _draw_panel(self, screen, game, pos: Pos, can_harvest: bool) -> None:
        screen.blit(self._panel_bg, self.PANEL.topleft)
        y = self.PANEL.y + 8
        for line in self._tile_lines(game, pos):
            screen.blit(self.font.render(line, True, "black"), (20, y))
            y += 30
        self.harvest_button.colour = "red" if can_harvest else "grey"
        self.harvest_button.draw(screen)

    def _draw_end_turn(self, screen, game) -> None:
        self.end_turn_button.colour = "seagreen4" if game.is_human_turn else "grey"
        self.end_turn_button.draw(screen)

    def _draw_message(self, screen, message: str) -> None:
        text = self.font.render(message, True, "white")
        box = text.get_rect(bottomleft=(20, HEIGHT - 20)).inflate(20, 12)
        pygame.draw.rect(screen, (0, 0, 0), box)
        screen.blit(text, text.get_rect(center=box.center))

    @staticmethod
    def _tile_lines(game, pos: Pos) -> List[str]:
        board = game.board
        row, column = pos
        lines = [f"Tile ({row}, {column}): {TILE_DEFS[board.terrain_at(pos)].name}"]
        village = board.village_at(pos)
        if village is not None:
            lines.append(f"Village: {VILLAGE_DEFS[village].name}")
        resource = board.resource_at(pos)
        if resource is not None:
            definition = RESOURCE_DEFS[resource]
            lines.append(f"Resource: {definition.name} (+{definition.star_value} stars)")
        return lines
