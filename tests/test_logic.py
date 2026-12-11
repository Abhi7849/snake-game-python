"""Headless tests for the Snake logic — run with unittest (no pytest needed).

    python3 -m unittest discover -s tests -v
"""

import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from snake_game.logic import Direction, Point, SnakeGame  # noqa: E402


class TestSetup(unittest.TestCase):
    def test_starts_centred_facing_right(self):
        game = SnakeGame(width=20, height=20, seed=1)
        self.assertEqual(game.head, Point(10, 10))
        self.assertEqual(game.length, 3)
        self.assertEqual(game.direction, Direction.RIGHT)
        self.assertEqual(game.score, 0)
        self.assertTrue(game.alive)
        self.assertFalse(game.game_over)

    def test_food_is_on_board_and_not_on_snake(self):
        for seed in range(50):
            game = SnakeGame(seed=seed)
            self.assertIsNotNone(game.food)
            self.assertNotIn(game.food, game.snake)
            self.assertTrue(0 <= game.food.x < game.width)
            self.assertTrue(0 <= game.food.y < game.height)

    def test_rejects_tiny_board_and_bad_length(self):
        with self.assertRaises(ValueError):
            SnakeGame(width=4, height=20)
        with self.assertRaises(ValueError):
            SnakeGame(initial_length=0)
        with self.assertRaises(ValueError):
            SnakeGame(width=5, height=5, initial_length=10)


class TestMovement(unittest.TestCase):
    def test_step_moves_head_and_keeps_length(self):
        game = SnakeGame(seed=1)
        game.food = Point(0, 0)  # keep food out of the way
        self.assertTrue(game.step())
        self.assertEqual(game.head, Point(11, 10))
        self.assertEqual(game.length, 3)
        self.assertEqual(game.score, 0)

    def test_turning(self):
        game = SnakeGame(seed=1)
        game.food = Point(0, 0)
        self.assertTrue(game.set_direction(Direction.UP))
        game.step()
        self.assertEqual(game.head, Point(10, 9))

    def test_reverse_turn_is_ignored(self):
        game = SnakeGame(seed=1)
        game.food = Point(0, 0)
        self.assertFalse(game.set_direction(Direction.LEFT))
        game.step()
        self.assertEqual(game.head, Point(11, 10))  # still moving right
        self.assertTrue(game.alive)

    def test_wall_collision_ends_game(self):
        game = SnakeGame(width=6, height=6, seed=1)
        game.food = Point(0, 0)
        # Head starts at x=3; three steps right hits the wall.
        game.step()
        game.step()
        self.assertTrue(game.alive)
        self.assertFalse(game.step())
        self.assertFalse(game.alive)
        self.assertTrue(game.game_over)

    def test_step_after_game_over_is_noop(self):
        game = SnakeGame(width=6, height=6, seed=1)
        game.food = Point(0, 0)
        for _ in range(3):
            game.step()
        snake_before = list(game.snake)
        self.assertFalse(game.step())
        self.assertEqual(game.snake, snake_before)


class TestEatingAndGrowth(unittest.TestCase):
    def test_eating_grows_and_scores(self):
        game = SnakeGame(seed=1)
        game.food = Point(11, 10)  # directly ahead of the head
        game.step()
        self.assertEqual(game.length, 4)
        self.assertEqual(game.score, 10)
        self.assertEqual(game.foods_eaten, 1)
        self.assertNotIn(game.food, game.snake)  # new food spawned safely

    def test_level_rises_every_five_foods(self):
        game = SnakeGame(seed=1)
        self.assertEqual(game.level, 1)
        game.foods_eaten = 5
        self.assertEqual(game.level, 2)
        game.foods_eaten = 12
        self.assertEqual(game.level, 3)


class TestSelfCollision(unittest.TestCase):
    def test_biting_own_body_ends_game(self):
        game = SnakeGame(width=10, height=10, seed=1, initial_length=5)
        game.food = Point(0, 0)
        # Curl into a U: up, left, down — the head lands on the body.
        for direction in (Direction.UP, Direction.LEFT, Direction.DOWN):
            game.set_direction(direction)
            game.step()
        self.assertFalse(game.alive)

    def test_moving_into_vacating_tail_is_allowed(self):
        game = SnakeGame(width=10, height=10, seed=1, initial_length=4)
        game.food = Point(0, 0)
        # Up, left, down: head enters the cell the tail just left.
        for direction in (Direction.UP, Direction.LEFT, Direction.DOWN):
            game.set_direction(direction)
            self.assertTrue(game.step())
        self.assertTrue(game.alive)


class TestDeterminismAndRestart(unittest.TestCase):
    def test_same_seed_same_food_sequence(self):
        foods_a, foods_b = [], []
        for foods in (foods_a, foods_b):
            game = SnakeGame(seed=42)
            for _ in range(10):
                foods.append(game.food)
                game.food = Point(game.head.x + 1, game.head.y)
                game.step()  # eat, forcing the next spawn
                if game.game_over:
                    break
        self.assertEqual(foods_a, foods_b)
        self.assertGreater(len(set(foods_a)), 1)  # food actually moves around

    def test_reset_restores_start_and_replays_seed(self):
        game = SnakeGame(seed=7)
        first_food = game.food
        game.food = Point(0, 0)
        game.step()
        game.step()
        game.reset()
        self.assertEqual(game.score, 0)
        self.assertEqual(game.length, 3)
        self.assertEqual(game.head, Point(10, 10))
        self.assertTrue(game.alive)
        self.assertEqual(game.food, first_food)  # same seed, same first food

    def test_reset_with_new_seed(self):
        game = SnakeGame(seed=7)
        game.reset(seed=99)
        self.assertEqual(game.food, SnakeGame(seed=99).food)


class TestRender(unittest.TestCase):
    def test_ascii_board_shape_and_symbols(self):
        game = SnakeGame(width=8, height=6, seed=3)
        lines = game.render_ascii().splitlines()
        self.assertEqual(len(lines), 6)
        self.assertTrue(all(len(line) == 8 for line in lines))
        board = "\n".join(lines)
        self.assertEqual(board.count("@"), 1)   # one head
        self.assertEqual(board.count("o"), 2)   # two body segments
        self.assertEqual(board.count("*"), 1)   # one food


if __name__ == "__main__":
    unittest.main()
