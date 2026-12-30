# imports from my other files

import pygame
from State_handles.State_base import state_template 
from Interface_assets.button import Button
from usefulls.global_constants import FONT_GRADE_3, WIDTH, HEIGHT, FONT_GRADE_1
from usefulls.assets import Tribe_game_assets
from usefulls.user_conditions import User_Conditions


# main class sorting the tribe selection
class Tribe_Selection(state_template):
  def __init__(self, manager):
    super().__init__(manager)
    
    # text stuff
    self.title_surface = FONT_GRADE_3.render("Tribe Game", True, ("white"))

    
    # info box
    self.info_rect = pygame.Rect(500,205,300,300)
    self.info_lines = "Select your Tribe!"
    self.text_surface = FONT_GRADE_1.render(self.info_lines, True, ("violet red"))
    
    # island areas (at start)
    self.himba_area = pygame.Rect(0,0,0,0)
    self.tuareg_area = pygame.Rect(0,0,0,0)
    self.himba_mask = None
    self.tuareg_mask = None
    
    # buttons individual here
    self.back_button = Button(50, 620, 200, 50, ("red"), "Back", ("white"), action = "menu")
    self.confirm_button = Button(545, 620, 200, 50, ("grey"), "Confirm?", ("white"), action = "bot difficulty")

    self.buttons = [self.back_button, self.confirm_button]    
    
    # state / game feature managment
    self.selected_tribe = None
    self.sub_state = "playing"
    
    if not hasattr(self.manager, "user_conditions") or self.manager.user_conditions is None:
       self.manager.user_conditions = User_Conditions()
       
       
  def get_conditions(self):
      if not hasattr(self.manager, "user_conditions") or self.manager.user_conditions is None:
          self.manager.user_conditions = User_Conditions()
      return self.manager.user_conditions
          
          
  def handle_event(self,event):
      if self.sub_state == "playing":
          if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
              
              # himba selection
              himba_click = False
              if self.himba_area.collidepoint(event.pos) and self.himba_mask is not None:
                  himba_x = event.pos[0] - self.himba_area.x
                  himba_y = event.pos[1] - self.himba_area.y
                  himba_click = bool(self.himba_mask.get_at((himba_x, himba_y)))

                  
              # Tuareg selection
              tuareg_click = False
              if self.tuareg_area.collidepoint(event.pos) and self.tuareg_mask is not None:
                  tuareg_x = event.pos[0] - self.tuareg_area.x
                  tuareg_y = event.pos[1] - self.tuareg_area.y
                  tuareg_click = bool(self.tuareg_mask.get_at((tuareg_x, tuareg_y)))


              if himba_click:
                  self.selected_tribe = "Himba"
                  self.info_lines = "Himba: Attacker Unit"
                  self.confirm_button.colour = "green"
                  self.get_conditions().player_tribe = self.selected_tribe
             
              if tuareg_click:
                  self.selected_tribe = "Tuareg"
                  self.info_lines = "TUAREG: Harvest node"
                  self.confirm_button.colour = "green"
                  self.get_conditions().player_tribe = self.selected_tribe
                  
                  
       
          # Back button logic
          if self.back_button.is_clicked(event):
              self.get_conditions().reset_choices()
              self.manager.switch_to("menu")
              self.selected_tribe = None
              self.info_lines = "Select your Tribe!!!!"
              self.confirm_button.colour = "grey"
              
          # confirm button logic    
          elif self.confirm_button.is_clicked(event) and self.selected_tribe: 
              self.get_conditions().player_tribe = self.selected_tribe
              self.manager.switch_to("bot difficulty")
          
          
         
         
    
  # text updates (info box)
  def update(self):
    self.text_surface = FONT_GRADE_1.render(self.info_lines, True, ("violet red"))


  def draw(self,screen):
      
      # get images
      new_game_stuff = Tribe_game_assets.get("new_game",{})
      
      himba_island = new_game_stuff.get("Himba_island")
      tuareg_island = new_game_stuff.get("Tuareg_island")
      
      # draws text stuff first
      if self.sub_state == "playing":
          screen.fill("black")
          screen.blit(self.title_surface, (535,50))
          pygame.draw.rect(screen, ("SeaGreen2"), self.info_rect)
          screen.blit(self.text_surface, self.text_surface.get_rect(center=self.info_rect.center))
          

          #  call for buttons 
          for buttons in self.buttons:
              buttons.draw(screen)
        
        
          # Himba display
          location_himba = (0,110)
          location_tuareg = (800,110)
          
          
          if himba_island:
            self.himba_area = pygame.Rect(location_himba[0],location_himba[1], himba_island.get_width(), himba_island.get_height())
            self.himba_mask = pygame.mask.from_surface(himba_island, threshold = 1)
            screen.blit(himba_island, (location_himba))
            
            if self.selected_tribe == "Himba": 
                red_tint = self.himba_mask.to_surface( setcolor = ("red"), unsetcolor = (0,0,0,0),).convert_alpha()
                screen.blit(red_tint, (location_himba))
                  
              
          # Tuareg display  
          if tuareg_island:
              self.tuareg_area = pygame.Rect(location_tuareg[0],location_tuareg[1], tuareg_island.get_width(), tuareg_island.get_height())
              self.tuareg_mask = pygame.mask.from_surface(tuareg_island, threshold = 1)
              screen.blit(tuareg_island, (location_tuareg))
              
              if self.selected_tribe == "Tuareg":
                  blue_tint = self.tuareg_mask.to_surface( setcolor = ("blue"), unsetcolor = (0,0,0,0),).convert_alpha()
                  screen.blit(blue_tint, (location_tuareg))
 



      

