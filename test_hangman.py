"""Tests for hangman.py"""

import pytest

from hangman import HANGMAN_STAGES, MAX_WRONG_GUESSES, HangmanGame


def test_correct_guess_returns_true():
    game = HangmanGame("python")
    assert game.guess("p") is True
    assert game.wrong_guesses == 0


def test_wrong_guess_returns_false_and_counts():
    game = HangmanGame("python")
    assert game.guess("z") is False
    assert game.wrong_guesses == 1
    assert game.wrong_letters == ["z"]


def test_masked_word_hides_unguessed_letters():
    game = HangmanGame("cat")
    assert game.masked_word == "_ _ _"
    game.guess("c")
    game.guess("t")
    assert game.masked_word == "c _ t"


def test_repeated_letter_guess_reveals_all_occurrences():
    game = HangmanGame("banana")
    game.guess("a")
    assert game.masked_word == "_ a _ a _ a"


def test_winning_the_game():
    game = HangmanGame("cat")
    game.guess("c")
    game.guess("a")
    game.guess("t")
    assert game.is_won
    assert game.is_over
    assert not game.is_lost


def test_losing_the_game():
    game = HangmanGame("cat")
    for letter in "xyzwvu":  # 6 wrong guesses in a row
        game.guess(letter)
    assert game.wrong_guesses == MAX_WRONG_GUESSES
    assert game.is_lost
    assert game.is_over
    assert not game.is_won


def test_duplicate_guess_raises_value_error():
    game = HangmanGame("cat")
    game.guess("c")
    with pytest.raises(ValueError):
        game.guess("c")


def test_invalid_input_raises_value_error():
    game = HangmanGame("cat")
    for bad in ["", "ab", "1", "!"]:
        with pytest.raises(ValueError):
            game.guess(bad)


def test_uppercase_guess_is_accepted():
    game = HangmanGame("cat")
    assert game.guess("C") is True


def test_invalid_word_raises_value_error():
    with pytest.raises(ValueError):
        HangmanGame("")
    with pytest.raises(ValueError):
        HangmanGame("abc123")


def test_draw_matches_wrong_guesses():
    game = HangmanGame("cat")
    assert game.draw() == HANGMAN_STAGES[0]
    game.guess("z")
    assert game.draw() == HANGMAN_STAGES[1]
    assert len(HANGMAN_STAGES) == MAX_WRONG_GUESSES + 1
