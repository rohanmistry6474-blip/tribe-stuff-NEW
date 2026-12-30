import pygame
import random

from State_handles.State_base import state_template
from usefulls.user_conditions import User_Conditions
from map_generation.board import Board
from map_generation.tiles import Tile
from map_generation.resources import Resource
from map_generation.villages import Villages
from map_generation.camera import Camera
from map_generation.map_builder import Map_Builder
from states.turn_interface import turn_management


class Map_maker(state_template):
    def __init__(self, manager, player_tribe = None):
        super().__init__(manager)
        
        
        self.builder = Map_Builder()
        self.village = Villages()
        self.tiles_helper = Tile()
        
        self.resource_helper = Resource()
        self.camera_helper = Camera()
        self.board =  Board()
        self.turn_manager = turn_management(manager, on_harvest=self.handle_harvest)
        
        self.selected_tile = None
        self.player_tribe = None
        self.bot_tribe = None
        
        
        
        self.sync_user_conditions(fallback_tribe = player_tribe)
        self.board, self.resources_grid = self.builder.build(
            player_tribe = self.player_tribe
            )
        self.resource_helper.set_fruit_grid(self.resources_grid)
    
    def sync_user_conditions(self, fallback_tribe = None):
        conditions = getattr(self.manager, "user_conditions", None)
        if conditions is None:
            conditions = User_Conditions()
            self.manager.user_conditions = conditions
        
        condition_tribe = getattr(conditions, "player_tribe", None)
        self.player_tribe = (
            condition_tribe
            if condition_tribe is not None
            else (fallback_tribe if fallback_tribe is not None else getattr(self.manager,"player_tribe", None))
             )
        self.bot_difficulty = getattr(conditions, "bot_difficulty", None)
        self.selected_map = getattr(conditions, "selected_map", None)
    
    def update(self, dt= 0):
        self.selected_tile = self.camera_helper.selected_tile
        self.turn_manager.update(self.camera_helper)
         
    def handle_harvest(self):
        harvested = self.resource_helper.harvest(self.selected_tile)
        print("Harvest attempt:", self.selected_tile, "-> returned:", harvested)
        return harvested
        
        #return self.resource_helper.harvest(self.selected_tile)
    
    
    def handle_event(self,event):
        self.camera_helper.handle_event(
            event,
            self.board.board_width,
            self.board.board_height,
             )
        
        self.selected_tile = self.camera_helper.selected_tile
        self.turn_manager.handle_event(event, self.camera_helper)
        
        
        if event.type == pygame.MOUSEBUTTONUP and self.selected_tile is not None:
            if self.board.off_edge(self.selected_tile):
                row,column = self.selected_tile
                cell_ID = self.board.grid[row][column]
                resource_ID = self.resources_grid[row][column]
                print("your on: ", cell_ID, "and", resource_ID)
               
    
    def draw_cell(self, screen, row, column):
        tile_size = self.camera_helper.tile_size
        x_offset = self.camera_helper.x_offset
        y_offset = self.camera_helper.y_offset
        
        x_coordinate = int(x_offset + column * tile_size)
        y_coordinate = int(y_offset + row * tile_size)
        
        rect = pygame.Rect(x_coordinate,y_coordinate,tile_size,tile_size)
        
        cell_ID = self.board.grid[row][column]
        if cell_ID in Villages.ALL_VILLAGES:
            self.tiles_helper.draw_tile(screen, Tile.GRASS, rect, auto_refresh =False) 
            self.village.draw_villages(screen, cell_ID, rect, auto_refresh =False)
        else:
            self.tiles_helper.draw_tile(screen, cell_ID, rect, auto_refresh =False)
        
        resource_ID = self.resources_grid[row][column]
        if resource_ID is not None:
            self.resource_helper.draw_resource(screen, resource_ID, rect, auto_refresh = False)
        pygame.draw.rect(screen, self.camera_helper.grid_colour, rect, 1 )    
    
            
   
    
    def draw(self,screen):
        self.village.refresh()
        self.tiles_helper.refresh()
        self.resource_helper.refresh()
        
        
        for row,column, _ in self.board.traverse_grid():
            self.draw_cell(screen, row, column)
        self.camera_helper.draw_tile_selector(screen)
        self.turn_manager.draw(screen)


