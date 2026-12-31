from core.session import Session


class StateManager:
    def __init__(self, session=None):
        self.states = {}
        self.current_name = None
        self.current_state = None
        self.session = session or Session()

    def register(self, name, state):
        self.states[name] = state

    def switch_to(self, name):
        state = self.states.get(name)
        if state is None:
            print(f"[StateManager] no screen registered as '{name}' - staying put")
            return
        previous = self.current_name
        if self.current_state is not None:
            self.current_state.on_exit()
        self.current_name, self.current_state = name, state
        state.on_enter(previous)

    def handle_event(self, event):
        if self.current_state:
            self.current_state.handle_event(event)

    def update(self):
        if self.current_state:
            self.current_state.update()

    def draw(self, screen):
        if self.current_state:
            self.current_state.draw(screen)
