"""A small snake game.

Usage:
    python snake.py            # interactive game (arrow keys to move, 'q' to quit)
    python snake.py --demo     # non-interactive demo, prints the final board

The interactive mode needs the 'curses' module (on Windows install it with:
pip install windows-curses). The game logic itself is pure Python and fully
testable without a terminal.
"""

import random
import sys
from collections import deque

# Directions as (dx, dy) offsets on the board.
UP = (0, -1)
DOWN = (0, 1)
LEFT = (-1, 0)
RIGHT = (1, 0)

ALL_DIRECTIONS = (UP, DOWN, LEFT, RIGHT)


class SnakeGame:
    """The state and rules of a snake game, independent of any UI."""

    def __init__(self, width=20, height=15, rng=None):
        if width < 5 or height < 5:
            raise ValueError("Board must be at least 5x5.")
        self.width = width
        self.height = height
        self._rng = rng if rng is not None else random.Random()
        self.reset()

    def reset(self):
        """Put the snake back in the middle of an empty board."""
        cx, cy = self.width // 2, self.height // 2
        self.snake = deque([(cx, cy), (cx - 1, cy), (cx - 2, cy)])
        self.direction = RIGHT
        self._pending_direction = RIGHT
        self.score = 0
        self.game_over = False
        self.food = None
        self.place_food()

    def place_food(self):
        """Put food on a random free cell (or None if the board is full)."""
        occupied = set(self.snake)
        free = [
            (x, y)
            for x in range(self.width)
            for y in range(self.height)
            if (x, y) not in occupied
        ]
        self.food = self._rng.choice(free) if free else None

    def change_direction(self, new_direction):
        """Queue a new direction; reversing straight into the neck is ignored."""
        if (new_direction[0] == -self.direction[0]
                and new_direction[1] == -self.direction[1]):
            return
        self._pending_direction = new_direction

    def step(self):
        """Advance the game by one tick."""
        if self.game_over:
            return

        self.direction = self._pending_direction
        head_x, head_y = self.snake[0]
        dx, dy = self.direction
        new_head = (head_x + dx, head_y + dy)

        # Hitting a wall ends the game.
        if not (0 <= new_head[0] < self.width and 0 <= new_head[1] < self.height):
            self.game_over = True
            return

        eating = new_head == self.food
        # When not eating, the tail moves away this tick, so it cannot collide.
        body = list(self.snake) if eating else list(self.snake)[:-1]
        if new_head in body:
            self.game_over = True
            return

        self.snake.appendleft(new_head)
        if eating:
            self.score += 1
            self.place_food()
        else:
            self.snake.pop()

    def render(self):
        """Return an ASCII picture of the board with the score."""
        grid = [["." for _ in range(self.width)] for _ in range(self.height)]
        for x, y in self.snake:
            grid[y][x] = "o"
        head_x, head_y = self.snake[0]
        grid[head_y][head_x] = "@"
        if self.food is not None:
            food_x, food_y = self.food
            grid[food_y][food_x] = "*"
        border = "+" + "-" * self.width + "+"
        lines = [border]
        lines.extend("|" + "".join(row) + "|" for row in grid)
        lines.append(border)
        lines.append("Score: {0}".format(self.score))
        return "\n".join(lines)


def choose_direction(game):
    """A tiny greedy AI: pick a safe step that gets closer to the food."""
    head_x, head_y = game.snake[0]
    body = set(list(game.snake)[:-1])
    candidates = []
    for direction in ALL_DIRECTIONS:
        # Never reverse straight into the neck.
        if (direction[0] == -game.direction[0]
                and direction[1] == -game.direction[1]):
            continue
        nx, ny = head_x + direction[0], head_y + direction[1]
        if not (0 <= nx < game.width and 0 <= ny < game.height):
            continue
        if (nx, ny) in body:
            continue
        if game.food is not None:
            distance = abs(nx - game.food[0]) + abs(ny - game.food[1])
        else:
            distance = 0
        candidates.append((distance, direction))
    if not candidates:
        return game.direction
    candidates.sort(key=lambda item: item[0])
    return candidates[0][1]


def demo(width=20, height=12, max_steps=300, seed=None):
    """Play a non-interactive game with the built-in AI and print the result."""
    game = SnakeGame(width, height, rng=random.Random(seed))
    for _ in range(max_steps):
        if game.game_over:
            break
        game.change_direction(choose_direction(game))
        game.step()
    print(game.render())
    if game.game_over:
        print("Game over!")
    else:
        print("Demo finished after {0} steps.".format(max_steps))
    return game


def run_curses(stdscr):  # pragma: no cover - needs a real terminal
    """Interactive game loop: arrow keys to move, 'q' to quit."""
    import curses

    curses.curs_set(0)
    stdscr.nodelay(True)
    key_map = {
        curses.KEY_UP: UP,
        curses.KEY_DOWN: DOWN,
        curses.KEY_LEFT: LEFT,
        curses.KEY_RIGHT: RIGHT,
    }
    game = SnakeGame()
    while True:
        key = stdscr.getch()
        if key in (ord("q"), ord("Q")):
            break
        if key in key_map:
            game.change_direction(key_map[key])
        game.step()
        stdscr.erase()
        try:
            stdscr.addstr(0, 0, game.render())
            if game.game_over:
                stdscr.addstr(game.height + 3, 0, "Game over! Press 'q' to quit.")
        except curses.error:
            pass  # Terminal window is too small to draw everything.
        stdscr.refresh()
        curses.napms(120)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if "--demo" in argv:
        demo()
        return 0
    try:
        import curses  # noqa: F401
    except ImportError:
        print("The 'curses' module is not available on this system.")
        print("On Windows install it with: pip install windows-curses")
        print("Or try the non-interactive demo: python snake.py --demo")
        return 1
    curses.wrapper(run_curses)
    return 0


if __name__ == "__main__":
    sys.exit(main())
