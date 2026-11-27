"""Unit tests for alien fire, bullets, and boundary conditions."""

from __future__ import annotations

import os
import random
import sys
import unittest

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from aliens import (
    ALIEN_BULLET_SPEED,
    ALIEN_FIRE_INTERVAL_MS,
    AlienBullet,
    AlienFleet,
)


class TestAlienBullet(unittest.TestCase):
    def test_bullet_moves_down(self) -> None:
        b = AlienBullet(100, 200)
        b.update(600)
        self.assertEqual(b.rect.y, 200 + ALIEN_BULLET_SPEED)
        self.assertTrue(b.active)

    def test_bullet_deactivates_off_screen(self) -> None:
        b = AlienBullet(100, 596)
        b.update(600)
        self.assertFalse(b.active)


class TestAlienFleetFire(unittest.TestCase):
    def test_pick_shooter_returns_alive_alien(self) -> None:
        fleet = AlienFleet(800, 600, rng=random.Random(0))
        shooter = fleet.pick_shooter()
        self.assertIsNotNone(shooter)
        self.assertTrue(shooter.alive)

    def test_pick_shooter_none_when_empty(self) -> None:
        fleet = AlienFleet(800, 600, rng=random.Random(0))
        for a in fleet.aliens:
            a.alive = False
        self.assertIsNone(fleet.pick_shooter())

    def test_shoot_creates_bullet(self) -> None:
        fleet = AlienFleet(800, 600, rng=random.Random(1))
        bullet = fleet.shoot()
        self.assertIsNotNone(bullet)
        self.assertEqual(len(fleet.bullets), 1)
        self.assertTrue(bullet.active)

    def test_update_fires_after_interval(self) -> None:
        fleet = AlienFleet(800, 600, rng=random.Random(2))
        self.assertEqual(len(fleet.bullets), 0)
        fleet.update(ALIEN_FIRE_INTERVAL_MS + 1)
        self.assertGreaterEqual(len(fleet.bullets), 1)

    def test_reached_y(self) -> None:
        fleet = AlienFleet(800, 600, rng=random.Random(0))
        # Initially aliens are high up
        self.assertFalse(fleet.reached_y(500))
        # Move an alien down past threshold
        fleet.aliens[0].rect.bottom = 501
        self.assertTrue(fleet.reached_y(500))

    def test_reset_clears_bullets_and_timer(self) -> None:
        fleet = AlienFleet(800, 600, rng=random.Random(0))
        fleet.shoot()
        fleet.fire_timer_ms = 123
        fleet.reset()
        self.assertEqual(fleet.bullets, [])
        self.assertEqual(fleet.fire_timer_ms, 0)


if __name__ == "__main__":
    unittest.main()
