#!/usr/bin/env python3
"""Play Snake.

    python3 main.py              # tkinter GUI (default)
    python3 main.py --terminal   # curses version, no display needed
    python3 main.py --seed 42    # reproducible food placement
    python3 main.py --demo       # headless logic demo (no window)
"""

from __future__ import annotations

import argparse
import sys


def run_demo(seed: int = 42) -> None:
    """Play a few scripted moves using only the logic module."""
    from snake_game.logic import Direction, SnakeGame

    game = SnakeGame(width=12, height=10, seed=seed)
    print(f"Headless demo (seed={seed}) — @ head, o body, * food")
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


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Snake game (stdlib only)")
    parser.add_argument("--terminal", action="store_true",
                        help="play in the terminal (curses) instead of the GUI")
    parser.add_argument("--demo", action="store_true",
                        help="run a headless logic demo and exit")
    parser.add_argument("--seed", type=int, default=None,
                        help="seed for reproducible food placement")
    args = parser.parse_args(argv)

    if args.demo:
        run_demo(seed=42 if args.seed is None else args.seed)
        return 0

    if args.terminal:
        try:
            from snake_game.terminal import main as terminal_main
        except ImportError:
            print("curses is not available on this system; try the GUI instead.",
                  file=sys.stderr)
            return 1
        terminal_main(seed=args.seed)
        return 0

    try:
        from snake_game.gui import main as gui_main
        gui_main(seed=args.seed)
    except Exception as exc:  # no tkinter, or no display to open a window on
        print(f"Could not open the GUI ({exc}).", file=sys.stderr)
        print("Try the terminal version:  python3 main.py --terminal", file=sys.stderr)
        print("Or the headless demo:      python3 main.py --demo", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
