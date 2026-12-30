import pygame 
from usefulls.assets import Tribe_game_assets

class Tile:
    GRASS = 1
    WATER = 2
    MOUNTAIN = 3
    HIVE = 4 
    
    def __init__(self):
        self.tile_things = {
            self.GRASS: {
                "name":"grass_tile",
                "image": None },
            
            self.WATER: {
                "name":"water_tile",
                "image": None },
            
            self.MOUNTAIN: {
                "name":"mountain_tile",
                "image": None },
            self.HIVE: {
                "name":"hive_tile",
                "image": None },
                        }
        self.refresh()
        
    def refresh(self):
        tiles_stuff = Tribe_game_assets.get("tiles",{})
        for info in self.tile_things.values():
            info["image"] = tiles_stuff.get(info["name"])
        
       
    def tile_dictionary(self, auto_refresh = False):
        if auto_refresh:
            self.refresh()
        image = {}
        for tile_ID, info in self.tile_things.items():
            image[tile_ID] = info["image"]
        return image
    
    def draw_tile(self, screen, tile_ID, tile_rect, auto_refresh=True):
        if auto_refresh:
            self.refresh()
        tile_surface = self.tile_things.get(tile_ID, {}).get("image")
        if tile_surface is not None:
            scaled_tile = pygame.transform.scale(tile_surface, (tile_rect.width, tile_rect.height))
            screen.blit(scaled_tile, tile_rect.topleft)
        
        
        
    
    
    
    
    
    
    

