"""A small hangman game.

Usage:
    python hangman.py              # play interactively with a random word
    python hangman.py python       # play interactively with a specific word
"""

import random
import string
import sys

WORDS = [
    "python",
    "hangman",
    "computer",
    "keyboard",
    "developer",
    "programming",
    "elephant",
    "guitar",
    "rainbow",
    "spaceship",
]

MAX_WRONG_GUESSES = 6

HANGMAN_STAGES = [
    """
       ------
       |    |
       |
       |
       |
       |
    =========
    """,
    """
       ------
       |    |
       |    O
       |
       |
       |
    =========
    """,
    """
       ------
       |    |
       |    O
       |    |
       |
       |
    =========
    """,
    """
       ------
       |    |
       |    O
       |   /|
       |
       |
    =========
    """,
    """
       ------
       |    |
       |    O
       |   /|\\
       |
       |
    =========
    """,
    """
       ------
       |    |
       |    O
       |   /|\\
       |   /
       |
    =========
    """,
    """
       ------
       |    |
       |    O
       |   /|\\
       |   / \\
       |
    =========
    """,
]


class HangmanGame:
    """Game logic for a single round of hangman."""

    def __init__(self, word, max_wrong_guesses=MAX_WRONG_GUESSES):
        if not word or not word.isalpha():
            raise ValueError("Word must be a non-empty string of letters.")
        self.word = word.lower()
        self.max_wrong_guesses = max_wrong_guesses
        self.guessed_letters = set()
        self.wrong_guesses = 0

    def guess(self, letter):
        """Guess a single letter.

        Returns True if the letter is in the word, False otherwise.
        Raises ValueError for anything that is not a single new letter.
        """
        letter = letter.lower()
        if len(letter) != 1 or letter not in string.ascii_lowercase:
            raise ValueError("Please guess a single letter (a-z).")
        if letter in self.guessed_letters:
            raise ValueError("You already guessed that letter.")
        self.guessed_letters.add(letter)
        if letter not in self.word:
            self.wrong_guesses += 1
            return False
        return True

    @property
    def masked_word(self):
        """The word with unguessed letters replaced by underscores."""
        return " ".join(
            letter if letter in self.guessed_letters else "_"
            for letter in self.word
        )

    @property
    def is_won(self):
        return all(letter in self.guessed_letters for letter in self.word)

    @property
    def is_lost(self):
        return self.wrong_guesses >= self.max_wrong_guesses

    @property
    def is_over(self):
        return self.is_won or self.is_lost

    @property
    def wrong_letters(self):
        """Letters that were guessed but are not in the word, sorted."""
        return sorted(
            letter for letter in self.guessed_letters if letter not in self.word
        )

    def draw(self):
        """Return the current ASCII art of the gallows."""
        return HANGMAN_STAGES[self.wrong_guesses]


def play(word=None):
    """Play one interactive round of hangman."""
    if word is None:
        word = random.choice(WORDS)
    game = HangmanGame(word)

    print("Welcome to Hangman!")
    print(f"I picked a word with {len(game.word)} letters. You get "
          f"{game.max_wrong_guesses} wrong guesses.")

    while not game.is_over:
        print(game.draw())
        print("Word:", game.masked_word)
        if game.wrong_letters:
            print("Wrong guesses:", ", ".join(game.wrong_letters))
        try:
            guess = input("Guess a letter: ").strip()
            game.guess(guess)
        except ValueError as exc:
            print(exc)

    print(game.draw())
    if game.is_won:
        print(f"You won! The word was '{game.word}'.")
        return 0
    print(f"You lost! The word was '{game.word}'.")
    return 1


def main(argv):
    word = argv[1] if len(argv) > 1 else None
    return play(word)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
