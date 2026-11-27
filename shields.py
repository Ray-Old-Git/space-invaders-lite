"""Destructible shields for Space Invaders Lite.

Shields are built from small block cells. Bullets from player or aliens erode
shield cells on collision. Helpers are deterministic and unit-test friendly.
"""

from __future__ import annotations

import pygame


SHIELD_BLOCK = 6
SHIELD_WIDTH = 90
SHIELD_HEIGHT = 50
SHIELD_Y = 430
SHIELD_POSITIONS_X = [120, 270, 420, 570]
SHIELD_COLOR = (90, 200, 120)


class ShieldCell:
    """A single destructible shield block."""

    def __init__(self, x: int, y: int, size: int = SHIELD_BLOCK) -> None:
        self.rect = pygame.Rect(x, y, size - 1, size - 1)
        self.alive = True


def build_shield_cells(
    origin_x: int,
    origin_y: int = SHIELD_Y,
    width: int = SHIELD_WIDTH,
    height: int = SHIELD_HEIGHT,
    block: int = SHIELD_BLOCK,
) -> list[ShieldCell]:
    """Create shield cells with a classic bottom-center notch carved out."""
    cells: list[ShieldCell] = []
    for by in range(0, height, block):
        for bx in range(0, width, block):
            in_notch = (
                by >= height - block * 2
                and width // 3 <= bx < 2 * width // 3
            )
            if in_notch:
                continue
            cells.append(ShieldCell(origin_x + bx, origin_y + by, block))
    return cells


class Shield:
    """One shield composed of many small destructible cells."""

    def __init__(self, origin_x: int, origin_y: int = SHIELD_Y) -> None:
        self.origin_x = origin_x
        self.origin_y = origin_y
        self.cells: list[ShieldCell] = build_shield_cells(origin_x, origin_y)

    def reset(self) -> None:
        self.cells = build_shield_cells(self.origin_x, self.origin_y)

    @property
    def alive_cells(self) -> list[ShieldCell]:
        return [c for c in self.cells if c.alive]

    def hit_by_rect(self, rect: pygame.Rect) -> bool:
        """Destroy the first colliding cell and report whether any hit occurred.

        Only one cell is eroded per bullet collision to keep behavior simple and
        deterministic.
        """
        for cell in self.cells:
            if not cell.alive:
                continue
            if rect.colliderect(cell.rect):
                cell.alive = False
                return True
        return False

    def draw(self, screen: pygame.Surface) -> None:
        for cell in self.cells:
            if cell.alive:
                pygame.draw.rect(screen, SHIELD_COLOR, cell.rect)


class ShieldManager:
    """Manages all shields on screen."""

    def __init__(self, positions_x: list[int] | None = None, y: int = SHIELD_Y) -> None:
        xs = SHIELD_POSITIONS_X if positions_x is None else positions_x
        self.shields: list[Shield] = [Shield(x, y) for x in xs]

    def reset(self) -> None:
        for shield in self.shields:
            shield.reset()

    def hit_by_rect(self, rect: pygame.Rect) -> bool:
        """Apply bullet collision against shields. Returns True if eroded."""
        for shield in self.shields:
            if shield.hit_by_rect(rect):
                return True
        return False

    def draw(self, screen: pygame.Surface) -> None:
        for shield in self.shields:
            shield.draw(screen)
