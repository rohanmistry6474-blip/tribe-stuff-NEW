import pygame

class Camera:
    def __init__(self):
        self.tile_size = 180
        self.x_offset = 10
        self.y_offset = 10
        self.margin = 500
        
        self.grid_colour = ("blue")
        self.is_dragging = False
        self.drag_moved =  False
        
        self.last_mouse_pos = (0,0)  #smooth draggin'
        self.selected_tile = None
        
        self.zoom = 1.0
        self.max_zoom = 1.5
        self.min_zoom = 0.20
        self.zoom_scale = 1.2
    
    def keep_board_view(self,board_width, board_height, surface = None):
        if board_width is None or board_height is None:
            return
        if surface is None:
            surface = pygame.display.get_surface()
        if not surface:
            return
        
        view_width, view_height = surface.get_size()
        map_width = board_width * self.tile_size
        map_height = board_height * self.tile_size
        margin = self.margin
        
        min_x = min(margin, view_width - map_width - margin)
        max_x = max(margin, view_width - map_width - margin)
        self.x_offset = max(min_x, min(self.x_offset, max_x))
        
        min_y = min(margin,view_height - map_height - margin)
        max_y = max(margin,view_height - map_height - margin)
        self.y_offset = max(min_y, min(self.y_offset, max_y))
            
        

        
      
        
    
    
    def tile_selector(self, position, board_width, board_height):
        mouse_x, mouse_y = position
        if self.tile_size <=0:
            return None
        
        column = int((mouse_x - self.x_offset) // self.tile_size)
        row = int((mouse_y - self.y_offset) // self.tile_size)
        
        if not (0 <= row < board_height and 0 <= column < board_width):
            return None
        
        clicked_tile = (row,column)
        
        if self.selected_tile == clicked_tile:
            self.selected_tile = None
        else:
            self.selected_tile = clicked_tile
        return self.selected_tile
        
    def draw_tile_selector(self, screen):
        if self.selected_tile is not None:
            
            row,column = self.selected_tile
            x_coordinate = int(self.x_offset + column * self.tile_size)
            y_coordinate = int(self.y_offset + row * self.tile_size)
            rect = pygame.Rect(x_coordinate, y_coordinate, self.tile_size,self.tile_size)
            pygame.draw.rect(screen,("yellow"), rect, 3)
        
        
    def handle_event(self,event, board_width, board_height):
            surface = pygame.display.get_surface()
            if surface:
                center_x, center_y = surface.get_rect().center
            else:
                center_x, center_y = (0,0)
                
            center_tile_x = (center_x - self.x_offset) / self.tile_size    
            center_tile_y = (center_y - self.y_offset) / self.tile_size    
            
            
            if event.type == pygame.KEYDOWN:
                 zoom_changed = False
                 if event.key == pygame.K_a:
                    self.zoom = min(self.max_zoom, self.zoom * self.zoom_scale)
                    self.tile_size = int(180 * self.zoom)
                    self.x_offset = center_x - center_tile_x * self.tile_size
                    self.y_offset = center_y - center_tile_y * self.tile_size
                    zoom_changed = True
            
                 elif event.key == pygame.K_l:
                    self.zoom = max(self.min_zoom, self.zoom / self.zoom_scale)
                    self.tile_size = int(180 * self.zoom)
                    self.x_offset = center_x - center_tile_x * self.tile_size
                    self.y_offset = center_y - center_tile_y * self.tile_size
                    zoom_changed = True
                    
                 elif event.key == pygame.K_r:
                    self.zoom = 1.0
                    self.tile_size = int(180 * self.zoom)
                    self.x_offset = center_x - center_tile_x * self.tile_size
                    self.y_offset = center_y - center_tile_y * self.tile_size
                    zoom_changed = true  
                     
                 if zoom_changed:
                     self.keep_board_view(board_width, board_height,surface)
            
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                self.is_dragging = True
                self.drag_moved = False
                self.last_mouse_pos = event.pos
                
                
            elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
                was_dragging = self.is_dragging
                self.is_dragging = False
                
                if (
                    was_dragging
                    and not self.drag_moved
                    and board_width is not None
                    and board_height is not None
                ):
                    self.tile_selector(event.pos, board_width, board_height)
                
                
                
            elif event.type == pygame.MOUSEMOTION and self.is_dragging == True:
                
                new_virt_pos_x, new_virt_pos_y = event.pos
                last_virt_x, last_virt_y = self.last_mouse_pos
                
                changed_x = (new_virt_pos_x - last_virt_x) 
                changed_y = (new_virt_pos_y - last_virt_y) 
                
                if abs(new_virt_pos_x - last_virt_x) > 3 or abs(new_virt_pos_y - last_virt_y) > 3:
                    self.drag_moved = True
        
                
                self.x_offset +=  changed_x
                self.y_offset +=  changed_y
                self.keep_board_view(board_width, board_height, surface)
                self.last_mouse_pos = (new_virt_pos_x, new_virt_pos_y)
