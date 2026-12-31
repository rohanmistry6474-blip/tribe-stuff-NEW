class State:
    """Base class for screens."""

    def __init__(self, manager):
        self.manager = manager

    @property
    def session(self):
        return self.manager.session

    def on_enter(self, previous=None):   # called every time this screen becomes active
        pass

    def on_exit(self):                   # called when leaving it
        pass

    def handle_event(self, event):       # input
        pass

    def update(self):                    # logic
        pass

    def draw(self, screen):              # visuals
        pass
