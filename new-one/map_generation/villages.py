import pygame
from usefulls.assets import Tribe_game_assets



class Villages():
    HIMBA_CAPITAL = 8
    TUAREG_CAPITAL = 9
    NORMAL_VILLAGE = 5
    
    ALL_VILLAGES = (NORMAL_VILLAGE, TUAREG_CAPITAL,HIMBA_CAPITAL)
      
        
    def __init__(self):
        self.village_things = {
            self.NORMAL_VILLAGE:{
                "name":"normal_village",
                "image": None},
            
            self.HIMBA_CAPITAL: {
                "name":"blue_village",
                "image": None},
            
            self.TUAREG_CAPITAL: {
                "name":"red_village",
                "image": None}, 
                     }
        self.refresh()
       
       
    def refresh(self):
        village_stuff = Tribe_game_assets.get("villages",{})
        for info in self.village_things.values():
            info["image"] = village_stuff.get(info["name"])
        
       
    def village_dictionary(self, auto_refresh = False):
        if auto_refresh:
            self.refresh()
        image = {}
        for village_ID, info in self.village_things.items():
            image[village_ID] = info["image"]
        return image
    
    def draw_villages(self,screen, village_ID,village_rect, auto_refresh = False):
        if auto_refresh:
            self.refresh()
        village_surface = self.village_things.get(village_ID,{}).get("image")    
        if village_surface is not None:
            scaled_village = pygame.transform.scale(village_surface, (village_rect.width, village_rect.height))
            screen.blit(scaled_village, village_rect.topleft)




