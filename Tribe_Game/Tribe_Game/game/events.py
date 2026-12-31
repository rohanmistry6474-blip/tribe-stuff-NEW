"""A tiny publish/subscribe helper so rules can react to each other
(e.g. 'turn_started' -> grant income) without importing one another."""
from __future__ import annotations

from collections import defaultdict
from typing import Callable, DefaultDict, List


class EventEmitter:
    def __init__(self) -> None:
        self._handlers: DefaultDict[str, List[Callable[..., None]]] = defaultdict(list)

    def on(self, name: str, handler: Callable[..., None]) -> None:
        self._handlers[name].append(handler)

    def emit(self, name: str, **payload) -> None:
        for handler in list(self._handlers[name]):
            handler(**payload)
