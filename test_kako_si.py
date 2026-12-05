"""Tests for kako_si.py"""

from kako_si import REPLY, REPLY_ENGLISH, answer, main


def test_answer_default_is_serbian():
    assert answer() == REPLY
    assert "Dobro sam" in answer()


def test_answer_english():
    assert answer("en") == REPLY_ENGLISH
    assert "How are you" in answer("en")


def test_main_default_prints_reply(capsys):
    assert main(["kako_si.py"]) == 0
    assert REPLY in capsys.readouterr().out


def test_main_english_flag(capsys):
    assert main(["kako_si.py", "--english"]) == 0
    assert REPLY_ENGLISH in capsys.readouterr().out


def test_main_unknown_arguments(capsys):
    assert main(["kako_si.py", "--nonsense"]) == 1
    assert "Error" in capsys.readouterr().out
