"""Player cannon and bullet logic for Space Invaders Lite."""

from __future__ import annotations

import pygame


PLAYER_WIDTH = 60
PLAYER_HEIGHT = 36
PLAYER_SPEED = 5
PLAYER_Y_OFFSET = 50  # distance from bottom of screen to player bottom

BULLET_WIDTH = 4
BULLET_HEIGHT = 14
BULLET_SPEED = -8  # negative = upward


class Bullet:
    """A single projectile fired by the player."""

    def __init__(self, x: int, y: int) -> None:
        # x, y are the top-left of the bullet.
        self.rect = pygame.Rect(x, y, BULLET_WIDTH, BULLET_HEIGHT)
        self.active = True

    def update(self) -> None:
        if not self.active:
            return
        self.rect.y += BULLET_SPEED
        if self.rect.bottom < 0:
            self.active = False

    def draw(self, screen: pygame.Surface) -> None:
        if self.active:
            pygame.draw.rect(screen, (240, 240, 120), self.rect, border_radius=2)


class Player:
    """Player-controlled cannon at the bottom of the screen."""

    def __init__(self, screen_width: int, screen_height: int) -> None:
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.width = PLAYER_WIDTH
        self.height = PLAYER_HEIGHT
        self.speed = PLAYER_SPEED
        x = screen_width // 2 - self.width // 2
        y = screen_height - PLAYER_Y_OFFSET - self.height
        self.rect = pygame.Rect(x, y, self.width, self.height)
        self.bullets: list[Bullet] = []
        self.color = (80, 220, 100)
        self.invulnerable_ms = 0

    def reset(self) -> None:
        self.rect.x = self.screen_width // 2 - self.width // 2
        self.rect.y = self.screen_height - PLAYER_Y_OFFSET - self.height
        self.bullets.clear()
        self.invulnerable_ms = 0

    @property
    def is_invulnerable(self) -> bool:
        return self.invulnerable_ms > 0

    def trigger_invulnerability(self, duration_ms: int = 1500) -> None:
        self.invulnerable_ms = duration_ms

    def move(self, direction: int) -> None:
        """Move player horizontally. direction: -1 left, 1 right, 0 none."""
        self.rect.x += direction * self.speed
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > self.screen_width:
            self.rect.right = self.screen_width

    def shoot(self) -> bool:
        """Fire a bullet if no player bullet is currently active.

        Returns True when a bullet was fired.
        """
        if any(b.active for b in self.bullets):
            return False
        bullet_x = self.rect.centerx - BULLET_WIDTH // 2
        bullet_y = self.rect.top - BULLET_HEIGHT
        self.bullets.append(Bullet(bullet_x, bullet_y))
        return True

    def update(self, dt_ms: int = 0) -> None:
        if self.invulnerable_ms > 0:
            self.invulnerable_ms = max(0, self.invulnerable_ms - dt_ms)
        for bullet in self.bullets:
            bullet.update()
        self.bullets = [b for b in self.bullets if b.active]

    def draw(self, screen: pygame.Surface) -> None:
        # Blink while invulnerable.
        visible = True
        if self.invulnerable_ms > 0:
            visible = (self.invulnerable_ms // 120) % 2 == 0
        if visible:
            # Cannon base
            base_rect = pygame.Rect(self.rect.x, self.rect.y + 14, self.width, 22)
            pygame.draw.rect(screen, self.color, base_rect, border_radius=4)
            # Turret
            turret_rect = pygame.Rect(self.rect.centerx - 16, self.rect.y + 6, 32, 14)
            pygame.draw.rect(screen, self.color, turret_rect, border_radius=3)
            # Barrel
            barrel_rect = pygame.Rect(self.rect.centerx - 4, self.rect.y, 8, 16)
            pygame.draw.rect(screen, self.color, barrel_rect, border_radius=2)
        for bullet in self.bullets:
            bullet.draw(screen)
