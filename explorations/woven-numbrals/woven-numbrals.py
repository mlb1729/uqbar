# Starter script for the exploration woven-numbrals.
# Open a session with it from the top of the clone:  bin/jam woven-numbrals

from seqtab import *

from plusf import FIRST_RULES, plus_f, scale


def addition_table(name, factor):
    """Table of n +_f k, origin 0, with f(z) = factor * z."""
    f = scale(factor)
    return Table(lambda n, k, f=f: plus_f(n, k, f), name=name)


xor_table = addition_table("xor", 0)
ior_table = addition_table("ior", 1)
sum_table = addition_table("sum", 2)
shift2_table = addition_table("shift2", 4)
shift3_table = addition_table("shift3", 8)

# name -> table, in the same order as FIRST_RULES.
TABLES = {
    "xor": xor_table,
    "ior": ior_table,
    "sum": sum_table,
    "shift2": shift2_table,
    "shift3": shift3_table,
}


def phi(n):
    """Where the carry-out of bit n is wired.

    The j-th chain is anchored at 2^(j-1)-1 and steps by 2^j. With m = n+1
    and s the least set bit of m, phi(n) = m + 2*s - 1.
    """
    if isinstance(n, bool) or not isinstance(n, int):
        raise TypeError("n must be an integer, not %s" % type(n).__name__)
    if n < 0:
        raise ValueError("n must be non-negative, not %d" % n)
    m = n + 1
    s = m & -m
    return m + 2 * s - 1


def f(z):
    """Scatter the set bits of z along phi: bit n moves to bit phi(n).

    Positions phi never hits stay 0. One pass over the set bits.
    """
    if isinstance(z, bool) or not isinstance(z, int):
        raise TypeError("z must be an integer, not %s" % type(z).__name__)
    if z < 0:
        raise ValueError("z must be non-negative, not %d" % z)
    out = 0
    while z:
        bit = z & -z
        out |= 1 << phi(bit.bit_length() - 1)
        z -= bit
    return out


phi_seq = Sequence(phi, name="phi")
f_seq = Sequence(f, name="f")

# n +_f k with the skip-chain carry rule. phi(n) = A100710(n+1).
woven = Table(lambda n, k: plus_f(n, k, f), name="woven")
