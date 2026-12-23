from usefulls.assets import Tribe_game_assets



class Tile:
    def __init__(self):
        tiles_stuff = Tribe_game_assets.get("tiles",{})
  
        self.tile_things = {
            1: {"name":"grass_tile", "image": tiles_stuff.get("grass_tile")},
            2: {"name":"water_tile", "image": tiles_stuff.get("water_tile")}, 
            3: {"name":"mountain_tile", "image": tiles_stuff.get("mountain_tile")}, 
            4: {"name":"hive_tile", "image": tiles_stuff.get("hive_tile")},
            5: {"name":"village_tile", "image": tiles_stuff.get("village_tile")},
            }
        
    def refresh(self):
        tiles_stuff = Tribe_game_assets.get("tiles",{})
        for info in self.tile_things.values():
            info["image"] = tiles_stuff.get(info["name"])
        
       
    def tile_dictionary(self):
        self.refresh()
        image = {}
        for tile_ID, info in self.tile_things.items():
            image[tile_ID] = info["image"]
        return image
  