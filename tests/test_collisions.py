"""Unit tests for deterministic collision/helper logic."""

from __future__ import annotations

import os
import sys
import unittest

# Ensure project root is importable when tests are run from different cwd.
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from collisions import alien_score_for_row, find_first_collision, rects_overlap


class FakeRect:
    def __init__(self, x: int, y: int, w: int, h: int) -> None:
        self.x = x
        self.y = y
        self.w = w
        self.h = h

    def colliderect(self, other: object) -> bool:
        r = other
        # Support FakeRect and pygame.Rect-like objects.
        ox = getattr(r, "x")
        oy = getattr(r, "y")
        ow = getattr(r, "w", None)
        oh = getattr(r, "h", None)
        if ow is None or oh is None:
            ow = r.width
            oh = r.height
        return rects_overlap((self.x, self.y, self.w, self.h), (ox, oy, ow, oh))


class FakeAlien:
    def __init__(self, x: int, y: int, w: int, h: int, alive: bool = True, row: int = 0) -> None:
        self.rect = FakeRect(x, y, w, h)
        self.alive = alive
        self.row = row


class TestRectsOverlap(unittest.TestCase):
    def test_overlapping_rects(self) -> None:
        self.assertTrue(rects_overlap((0, 0, 10, 10), (5, 5, 10, 10)))

    def test_non_overlapping_rects(self) -> None:
        self.assertFalse(rects_overlap((0, 0, 10, 10), (20, 20, 10, 10)))

    def test_touching_edge_does_not_overlap(self) -> None:
        self.assertFalse(rects_overlap((0, 0, 10, 10), (10, 0, 10, 10)))

    def test_contained_rect_overlaps(self) -> None:
        self.assertTrue(rects_overlap((0, 0, 20, 20), (5, 5, 5, 5)))


class TestFindFirstCollision(unittest.TestCase):
    def test_returns_first_alive_collision_in_order(self) -> None:
        targets = [
            FakeAlien(100, 100, 10, 10, alive=True),
            FakeAlien(10, 10, 10, 10, alive=True),
            FakeAlien(12, 12, 10, 10, alive=True),
        ]
        bullet = FakeRect(11, 11, 4, 4)
        hit = find_first_collision(bullet, targets, is_alive=lambda a: a.alive)
        self.assertIs(hit, targets[1])

    def test_ignores_dead_targets(self) -> None:
        targets = [
            FakeAlien(10, 10, 10, 10, alive=False),
            FakeAlien(10, 10, 10, 10, alive=True),
        ]
        bullet = FakeRect(12, 12, 2, 2)
        hit = find_first_collision(bullet, targets, is_alive=lambda a: a.alive)
        self.assertIs(hit, targets[1])

    def test_returns_none_when_no_collision(self) -> None:
        targets = [FakeAlien(0, 0, 10, 10, alive=True)]
        bullet = FakeRect(100, 100, 2, 2)
        self.assertIsNone(find_first_collision(bullet, targets, is_alive=lambda a: a.alive))


class TestAlienScoreForRow(unittest.TestCase):
    def test_top_rows_score_higher(self) -> None:
        self.assertEqual(alien_score_for_row(0), 30)
        self.assertEqual(alien_score_for_row(1), 20)
        self.assertEqual(alien_score_for_row(3), 10)

    def test_unknown_row_defaults(self) -> None:
        self.assertEqual(alien_score_for_row(99), 10)


if __name__ == "__main__":
    unittest.main()
