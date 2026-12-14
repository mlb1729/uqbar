# Checks for phi, the skip-chain scatter f, and the woven table.
# Assumes the five scaling checks have already passed; it does not repeat them.
#
# From the top of the clone:
#   .venv/bin/python explorations/woven-numbrals/check_skip.py
#
# The A100710 prefix below is copyright the OEIS Foundation, Inc.,
# and is included under CC BY-SA 4.0.

import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

_spec = importlib.util.spec_from_file_location("woven_numbrals", HERE / "woven-numbrals.py")
jam = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(jam)

# DATA prefix of A100710, offset 1, so term i is phi(i). 71 terms.
A100710 = [
    2, 5, 4, 11, 6, 9, 8, 23, 10, 13, 12, 19, 14, 17, 16, 47, 18, 21, 20,
    27, 22, 25, 24, 39, 26, 29, 28, 35, 30, 33, 32, 95, 34, 37, 36, 43, 38,
    41, 40, 55, 42, 45, 44, 51, 46, 49, 48, 79, 50, 53, 52, 59, 54, 57, 56,
    71, 58, 61, 60, 67, 62, 65, 64, 191, 66, 69, 68, 75, 70, 73, 72,
]

CORNER = [
    [0, 1, 2, 3, 4, 5, 6, 7],
    [1, 4, 3, 6, 5, 16, 7, 18],
    [2, 3, 32, 33, 6, 7, 36, 37],
    [3, 6, 33, 36, 7, 18, 37, 48],
    [4, 5, 6, 7, 16, 17, 18, 19],
    [5, 16, 7, 18, 17, 20, 19, 22],
    [6, 7, 36, 37, 18, 19, 48, 49],
    [7, 18, 37, 48, 19, 22, 49, 52],
]


def fail(message):
    print(message, file=sys.stderr)
    return 1


def main():
    phi, f, woven = jam.phi, jam.f, jam.woven
    for j in range(1, 7):
        anchor = 2 ** (j - 1) - 1
        step = 2 ** j
        x = anchor
        for t in range(8):
            if x != anchor + t * step:
                return fail("chain j=%d broke at step %d: got %d" % (j, t, x))
            x = phi(x)
    print("chains: j from 1 through 6, eight steps each")

    for n in range(200):
        m = n + 1
        s = m & -m
        if phi(n) != m + 2 * s - 1:
            return fail("phi(%d) disagrees with the least-set-bit formula" % n)
    print("formula: phi(n) for n from 0 through 199")

    got = [phi(n) for n in range(len(A100710))]
    if got != A100710:
        return fail("phi disagrees with the A100710 prefix at the first mismatch")
    print("A100710: %d terms match phi(0) onward" % len(A100710))

    if f(0) != 0:
        return fail("f(0) is %d" % f(0))
    for z in range(1 << 12):
        expect = 0
        bits = z
        n = 0
        while bits:
            if bits & 1:
                expect |= 1 << phi(n)
            bits >>= 1
            n += 1
        if f(z) != expect:
            return fail("f(%d) is %d, bit placement %d" % (z, f(z), expect))
    print("scatter: f(z) for z from 0 through 4095")

    for n, row in enumerate(CORNER):
        for k, expect in enumerate(row):
            if woven(n, k) != expect:
                return fail("woven(%d, %d) is %d, corner has %d" % (n, k, woven(n, k), expect))
    print("corner: n, k from 0 through 7")

    for n in range(16):
        for k in range(n):
            if woven(n, k) != woven(k, n):
                return fail("woven(%d, %d) != woven(%d, %d)" % (n, k, k, n))
    print("symmetry: n, k from 0 through 15")
    print("OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
