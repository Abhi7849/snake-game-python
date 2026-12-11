"""Pure Snake game logic — no GUI, no third-party dependencies.

This module is deliberately display-free so the rules can be unit-tested
headlessly (no window, no terminal) and reused by any front end
(tkinter, curses, or your own).

Coordinates: ``Point(x, y)`` with ``(0, 0)`` at the top-left.
``x`` grows to the right, ``y`` grows downwards.
"""

from __future__ import annotations

import random
from dataclasses import dataclass
from enum import Enum


@dataclass(frozen=True)
class Point:
    """One cell on the board."""

    x: int
    y: int

    def moved(self, direction: "Direction") -> "Point":
        dx, dy = direction.delta
        return Point(self.x + dx, self.y + dy)


class Direction(Enum):
    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

    @property
    def delta(self) -> tuple[int, int]:
        return self.value

    @property
    def opposite(self) -> "Direction":
        return _OPPOSITES[self]


_OPPOSITES = {
    Direction.UP: Direction.DOWN,
    Direction.DOWN: Direction.UP,
    Direction.LEFT: Direction.RIGHT,
    Direction.RIGHT: Direction.LEFT,
}

POINTS_PER_FOOD = 10


class SnakeGame:
    """One game of Snake on a ``width`` x ``height`` grid.

    Args:
        width: Board width in cells (at least 5).
        height: Board height in cells (at least 5).
        seed: Seed for food placement. The same seed always produces the
            same sequence of food positions, which makes games (and tests)
            reproducible. ``None`` means random each run.
        initial_length: Starting snake length (at least 1, must fit).

    Attributes:
        snake: List of :class:`Point`, head first.
        food: Current food cell, or ``None`` when the board is full.
        score: Points so far (10 per food eaten).
        alive: ``False`` after hitting a wall or the snake itself.
        won: ``True`` when the snake fills the whole board.
        foods_eaten: How many food items have been eaten.
    """

    def __init__(
        self,
        width: int = 20,
        height: int = 20,
        seed: int | None = None,
        initial_length: int = 3,
    ) -> None:
        if width < 5 or height < 5:
            raise ValueError("board must be at least 5x5")
        if initial_length < 1:
            raise ValueError("initial_length must be at least 1")
        if initial_length > width // 2 + 1:
            raise ValueError("initial_length does not fit on the board")
        self.width = width
        self.height = height
        self.initial_length = initial_length
        self._seed = seed
        self._rng = random.Random(seed)
        self._setup()

    # -- setup / restart -------------------------------------------------

    def _setup(self) -> None:
        centre_x, centre_y = self.width // 2, self.height // 2
        # Head at the centre, body trailing to the left, facing right.
        self.snake: list[Point] = [
            Point(centre_x - i, centre_y) for i in range(self.initial_length)
        ]
        self.direction = Direction.RIGHT
        self._pending_direction = Direction.RIGHT
        self.score = 0
        self.foods_eaten = 0
        self.alive = True
        self.won = False
        self.food: Point | None = None
        self._spawn_food()

    def reset(self, seed: int | None = None) -> None:
        """Restart the game. Pass a seed to replay a known food sequence."""
        if seed is not None:
            self._seed = seed
        self._rng = random.Random(self._seed)
        self._setup()

    # -- food ------------------------------------------------------------

    def _empty_cells(self) -> list[Point]:
        occupied = set(self.snake)
        return [
            Point(x, y)
            for y in range(self.height)
            for x in range(self.width)
            if Point(x, y) not in occupied
        ]

    def _spawn_food(self) -> None:
        empty = self._empty_cells()
        if not empty:
            self.food = None
            self.won = True
            return
        self.food = self._rng.choice(empty)

    # -- gameplay --------------------------------------------------------

    @property
    def head(self) -> Point:
        return self.snake[0]

    @property
    def length(self) -> int:
        return len(self.snake)

    @property
    def level(self) -> int:
        """Difficulty level: goes up every 5 foods (front ends speed up)."""
        return 1 + self.foods_eaten // 5

    @property
    def game_over(self) -> bool:
        return not self.alive or self.won

    def set_direction(self, direction: Direction) -> bool:
        """Queue a turn for the next step.

        Reversing straight into your own neck is ignored (it would be an
        instant, unfair death). Returns ``True`` if the turn was accepted.
        """
        if direction is self.direction.opposite and self.length > 1:
            return False
        self._pending_direction = direction
        return True

    def step(self) -> bool:
        """Advance the game by one tick.

        Returns ``True`` while the snake is still alive and playing.
        Calling ``step()`` after game over does nothing.
        """
        if self.game_over:
            return False

        self.direction = self._pending_direction
        new_head = self.head.moved(self.direction)

        # Wall collision.
        if not (0 <= new_head.x < self.width and 0 <= new_head.y < self.height):
            self.alive = False
            return False

        eating = new_head == self.food

        # Self collision. When not eating, the tail cell is about to be
        # vacated, so moving into it is legal.
        body_to_check = self.snake if eating else self.snake[:-1]
        if new_head in body_to_check:
            self.alive = False
            return False

        self.snake.insert(0, new_head)
        if eating:
            self.score += POINTS_PER_FOOD
            self.foods_eaten += 1
            self._spawn_food()  # sets won=True if the board is now full
        else:
            self.snake.pop()

        return not self.game_over

    # -- helpers for demos / debugging -----------------------------------

    def render_ascii(self) -> str:
        """Return the board as text: ``@`` head, ``o`` body, ``*`` food."""
        body = set(self.snake[1:])
        rows = []
        for y in range(self.height):
            row = []
            for x in range(self.width):
                cell = Point(x, y)
                if cell == self.head:
                    row.append("@")
                elif cell in body:
                    row.append("o")
                elif cell == self.food:
                    row.append("*")
                else:
                    row.append(".")
            rows.append("".join(row))
        return "\n".join(rows)
