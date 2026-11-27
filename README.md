# Space Invaders Lite

A small Space Invaders-style arcade game built with Python and Pygame. The game uses only open/free software and programmatically generated assets (shapes and synthesized sound effects) - no proprietary SDKs, paid engines, or copyrighted external media.

## Features

- 800x600 Pygame window with 60 FPS game loop
- Game states: Start, Playing, Game Over, Win
- Start screen with gameplay-representative background, title, and key legend
- Player cannon movement and single-bullet shooting
- Alien fleet formation with horizontal movement, edge drop/reversal, and speed ramp
- Destructible shields that erode on bullet hits
- Alien fire, lives, invulnerability after hit, win/lose flow
- HUD with score, lives, wave, and state
- Programmatically generated sound effects (shoot, alien hit, player hit, shield hit, game over, win)

## Requirements

- Linux (tested with X11; works with standard SDL/Pygame environments)
- Python 3.10+ recommended
- Pygame 2.x

## Install

```bash
python3 -m pip install pygame
```

If you prefer a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install pygame
```

## Run

From the project directory:

```bash
python3 main.py
```

`game.py` is also provided as the default entrypoint:

```bash
python3 game.py
```

## Controls

- **Left/Right** or **A/D**: Move
- **Space**: Shoot
- **Enter**: Start game (from Start screen)
- **R**: Restart
- **Esc**: Quit

## Test

Run deterministic unit tests:

```bash
python3 -m unittest discover -s tests -p "test*.py" -v
```

The test suite covers pure logic such as collision helpers, score mapping, player bounds/movement behavior, alien formation/edge/step behavior, and shield erosion.

## Project Structure

- `main.py` - main game loop, state machine, rendering, collision wiring
- `game.py` - simple entrypoint for `python3 game.py`
- `player.py` - player movement, shooting, bullet lifecycle
- `aliens.py` - alien formation, movement, fire, and bullets
- `shields.py` - destructible shield cells and manager
- `collisions.py` - deterministic collision/score helpers
- `sound.py` - programmatically generated sound effects
- `tests/` - deterministic unit tests
