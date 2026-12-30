import pygame
from State_handles.State_base import state_template
from map_generation.camera import Camera
from Interface_assets.button import Button


class turn_management(state_template):
    def __init__(self, manager, on_harvest=None):
        super().__init__(manager)

        self.turns_played = 0
        self.turn_menu = False
        self.can_harvest = False
        self.harvest_button = Button(
            110, 100, 500, 50, "red", "Harvest", "white", action=on_harvest
        )

        self.camera_helper = Camera()
        self.tile_flag = self.camera_helper.selected_tile
    
    def handle_harvest(self):
        return self.resource_helper.harvest(self.selected_tile)
    
    
    def update(self, camera_helper, can_harvest=None):
        if camera_helper is not None:
            self.turn_menu = camera_helper.selected_tile is not None
            self.tile_flag = camera_helper.selected_tile
        if can_harvest is not None:
            self.can_harvest = can_harvest

    def handle_event(self, event, camera_helper):
        if camera_helper is not None:
            self.turn_menu = camera_helper.selected_tile is not None
            self.tile_flag = camera_helper.selected_tile

        if self.turn_menu and self.can_harvest:
            if self.harvest_button.is_clicked(event):
                if callable(self.harvest_button.action):
                    self.harvest_button.action()
                return True
        return False

    def draw(self, screen):
        if self.turn_menu:
            bar_width = screen.get_width()
            bar_height = 200

            turn_bar = pygame.Surface((bar_width, bar_height), pygame.SRCALPHA)
            turn_bar.fill((255, 255, 255, 160))
            
            screen.blit(turn_bar, (0, 0))
            self.harvest_button.draw(screen)

            if self.can_harvest:
                self.harvest_button.draw(screen)
