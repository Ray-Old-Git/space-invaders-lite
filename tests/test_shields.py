"""Unit tests for deterministic shield erosion logic."""

from __future__ import annotations

import os
import sys
import unittest

import pygame

# Ensure project root is importable when tests are run from different cwd.
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from shields import SHIELD_POSITIONS_X, Shield, ShieldManager, build_shield_cells


class TestBuildShieldCells(unittest.TestCase):
    def test_builds_cells_with_notch(self) -> None:
        cells = build_shield_cells(100, 400, width=90, height=50, block=6)
        self.assertGreater(len(cells), 0)
        total_grid = len(list(range(0, 50, 6))) * len(list(range(0, 90, 6)))
        self.assertEqual(total_grid, 135)
        # Notch removes bottom 2 rows x middle third (5 cols) = 10 cells.
        self.assertEqual(len(cells), 125)

    def test_cells_are_alive_and_have_rects(self) -> None:
        cells = build_shield_cells(10, 20)
        self.assertTrue(all(c.alive for c in cells))
        self.assertTrue(all(hasattr(c, "rect") for c in cells))


class TestShieldHit(unittest.TestCase):
    def test_hit_destroys_single_cell(self) -> None:
        shield = Shield(100, 400)
        initial = len(shield.alive_cells)
        target = shield.alive_cells[0]
        bullet = pygame.Rect(target.rect.x, target.rect.y, 4, 10)
        hit = shield.hit_by_rect(bullet)
        self.assertTrue(hit)
        self.assertEqual(len(shield.alive_cells), initial - 1)
        self.assertFalse(target.alive)

    def test_miss_does_not_destroy(self) -> None:
        shield = Shield(100, 400)
        initial = len(shield.alive_cells)
        bullet = pygame.Rect(0, 0, 4, 10)
        hit = shield.hit_by_rect(bullet)
        self.assertFalse(hit)
        self.assertEqual(len(shield.alive_cells), initial)

    def test_reset_restores_cells(self) -> None:
        shield = Shield(100, 400)
        target = shield.alive_cells[0]
        shield.hit_by_rect(pygame.Rect(target.rect.x, target.rect.y, 4, 10))
        self.assertLess(len(shield.alive_cells), len(build_shield_cells(100, 400)))
        shield.reset()
        self.assertEqual(len(shield.alive_cells), len(build_shield_cells(100, 400)))


class TestShieldManager(unittest.TestCase):
    def test_default_creates_four_shields(self) -> None:
        manager = ShieldManager()
        self.assertEqual(len(manager.shields), 4)
        self.assertEqual([s.origin_x for s in manager.shields], SHIELD_POSITIONS_X)

    def test_manager_hit_erodes_first_matching_shield(self) -> None:
        manager = ShieldManager()
        first_cell = manager.shields[0].alive_cells[0]
        bullet = pygame.Rect(first_cell.rect.x, first_cell.rect.y, 4, 10)
        self.assertTrue(manager.hit_by_rect(bullet))
        self.assertFalse(first_cell.alive)
        # Other shields untouched
        self.assertEqual(len(manager.shields[1].alive_cells), len(build_shield_cells(SHIELD_POSITIONS_X[1])))

    def test_manager_reset(self) -> None:
        manager = ShieldManager()
        first_cell = manager.shields[0].alive_cells[0]
        manager.hit_by_rect(pygame.Rect(first_cell.rect.x, first_cell.rect.y, 4, 10))
        manager.reset()
        self.assertTrue(all(c.alive for s in manager.shields for c in s.cells))


if __name__ == "__main__":
    unittest.main()
