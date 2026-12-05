"""Tests for snake.py"""

import contextlib
import os
import random
import subprocess
import sys
import types

import pytest

import snake
from snake import DOWN, LEFT, RIGHT, SnakeGame, main


def make_game(**kwargs):
    """Create a game with a seeded RNG so the tests are deterministic."""
    kwargs.setdefault("rng", random.Random(1))
    return SnakeGame(**kwargs)


def test_initial_state():
    game = make_game()
    assert len(game.snake) == 3
    assert game.direction == RIGHT
    assert game.score == 0
    assert not game.game_over
    assert game.food is not None
    assert game.food not in game.snake


def test_board_must_be_big_enough():
    with pytest.raises(ValueError):
        SnakeGame(width=4, height=10)


def test_snake_moves_forward_by_default():
    game = make_game()
    head_before = game.snake[0]
    length_before = len(game.snake)
    game.step()
    assert game.snake[0] == (head_before[0] + 1, head_before[1])
    assert len(game.snake) == length_before  # moving does not grow the snake


def test_change_direction():
    game = make_game()
    game.change_direction(DOWN)
    game.step()
    assert game.direction == DOWN


def test_cannot_reverse_into_itself():
    game = make_game()
    game.change_direction(LEFT)  # the snake moves right, so this is ignored
    game.step()
    assert game.direction == RIGHT
    assert not game.game_over


def test_eating_food_grows_snake_and_scores():
    game = make_game()
    head_x, head_y = game.snake[0]
    game.food = (head_x + 1, head_y)  # put food right in front of the head
    length_before = len(game.snake)
    game.step()
    assert game.score == 1
    assert len(game.snake) == length_before + 1
    assert game.food is not None and game.food not in game.snake


def test_hitting_wall_ends_game():
    game = make_game(width=5, height=5)
    for _ in range(10):  # moving right, must hit the wall eventually
        game.step()
    assert game.game_over


def test_hitting_own_body_ends_game():
    game = make_game()
    # Head at (5, 5) moving right, with a body segment at (6, 5).
    game.snake = [(5, 5), (5, 6), (6, 6), (6, 5), (6, 4), (5, 4), (4, 4)]
    game.food = (0, 0)
    game.step()
    assert game.game_over


def test_can_move_into_cell_freed_by_tail():
    game = make_game()
    # Head at (4, 5) moving right into the tail cell (5, 5), which is
    # freed on the same tick, so this is a legal move.
    game.snake = [(4, 5), (4, 6), (5, 6), (5, 5)]
    game.food = (0, 0)
    game.step()
    assert not game.game_over
    assert game.snake[0] == (5, 5)
    assert len(game.snake) == 4


def test_step_after_game_over_does_nothing():
    game = make_game(width=5, height=5)
    for _ in range(10):
        game.step()
    assert game.game_over
    snake_after_death = list(game.snake)
    game.step()
    assert game.snake == snake_after_death


def test_food_is_none_when_board_is_full():
    game = make_game(width=5, height=5)
    game.snake = [(x, y) for y in range(5) for x in range(5)]
    game.food = game._place_food()
    assert game.food is None
    board = game.render()  # rendering must still work without food
    assert "*" not in board


def test_render_contains_snake_food_and_score():
    game = make_game()
    board = game.render()
    assert "@" in board
    assert "o" in board
    assert "*" in board
    assert "Score: 0" in board
    lines = board.splitlines()
    assert len(lines) == game.height + 3  # two borders + score line
    assert all(len(line) == game.width + 2 for line in lines[:-1])


def test_reset_after_game_over():
    game = make_game(width=5, height=5)
    for _ in range(10):
        game.step()
    assert game.game_over
    game.reset()
    assert not game.game_over
    assert game.score == 0
    assert len(game.snake) == 3


def test_main_demo_mode(capsys):
    assert main(["snake.py", "--demo"]) == 0
    out = capsys.readouterr().out
    assert "Demo finished" in out
    assert "Score:" in out


def test_main_help(capsys):
    assert main(["snake.py", "--help"]) == 0
    assert "Usage:" in capsys.readouterr().out


def test_main_unknown_argument(capsys):
    assert main(["snake.py", "--bogus"]) == 1
    assert "unknown arguments" in capsys.readouterr().out


def test_demo_runs_as_script():
    """Regression test for issue #18: `python snake.py --demo` crashed
    immediately with NameError because snake.py used sys/random/time
    without importing them."""
    script = os.path.join(os.path.dirname(os.path.abspath(__file__)), "snake.py")
    result = subprocess.run(
        [sys.executable, script, "--demo"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    assert "Demo finished" in result.stdout


def test_play_runs_headless_until_game_over(monkeypatch, capsys):
    """Regression test for issue #18: play() uses time.sleep, which was
    never imported, so an interactive game would crash on the first tick.

    The keyboard, screen clearing and terminal handling are stubbed out so
    the loop runs headless; the snake just moves right into the wall.
    """
    fake_time = types.SimpleNamespace(sleep=lambda _seconds: None)
    monkeypatch.setattr(snake, "read_key", lambda: None)
    monkeypatch.setattr(snake, "_clear_screen", lambda: None)
    monkeypatch.setattr(snake, "_raw_terminal", contextlib.nullcontext)
    monkeypatch.setattr(snake, "time", fake_time)  # fails if not imported
    score = snake.play(width=5, height=5, tick=0)
    assert isinstance(score, int)
    assert "Game over! Final score:" in capsys.readouterr().out
