"""Safe publishing when several agents edit the same artifact.

Rules:
1. Read the live version right before publishing, not at the start of the job.
2. Publish against that version. If someone else published first, the store
   refuses with a conflict.
3. On a conflict, read again and re-apply your own change to the new live
   text. Never send your stale copy over theirs.
4. Give up after a few tries and report it. Don't force.
"""

from __future__ import annotations

from typing import Callable


class Conflict(Exception):
    pass


class Store:
    """A tiny versioned store, the shape most artifact and doc APIs have."""

    def __init__(self, text: str = ""):
        self.version = 1
        self.text = text

    def read(self) -> tuple[int, str]:
        return self.version, self.text

    def publish(self, base_version: int, text: str) -> int:
        if base_version != self.version:
            raise Conflict(f"live version is {self.version}, you sent {base_version}")
        self.version += 1
        self.text = text
        return self.version


def publish_change(store, change: Callable[[str], str], tries: int = 3) -> int:
    """Apply change(live_text) -> new_text and publish it safely.

    change must be a function of the live text (add a section, replace one
    line), never a whole saved copy, so it can be re-applied after a conflict.
    """
    last = None
    for _ in range(tries):
        version, live = store.read()
        try:
            return store.publish(version, change(live))
        except Conflict as err:
            last = err
    raise Conflict(f"gave up after {tries} tries: {last}")
