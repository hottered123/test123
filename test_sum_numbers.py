"""Tests for sum_numbers.py"""

from sum_numbers import sum_two_numbers


def test_sum_positive_numbers():
    assert sum_two_numbers(2, 3) == 5


def test_sum_negative_and_positive():
    assert sum_two_numbers(-1.5, 4.5) == 3.0


def test_sum_with_zero():
    assert sum_two_numbers(0, 0) == 0
