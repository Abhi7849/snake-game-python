"""Tkinter front end for Snake (standard library only).

All rules live in :mod:`snake_game.logic`; this file only draws the board
and forwards key presses, so the game logic stays testable headlessly.
"""

from __future__ import annotations

import tkinter as tk

from .logic import Direction, SnakeGame

CELL = 24            # pixels per board cell
BASE_DELAY_MS = 160  # tick interval at level 1
MIN_DELAY_MS = 70    # fastest tick interval

KEY_DIRECTIONS = {
    "Up": Direction.UP,
    "Down": Direction.DOWN,
    "Left": Direction.LEFT,
    "Right": Direction.RIGHT,
    "w": Direction.UP,
    "s": Direction.DOWN,
    "a": Direction.LEFT,
    "d": Direction.RIGHT,
    "W": Direction.UP,
    "S": Direction.DOWN,
    "A": Direction.LEFT,
    "D": Direction.RIGHT,
}


class SnakeApp:
    """A small dark-themed Snake window."""

    def __init__(self, root: tk.Tk, seed: int | None = None) -> None:
        self.root = root
        self.game = SnakeGame(seed=seed)
        self.paused = False
        self._timer: str | None = None

        root.title("Snake — Python")
        root.resizable(False, False)
        root.configure(bg="#111827")

        self.status = tk.Label(
            root,
            text="",
            font=("Helvetica", 14, "bold"),
            fg="#f9fafb",
            bg="#111827",
            pady=8,
        )
        self.status.pack()

        self.canvas = tk.Canvas(
            root,
            width=self.game.width * CELL,
            height=self.game.height * CELL,
            bg="#1f2937",
            highlightthickness=0,
        )
        self.canvas.pack(padx=12)

        controls = tk.Frame(root, bg="#111827")
        controls.pack(pady=10)
        tk.Button(controls, text="Restart (R)", command=self.restart).pack(
            side="left", padx=4
        )
        tk.Button(controls, text="Pause (Space)", command=self.toggle_pause).pack(
            side="left", padx=4
        )

        tk.Label(
            root,
            text="Arrow keys / WASD to move · Space pause · R restart · Q quit",
            font=("Helvetica", 10),
            fg="#9ca3af",
            bg="#111827",
            pady=6,
        ).pack()

        root.bind("<KeyPress>", self._on_key)
        self._draw()
        self._schedule()

    # -- input -----------------------------------------------------------

    def _on_key(self, event: tk.Event) -> None:
        key = event.keysym
        if key in KEY_DIRECTIONS:
            self.game.set_direction(KEY_DIRECTIONS[key])
        elif key in ("space", "p", "P"):
            self.toggle_pause()
        elif key in ("r", "R"):
            self.restart()
        elif key in ("q", "Q", "Escape"):
            self.root.destroy()

    def toggle_pause(self) -> None:
        if self.game.game_over:
            return
        self.paused = not self.paused
        self._draw()

    def restart(self) -> None:
        self.game.reset()
        self.paused = False
        self._draw()
        if self._timer is None:
            self._schedule()

    # -- game loop -------------------------------------------------------

    def _delay_ms(self) -> int:
        return max(MIN_DELAY_MS, BASE_DELAY_MS - (self.game.level - 1) * 15)

    def _schedule(self) -> None:
        self._timer = self.root.after(self._delay_ms(), self._tick)

    def _tick(self) -> None:
        self._timer = None
        if not self.paused and not self.game.game_over:
            self.game.step()
        self._draw()
        if not self.game.game_over:
            self._schedule()

    # -- drawing ---------------------------------------------------------

    def _draw(self) -> None:
        game = self.game
        if game.won:
            message = f"You win!  Score: {game.score}  —  press R to play again"
        elif not game.alive:
            message = f"Game over!  Score: {game.score}  —  press R to restart"
        elif self.paused:
            message = f"Paused  ·  Score: {game.score}  ·  Level: {game.level}"
        else:
            message = f"Score: {game.score}  ·  Level: {game.level}  ·  Length: {game.length}"
        self.status.config(text=message)

        canvas = self.canvas
        canvas.delete("all")

        # Subtle checkerboard so movement is easy to follow.
        for y in range(game.height):
            for x in range(game.width):
                if (x + y) % 2 == 0:
                    canvas.create_rectangle(
                        x * CELL, y * CELL, (x + 1) * CELL, (y + 1) * CELL,
                        fill="#243044", outline="",
                    )

        if game.food is not None:
            fx, fy = game.food.x * CELL, game.food.y * CELL
            canvas.create_oval(
                fx + 3, fy + 3, fx + CELL - 3, fy + CELL - 3,
                fill="#ef4444", outline="",
            )

        for index, segment in enumerate(game.snake):
            x, y = segment.x * CELL, segment.y * CELL
            canvas.create_rectangle(
                x + 1, y + 1, x + CELL - 1, y + CELL - 1,
                fill="#22c55e" if index == 0 else "#16a34a",
                outline="",
            )


def main(seed: int | None = None) -> None:
    root = tk.Tk()
    SnakeApp(root, seed=seed)
    root.mainloop()


if __name__ == "__main__":
    main()
