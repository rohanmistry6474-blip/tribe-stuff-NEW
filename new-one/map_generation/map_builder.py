import pygame
import random


from map_generation.board import Board
from map_generation.tiles import Tile
from map_generation.resources import Resource
from map_generation.villages import Villages



class Map_Builder:
    def __init__(self):
        
         
        self.board = None
        self.village = None
        self.tiles_helper = None
        self.resource_helper = None
        
        self.selected_map = None
        self.map_weights =  None
        self.water_coefficient = None
        
        self.map_types = {
            "drylands": {
                "weights": {
                    Tile.GRASS:85,
                    Tile.WATER:10,
                    Tile.MOUNTAIN:3,
                    Tile.HIVE:2,
                },
            
            "water_coefficient": 0.15,
            "max_water_pockets": 3,
            "water_range": 1,    
            },
        
            "lakes":{
                "weights": {
                    Tile.GRASS:65,
                    Tile.WATER:30,
                    Tile.MOUNTAIN:3,
                    Tile.HIVE:2,
                },
             
            "water_coefficient": 0.45,
            "max_water_pockets": 4,
            "water_range": 2,  
            },
            
            "wetlands":{
                "weights": {
                    Tile.GRASS:35,
                    Tile.WATER:60,
                    Tile.MOUNTAIN:2,
                    Tile.HIVE:3,
                },
            
            "water_coefficient": 0.85,
            "max_water_pockets": 6,
            "water_range": 3, 
            },
        }

        self.resources_grid = []
  
    def build(self, player_tribe = None):
        self.board = Board(player_tribe = player_tribe)
        
        self.resources_grid = [
            [None for column in range(self.board.board_width)]
             for row in range (self.board.board_height)
                      ]
        
        self.pick_map()
        self.place_villages()
        self.place_water_biomes()
        self.place_tiles()
        self.place_resources()
        
        return self.board, self.resources_grid
    
    def pick_map(self):
        self.selected_map = random.choice(list(self.map_types.keys()))
        biome_info = self.map_types[self.selected_map]
        self.map_weights = biome_info["weights"]
        self.water_coefficient = biome_info["water_coefficient"]
        return self.selected_map

        
    def place_villages(self, threshold = 8 ):
        village_count = 0
        attempts = 0
        max_attempts = 256

        while village_count < threshold and attempts < max_attempts:
            attempts += 1
            cells = self.board.traverse_grid()
            random.shuffle(cells)
            
            for row,column, tile_ID in cells:
                if village_count >= threshold:
                    break
                if self.board.capital_city_checks((row, column)):
                    continue
                elif self.board.on_edge((row,column)):
                    continue
                elif  self.board.grid[row][column] != Tile.GRASS:
                    continue
                
                neighbouring_tiles = self.board.check_neighbour_tiles((row,column), in_range=2)
                too_close = any(
                    self.board.grid[x][y] in Villages.ALL_VILLAGES
                    for x,y in neighbouring_tiles
                    )
                        
                if not too_close:
                    self.board.grid[row][column] = Villages.NORMAL_VILLAGE
                    village_count += 1
                    break 
                    
    
    def place_water_biomes(self):
        biome_info = self.map_types[self.selected_map]
        max_water_pockets = biome_info["max_water_pockets"]
        water_pockets = 0
        attempts = 0
        max_attempts = 256
        water_range = biome_info["water_range"]
        
    
        
        while water_pockets < max_water_pockets and attempts < max_attempts:
            attempts += 1
            cells = self.board.traverse_grid()
            random.shuffle(cells)
            
            
            for row,column, tile_ID in cells:
                if water_pockets >= max_water_pockets:
                    break
                
                if self.board.capital_city_checks((row, column)):
                    continue
                
                elif self.board.grid[row][column] != Tile.GRASS:
                    continue
                
                
                neighbouring_tiles = self.board.check_neighbour_tiles((row,column), water_range,include_self = True)
                too_close =  any(self.board.grid[x][y] in Villages.ALL_VILLAGES for x,y in neighbouring_tiles) 
                if too_close:
                    continue
                
                converted = False
                for x,y in neighbouring_tiles:
                    if (
                        not self.board.capital_city_checks((x,y))
                        and self.board.grid[x][y] == Tile.GRASS
                        and random.random() < self.water_coefficient
                    ):
                        self.board.grid[x][y] = Tile.WATER
                        converted = True
                        
                if converted and self.board.grid[row][column] not in Villages.ALL_VILLAGES:
                    self.board.grid[row][column] = Tile.WATER
                    water_pockets += 1

  
    def place_tiles(self):
        biome_weights = self.map_types[self.selected_map]["weights"]
        self.map_weights = biome_weights
        
        for row,column, tile_ID in self.board.traverse_grid():
            if self.board.capital_city_checks((row,column)) or tile_ID != Tile.GRASS or self.board.grid[row][column] in Villages.ALL_VILLAGES:
                continue
            
            cell_weights = dict(biome_weights)
            neighbours = self.board.check_neighbour_tiles((row,column), in_range=1)
            neighbours_IDs = [self.board.grid[n_x][n_y] for n_x,n_y in neighbours]
        
            water_neighbours =  neighbours_IDs.count(Tile.WATER)
            
            if water_neighbours > 0:
                water_rate_increase = 6 if self.selected_map == "lakes" else 3
                cell_weights[Tile.WATER] = max(0, cell_weights.get(Tile.WATER,0) + water_rate_increase * water_neighbours)
           
            if Tile.MOUNTAIN in cell_weights:
                mountain_neighbour = neighbours_IDs.count(Tile.MOUNTAIN)
                if mountain_neighbour > 0:
                    cluster_bonus = min(mountain_neighbour, 3) * 2
                    cell_weights[Tile.MOUNTAIN] = cell_weights[Tile.MOUNTAIN] + cluster_bonus
            
            
            if Tile.HIVE in cell_weights:
                hive_neighbour = neighbours_IDs.count(Tile.HIVE)
                if hive_neighbour > 0:
                    cell_weights[Tile.HIVE] = 0
                

            
            tile_IDs = list(cell_weights.keys())
            tile_weights = list(cell_weights.values())
            self.board.grid[row][column] = random.choices(tile_IDs, weights =tile_weights, k=1) [0]    

    
    def place_resources(self):
        spawn_chance = 0.25
        
        for row,column,tile_ID in self.board.traverse_grid():
            if self.board.capital_city_checks((row,column)):
                continue
            if random.random() >= spawn_chance:
                continue
            if tile_ID == Tile.GRASS:
                self.resources_grid[row][column] = random.choice(Resource.ALL_FRUITS)
            elif tile_ID ==Tile.WATER:
                 self.resources_grid[row][column] = Resource.BLUE_FRUIT
 
                 
        
                    
        
        
        
         
        
        
        
        
        






