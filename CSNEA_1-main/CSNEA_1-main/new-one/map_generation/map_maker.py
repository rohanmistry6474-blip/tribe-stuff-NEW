import pygame
import random

from State_handles.State_base import state_template
from map_generation.board import Board
from map_generation.tiles import Tile
from map_generation.resources import Resource
from map_generation.camera import Camera

class Map_maker(state_template):
    def __init__(self, manager):
        super().__init__(manager)
        
        self.board = Board()
        self.quadrants = self.board.total_quadrants()
        self.player_capital, self.bot_capital = self.board.place_capitals(self.quadrants)
        self.player_capital_x, self.player_capital_y = self.player_capital
        self.bot_capital_x, self.bot_capital_y = self.bot_capital
        
        
        self.tiles_helper = Tile()
        self.resource_helper = Resource()
        self.camera_helper = Camera()
        
        self.selected_map = None
        self.map_weights =  None
        
        self.map_types = {
            "drylands":{1:18, 2:1, 3:4, 4:2},
            "lakes": {1:14, 2:11, 3:2, 4:2},
            "wetlands":{1:9, 2:22, 3:1, 4:1},
          }
        
        self.fruit_weights = {
        1:2,
        2:2,
        3:1,
    }
        self.pick_map()
        self.capital()
        self.place_villages()
        self.place_water()
   
   
        self.resources_grid = [
            [None for col in range(self.board.board_width)]
             for row in range (self.board.board_height)
                      ]
        
    def pick_map(self):
        water_coeffcient = random.uniform(0.01,1.0)
        if water_coeffcient < 0.1:
            self.selected_map = "drylands"
        elif water_coeffcient < 0.3:
            self.selected_map = "lakes"
        else:
            self.selected_map = "wetlands"
        self.map_weights = self.map_types[self.selected_map]
        return self.map_weights
        
    
    def capital(self):
        self.board.grid[self.player_capital_x][self.player_capital_y] = 9
        self.board.grid[self.bot_capital_x][self.bot_capital_y] = 9
        
    def place_villages(self):
        threshold = 8
        village_count = 0
        capitals = self.player_capital, self.bot_capital
        attempts = 0
        max_attempts = 256
        cells = self.board.traverse_grid()

        while village_count < threshold and attempts < max_attempts:
            attempts += 1
            cells = self.board.traverse_grid()
            random.shuffle(cells)
            
            for row,column, tile_ID in cells:
                if village_count >= threshold:
                    break
                
                if (row, column) in capitals:
                    continue
                elif self.board.on_edge((row,column)):
                    continue
                elif  self.board.grid[row][column] != 1:
                    continue
                else:
                    neighbouring_tiles = self.board.check_neighbour_tiles((row,column), in_range=2)
                    too_close = False
                    for x,y in neighbouring_tiles:
                        if self.board.grid[x][y] == 5:
                            too_close = True
                            break
                        elif self.board.grid[x][y] == 9:
                            too_close = True
                            break
                            
                    if not too_close:
                        village_count += 1 
                        self.board.grid[row][column] = 5
    
    def place_water(self):
        capitals = self.player_capital, self.bot_capital 
        total_cells = self.board.traverse_grid()
        random.shuffle(total_cells)
        
        start_cell = None
        for row,column, tile_ID in total_cells:
            if (row,column) not in capitals and tile_ID == 1:
                start_cell = row,column
                break
        
        if start_cell is None:
            return
                
        target_tiles = 14  
        spread_chance = 0.75
        row,column = start_cell
        self.board.grid[row][column] = 2
        pool = [(row,column)]
        tries = 0
        max_tries = 150
        directions = [(-1,0),(1,0),(0,-1),(0,1)]
        placed = 1
        
        while placed < target_tiles and pool and tries < max_tries:
            tries += 1
            base_row, base_column = random.choice(pool)
            directed_row,directed_column = random.choice(directions)
            neighbour_row = base_row + directed_row
            neighbour_column =  base_column + directed_column
            
            
            in_bounds = 0 <= neighbour_row < self.board.board_height and 0 <= neighbour_column < self.board.board_width
            if not in_bounds:
                continue
            if (neighbour_row, neighbour_column) in capitals or self.board.grid[neighbour_row][neighbour_column] != 1:
                continue
            if self.board.grid[neighbour_row][neighbour_column] == 1:
                self.board.grid[neighbour_row][neighbour_column] = 2
                pool.append((neighbour_row, neighbour_column))
                placed += 1
            
            
        
        
        
        
            
            
            
        
        
        
        
        
        
        
        
        
        
        
        
            
            
        

    def handle_event(self,event):
        self.camera_helper.handle_event(event)
    
    def draw(self, screen):
        tile_images = self.tiles_helper.tile_dictionary()
        resource_images = self.resource_helper.fruit_dictionary()

        tile_size = self.camera_helper.tile_size
        x_offset = self.camera_helper.x_offset
        y_offset = self.camera_helper.y_offset
        grid_colour = "blue"

        for row in range(self.board.board_height):
            for col in range(self.board.board_width):
                x_coordinate = x_offset + col * tile_size
                y_coordinate = y_offset + row * tile_size
                cell_rectangle = pygame.Rect(x_coordinate, y_coordinate, tile_size, tile_size)

                tile_number = self.board.grid[row][col]
                
                if tile_number == 9 or tile_number == 10:
                    pygame.draw.rect(screen, "red", cell_rectangle)
                    
                
                tile_surface = tile_images.get(tile_number)
                if tile_surface is not None:
                    scaled_tile = pygame.transform.scale(tile_surface, (tile_size, tile_size))
                    screen.blit(scaled_tile, (x_coordinate, y_coordinate))

                resource_number = self.resources_grid[row][col]
                resource_surface = resource_images.get(resource_number)
                if resource_surface is not None:
                    scaled_resource = pygame.transform.scale(resource_surface, (tile_size, tile_size))
                    screen.blit(scaled_resource, (x_coordinate, y_coordinate))

                pygame.draw.rect(screen, grid_colour, cell_rectangle, 1)
       
        
        
        
                    
        
        
        
         
        
        
        
        
        





