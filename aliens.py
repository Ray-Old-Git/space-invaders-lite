"""Alien grid formation, movement, and rendering for Space Invaders Lite."""

from __future__ import annotations

import random

import pygame


ALIEN_WIDTH = 34
ALIEN_HEIGHT = 24
ALIEN_GAP_X = 14
ALIEN_GAP_Y = 12
ALIEN_COLS = 11
ALIEN_ROWS = 5

# Movement tuning
ALIEN_BASE_SPEED = 18  # pixels per horizontal step
ALIEN_DROP = 18
ALIEN_SPEED_RAMP = 1.5  # extra pixels/step per alien destroyed
ALIEN_MOVE_INTERVAL_MS = 450  # base interval between steps
ALIEN_MIN_MOVE_INTERVAL_MS = 60

ALIEN_COLORS = [(220, 80, 80), (220, 160, 80), (120, 200, 255)]

ALIEN_BULLET_WIDTH = 4
ALIEN_BULLET_HEIGHT = 12
ALIEN_BULLET_SPEED = 5
ALIEN_FIRE_INTERVAL_MS = 700
ALIEN_FIRE_JITTER_MS = 500


class AlienBullet:
    """A projectile fired downward by an alien."""

    def __init__(self, x: int, y: int) -> None:
        self.rect = pygame.Rect(x, y, ALIEN_BULLET_WIDTH, ALIEN_BULLET_HEIGHT)
        self.active = True

    def update(self, screen_height: int) -> None:
        if not self.active:
            return
        self.rect.y += ALIEN_BULLET_SPEED
        if self.rect.top > screen_height:
            self.active = False

    def draw(self, screen: pygame.Surface) -> None:
        if self.active:
            pygame.draw.rect(screen, (255, 120, 120), self.rect, border_radius=2)


class Alien:
    """Single alien in the fleet."""

    def __init__(self, x: int, y: int, row: int, col: int) -> None:
        self.rect = pygame.Rect(x, y, ALIEN_WIDTH, ALIEN_HEIGHT)
        self.row = row
        self.col = col
        self.alive = True

    @property
    def color(self) -> tuple[int, int, int]:
        return ALIEN_COLORS[self.row % len(ALIEN_COLORS)]

    def draw(self, screen: pygame.Surface) -> None:
        if not self.alive:
            return
        pygame.draw.rect(screen, self.color, self.rect, border_radius=4)
        eye_y = self.rect.y + 8
        pygame.draw.rect(screen, (0, 0, 0), (self.rect.x + 8, eye_y, 5, 5))
        pygame.draw.rect(
            screen,
            (0, 0, 0),
            (self.rect.x + ALIEN_WIDTH - 13, eye_y, 5, 5),
        )


