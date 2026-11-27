"""Space Invaders Lite - project shell.

Task 1: window, clock, game state machine, START screen with representative
background, title, and key legend.
Task 2: player movement and shooting.
"""

from __future__ import annotations

import sys

import pygame

from aliens import AlienFleet
from player import Player
from shields import ShieldManager
from sound import SoundManager

# --- Constants ---
WIDTH = 800
HEIGHT = 600
FPS = 60

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GREEN = (80, 220, 100)
RED = (220, 70, 70)
CYAN = (80, 220, 220)
YELLOW = (240, 220, 80)
GRAY = (160, 160, 160)
DARK_GRAY = (40, 40, 50)
SHIELD_GREEN = (90, 200, 120)
ALIEN_COLORS = [(220, 80, 80), (220, 160, 80), (120, 200, 255)]

# Game states
START = "START"
PLAYING = "PLAYING"
GAME_OVER = "GAME_OVER"
WIN = "WIN"


class Game:
    """Main game class holding state, rendering, and the main loop."""

    def __init__(self) -> None:
        try:
            pygame.mixer.pre_init(44100, -16, 1, 512)
        except Exception:
            pass
        pygame.init()
        pygame.display.set_caption("Space Invaders Lite")
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        self.clock = pygame.time.Clock()
        self.font_large = pygame.font.Font(None, 72)
        self.font_medium = pygame.font.Font(None, 40)
        self.font_small = pygame.font.Font(None, 28)
        self.running = True
        self.state = START
        self.score = 0
        self.lives = 3
        self.wave = 1
        self.player = Player(WIDTH, HEIGHT)
        self.alien_fleet = AlienFleet(WIDTH, HEIGHT)
        self.shields = ShieldManager()
        self.sound = SoundManager()

    def reset(self) -> None:
        """Reset runtime state for a new game."""
        self.score = 0
        self.lives = 3
        self.wave = 1
        self.state = START
        self.player.reset()
        self.alien_fleet.reset()
        self.shields.reset()

    def start_game(self) -> None:
        """Begin a fresh gameplay session."""
        self.score = 0
        self.lives = 3
        self.wave = 1
        self.player.reset()
        self.alien_fleet.reset()
        self.shields.reset()
        self.state = PLAYING

    def handle_events(self) -> None:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                elif event.key == pygame.K_RETURN and self.state == START:
                    self.start_game()
                elif event.key == pygame.K_r and self.state in (GAME_OVER, WIN, PLAYING):
                    self.reset()
                elif event.key == pygame.K_SPACE and self.state == PLAYING:
                    if self.player.shoot():
                        self.sound.play("shoot")

    def update(self, dt_ms: int) -> None:
        if self.state != PLAYING:
            return
        keys = pygame.key.get_pressed()
        direction = 0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            direction -= 1
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            direction += 1
        self.player.move(direction)
        self.player.update(dt_ms)
        self.alien_fleet.update(dt_ms)
        self.handle_collisions()
        self.check_game_state()

    def handle_collisions(self) -> None:
        """Resolve bullet collisions: player vs aliens/shields, aliens vs player/shields."""
        from collisions import alien_score_for_row, find_first_collision

        for bullet in self.player.bullets:
            if not bullet.active:
                continue
            hit = find_first_collision(
                bullet.rect,
                self.alien_fleet.aliens,
                is_alive=lambda a: a.alive,
            )
            if hit is not None:
                hit.alive = False
                bullet.active = False
                self.score += alien_score_for_row(hit.row)
                self.sound.play("alien_hit")
                continue
            if self.shields.hit_by_rect(bullet.rect):
                bullet.active = False
                self.sound.play("shield_hit")
        self.player.bullets = [b for b in self.player.bullets if b.active]

        for bullet in self.alien_fleet.bullets:
            if not bullet.active:
                continue
            if self.shields.hit_by_rect(bullet.rect):
                bullet.active = False
                self.sound.play("shield_hit")
                continue
            if (not self.player.is_invulnerable) and bullet.rect.colliderect(self.player.rect):
                bullet.active = False
                self.player_hit()
        self.alien_fleet.bullets = [b for b in self.alien_fleet.bullets if b.active]

    def player_hit(self) -> None:
        """Handle player being hit by an alien bullet."""
        self.lives -= 1
        self.sound.play("player_hit")
        if self.lives <= 0:
            self.lives = 0
            self.state = GAME_OVER
            self.sound.play("game_over")
            return
        self.player.rect.x = self.player.screen_width // 2 - self.player.width // 2
        self.player.trigger_invulnerability(1500)

    def check_game_state(self) -> None:
        """Check win/lose conditions after collisions and movement."""
        if self.state != PLAYING:
            return
        if self.alien_fleet.alive_count == 0:
            self.state = WIN
            self.sound.play("win")
            return
        # Lose if aliens reach the shield/player line.
        danger_line = self.shields.shields[0].origin_y if self.shields.shields else 430
        if self.alien_fleet.reached_y(danger_line):
            self.state = GAME_OVER
            self.sound.play("game_over")

    # --- Drawing helpers ---

    def draw_starfield(self) -> None:
        # Deterministic simple starfield for representative background.
        for i, (x, y, size) in enumerate(_STARFIELD):
            shade = 180 + (i % 3) * 25
            color = (shade, shade, shade)
            pygame.draw.circle(self.screen, color, (x, y), size)

    def draw_hud(self) -> None:
        score_surf = self.font_small.render(f"Score: {self.score}", True, WHITE)
        lives_surf = self.font_small.render(f"Lives: {self.lives}", True, GREEN)
        status_text = f"Wave: {self.wave}  State: {self.state}"
        status_surf = self.font_small.render(status_text, True, GRAY)
        self.screen.blit(score_surf, (20, 12))
        self.screen.blit(lives_surf, (WIDTH // 2 - lives_surf.get_width() // 2, 12))
        self.screen.blit(status_surf, (WIDTH - status_surf.get_width() - 20, 12))
        pygame.draw.line(self.screen, DARK_GRAY, (0, 40), (WIDTH, 40), 2)

    def draw_representative_aliens(self) -> None:
        rows = 5
        cols = 11
        alien_w = 34
        alien_h = 24
        gap_x = 14
        gap_y = 12
        start_x = 120
        start_y = 90
        for row in range(rows):
            color = ALIEN_COLORS[row % len(ALIEN_COLORS)]
            for col in range(cols):
                x = start_x + col * (alien_w + gap_x)
                y = start_y + row * (alien_h + gap_y)
                rect = pygame.Rect(x, y, alien_w, alien_h)
                pygame.draw.rect(self.screen, color, rect, border_radius=4)
                # Simple eyes for silhouette/detail
                eye_y = y + 8
                pygame.draw.rect(self.screen, BLACK, (x + 8, eye_y, 5, 5))
                pygame.draw.rect(self.screen, BLACK, (x + alien_w - 13, eye_y, 5, 5))

    def draw_representative_shields(self) -> None:
        shield_w = 90
        shield_h = 50
        shield_y = 430
        positions = [120, 270, 420, 570]
        block = 6
        for sx in positions:
            for by in range(0, shield_h, block):
                for bx in range(0, shield_w, block):
                    # Carve a small notch at bottom center for classic look.
                    in_notch = by >= shield_h - block * 2 and shield_w // 3 <= bx < 2 * shield_w // 3
                    if in_notch:
                        continue
                    rect = pygame.Rect(sx + bx, shield_y + by, block - 1, block - 1)
                    pygame.draw.rect(self.screen, SHIELD_GREEN, rect)

    def draw_player_silhouette(self) -> None:
        base_y = 535
        center_x = WIDTH // 2
        # Cannon base
        pygame.draw.rect(self.screen, GREEN, (center_x - 30, base_y, 60, 16), border_radius=3)
        # Cannon turret
        pygame.draw.rect(self.screen, GREEN, (center_x - 18, base_y - 10, 36, 12), border_radius=3)
        # Cannon barrel
        pygame.draw.rect(self.screen, GREEN, (center_x - 4, base_y - 24, 8, 16), border_radius=2)

    def draw_gameplay_background(self) -> None:
        self.draw_starfield()
        self.draw_hud()
        self.draw_representative_aliens()
        self.draw_representative_shields()
        self.draw_player_silhouette()

    def draw_centered_text(self, text: str, font: pygame.font.Font, color: tuple[int, int, int], y: int) -> None:
        surf = font.render(text, True, color)
        rect = surf.get_rect(center=(WIDTH // 2, y))
        self.screen.blit(surf, rect)

    def draw_start_screen(self) -> None:
        self.screen.fill(BLACK)
        self.draw_gameplay_background()

        # Overlay panel for readability
        panel = pygame.Surface((560, 250), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 170))
        self.screen.blit(panel, (WIDTH // 2 - 280, 170))

        self.draw_centered_text("SPACE INVADERS LITE", self.font_large, YELLOW, 220)
        self.draw_centered_text("Defend Earth from the alien invasion!", self.font_small, WHITE, 265)

        legend = [
            "Left/Right or A/D: Move",
            "Space: Shoot",
            "Enter: Start",
            "Esc: Quit    R: Restart",
        ]
        for i, line in enumerate(legend):
            self.draw_centered_text(line, self.font_small, CYAN, 315 + i * 28)

    def draw_playing_screen(self) -> None:
        self.screen.fill(BLACK)
        self.draw_starfield()
        self.draw_hud()
        self.alien_fleet.draw(self.screen)
        self.shields.draw(self.screen)
        self.player.draw(self.screen)

    def draw_game_over_screen(self) -> None:
        self.screen.fill(BLACK)
        self.draw_gameplay_background()
        panel = pygame.Surface((460, 180), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 180))
        self.screen.blit(panel, (WIDTH // 2 - 230, 210))
        self.draw_centered_text("GAME OVER", self.font_large, RED, 260)
        self.draw_centered_text(f"Score: {self.score}", self.font_medium, WHITE, 315)
        self.draw_centered_text("Press R to Restart  |  Esc to Quit", self.font_small, CYAN, 355)

    def draw_win_screen(self) -> None:
        self.screen.fill(BLACK)
        self.draw_gameplay_background()
        panel = pygame.Surface((460, 180), pygame.SRCALPHA)
        panel.fill((0, 0, 0, 180))
        self.screen.blit(panel, (WIDTH // 2 - 230, 210))
        self.draw_centered_text("YOU WIN!", self.font_large, GREEN, 260)
        self.draw_centered_text(f"Score: {self.score}", self.font_medium, WHITE, 315)
        self.draw_centered_text("Press R to Restart  |  Esc to Quit", self.font_small, CYAN, 355)

    def draw(self) -> None:
        if self.state == START:
            self.draw_start_screen()
        elif self.state == PLAYING:
            self.draw_playing_screen()
        elif self.state == GAME_OVER:
            self.draw_game_over_screen()
        elif self.state == WIN:
            self.draw_win_screen()
        else:
            self.screen.fill(BLACK)
            self.draw_centered_text(f"Unknown state: {self.state}", self.font_medium, RED, HEIGHT // 2)
        pygame.display.flip()

    def run(self) -> None:
        while self.running:
            dt_ms = self.clock.tick(FPS)
            self.handle_events()
            self.update(dt_ms)
            self.draw()
        pygame.quit()


# Precompute a deterministic "starfield" so the background is stable.
_STARFIELD: list[tuple[int, int, int]] = []
_rng_seed = 1337
for _ in range(90):
    _rng_seed = (_rng_seed * 1103515245 + 12345) & 0x7FFFFFFF
    _x = _rng_seed % WIDTH
    _rng_seed = (_rng_seed * 1103515245 + 12345) & 0x7FFFFFFF
    _y = _rng_seed % HEIGHT
    _rng_seed = (_rng_seed * 1103515245 + 12345) & 0x7FFFFFFF
    _size = 1 + (_rng_seed % 2)
    _STARFIELD.append((_x, _y, _size))


def main() -> int:
    """Entry point used by game.py and direct execution."""
    game = Game()
    game.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
