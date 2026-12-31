class StateName:
    """Registry keys for the screens (use these instead of loose strings)."""
    LOADING = "loading"
    MENU = "menu"
    TRIBE_SELECT = "tribe selection"
    BOT_LEVEL = "bot difficulty"
    GAMEPLAY = "gameplay"

    # Not built yet - the menu buttons point here and switch_to() just warns.
    LOAD_GAME = "resume"
    VIEW_DATA = "past data"
