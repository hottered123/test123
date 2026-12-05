"""Tests for sum_three_numbers.py"""

from sum_three_numbers import main, sum_three_numbers


def test_sum_positive_numbers():
    assert sum_three_numbers(2, 3, 4) == 9


def test_sum_negative_and_positive():
    assert sum_three_numbers(-1.5, 4.5, 2.0) == 5.0


def test_sum_with_zero():
    assert sum_three_numbers(0, 0, 0) == 0


def test_main_with_arguments(capsys):
    assert main(["sum_three_numbers.py", "1", "2", "3"]) == 0
    assert capsys.readouterr().out.strip() == "6.0"


def test_main_with_invalid_argument(capsys):
    assert main(["sum_three_numbers.py", "1", "x", "3"]) == 1
    assert "must be numbers" in capsys.readouterr().out


def test_main_prompts_for_input(monkeypatch, capsys):
    inputs = iter(["1", "2", "3"])
    monkeypatch.setattr("builtins.input", lambda prompt: next(inputs))
    assert main(["sum_three_numbers.py"]) == 0
    assert capsys.readouterr().out.strip() == "6.0"
