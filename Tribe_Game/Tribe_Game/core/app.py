"""Window, main loop and screen registration."""
from __future__ import annotations

from typing import Iterable, Optional, Tuple

import pygame

from core.constants import CAPTION, FPS, HEIGHT, WIDTH, WINDOW_SCALE
from core.display import VirtualDisplay
from states.bot_level import BotLevel
from states.gameplay import Gameplay
from states.loading_screen import LoadingScreen
from states.main_menu import MainMenu
from states.manager import StateManager
from states.names import StateName
from states.tribe_selection import TribeSelection


class App:
    def __init__(self, window_size: Optional[Tuple[int, int]] = None):
        pygame.init()
        if window_size is None:
            desktops = pygame.display.get_desktop_sizes()
            desk_w, desk_h = desktops[0] if desktops else (WIDTH, HEIGHT)
            window_size = (int(desk_w * WINDOW_SCALE), int(desk_h * WINDOW_SCALE))

        self.window = pygame.display.set_mode(window_size, pygame.RESIZABLE)
        pygame.display.set_caption(CAPTION)
        self.display = VirtualDisplay((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True

        self.manager = StateManager()
        self._register_states()
        self.manager.switch_to(StateName.GAMEPLAY)

    def _register_states(self) -> None:
        screens = {
            StateName.LOADING: LoadingScreen,
            StateName.MENU: MainMenu,
            StateName.TRIBE_SELECT: TribeSelection,
            StateName.BOT_LEVEL: BotLevel,
            StateName.GAMEPLAY: Gameplay,
        }
        for name, screen_class in screens.items():
            self.manager.register(name, screen_class(self.manager))

    def tick(self, events: Iterable[pygame.event.Event]) -> None:
        """One frame: input -> update -> draw -> present."""
        window_size = self.window.get_size()
        for event in events:
            if event.type == pygame.QUIT:
                self.running = False
                continue
            self.display.translate_event(event, window_size)   # window -> canvas coords
            self.manager.handle_event(event)

        self.manager.update()
        self.display.surface.fill("black")
        self.manager.draw(self.display.surface)
        self.display.present(self.window)
        pygame.display.flip()

    def run(self) -> None:
        try:
            while self.running:
                self.tick(pygame.event.get())
                self.clock.tick(FPS)
        finally:
            pygame.quit()
