"""Unit tests for deterministic movement and formation behavior.

These tests cover pure logic for player bounds/movement and alien fleet
formation step/edge behavior as required by task 7.
"""

from __future__ import annotations

import os
import random
import sys
import unittest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from aliens import ALIEN_BASE_SPEED, ALIEN_DROP, ALIEN_ROWS, ALIEN_COLS, ALIEN_WIDTH, ALIEN_GAP_X, AlienFleet
from player import PLAYER_SPEED, PLAYER_WIDTH, Player


class TestPlayerMovementBounds(unittest.TestCase):
    def test_player_starts_centered(self) -> None:
        p = Player(800, 600)
        self.assertEqual(p.rect.centerx, 400)
        self.assertEqual(p.rect.width, PLAYER_WIDTH)

    def test_move_right_increases_x(self) -> None:
        p = Player(800, 600)
        x0 = p.rect.x
        p.move(1)
        self.assertEqual(p.rect.x, x0 + PLAYER_SPEED)

    def test_move_left_decreases_x(self) -> None:
        p = Player(800, 600)
        x0 = p.rect.x
        p.move(-1)
        self.assertEqual(p.rect.x, x0 - PLAYER_SPEED)

    def test_left_bound_clamped(self) -> None:
        p = Player(800, 600)
        p.rect.x = 0
        p.move(-1)
        self.assertEqual(p.rect.left, 0)
        p.rect.x = -100
        p.move(-1)
        self.assertEqual(p.rect.left, 0)

    def test_right_bound_clamped(self) -> None:
        p = Player(800, 600)
        p.rect.right = 800
        p.move(1)
        self.assertEqual(p.rect.right, 800)
        p.rect.x = 900
        p.move(1)
        self.assertEqual(p.rect.right, 800)

    def test_shoot_single_bullet_behavior(self) -> None:
        p = Player(800, 600)
        p.shoot()
        self.assertEqual(len(p.bullets), 1)
        p.shoot()  # should not create a second active bullet
        self.assertEqual(len(p.bullets), 1)

    def test_bullet_removed_when_off_screen(self) -> None:
        p = Player(800, 600)
        p.shoot()
        b = p.bullets[0]
        b.rect.bottom = -1
        p.update(16)
        self.assertEqual(len(p.bullets), 0)


class TestAlienFormationMovement(unittest.TestCase):
    def test_formation_count(self) -> None:
        fleet = AlienFleet(800, 600, rng=random.Random(0))
        self.assertEqual(len(fleet.aliens), ALIEN_ROWS * ALIEN_COLS)
        self.assertEqual(fleet.alive_count, ALIEN_ROWS * ALIEN_COLS)

    def test_move_step_horizontal(self) -> None:
        fleet = AlienFleet(800, 600, rng=random.Random(0))
        xs = [a.rect.x for a in fleet.alive_aliens()]
        fleet.move_step()
        dxs = [a.rect.x - x0 for a, x0 in zip(fleet.alive_aliens(), xs)]
        self.assertTrue(all(dx == int(fleet.current_speed()) for dx in dxs))
        self.assertEqual(fleet.direction, 1)

    def test_edge_triggers_drop_and_reverse(self) -> None:
        fleet = AlienFleet(800, 600, rng=random.Random(0))
        # Force fleet close to right edge so next step would hit edge.
        alive = fleet.alive_aliens()
        rightmost = max(a.rect.right for a in alive)
        shift = (800 - 10) - rightmost  # bring right edge to boundary
        for a in alive:
            a.rect.x += shift
        ys = [a.rect.y for a in fleet.alive_aliens()]
        old_dir = fleet.direction
        fleet.move_step()
        self.assertEqual(fleet.direction, -old_dir)
        for a, y0 in zip(fleet.alive_aliens(), ys):
            self.assertEqual(a.rect.y, y0 + ALIEN_DROP)

    def test_bounds_none_when_all_dead(self) -> None:
        fleet = AlienFleet(800, 600, rng=random.Random(0))
        for a in fleet.aliens:
            a.alive = False
        self.assertIsNone(fleet.bounds())

    def test_speed_ramps_with_destructions(self) -> None:
        fleet = AlienFleet(800, 600, rng=random.Random(0))
        base = fleet.current_speed()
        fleet.aliens[0].alive = False
        self.assertGreater(fleet.current_speed(), base)

    def test_formation_layout_deterministic(self) -> None:
        fleet = AlienFleet(800, 600, rng=random.Random(0))
        first = fleet.aliens[0]
        second = fleet.aliens[1]
        self.assertEqual(second.rect.x - first.rect.x, ALIEN_WIDTH + ALIEN_GAP_X)
        self.assertEqual(first.row, 0)
        self.assertEqual(first.col, 0)


if __name__ == "__main__":
    unittest.main()
