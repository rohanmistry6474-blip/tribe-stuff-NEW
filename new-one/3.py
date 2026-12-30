import pygame
from usefulls.assets import Tribe_game_assets


class Resource:
    BLUE_FRUIT = 10
    RED_FRUIT = 11
    PINK_FRUIT = 12
    
    ALL_FRUITS = (BLUE_FRUIT, RED_FRUIT, PINK_FRUIT)
    
    def __init__(self):
  
        self.resource_things = {
            self.BLUE_FRUIT: {
                "name":"blue_fruit",
                "image": None },
            
            self.RED_FRUIT: {
                "name":"red_fruit",
                "image": None},
            
            self.PINK_FRUIT: {
                "name":"pink_fruit",
                "image": None},
                        }
        self.refresh()
        
    def refresh(self):
        resource_stuff = Tribe_game_assets.get("resources",{})
        for info in self.resource_things.values():
            info["image"] = resource_stuff.get(info["name"])
        
       
    def fruit_dictionary(self,auto_refresh = False):
        if auto_refresh:
            self.refresh()
        image = {}
        for fruit_ID, info in self.resource_things.items():
            image[fruit_ID] = info["image"]
        return image
    
    def harvest_check(self, fruit_ID):
        return fruit_ID in self.ALL_FRUITS
            
    def clear_cell (self, resources_grid, row,column):
        resources_grid[row][column] = None 
        
    
    
    def draw_resource(self, screen, fruit_ID, fruit_rect,auto_refresh = True):
        if auto_refresh:
            self.refresh()
        resource_surface = self.resource_things.get(fruit_ID, {}).get("image")
        if resource_surface is not None:
            scaled_resource = pygame.transform.scale(resource_surface, (fruit_rect.width, fruit_rect.height))
            screen.blit(scaled_resource, (fruit_rect.topleft))            
            


