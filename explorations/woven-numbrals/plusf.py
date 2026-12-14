# Prototype of generalized ripple-carry addition, X +_f Y.
# Loaded by woven-numbrals.py. The loop is the recursive definition.

_RIPPLE_LIMIT = 10000


def _operand(name, value):
    """Return value as a non-negative int, or raise."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise TypeError("%s must be an integer, not %s" % (name, type(value).__name__))
    if value < 0:
        raise ValueError(
            "%s must be non-negative; this prototype is only the non-negative case"
            % name
        )
    return value


def scale(factor):
    """Return the carry rule f(z) = factor * z."""
    factor = _operand("factor", factor)

    def f(z, factor=factor):
        return factor * z

    return f


def plus_f(x, y, f):
    """Return x +_f y for non-negative integers.

    If x * y == 0, return x + y (the other operand, or 0 when both are).
    Otherwise return (x XOR y) +_f f(x AND y). f maps that AND, the bits
    that generated a carry, to the carry-in of the next ripple cycle.

    f(z) = 2*z is ordinary addition. The loop stops if it has not finished
    within _RIPPLE_LIMIT cycles, so a carry rule that does not settle cannot
    hang the session.
    """
    x = _operand("x", x)
    y = _operand("y", y)
    for _ in range(_RIPPLE_LIMIT):
        if x * y == 0:
            return x + y
        carry = f(x & y)
        carry = _operand("f(x AND y)", carry)
        x, y = x ^ y, carry
    raise RuntimeError(
        "plus_f did not finish within %d ripple cycles" % _RIPPLE_LIMIT
    )


# The first family: phrase as Marc named it, factor in f(z) = factor * z,
# and the OEIS table of that operation read by antidiagonals.
FIRST_RULES = (
    ("xor", "f(z) = 0", 0, "A003987"),
    ("ior", "f(z) = z", 1, "A003986"),
    ("sum", "f(z) = 2*z", 2, "A003056"),
    ("shift2", "f(z) = 4*z", 4, "A054240"),
    ("shift3", "f(z) = 8*z", 8, "A400710"),
)
