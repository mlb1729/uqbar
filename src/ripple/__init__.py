"""Generalized ripple-carry addition x +_f y, and multiplication x *_f y,
on non-negative integers.

The carry rule f maps the bitwise AND of the two operands, the bits that
generated a carry, to the carry-in of the next ripple cycle::

    X +_f Y =
        if X * Y == 0
            then X + Y
            else (X XOR Y) +_f f(X AND Y)

Use it::

    from ripple import plus_f, scale

    plus_f(3, 1, lambda z: 4 * z)     # 6: carries move two places left
    plus_f(5, 3, scale(2))            # 8: f(z) = 2*z is ordinary addition
    plus_f(5, 3, scale(1))            # 7: f(z) = z is inclusive OR
    plus_f(5, 3, scale(0))            # 6: f(z) = 0 is XOR

As a table, with seqtab::

    from seqtab import Table
    shift2 = Table(lambda n, k: plus_f(n, k, scale(4)))   # OEIS A054240

The skip-chain rule rewires carries instead of scaling them. phi(n) is the
position that the carry-out of bit n feeds, and skip_chain(z) moves each set
bit n of z to bit phi(n)::

    from ripple import plus_f, phi, skip_chain

    phi(0), phi(1), phi(3)            # 2, 5, 11: chains anchored at 0, 1, 3
    skip_chain(0b1011)                # bits 0, 1, 3 -> bits 2, 5, 11
    woven = Table(lambda n, k: plus_f(n, k, skip_chain))
    woven(7, 7)                       # 52

Generalized multiplication x *_f y is schoolbook binary multiplication with
+_f in place of ordinary addition: x is the multiplicand, y the multiplier,
and the shifted copies of x for the set bits of y are summed under +_f in
increasing bit order, folded from the left::

    from ripple import plus_f, scale, times_f

    times_f(6, 7, scale(2))           # 42: f(z) = 2*z, ordinary product
    times_f(3, 3, scale(0))           # 5: carry-less product, 3 XOR 6
    times_f(3, 3, skip_chain)         # 37: 3 +_f 6 under skip_chain

Operands and every carry f returns must be non-negative integers; anything
else raises TypeError or ValueError. A carry rule need not settle, so plus_f
stops with RuntimeError after a number of ripple cycles: by default 10000
plus twice the operands' total bit length, which covers ordinary addition of
operands of any size. Pass limit= to set another bound, or
limit=math.inf for none.

The specification is explorations/woven-numbrals/background.md.

Standard library only.
"""

import operator

__all__ = ["phi", "plus_f", "scale", "skip_chain", "times_f"]

_BASE_LIMIT = 10000


def _non_negative(what, value):
    """Return value as a non-negative int, or raise TypeError or ValueError."""
    if isinstance(value, bool):
        raise TypeError("%s must be an integer, not bool" % what)
    try:
        value = operator.index(value)
    except TypeError:
        raise TypeError(
            "%s must be an integer, not %s" % (what, type(value).__name__)
        ) from None
    if value < 0:
        raise ValueError(
            "%s must be non-negative, not %d; negative operands are out of scope"
            % (what, value)
        )
    return value


def scale(c):
    """Return the carry rule f(z) = c * z, for a non-negative integer c.

    scale(0) gives XOR, scale(1) inclusive OR, scale(2) ordinary addition,
    scale(4) and scale(8) move each carry two and three places left.
    """
    c = _non_negative("c", c)

    def f(z):
        return c * z

    f.__name__ = f.__qualname__ = "scale_%d" % c
    f.__doc__ = "The carry rule f(z) = %d * z." % c
    return f


def plus_f(x, y, f, limit=None):
    """Return x +_f y for non-negative integers x and y.

    If x * y == 0, the result is x + y: the other operand, or 0 when both
    are. Otherwise it is (x XOR y) +_f f(x AND y), where f maps the bits
    that generated a carry to the carry-in of the next ripple cycle.

    limit bounds the number of ripple cycles. None, the default, means
    10000 plus twice the total bit length of x and y; math.inf means no
    bound. A carry rule that has not settled within it raises RuntimeError.
    """
    x = _non_negative("x", x)
    y = _non_negative("y", y)
    if limit is None:
        limit = _BASE_LIMIT + 2 * (x.bit_length() + y.bit_length())
    cycles = 0
    while x and y:
        if cycles >= limit:
            raise RuntimeError(
                "plus_f did not finish within %s ripple cycles; "
                "pass limit= to allow more" % limit
            )
        x, y = x ^ y, _non_negative("f(x AND y)", f(x & y))
        cycles += 1
    return x + y


def phi(n):
    """Return the carry-in position wired to the carry-out of bit n, n >= 0.

    With m = n + 1 and s = m AND -m, the least set bit of m,
    phi(n) = m + 2*s - 1, which is n + 2*s. The j-th chain, j = 1, 2, 3, ...,
    is anchored at bit 2^(j-1) - 1 and steps by 2^j: 0, 2, 4, ...;
    1, 5, 9, ...; 3, 11, 19, .... No position is hit twice, and the anchors
    are never hit. phi(n) is OEIS A100710(n + 1); that entry has offset 1.
    """
    m = _non_negative("n", n) + 1
    s = m & -m
    return m + 2 * s - 1


def skip_chain(z):
    """The skip-chain carry rule: move each set bit n of z to bit phi(n).

    Every other bit of the result is 0. phi never collides, so the result
    has as many set bits as z. Pass it to plus_f as the carry rule f.
    """
    z = _non_negative("z", z)
    out = 0
    while z:
        bit = z & -z
        out |= 1 << phi(bit.bit_length() - 1)
        z ^= bit
    return out


def times_f(x, y, f, limit=None):
    """Return x *_f y for non-negative integers x and y.

    x is the multiplicand and y the multiplier. If either is 0, the product
    is 0. Otherwise it is the left fold, from 0, in increasing k, of
    P = P +_f (x shifted left k places) over the set bits k of y. Clear
    bits of y give 0 summands, which +_f leaves out, so they are skipped.

    limit is passed to each plus_f; see plus_f.
    """
    x = _non_negative("x", x)
    y = _non_negative("y", y)
    if not x or not y:
        return 0
    product = 0
    while y:
        bit = y & -y
        product = plus_f(product, x << (bit.bit_length() - 1), f, limit=limit)
        y ^= bit
    return product
