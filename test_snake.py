"""Tests for snake.py"""

from collections import deque

import pytest

import snake
from snake import DOWN, LEFT, RIGHT, UP, SnakeGame


def test_initial_state():
    game = SnakeGame(20, 15)
    assert len(game.snake) == 3
    assert game.direction == RIGHT
    assert game.score == 0
    assert not game.game_over
    assert game.food is not None
    assert game.food not in game.snake


def test_board_too_small_raises():
    with pytest.raises(ValueError):
        SnakeGame(3, 3)


def test_snake_moves_forward():
    game = SnakeGame(20, 15)
    game.food = (0, 0)  # keep food far away so the snake does not eat
    head_x, head_y = game.snake[0]
    game.step()
    assert game.snake[0] == (head_x + 1, head_y)
    assert len(game.snake) == 3  # length stays the same when not eating


def test_change_direction():
    game = SnakeGame()
    game.change_direction(UP)
    game.step()
    assert game.direction == UP


def test_cannot_reverse_direction():
    game = SnakeGame()  # moving RIGHT
    game.change_direction(LEFT)  # straight back - must be ignored
    game.step()
    assert game.direction == RIGHT


def test_eating_food_grows_snake_and_scores():
    game = SnakeGame(20, 15)
    head_x, head_y = game.snake[0]
    game.food = (head_x + 1, head_y)
    game.step()
    assert game.score == 1
    assert len(game.snake) == 4
    assert game.food is not None
    assert game.food not in game.snake


def test_wall_collision_ends_game():
    game = SnakeGame(10, 10)
    for _ in range(20):  # far more than needed to reach the right wall
        game.step()
    assert game.game_over


def test_self_collision_ends_game():
    game = SnakeGame(10, 10)
    # Snake bent into a "U" so moving RIGHT bites into its own body.
    game.snake = deque([(3, 3), (3, 4), (4, 4), (4, 3), (5, 3), (5, 2)])
    game.food = (9, 9)  # out of the way
    game.step()  # head moves onto (4, 3), which is body
    assert game.game_over


def test_step_after_game_over_changes_nothing():
    game = SnakeGame(10, 10)
    for _ in range(20):
        game.step()
    assert game.game_over
    snapshot = list(game.snake)
    game.step()
    assert list(game.snake) == snapshot


def test_food_never_spawns_on_snake():
    game = SnakeGame(6, 6)
    for _ in range(100):
        game.place_food()
        assert game.food not in game.snake


def test_render_dimensions():
    game = SnakeGame(10, 8)
    lines = game.render().splitlines()
    # top border + 8 board rows + bottom border + score line
    assert len(lines) == 8 + 3
    assert lines[0] == "+" + "-" * 10 + "+"
    assert lines[-1].startswith("Score: ")


def test_choose_direction_avoids_reversal():
    game = SnakeGame(10, 10)
    chosen = snake.choose_direction(game)
    assert chosen != LEFT  # must never pick the reverse of RIGHT


def test_demo_runs_without_errors():
    game = snake.demo(seed=42, max_steps=50)
    assert len(game.snake) >= 3
    assert game.score >= 0