class AlienFleet:
    """Manages the alien grid, group movement, and speed ramp."""

    def __init__(self, screen_width: int, screen_height: int, rng: random.Random | None = None) -> None:
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.direction = 1  # 1 = right, -1 = left
        self.move_timer_ms = 0
        self.fire_timer_ms = 0
        self.next_fire_ms = ALIEN_FIRE_INTERVAL_MS
        self.rng = rng if rng is not None else random.Random()
        self.aliens: list[Alien] = []
        self.bullets: list[AlienBullet] = []
        self._total = ALIEN_ROWS * ALIEN_COLS
        self.reset()

    def reset(self) -> None:
        self.direction = 1
        self.move_timer_ms = 0
        self.fire_timer_ms = 0
        self.next_fire_ms = ALIEN_FIRE_INTERVAL_MS
        self.aliens = []
        self.bullets = []
        start_x = 120
        start_y = 90
        for row in range(ALIEN_ROWS):
            for col in range(ALIEN_COLS):
                x = start_x + col * (ALIEN_WIDTH + ALIEN_GAP_X)
                y = start_y + row * (ALIEN_HEIGHT + ALIEN_GAP_Y)
                self.aliens.append(Alien(x, y, row, col))
        self._total = len(self.aliens)

    def alive_aliens(self) -> list[Alien]:
        return [a for a in self.aliens if a.alive]

    @property
    def alive_count(self) -> int:
        return sum(1 for a in self.aliens if a.alive)

    def pick_shooter(self) -> Alien | None:
        """Pick a random living alien to fire. Prefers bottom-most in columns."""
        alive = self.alive_aliens()
        if not alive:
            return None
        # Choose from bottom-most alien in each column for classic feel.
        bottom_by_col: dict[int, Alien] = {}
        for alien in alive:
            prev = bottom_by_col.get(alien.col)
            if prev is None or alien.row > prev.row:
                bottom_by_col[alien.col] = alien
        shooters = list(bottom_by_col.values())
        return self.rng.choice(shooters)

    def shoot(self) -> AlienBullet | None:
        shooter = self.pick_shooter()
        if shooter is None:
            return None
        bullet_x = shooter.rect.centerx - ALIEN_BULLET_WIDTH // 2
        bullet_y = shooter.rect.bottom
        bullet = AlienBullet(bullet_x, bullet_y)
        self.bullets.append(bullet)
        return bullet

    def reached_y(self, y: int) -> bool:
        """True if any living alien has reached/passed the given y line."""
        b = self.bounds()
        if b is None:
            return False
        return b[3] >= y

    def update_bullets(self, screen_height: int) -> None:
        for bullet in self.bullets:
            bullet.update(screen_height)
        self.bullets = [b for b in self.bullets if b.active]

    def current_speed(self) -> float:
        """Horizontal pixels per step, ramped by destroyed aliens."""
        destroyed = self._total - self.alive_count
        return ALIEN_BASE_SPEED + destroyed * ALIEN_SPEED_RAMP

    def current_interval_ms(self) -> int:
        """Time between movement steps; decreases as aliens are destroyed."""
        if self._total <= 0:
            return ALIEN_MOVE_INTERVAL_MS
        alive_ratio = self.alive_count / self._total
        interval = int(ALIEN_MIN_MOVE_INTERVAL_MS + (ALIEN_MOVE_INTERVAL_MS - ALIEN_MIN_MOVE_INTERVAL_MS) * alive_ratio)
        return max(ALIEN_MIN_MOVE_INTERVAL_MS, interval)

    def bounds(self) -> tuple[int, int, int, int] | None:
        """Return (left, top, right, bottom) of living aliens, or None."""
        alive = self.alive_aliens()
        if not alive:
            return None
        left = min(a.rect.left for a in alive)
        top = min(a.rect.top for a in alive)
        right = max(a.rect.right for a in alive)
        bottom = max(a.rect.bottom for a in alive)
        return left, top, right, bottom

    def would_hit_edge(self, dx: int) -> bool:
        b = self.bounds()
        if b is None:
            return False
        left, _, right, _ = b
        return left + dx < 10 or right + dx > self.screen_width - 10

    def move_step(self) -> None:
        """Advance the fleet by one step: horizontal, or drop+reverse at edge."""
        alive = self.alive_aliens()
        if not alive:
            return
        dx = int(self.current_speed()) * self.direction
        if self.would_hit_edge(dx):
            self.direction *= -1
            for alien in alive:
                alien.rect.y += ALIEN_DROP
        else:
            for alien in alive:
                alien.rect.x += dx

    def update(self, dt_ms: int) -> None:
        self.update_bullets(self.screen_height)
        if self.alive_count == 0:
            return
        self.move_timer_ms += dt_ms
        interval = self.current_interval_ms()
        # Catch up if a large dt occurred, but cap iterations to avoid spirals.
        steps = 0
        while self.move_timer_ms >= interval and steps < 5:
            self.move_timer_ms -= interval
            self.move_step()
            interval = self.current_interval_ms()
            steps += 1
        self.fire_timer_ms += dt_ms
        if self.fire_timer_ms >= self.next_fire_ms:
            self.fire_timer_ms = 0
            self.shoot()
            jitter = self.rng.randint(0, ALIEN_FIRE_JITTER_MS)
            self.next_fire_ms = ALIEN_FIRE_INTERVAL_MS + jitter

    def draw(self, screen: pygame.Surface) -> None:
        for alien in self.aliens:
            alien.draw(screen)
        for bullet in self.bullets:
            bullet.draw(screen)
