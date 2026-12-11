"""Terminal (curses) front end — used when no GUI/display is available.

Standard library only. Run it with ``python3 main.py --terminal``.
On Windows, curses is not in the standard library; use the tkinter GUI
there instead (the default).
"""

from __future__ import annotations

import curses

from .logic import Direction, SnakeGame

KEY_DIRECTIONS = {
    curses.KEY_UP: Direction.UP,
    curses.KEY_DOWN: Direction.DOWN,
    curses.KEY_LEFT: Direction.LEFT,
    curses.KEY_RIGHT: Direction.RIGHT,
    ord("w"): Direction.UP,
    ord("s"): Direction.DOWN,
    ord("a"): Direction.LEFT,
    ord("d"): Direction.RIGHT,
}


def _play(stdscr: "curses.window", seed: int | None) -> None:
    curses.curs_set(0)
    stdscr.nodelay(True)
    stdscr.keypad(True)
    game = SnakeGame(seed=seed)
    paused = False

    while True:
        stdscr.erase()
        stdscr.addstr(0, 0, f"Snake  Score: {game.score}  Level: {game.level}")
        border = "+" + "-" * game.width + "+"
        stdscr.addstr(1, 0, border)
        for row_index, row in enumerate(game.render_ascii().splitlines()):
            stdscr.addstr(2 + row_index, 0, "|" + row + "|")
        stdscr.addstr(2 + game.height, 0, border)
        if game.game_over:
            stdscr.addstr(
                3 + game.height, 0,
                "You win! Press R to play again, Q to quit."
                if game.won
                else "Game over! Press R to restart, Q to quit.",
            )
        elif paused:
            stdscr.addstr(3 + game.height, 0, "Paused — Space to resume")
        else:
            stdscr.addstr(
                3 + game.height, 0, "Arrows/WASD move · Space pause · R restart · Q quit"
            )
        stdscr.refresh()

        delay_ms = max(70, 160 - (game.level - 1) * 15)
        curses.napms(delay_ms)

        key = stdscr.getch()
        if key in KEY_DIRECTIONS:
            game.set_direction(KEY_DIRECTIONS[key])
        elif key in (ord(" "), ord("p")):
            paused = not paused
        elif key in (ord("r"), ord("R")):
            game.reset()
            paused = False
        elif key in (ord("q"), ord("Q"), 27):
            return

        if not paused and not game.game_over:
            game.step()


def main(seed: int | None = None) -> None:
    curses.wrapper(_play, seed)


if __name__ == "__main__":
    main()
