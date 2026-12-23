import random
import pygame

from usefulls.assets import Tribe_game_assets


class Resource:
    def __init__(self):
        resource_stuff = Tribe_game_assets.get("resources",{})
  
        self.resource_things = {
            1: {"name":"blue_fruit", "image": resource_stuff.get("blue_fruit")},
            2: {"name":"red_fruit", "image": resource_stuff.get("red_fruit")}, 
            3: {"name":"pink_fruit", "image": resource_stuff.get("pink_fruit")}, 
                        }
        
    def refresh(self):
        resource_stuff = Tribe_game_assets.get("resources",{})
        for info in self.resource_things.values():
            info["image"] = resource_stuff.get(info["name"])
        
       
    def fruit_dictionary(self):
        self.refresh()
        image = {}
        for fruit_ID, info in self.resource_things.items():
            image[fruit_ID] = info["image"]
        return image
  