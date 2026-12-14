"""Generalized ripple-carry addition, x +_f y, on non-negative integers.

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

__all__ = ["plus_f", "scale"]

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
