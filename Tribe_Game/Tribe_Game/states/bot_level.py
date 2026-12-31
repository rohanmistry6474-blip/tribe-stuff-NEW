import pygame

from game.rules import DIFFICULTIES
from states.choice_screen import ChoiceScreen
from states.names import StateName
from ui.image_choice import ImageChoice

# difficulty -> (asset key, top-left position, highlight colour)
LEVEL_LAYOUT = {
    "Easy": ("easy_level", (-140, 150), "green"),
    "Medium": ("medium_level", (306, 180), "orange"),
    "Hard": ("hard_level", (750, 150), "red"),
}


class BotLevel(ChoiceScreen):
    PROMPT = "Select Difficulty!"
    INFO_RECT = pygame.Rect(500, 100, 300, 150)
    CONFIRM_POS = (548, 620)
    BACK_TARGET = StateName.TRIBE_SELECT
    NEXT_TARGET = StateName.GAMEPLAY

    def build_choices(self):
        return [
            ImageChoice(level, "new_game", *LEVEL_LAYOUT[level])
            for level in DIFFICULTIES
        ]

    def describe(self, value):
        return f"{value} Difficulty"

    def stored_value(self):
        return self.session.setup.bot_difficulty

    def on_select(self, value):
        self.session.setup.bot_difficulty = value

    def on_back(self):
        self.session.setup.bot_difficulty = None
