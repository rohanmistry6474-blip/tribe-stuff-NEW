"""Project-wide constants. No pygame import, so any layer can use them."""

CAPTION = "|| TRIBE GAME |||"

# The game is drawn on a fixed virtual canvas and scaled to the window.
WIDTH = 1280
HEIGHT = 720
FPS = 60
WINDOW_SCALE = 0.8          # initial window = 80% of the desktop (avoids the task bar)

BASE_TILE_SIZE = 180        # tile size in pixels at zoom 1.0
