"""Tests for sum_numbers.py"""

from sum_numbers import main, sum_two_numbers


def test_sum_positive_numbers():
    assert sum_two_numbers(2, 3) == 5


def test_sum_negative_and_positive():
    assert sum_two_numbers(-1.5, 4.5) == 3.0


def test_sum_with_zero():
    assert sum_two_numbers(0, 0) == 0


def test_main_with_two_number_args(capsys):
    assert main(["sum_numbers.py", "2", "3"]) == 0
    assert capsys.readouterr().out.strip() == "5.0"


def test_main_with_non_numeric_arg(capsys):
    assert main(["sum_numbers.py", "2", "abc"]) == 1
    assert "must be numbers" in capsys.readouterr().out


def test_main_with_one_arg_is_usage_error(capsys):
    # Previously a single argument was silently ignored and the script
    # prompted for input instead.
    assert main(["sum_numbers.py", "7"]) == 1
    assert "Usage" in capsys.readouterr().out


def test_main_with_three_args_is_usage_error(capsys):
    # Previously the extra arguments were silently ignored and the
    # script prompted for input instead.
    assert main(["sum_numbers.py", "1", "2", "3"]) == 1
    assert "Usage" in capsys.readouterr().out


def test_main_prompts_when_no_args(monkeypatch, capsys):
    inputs = iter(["2", "3"])
    monkeypatch.setattr("builtins.input", lambda prompt="": next(inputs))
    assert main(["sum_numbers.py"]) == 0
    assert capsys.readouterr().out.strip() == "5.0"


def test_main_invalid_prompt_input(monkeypatch, capsys):
    monkeypatch.setattr("builtins.input", lambda prompt="": "abc")
    assert main(["sum_numbers.py"]) == 1
    assert "must be numbers" in capsys.readouterr().out


def test_main_eof_during_prompt(monkeypatch, capsys):
    # Previously an EOFError escaped and crashed the script with a
    # traceback when stdin was closed.
    def raise_eof(prompt=""):
        raise EOFError

    monkeypatch.setattr("builtins.input", raise_eof)
    assert main(["sum_numbers.py"]) == 1
    assert "no input" in capsys.readouterr().out
