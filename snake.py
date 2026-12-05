"""A small terminal Snake game.

Usage:
    python snake.py            # play in the terminal
    python snake.py --demo     # run a short scripted demo (no keyboard needed)
    python snake.py --help     # show this help

Controls: arrow keys or WASD to move, Q to quit.
The game logic lives in the SnakeGame class so it can be tested without
a terminal (see test_snake.py).
"""

import contextlib
import os
import random
import sys
import time

# Directions as (dx, dy) vectors.
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

KEY_TO_DIRECTION = {
    "up": UP,
    "down": DOWN,
    "left": LEFT,
    "right": RIGHT,
}


class SnakeGame:
    """The pure game logic of Snake (no rendering or keyboard input)."""

    def __init__(self, width=20, height=12, rng=None):
        if width < 5 or height < 5:
            raise ValueError("The board must be at least 5x5.")
        self.width = width
        self.height = height
        self._rng = rng if rng is not None else random.Random()
        self.reset()

    def reset(self):
        """Put the snake in the middle of an empty board and place food."""
        cx, cy = self.width // 2, self.height // 2
        self.snake = [(cx, cy), (cx - 1, cy), (cx - 2, cy)]  # head first
        self.direction = RIGHT
        self._next_direction = RIGHT
        self.score = 0
        self.game_over = False
        self.food = self._place_food()

    def _place_food(self):
        """Put food on a random free cell, or None when the board is full."""
        free_cells = [
            (x, y)
            for x in range(self.width)
            for y in range(self.height)
            if (x, y) not in self.snake
        ]
        if not free_cells:
            return None
        return self._rng.choice(free_cells)

    def change_direction(self, direction):
        """Queue a new direction; moving straight back is ignored."""
        dx, dy = direction
        cur_dx, cur_dy = self.direction
        if (dx, dy) != (-cur_dx, -cur_dy):
            self._next_direction = (dx, dy)

    def step(self):
        """Advance the game by one tick."""
        if self.game_over:
            return
        self.direction = self._next_direction
        head_x, head_y = self.snake[0]
        new_head = (head_x + self.direction[0], head_y + self.direction[1])

        hit_wall = not (
            0 <= new_head[0] < self.width and 0 <= new_head[1] < self.height
        )
        # The tail cell frees up on this tick unless the snake eats.
        body = self.snake if new_head == self.food else self.snake[:-1]
        if hit_wall or new_head in body:
            self.game_over = True
            return

        self.snake.insert(0, new_head)
        if new_head == self.food:
            self.score += 1
            self.food = self._place_food()
        else:
            self.snake.pop()

    def render(self):
        """Return the current board as a string."""
        cells = {pos: "o" for pos in self.snake[1:]}
        cells[self.snake[0]] = "@"
        if self.food is not None:
            cells[self.food] = "*"
        border = "+" + "-" * self.width + "+"
        rows = [border]
        for y in range(self.height):
            row = "".join(cells.get((x, y), " ") for x in range(self.width))
            rows.append("|" + row + "|")
        rows.append(border)
        rows.append(f"Score: {self.score}")
        return "\n".join(rows)


if sys.platform == "win32":
    import msvcrt

    _WINDOWS_ARROWS = {"H": "up", "P": "down", "K": "left", "M": "right"}
    _LETTERS = {"w": "up", "s": "down", "a": "left", "d": "right"}

    def read_key():
        """Return the pressed key ('up', 'down', 'left', 'right', 'quit')
        or None if no key was pressed (non-blocking)."""
        if not msvcrt.kbhit():
            return None
        ch = msvcrt.getwch()
        if ch in ("\x00", "\xe0"):  # arrow keys send a two-byte code
            return _WINDOWS_ARROWS.get(msvcrt.getwch())
        ch = ch.lower()
        if ch == "q":
            return "quit"
        return _LETTERS.get(ch)

else:
    import select

    _UNIX_KEYS = {
        "\x1b[A": "up",
        "\x1b[B": "down",
        "\x1b[C": "right",
        "\x1b[D": "left",
        "w": "up",
        "s": "down",
        "a": "left",
        "d": "right",
    }

    def read_key():
        """Return the pressed key ('up', 'down', 'left', 'right', 'quit')
        or None if no key was pressed (non-blocking)."""
        if not select.select([sys.stdin], [], [], 0)[0]:
            return None
        ch = sys.stdin.read(1)
        if ch == "\x1b":  # arrow keys are escape sequences
            ch += sys.stdin.read(2)
        if ch == "q":
            return "quit"
        return _UNIX_KEYS.get(ch)


@contextlib.contextmanager
def _raw_terminal():
    """Put the terminal in cbreak mode so keys arrive without Enter.

    No-op on Windows, where msvcrt reads keys directly.
    """
    if sys.platform == "win32":
        yield
        return
    import termios
    import tty

    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setcbreak(fd)
        yield
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)


def _clear_screen():
    os.system("cls" if os.name == "nt" else "clear")


def play(width=20, height=12, tick=0.15):
    """Run the interactive game loop and return the final score."""
    game = SnakeGame(width, height)
    with _raw_terminal():
        _clear_screen()
        print(game.render())
        while not game.game_over:
            key = read_key()
            if key == "quit":
                break
            if key in KEY_TO_DIRECTION:
                game.change_direction(KEY_TO_DIRECTION[key])
            game.step()
            _clear_screen()
            print(game.render())
            time.sleep(tick)
    print(f"Game over! Final score: {game.score}")
    return game.score


# Moves for the scripted demo game (down, down, left, left, ...).
DEMO_MOVES = ["down", "down", "left", "left", "up", "right", "right", "right"]


def demo():
    """Play a short scripted game and print every frame.

    Useful to check that the game works without a keyboard, e.g. in CI.
    """
    game = SnakeGame(rng=random.Random(9))
    print(game.render())
    for move in DEMO_MOVES:
        game.change_direction(KEY_TO_DIRECTION[move])
        game.step()
        print()
        print(game.render())
        if game.game_over:
            break
    print(f"\nDemo finished - final score: {game.score}")
    return 0


def main(argv):
    args = argv[1:]
    if any(a in ("-h", "--help") for a in args):
        print(__doc__)
        return 0
    if args == ["--demo"]:
        return demo()
    if args:
        print("Error: unknown arguments: " + " ".join(args))
        print(__doc__)
        return 1
    play()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
