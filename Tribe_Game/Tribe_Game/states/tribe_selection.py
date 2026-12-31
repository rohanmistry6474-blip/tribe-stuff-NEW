import pygame

from game.tribes import TRIBES
from states.choice_screen import ChoiceScreen
from states.names import StateName
from ui.image_choice import ImageChoice

# tribe name -> (asset key, top-left position, highlight colour)
ISLAND_LAYOUT = {
    "Himba": ("Himba_island", (0, 110), "red"),
    "Tuareg": ("Tuareg_island", (800, 110), "blue"),
}


class TribeSelection(ChoiceScreen):
    PROMPT = "Select your Tribe!"
    INFO_RECT = pygame.Rect(500, 205, 300, 300)
    CONFIRM_POS = (545, 620)
    BACK_TARGET = StateName.MENU
    NEXT_TARGET = StateName.BOT_LEVEL

    def build_choices(self):
        return [
            ImageChoice(name, "new_game", asset, pos, tint)
            for name, (asset, pos, tint) in ISLAND_LAYOUT.items()
            if name in TRIBES
        ]

    def describe(self, value):
        return TRIBES[value].blurb

    def stored_value(self):
        return self.session.setup.player_tribe

    def on_select(self, value):
        self.session.setup.player_tribe = value

    def on_back(self):
        self.session.setup.reset()
