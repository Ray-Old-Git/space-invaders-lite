"""Deterministic collision helpers for Space Invaders Lite.

These helpers operate on simple rect-like objects with `colliderect` or on
(x, y, w, h) tuples, making them easy to unit test.
"""

from __future__ import annotations

from typing import Protocol, Sequence, TypeVar


class RectLike(Protocol):
    def colliderect(self, other: object) -> bool: ...


T = TypeVar("T")


def rects_overlap(a: tuple[int, int, int, int], b: tuple[int, int, int, int]) -> bool:
    """Return True when two (x, y, w, h) rects overlap."""
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    return ax < bx + bw and ax + aw > bx and ay < by + bh and ay + ah > by


def find_first_collision(bullet_rect: RectLike, targets: Sequence[T], *, is_alive) -> T | None:
    """Return the first alive target whose rect collides with bullet_rect.

    `is_alive` is a callable(target) -> bool so callers can pass any object
    shape. Iteration order is deterministic (target sequence order).
    """
    for target in targets:
        if not is_alive(target):
            continue
        rect = getattr(target, "rect", None)
        if rect is None:
            continue
        if bullet_rect.colliderect(rect):
            return target
    return None


def alien_score_for_row(row: int) -> int:
    """Deterministic score award by alien row (top rows worth more)."""
    scores_by_row = {
        0: 30,
        1: 20,
        2: 20,
        3: 10,
        4: 10,
    }
    return scores_by_row.get(row, 10)
