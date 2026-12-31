"""Checks (and a last-resort repair) that make sure a generated map is fair."""
from __future__ import annotations

from collections import deque
from typing import Dict, Iterable, List, Optional, Set, TYPE_CHECKING

from world.coords import Pos
from world.tiles import TileType, is_walkable

if TYPE_CHECKING:
    from world.board import Board


def reachable_from(board: "Board", start: Pos) -> Set[Pos]:
    """Every walkable cell connected to `start` (8-way movement)."""
    seen = {start}
    queue = deque([start])
    while queue:
        current = queue.popleft()
        for n in board.neighbours(current):
            if n not in seen and is_walkable(board.terrain_at(n)):
                seen.add(n)
                queue.append(n)
    return seen


def stranded_sites(board: "Board", anchor: Pos, sites: Iterable[Pos]) -> List[Pos]:
    """Sites (capitals/villages) that cannot be reached on foot from `anchor`."""
    reachable = reachable_from(board, anchor)
    return [s for s in sites if s not in reachable]


def repair_connectivity(board: "Board", anchor: Pos, sites: Iterable[Pos]) -> bool:
    """Carve land bridges (water/obstacle -> grass) until every site is reachable."""
    sites = list(sites)
    for _ in range(len(sites) + 1):
        reachable = reachable_from(board, anchor)
        stranded = [s for s in sites if s not in reachable]
        if not stranded:
            return True
        path = _shortest_path_to(board, stranded[0], reachable)
        if path is None:
            return False
        for pos in path:
            if not is_walkable(board.terrain_at(pos)):
                board.set_terrain(pos, TileType.GRASS)
    return not stranded_sites(board, anchor, sites)


def _shortest_path_to(board: "Board", start: Pos, goal: Set[Pos]) -> Optional[List[Pos]]:
    parents: Dict[Pos, Optional[Pos]] = {start: None}
    queue = deque([start])
    while queue:
        current = queue.popleft()
        if current in goal:
            path = []
            node: Optional[Pos] = current
            while node is not None:
                path.append(node)
                node = parents[node]
            return path
        for n in board.neighbours(current):
            if n not in parents:
                parents[n] = current
                queue.append(n)
    return None
