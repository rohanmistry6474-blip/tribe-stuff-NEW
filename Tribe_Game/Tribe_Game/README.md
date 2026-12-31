# Tribe Game

Run: `pip install -r requirements.txt` then `python main.py`
Test: `python -m unittest discover -s tests -t .` (headless, no window needed)

Keep your existing `Interface_assets/` image folder next to `main.py`
(it now contains images only - the old `button.py` moved to `ui/`).
If an image is missing the game prints a warning and draws a flat colour instead.

## Layers (each only imports from the ones above it)

```
world/       the map. Definitions + operations. NO pygame.
  coords.py        Pos, quadrants, distance
  tiles.py         TileType, TileDef (name, sprite, colour, walkable)
  villages.py      VillageType, VillageDef  + place_capitals(), place_villages()
  resources.py     ResourceType, ResourceDef + spawn_resources(), harvest(), find_resources()
  board.py         Board: terrain / village / resource layers + neighbours(), quadrants()...
  generation/      biomes.py (presets) · terrain.py (water, scatter) ·
                   validation.py (reachability + repair) · generator.py (MapGenerator)
game/        the rules. NO pygame.
  rules.py         tunable numbers (starting stars, income per city...)
  tribes.py        Tribe data            player.py   Player (stars, cities, income)
  turns.py         TurnManager (order, rounds, events)
  actions.py       Action / HarvestAction (validate + execute)
  bot.py           BotController.take_turn()  <- AI goes here
  game_state.py    GameState: board + players + turns; perform(action), end_turn()
rendering/   camera.py (pan/zoom/pick) · sprites.py (scaled cache) · board_renderer.py
ui/          button.py · image_choice.py (pixel-accurate picture button) · game_hud.py
states/      screens: loading, main_menu, tribe_selection, bot_level, gameplay
             (choice_screen.py is the shared base for the two "pick one" screens)
core/        constants, fonts, assets (manifest), session, display (scaling), app (main loop)
```

## How a turn works

1. `GameplayState` turns clicks into either camera moves, tile selection, or a HUD command.
2. Commands become **Actions** (`HarvestAction(player, pos)`); `GameState.perform()` validates
   (is it your turn? is there a resource?) then executes.
3. **End Turn** -> `GameState.end_turn()` -> `TurnManager.end_turn()` -> next player's
   `turn_started` event grants income -> bots play via `BotController.take_turn()` until it is
   the human's turn again. Round 2+ pays `cities x STARS_PER_CITY`.

## Recipes

* **New terrain**: add to `TileType` + `TILE_DEFS` (+ a weight in `biomes.py`, + a manifest line in `core/assets.py`). Renderer and HUD pick it up automatically.
* **New resource**: `ResourceType` + `RESOURCE_DEFS` (set `star_value` and which `terrains` it spawns on).
* **New biome**: one entry in `BIOMES`.
* **New move** (spawn unit, capture village...): subclass `Action`, then add a HUD button/command.
  Bots use the exact same action classes.
* **New generation step**: write `def my_step(board, rng, ...)` next to the feature it concerns and call it in `MapGenerator._build`.
* **New menu screen**: subclass `ChoiceScreen` (pictures + Confirm) or `State`, register it in `core/app.py`.
* Reproduce a map: `GameState.new_game("Himba", seed=1234, biome="lakes")`.

## Old file -> new home

| Old | New |
|---|---|
| main.py | `main.py` (3 lines) + `core/app.py` + `core/display.py` |
| usefulls/global_constants.py | `core/constants.py`, `core/fonts.py` |
| usefulls/assets.py | `core/assets.py` |
| usefulls/user_conditions.py | `core/session.py` (`GameSetup`) |
| State_handles/State_base.py, state_manager.py | `states/base.py`, `states/manager.py` |
| Interface_assets/button.py | `ui/button.py` |
| states/navigation/* | `states/loading_screen.py`, `main_menu.py`, `tribe_selection.py`, `bot_level.py` |
| map_generation/map_maker.py | `states/gameplay.py` (input + flow only) |
| map_generation/map_builder.py | `world/generation/*` |
| map_generation/board.py | `world/board.py` |
| map_generation/tiles.py / villages.py / resources.py | `world/tiles.py` / `villages.py` / `resources.py` (data + map ops) and `rendering/board_renderer.py` (drawing) |
| map_generation/camera.py | `rendering/camera.py` |
| states/turn_interface.py | `game/turns.py` + `game/actions.py` (rules), `ui/game_hud.py` (UI) |
