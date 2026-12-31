from core.assets import assets
from core.constants import HEIGHT, WIDTH
from core.fonts import get_font
from states.base import State
from states.names import StateName


class LoadingScreen(State):
    LOAD_DURATION = 70          # minimum frames on screen

    def __init__(self, manager):
        super().__init__(manager)
        self.message = "Loading Tribe Game..."
        self.target_state = StateName.MENU
        self.frames = 0

    def update(self):
        self.frames += 1
        # wait one frame so the loading text is visible before the (blocking) load
        if not assets.loaded and self.frames >= 2:
            assets.load_all()
        if assets.loaded and self.frames >= self.LOAD_DURATION:
            self.manager.switch_to(self.target_state)

    def draw(self, screen):
        screen.fill("white")
        surface = get_font(3).render(self.message, True, "purple")
        screen.blit(surface, ((WIDTH - surface.get_width()) // 2, HEIGHT // 2 - 30))
