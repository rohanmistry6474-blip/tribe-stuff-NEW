"""World model: the board and everything that lives on it.

Nothing in this package imports pygame. Each feature module (tiles, villages,
resources) owns its *definitions* and the *map operations* for that feature, so
the same code serves map generation, gameplay rules and bots. Drawing lives in
the `rendering` package.
"""
