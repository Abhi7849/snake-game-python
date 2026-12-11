#!/usr/bin/env python3
"""Headless demo: scripted moves through the pure logic module.

No window or terminal UI needed — handy for seeing how the rules work:

    python3 examples/headless_demo.py
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from snake_game.logic import Direction, SnakeGame  # noqa: E402


def main() -> None:
    game = SnakeGame(width=12, height=10, seed=42)
    print("Headless demo (seed=42) — @ head, o body, * food\n")
    print(game.render_ascii())
    # Steer down and across to the food, eat it, then head back right.
    moves = (
        [Direction.DOWN]
        + [Direction.LEFT] * 6
        + [Direction.DOWN, Direction.RIGHT, Direction.RIGHT, Direction.UP]
    )
    for move in moves:
        game.set_direction(move)
        alive = game.step()
        print(f"\nMove {move.name}: score={game.score} length={game.length} alive={alive}")
        print(game.render_ascii())
        if game.game_over:
            break
    print(f"\nFinal score: {game.score} | foods eaten: {game.foods_eaten} | alive: {game.alive}")


if __name__ == "__main__":
    main()
