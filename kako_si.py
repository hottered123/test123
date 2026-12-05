"""A tiny script that answers the greeting "CAo kako si?" (issue #12).

The reply is kept ASCII-only (no diacritics) so it prints fine on any
terminal, including Windows consoles that use cp1252.

Usage:
    python kako_si.py             # prints a friendly reply in Serbian/Croatian
    python kako_si.py --english   # prints the reply in English
    python kako_si.py --help      # show this help
"""

import sys

REPLY = "Cao! Dobro sam, hvala na pitanju. Kako si ti?"
REPLY_ENGLISH = "Hi! I'm doing well, thanks for asking. How are you?"


def answer(language="sr"):
    """Return a friendly reply to the greeting "Cao kako si?"."""
    if language == "en":
        return REPLY_ENGLISH
    return REPLY


def main(argv):
    args = argv[1:]
    if any(a in ("-h", "--help") for a in args):
        print(__doc__)
        return 0
    if args == ["--english"]:
        print(answer("en"))
        return 0
    if args:
        print("Error: unknown arguments: " + " ".join(args))
        print(__doc__)
        return 1
    print(answer())
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
