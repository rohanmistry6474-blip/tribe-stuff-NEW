"""Headless click-through of the whole app using generated placeholder art.
Set SCREENSHOT_DIR to also save a PNG of key screens."""
import os
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402

import core.assets as assets_module  # noqa: E402
from core.app import App  # noqa: E402
from game.actions import HarvestAction  # noqa: E402
from states.names import StateName  # noqa: E402


def make_placeholder_art(root: Path) -> None:
    """One simple picture per manifest entry (opaque circles, so hit-testing works)."""
    pygame.display.init()
    for spec in assets_module.MANIFEST:
        path = root / spec.path
        path.parent.mkdir(parents=True, exist_ok=True)
        w, h = spec.size or (64, 64)
        surface = pygame.Surface((w, h), pygame.SRCALPHA)
        colour = (hash(spec.key) % 200 + 40, hash(spec.key[::-1]) % 200 + 40, 120, 255)
        if spec.category in ("new_game", "main_menu"):
            pygame.draw.ellipse(surface, colour, surface.get_rect())
        else:
            pygame.draw.rect(surface, colour, surface.get_rect().inflate(-w // 6, -h // 6))
        pygame.image.save(surface, str(path))


def click(app, pos, frames=1):
    app.tick([pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=pos, button=1)])
    app.tick([pygame.event.Event(pygame.MOUSEBUTTONUP, pos=pos, button=1)])
    for _ in range(frames - 1):
        app.tick([])


class SmokeTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        make_placeholder_art(Path(cls.tmp.name))
        cls._old_root = assets_module.ASSET_ROOT
        assets_module.ASSET_ROOT = Path(cls.tmp.name)
        cls.app = App(window_size=(1280, 720))

    @classmethod
    def tearDownClass(cls):
        assets_module.ASSET_ROOT = cls._old_root
        pygame.quit()
        cls.tmp.cleanup()

    def shot(self, name):
        folder = os.environ.get("SCREENSHOT_DIR")
        if folder:
            pygame.image.save(self.app.display.surface, os.path.join(folder, name + ".png"))

    def test_full_flow(self):
        app, manager = self.app, self.app.manager
        for _ in range(80):                                  # loading screen
            app.tick([])
        self.assertEqual(manager.current_name, StateName.MENU)
        self.shot("1_menu")

        click(app, (150, 205))                               # New Game
        self.assertEqual(manager.current_name, StateName.TRIBE_SELECT)

        click(app, (800, 600))                               # empty space: nothing selected
        click(app, (645, 645))                               # Confirm with nothing selected
        self.assertEqual(manager.current_name, StateName.TRIBE_SELECT)

        click(app, (1000, 300))                              # Tuareg island
        self.assertEqual(manager.session.setup.player_tribe, "Tuareg")
        self.shot("2_tribe")
        click(app, (645, 645))                               # Confirm
        self.assertEqual(manager.current_name, StateName.BOT_LEVEL)

        click(app, (100, 350))                               # Easy
        self.assertEqual(manager.session.setup.bot_difficulty, "Easy")
        click(app, (900, 350))                               # Hard (topmost at that point)
        self.assertEqual(manager.session.setup.bot_difficulty, "Hard")
        self.shot("3_difficulty")
        click(app, (150, 645))                               # Back -> tribe stays remembered
        self.assertEqual(manager.current_name, StateName.TRIBE_SELECT)
        self.assertEqual(manager.session.setup.player_tribe, "Tuareg")
        self.assertIsNotNone(manager.current_state.selected)
        click(app, (645, 645))
        click(app, (900, 350))
        click(app, (648, 645))                               # Confirm -> game starts
        self.assertEqual(manager.current_name, StateName.GAMEPLAY)

        gameplay = manager.current_state
        game = gameplay.game
        self.assertEqual(game.human_player.tribe.name, "Tuareg")
        self.assertEqual(game.bots[game.players[1]].difficulty, "Hard")
        app.tick([])
        self.shot("4_gameplay")

        # select the capital's tile by clicking the screen centre (camera starts centred on it)
        click(app, (640, 360))
        self.assertEqual(gameplay.selected_tile, game.human_player.capital)
        click(app, (640, 360))                               # same tile again -> deselect
        self.assertIsNone(gameplay.selected_tile)

        # pick a tile with a resource, bring it into view, select and harvest it
        target = next(iter(game.board.resources()))
        gameplay.camera.center_on_tile(target, game.board.width, game.board.height)
        click(app, (640, 360))
        self.assertEqual(gameplay.selected_tile, target)
        app.tick([])
        self.shot("5_selected")
        stars = game.human_player.stars
        click(app, (170, 167))                               # Harvest button
        self.assertGreater(game.human_player.stars, stars)
        self.assertIsNone(game.board.resource_at(target))
        self.assertEqual(gameplay.selected_tile, target)     # HUD click did not touch the map
        click(app, (170, 167))                               # nothing left -> message, no crash
        self.assertIn("nothing", gameplay.message.lower())

        # camera: zoom keys and drag
        for key in (pygame.K_a, pygame.K_l, pygame.K_l, pygame.K_r):
            app.tick([pygame.event.Event(pygame.KEYDOWN, key=key)])
        app.tick([pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=(500, 400), button=1)])
        app.tick([pygame.event.Event(pygame.MOUSEMOTION, pos=(560, 430), rel=(60, 30), buttons=(1, 0, 0))])
        before = gameplay.selected_tile
        app.tick([pygame.event.Event(pygame.MOUSEBUTTONUP, pos=(560, 430), button=1)])
        self.assertEqual(gameplay.selected_tile, before)     # a drag is not a click

        # end turn
        click(app, (1175, 650))
        self.assertEqual(game.turns.round_number, 2)
        self.assertTrue(game.is_human_turn)
        self.shot("6_turn2")

        click(app, (1210, 25))                               # Menu
        self.assertEqual(manager.current_name, StateName.MENU)
        self.assertIsNone(manager.session.setup.player_tribe)
        click(app, (150, 205))                               # New Game: nothing pre-selected
        self.assertIsNone(manager.current_state.selected)

    def test_window_resize_maps_mouse(self):
        display = self.app.display
        # 2560x1440 window: exact 2x scale, no letterbox
        self.assertEqual(display.to_virtual((1280, 720), (2560, 1440)), (640, 360))
        # 1280x1000 window: letterboxed vertically (140px bars), scale 1
        self.assertEqual(display.to_virtual((100, 140 + 50), (1280, 1000)), (100, 50))


if __name__ == "__main__":
    unittest.main()
