"""Shared layout for 'pick one of these pictures, then Confirm' screens
(tribe selection, bot difficulty, and any future setup step)."""
from __future__ import annotations

from typing import Any, List, Optional

import pygame

from core.fonts import get_font
from states.base import State
from states.names import StateName
from ui.button import Button
from ui.image_choice import ImageChoice


class ChoiceScreen(State):
    TITLE = "Tribe Game"
    TITLE_POS = (535, 50)
    PROMPT = "Select!"
    INFO_RECT = pygame.Rect(500, 205, 300, 300)
    INFO_COLOUR = "SeaGreen2"
    INFO_TEXT_COLOUR = "violet red"
    CONFIRM_POS = (545, 620)
    BACK_TARGET = StateName.MENU
    NEXT_TARGET = StateName.MENU

    def __init__(self, manager):
        super().__init__(manager)
        self.title_surface = get_font(3).render(self.TITLE, True, "white")
        self.back_button = Button(50, 620, 200, 50, "red", "Back", "white",
                                  action=self.BACK_TARGET)
        self.confirm_button = Button(*self.CONFIRM_POS, 200, 50, "grey", "Confirm?", "white",
                                     action=self.NEXT_TARGET)
        self.choices: List[ImageChoice] = self.build_choices()
        self.selected: Optional[ImageChoice] = None
        self._info_surface = None
        self.set_info(self.PROMPT)

    # ---- hooks for subclasses -------------------------------------------------
    def build_choices(self) -> List[ImageChoice]:
        raise NotImplementedError

    def describe(self, value: Any) -> str:
        return str(value)

    def stored_value(self) -> Any:
        """The choice already saved in the session (to restore when re-entering)."""
        return None

    def on_select(self, value: Any) -> None:
        pass

    def on_back(self) -> None:
        pass

    # ---- selection ------------------------------------------------------------
    def set_info(self, text: str) -> None:
        self._info_surface = get_font(1).render(text, True, self.INFO_TEXT_COLOUR)

    def select(self, choice: ImageChoice, notify: bool = True) -> None:
        self.selected = choice
        self.set_info(self.describe(choice.value))
        self.confirm_button.colour = "green"
        if notify:
            self.on_select(choice.value)

    def clear_selection(self) -> None:
        self.selected = None
        self.set_info(self.PROMPT)
        self.confirm_button.colour = "grey"

    # ---- State API ------------------------------------------------------------
    def on_enter(self, previous=None):
        value = self.stored_value()
        match = next((c for c in self.choices if c.value == value), None)
        if match is not None:
            self.select(match, notify=False)
        else:
            self.clear_selection()

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for choice in reversed(self.choices):       # topmost picture wins
                if choice.hit(event.pos):
                    self.select(choice)
                    break

        if self.back_button.is_clicked(event):
            self.on_back()
            self.manager.switch_to(self.BACK_TARGET)
        elif self.confirm_button.is_clicked(event) and self.selected is not None:
            self.manager.switch_to(self.NEXT_TARGET)

    def draw(self, screen):
        screen.fill("black")
        screen.blit(self.title_surface, self.TITLE_POS)
        pygame.draw.rect(screen, self.INFO_COLOUR, self.INFO_RECT)
        screen.blit(self._info_surface,
                    self._info_surface.get_rect(center=self.INFO_RECT.center))
        self.back_button.draw(screen)
        self.confirm_button.draw(screen)
        for choice in self.choices:
            choice.draw(screen, selected=choice is self.selected)
