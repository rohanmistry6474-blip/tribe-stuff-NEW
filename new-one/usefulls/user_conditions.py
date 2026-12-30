
class User_Conditions:
    def __init__(self):
        self.player_tribe = None
        self.bot_difficulty = None
    
    def reset_choices(self):
        self.player_tribe = None
        self.bot_difficulty = None
    
    def map_ready(self):
        return self.player_tribe is not None
    