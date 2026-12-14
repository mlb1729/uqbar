# Print a small corner of each variant addition table, and compare the
# antidiagonal reading with the OEIS DATA prefix stored below.
#
# From the top of the clone:
#   .venv/bin/python explorations/woven-numbrals/check_tables.py
#
# The integers in OEIS_DATA are copyright the OEIS Foundation, Inc.,
# and are included under CC BY-SA 4.0. They are the DATA sections of
# A003987, A003986, A003056, A054240, and A400710.

import importlib.util
import sys
from pathlib import Path

from seqtab import show

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

_spec = importlib.util.spec_from_file_location(
    "woven_numbrals", HERE / "woven-numbrals.py"
)
jam = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(jam)

# Corner printed for each rule: n, k from 0 through 5.
CORNER = 6

# Closed forms on that same corner, where we have one.
CORNER_CHECK = {
    "xor": lambda n, k: n ^ k,
    "ior": lambda n, k: n | k,
    "sum": lambda n, k: n + k,
}

# DATA prefixes. Lengths: A003987 105, A003986 94, A003056 91,
# A054240 82, A400710 91.
OEIS_DATA = {
    "A003987": [
        0, 1, 1, 2, 0, 2, 3, 3, 3, 3, 4, 2, 0, 2, 4, 5, 5, 1, 1, 5, 5, 6,
        4, 6, 0, 6, 4, 6, 7, 7, 7, 7, 7, 7, 7, 7, 8, 6, 4, 6, 0, 6, 4, 6, 8,
        9, 9, 5, 5, 1, 1, 5, 5, 9, 9, 10, 8, 10, 4, 2, 0, 2, 4, 10, 8, 10,
        11, 11, 11, 11, 3, 3, 3, 3, 11, 11, 11, 11, 12, 10, 8, 10, 12, 2, 0,
        2, 12, 10, 8, 10, 12, 13, 13, 9, 9, 13, 13, 1, 1, 13, 13, 9, 9, 13, 13,
    ],
    "A003986": [
        0, 1, 1, 2, 1, 2, 3, 3, 3, 3, 4, 3, 2, 3, 4, 5, 5, 3, 3, 5, 5, 6, 5,
        6, 3, 6, 5, 6, 7, 7, 7, 7, 7, 7, 7, 7, 8, 7, 6, 7, 4, 7, 6, 7, 8, 9,
        9, 7, 7, 5, 5, 7, 7, 9, 9, 10, 9, 10, 7, 6, 5, 6, 7, 10, 9, 10, 11,
        11, 11, 11, 7, 7, 7, 7, 11, 11, 11, 11, 12, 11, 10, 11, 12, 7, 6, 7,
        12, 11, 10, 11, 12, 13, 13, 11,
    ],
    "A003056": [
        0, 1, 1, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4, 4, 5, 5, 5, 5, 5, 5, 6,
        6, 6, 6, 6, 6, 6, 7, 7, 7, 7, 7, 7, 7, 7, 8, 8, 8, 8, 8, 8, 8, 8, 8,
        9, 9, 9, 9, 9, 9, 9, 9, 9, 9, 10, 10, 10, 10, 10, 10, 10, 10, 10, 10,
        10, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 12, 12, 12, 12,
        12, 12, 12, 12, 12, 12, 12, 12, 12,
    ],
    "A054240": [
        0, 1, 1, 2, 4, 2, 3, 3, 3, 3, 4, 6, 8, 6, 4, 5, 5, 9, 9, 5, 5, 6,
        16, 6, 12, 6, 16, 6, 7, 7, 7, 7, 7, 7, 7, 7, 8, 18, 12, 18, 16, 18,
        12, 18, 8, 9, 9, 13, 13, 17, 17, 13, 13, 9, 9, 10, 12, 10, 24, 18,
        20, 18, 24, 10, 12, 10, 11, 11, 11, 11, 19, 19, 19, 19, 11, 11, 11,
        11, 12, 14, 32, 14,
    ],
    "A400710": [
        0, 1, 1, 2, 8, 2, 3, 3, 3, 3, 4, 10, 16, 10, 4, 5, 5, 17, 17, 5, 5,
        6, 12, 6, 24, 6, 12, 6, 7, 7, 7, 7, 7, 7, 7, 7, 8, 14, 20, 14, 32,
        14, 20, 14, 8, 9, 9, 21, 21, 33, 33, 21, 21, 9, 9, 10, 64, 10, 28,
        34, 40, 34, 28, 10, 64, 10, 11, 11, 11, 11, 35, 35, 35, 35, 11, 11,
        11, 11, 12, 66, 24, 66, 12, 42, 48, 42, 12, 66, 24, 66, 12,
    ],
}


def _fail(message):
    print(message, file=sys.stderr)
    return 1


def compare(name, got, expected):
    """Return 0 if the lists agree, 1 and a report if they do not."""
    if got == expected:
        print("%s: %d terms match" % (name, len(expected)))
        return 0
    for i, (g, e) in enumerate(zip(got, expected)):
        if g != e:
            return _fail("%s: flat index %d is %d, OEIS has %d" % (name, i, g, e))
    return _fail(
        "%s: length %d, OEIS prefix length %d" % (name, len(got), len(expected))
    )


def main():
    status = 0
    for name, phrase, factor, oeis in jam.FIRST_RULES:
        table = jam.TABLES[name]
        print("%s    %s    %s" % (name, phrase, oeis))
        show(table, form="labelled", rows=CORNER, cols=CORNER)
        print()
        if name in CORNER_CHECK:
            closed = CORNER_CHECK[name]
            for n in range(CORNER):
                for k in range(CORNER):
                    got = table(n, k)
                    expect = closed(n, k)
                    if got != expect:
                        status = _fail(
                            "%s(%d, %d) is %d, closed form %d" % (name, n, k, got, expect)
                        )
                        return status
        prefix = OEIS_DATA[oeis]
        count = len(prefix)
        status |= compare(
            oeis + " upwards",
            table.flatten("upwards").first(count),
            prefix,
        )
        status |= compare(
            oeis + " downwards",
            table.flatten("downwards").first(count),
            prefix,
        )
        if status:
            return status
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
