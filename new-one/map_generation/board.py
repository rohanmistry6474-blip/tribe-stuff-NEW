import random
from map_generation.villages import Villages
from map_generation.tiles import Tile


            
class Board():
    def __init__(self, player_tribe = None):
        self.tile_helper = Tile()
        
        self.board_width  = 16
        self.board_height = 16
        self.total_squares = self.board_width * self.board_height
        
        self.grid = []
        self.player_capital  = None
        self.bot_capital = None
        self.proto_board(player_tribe = player_tribe)
        
    
    def proto_board(self, player_quad = None, player_tribe = None):
        self.grid = [
            [Tile.GRASS for columns in range(self.board_width)]
             for rows in range (self.board_height)]
        
        self.player_capital  = None
        self.bot_capital = None
        self.place_capitals(
            self.total_quadrants(),
            player_quad = player_quad,
            player_tribe = player_tribe
            )
        
    
    def capital_city_checks(self,cell):
        return cell == self.player_capital or cell == self.bot_capital
    
    
    def traverse_grid(self):
        cells = []
        for row in range(self.board_height):
            for column in range(self.board_width):
                cells.append((row, column, self.grid[row][column]))
        return cells
        
    
    def on_edge(self,cell):
        row, column = cell
        return (
            row == 0
            or row == self.board_height -1
            or column == 0
            or column == self.board_width -1
            )
    
    def check_neighbour_tiles(self, cell, in_range = 1, include_self = False):
        center_row, center_column = cell
        neighbours = []
        
        for row, column, tile_ID in self.traverse_grid():
            row_range = abs(row - center_row) <= in_range
            column_range = abs(column - center_column) <= in_range
            if row_range and column_range:
                if not include_self and row == center_row  and column == center_column:
                    continue
                else:
                    neighbours.append((row,column))
        return neighbours
        
    
    def off_edge(self,cell):
        row, column = cell
        return (
            row < 0
            or row >= self.board_height
            or column < 0
            or column >- self.board_width
            )
    
    def total_quadrants(self):
        quad_width = self.board_width // 2
        quad_height = self.board_height // 2
        quadrants = {
            "top left": [],
            "top right": [],
            "bottom left": [],
            "bottom right": [],
            }
        for row, column, tile_ID in self.traverse_grid():
            
            if row < quad_height and column < quad_width:
                quadrants["top left"].append((row,column))
            elif row < quad_height and column >= quad_width:
                quadrants["top right"].append((row,column))
            elif row >= quad_height and column < quad_width:
                quadrants["bottom left"].append((row,column))
            else:
                quadrants["bottom right"].append((row,column))
        
        return quadrants
    
    def place_capitals(self, quadrants, player_quad=None, player_tribe = None):
        alt_quads = {
            "top left": "bottom right",
            "bottom left":"top right",
            "top right": "bottom left",
            "bottom right":"top left",
            }
        if player_quad == None:
            player_quad = random.choice(list(quadrants.keys()))
        bot_quad = alt_quads[player_quad]
        
        player_capital = random.choice(quadrants[player_quad])
        bot_capital = random.choice(quadrants[bot_quad])
        
        while self.on_edge(player_capital) or self.on_edge(bot_capital):
            if self.on_edge(player_capital):
                player_capital = random.choice(quadrants[player_quad])
            if self.on_edge(bot_capital):
                bot_capital = random.choice(quadrants[bot_quad])
        
        self.player_capital = player_capital
        self.bot_capital = bot_capital
        
        if player_tribe == "Tuareg":
            player_capital_ID = Villages.TUAREG_CAPITAL
            bot_capital_ID = Villages.HIMBA_CAPITAL
        else:
            player_capital_ID = Villages.HIMBA_CAPITAL
            bot_capital_ID = Villages.TUAREG_CAPITAL
    
        
        player_row, player_column = self.player_capital
        bot_row,bot_column = self.bot_capital
        
        self.grid[player_row][player_column] = player_capital_ID
        self.grid[bot_row][bot_column] = bot_capital_ID
        
        
        return self.player_capital, self.bot_capital 
  
            
            
            
        
            


            
            
            
            
        
        
        

                
        

