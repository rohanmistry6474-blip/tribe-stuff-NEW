import pygame

from core.assets import assets
from core.fonts import get_font
from states.base import State
from states.names import StateName
from ui.button import Button

DESCRIPTION = [
    "Welcome...to Tribe Game!",
    "This is a 4X strategy game meaning:",
    "",
    "EXPLORE - spawn units to traverse the 16 x 16 map!",
    "EXPAND  - conquer villages to expand your tribe!",
    "EXPLOIT - use resources to increase your star income! ",
    "EXTERMINATE - fight the bot by placing units down!",
    "",
    "Your objective is to either capture the capital city or all the cities",
    "to win the game. Earn stars through owning more cities and make",
    "sure to invest in units. The technology tree helps you unlock differ-",
    "rent methods benefitting each aspect of the 4X experience. Enjoy >:)",
]

SHOW_DESCRIPTION = "description"        # internal action, not a screen


class MainMenu(State):
    def __init__(self, manager):
        super().__init__(manager)
        self.title_surface = get_font(3).render("Tribe Game", True, "white")

        entries = [
            ("New Game", StateName.TRIBE_SELECT),
            ("Load Game", StateName.LOAD_GAME),
            ("View Data", StateName.VIEW_DATA),
            ("Description", SHOW_DESCRIPTION),
        ]
        self.buttons = [
            Button(50, 180 + 60 * i, 200, 50, "red", label, "white", action=target)
            for i, (label, target) in enumerate(entries)
        ]
        self.back_button = Button(50, 620, 200, 50, "red", "Back", "white")

        font = get_font(1)
        self.description_title = font.render("Game description", True, "white")
        self.description_lines = [font.render(line, True, "white") for line in DESCRIPTION]
        self.sub_state = "menu"

    def on_enter(self, previous=None):
        self.sub_state = "menu"
        self.session.setup.reset()          # starting over: forget old choices

    def handle_event(self, event):
        if self.sub_state == "menu":
            for button in self.buttons:
                if button.is_clicked(event):
                    if button.action == SHOW_DESCRIPTION:
                        self.sub_state = "description"
                    else:
                        self.manager.switch_to(button.action)
                    break
        elif self.back_button.is_clicked(event):
            self.sub_state = "menu"

    def draw(self, screen):
        screen.fill("black")
        if self.sub_state == "menu":
            screen.blit(self.title_surface, (50, 100))
            for button in self.buttons:
                button.draw(screen)
            self._blit_asset(screen, "map", (500, 20))
            self._blit_asset(screen, "colour_bar", (200, 0))
        else:
            screen.blit(self.description_title, (50, 50))
            y = 100
            for line in self.description_lines:
                screen.blit(line, (50, y))
                y += 30
            self.back_button.draw(screen)
            self._blit_asset(screen, "desc_map", (720, -30))

    @staticmethod
    def _blit_asset(screen, key, pos):
        image = assets.get("main_menu", key)
        if image is not None:
            screen.blit(image, pos)
