"""A small script that sums up three numbers.

Usage:
    python sum_three_numbers.py 2 3 4     # prints 9.0
    python sum_three_numbers.py           # prompts for the three numbers
"""

import sys


def sum_three_numbers(a, b, c):
    """Return the sum of three numbers."""
    return a + b + c


def main(argv):
    if len(argv) == 4:
        try:
            a = float(argv[1])
            b = float(argv[2])
            c = float(argv[3])
        except ValueError:
            print("Error: all arguments must be numbers.")
            return 1
    else:
        try:
            a = float(input("Enter the first number: "))
            b = float(input("Enter the second number: "))
            c = float(input("Enter the third number: "))
        except ValueError:
            print("Error: all inputs must be numbers.")
            return 1

    print(sum_three_numbers(a, b, c))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
