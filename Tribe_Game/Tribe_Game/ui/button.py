import pygame

from core.fonts import get_font


class Button:
    def __init__(self, x, y, width, height, colour, text, text_colour, action=None):
        self.rect = pygame.Rect(x, y, width, height)
        self.colour = colour
        self.text_colour = text_colour
        self.action = action          # e.g. a StateName, or a command string
        self.text = ""
        self._text_surface = None
        self.set_text(text)

    def set_text(self, text: str) -> None:
        self.text = text
        self._text_surface = get_font(1).render(text, True, self.text_colour)

    def draw(self, screen) -> None:
        pygame.draw.rect(screen, self.colour, self.rect)
        screen.blit(self._text_surface, self._text_surface.get_rect(center=self.rect.center))

    def is_clicked(self, event) -> bool:
        return (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.rect.collidepoint(event.pos)
        )
