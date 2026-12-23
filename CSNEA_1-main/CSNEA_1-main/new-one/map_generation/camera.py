import pygame

class Camera:
    def __init__(self):
        self.tile_size = 180
        self.x_offset = 10
        self.y_offset = 10
        self.grid_colour = ("blue")
        self.is_dragging = False
        self.last_mouse_pos = (0,0)  #smooth draggin'
        
        self.zoom = 1.0
        self.max_zoom = 1.5
        self.min_zoom = 0.5
        self.zoom_scale = 1.2
        
        
    def handle_event(self,event):
            surface = pygame.display.get_surface()
            if surface:
                center_x, center_y = surface.get_rect().center
            else:
                center_x, center_y = (0,0)
                
            center_tile_x = (center_x - self.x_offset) / self.tile_size    
            center_tile_y = (center_y - self.y_offset) / self.tile_size    
            
            
            if event.type == pygame.KEYDOWN:
                 if event.key == pygame.K_a:
                    self.zoom = min(self.max_zoom, self.zoom * self.zoom_scale)
                    self.tile_size = int(180 * self.zoom)
                    self.x_offset = center_x - center_tile_x * self.tile_size
                    self.y_offset = center_y - center_tile_y * self.tile_size
            
            
                 elif event.key == pygame.K_l:
                    self.zoom = max(self.min_zoom, self.zoom / self.zoom_scale)
                    self.tile_size = int(180 * self.zoom)
                    self.x_offset = center_x - center_tile_x * self.tile_size
                    self.y_offset = center_y - center_tile_y * self.tile_size
                    
                 elif event.key == pygame.K_r:
                    self.zoom = 1.0
                    self.tile_size = int(180 * self.zoom)
                    self.x_offset = center_x - center_tile_x * self.tile_size
                    self.y_offset = center_y - center_tile_y * self.tile_size
                    
            
            
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self.is_dragging = True
                self.last_mouse_pos = event.pos
                
                
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                self.is_dragging = False
                
                
            elif event.type == pygame.MOUSEMOTION and self.is_dragging == True:
                
                new_virt_pos_x, new_virt_pos_y = event.pos
                last_virt_x, last_virt_y = self.last_mouse_pos
                
                changed_x = (new_virt_pos_x - last_virt_x) * 0.85
                changed_y = (new_virt_pos_y - last_virt_y) * 0.85
                
                self.x_offset +=  changed_x
                self.y_offset +=  changed_y
                
                self.last_mouse_pos = (new_virt_pos_x, new_virt_pos_y)
