"""The in-game screen. It is deliberately thin: it routes input to the HUD /
camera, asks the GameState to do things, and asks the renderer to draw."""
from __future__ import annotations

from game.actions import HarvestAction
from game.game_state import GameState
from game.rules import DEFAULT_DIFFICULTY
from game.tribes import DEFAULT_TRIBE
from rendering.board_renderer import BoardRenderer
from rendering.camera import Camera
from states.base import State
from states.names import StateName
from ui.game_hud import GameHUD, HudCommand

MESSAGE_FRAMES = 180


class Gameplay(State):
    def __init__(self, manager):
        super().__init__(manager)
        self.game = None
        self.camera = Camera()
        self.renderer = BoardRenderer()
        self.hud = GameHUD()
        self.selected_tile = None
        self.message = ""
        self._message_frames = 0

    # ---- lifecycle --------------------------------------------------------------
    def on_enter(self, previous=None):
        """A fresh game (and map) is built every time this screen is entered,
        using the choices made in the menus."""
        setup = self.session.setup
        self.game = GameState.new_game(
            player_tribe=setup.player_tribe or DEFAULT_TRIBE,
            bot_difficulty=setup.bot_difficulty or DEFAULT_DIFFICULTY,
        )
        self.session.game = self.game

        self.camera = Camera()
        board = self.game.board
        self.camera.center_on_tile(self.game.human_player.capital, board.width, board.height)
        self.selected_tile = None
        self.show_message("")

    # ---- input ------------------------------------------------------------------
    def handle_event(self, event):
        if self.game is None:
            return

        command = self.hud.handle_event(event, self.game, self.selected_tile)
        if command is not None:
            self._run_command(command)
            return
        if self.hud.blocks_pointer(event, self.selected_tile is not None):
            return                                   # click landed on the HUD, not the map

        board = self.game.board
        clicked = self.camera.handle_event(event, board.width, board.height)
        if clicked is not None:                      # clicking the same tile again deselects
            self.selected_tile = None if clicked == self.selected_tile else clicked

    def _run_command(self, command):
        if command == HudCommand.MENU:
            self.manager.switch_to(StateName.MENU)
        elif command == HudCommand.END_TURN:
            self.show_message(self.game.end_turn().message)
        elif command == HudCommand.HARVEST:
            result = self.game.perform(HarvestAction(self.game.human_player, self.selected_tile))
            self.show_message(result.message)

    # ---- frame ------------------------------------------------------------------
    def show_message(self, text):
        self.message = text
        self._message_frames = MESSAGE_FRAMES if text else 0

    def update(self):
        if self._message_frames > 0:
            self._message_frames -= 1
            if self._message_frames == 0:
                self.message = ""

    def draw(self, screen):
        if self.game is None:
            return
        self.renderer.draw(screen, self.game.board, self.camera, self.selected_tile)

        can_harvest = (
            self.selected_tile is not None
            and self.game.can_perform(HarvestAction(self.game.human_player, self.selected_tile))
        )
        self.hud.draw(screen, self.game, self.selected_tile, can_harvest, self.message)
