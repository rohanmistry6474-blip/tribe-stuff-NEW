"""The Board: three layers (terrain, villages, resources) plus spatial queries.

The board only stores and answers questions about the map. Generating it is
`world.generation`, changing it during play is `game.actions`.
"""
from __future__ import annotations

from typing import Dict, Iterator, List, Optional, Tuple

from world.coords import Pos
from world.resources import ResourceType
from world.tiles import TileType
from world.villages import VillageType


class Board:
    def __init__(self, width: int = 16, height: int = 16):
        self.width = width
        self.height = height
        self._terrain: List[List[TileType]] = [
            [TileType.GRASS for _ in range(width)] for _ in range(height)
        ]
        self._villages: Dict[Pos, VillageType] = {}
        self._resources: Dict[Pos, ResourceType] = {}

    # ---- geometry ---------------------------------------------------------
    def in_bounds(self, pos: Pos) -> bool:
        row, column = pos
        return 0 <= row < self.height and 0 <= column < self.width

    def on_edge(self, pos: Pos) -> bool:
        row, column = pos
        return (
            row == 0 or row == self.height - 1
            or column == 0 or column == self.width - 1
        )

    def positions(self) -> Iterator[Pos]:
        for row in range(self.height):
            for column in range(self.width):
                yield (row, column)

    def neighbours(self, pos: Pos, radius: int = 1, include_self: bool = False) -> List[Pos]:
        """All in-bounds cells within `radius` (square, so diagonals count)."""
        row, column = pos
        found: List[Pos] = []
        for r in range(max(0, row - radius), min(self.height, row + radius + 1)):
            for c in range(max(0, column - radius), min(self.width, column + radius + 1)):
                if not include_self and (r, c) == pos:
                    continue
                found.append((r, c))
        return found

    def quadrants(self) -> Dict[str, List[Pos]]:
        half_h, half_w = self.height // 2, self.width // 2
        quads: Dict[str, List[Pos]] = {
            "top left": [], "top right": [], "bottom left": [], "bottom right": [],
        }
        for row, column in self.positions():
            vertical = "top" if row < half_h else "bottom"
            horizontal = "left" if column < half_w else "right"
            quads[f"{vertical} {horizontal}"].append((row, column))
        return quads

    # ---- terrain ----------------------------------------------------------
    def terrain_at(self, pos: Pos) -> TileType:
        row, column = pos
        return self._terrain[row][column]

    def set_terrain(self, pos: Pos, tile: TileType) -> None:
        self._check(pos)
        row, column = pos
        self._terrain[row][column] = tile

    # ---- villages ---------------------------------------------------------
    def village_at(self, pos: Pos) -> Optional[VillageType]:
        return self._villages.get(pos)

    def set_village(self, pos: Pos, village: VillageType) -> None:
        self._check(pos)
        self._villages[pos] = village

    def villages(self) -> Dict[Pos, VillageType]:
        return dict(self._villages)

    # ---- resources --------------------------------------------------------
    def resource_at(self, pos: Pos) -> Optional[ResourceType]:
        return self._resources.get(pos)

    def set_resource(self, pos: Pos, resource: ResourceType) -> None:
        self._check(pos)
        self._resources[pos] = resource

    def take_resource(self, pos: Pos) -> Optional[ResourceType]:
        """Remove and return the resource on `pos` (None if there isn't one)."""
        return self._resources.pop(pos, None)

    def resources(self) -> Dict[Pos, ResourceType]:
        return dict(self._resources)

    # ---- convenience ------------------------------------------------------
    def is_open_grass(self, pos: Pos) -> bool:
        """Plain grass with no village on it - the only thing terrain steps may overwrite."""
        return self.terrain_at(pos) is TileType.GRASS and pos not in self._villages

    def _check(self, pos: Pos) -> None:
        if not self.in_bounds(pos):
            raise IndexError(f"{pos} is outside the {self.width}x{self.height} board")
