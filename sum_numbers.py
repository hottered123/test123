"""A small script that sums up two numbers.

Usage:
    python sum_numbers.py 2 3        # prints 5.0
    python sum_numbers.py            # prompts for the two numbers
"""

import sys


def sum_two_numbers(a, b):
    """Return the sum of two numbers."""
    return a + b


def main(argv):
    if len(argv) == 3:
        try:
            a = float(argv[1])
            b = float(argv[2])
        except ValueError:
            print("Error: both arguments must be numbers.")
            return 1
    else:
        try:
            a = float(input("Enter the first number: "))
            b = float(input("Enter the second number: "))
        except ValueError:
            print("Error: both inputs must be numbers.")
            return 1

    print(sum_two_numbers(a, b))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
