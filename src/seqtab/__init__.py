"""Integer sequences and tables, defined by a function and memoised.

A sequence maps every integer n at or above its origin to an integer a(n).
A table does the same for pairs (n, k), both at or above its origin.
The origin is 0 or 1, and 0 by default.

Define one by a function. The function may refer to other terms of the same
sequence or table, or of another one, by name::

    from seqtab import *

    @sequence
    def fib(n):
        return n if n < 2 else fib(n - 1) + fib(n - 2)

    @table(origin=1)
    def paths(n, k):
        return 1 if n == 1 or k == 1 else paths(n - 1, k) + paths(n, k - 1)

    triangular = Sequence(lambda n: n * (n + 1) // 2)

Read terms::

    fib(10), fib[10]      # one term: 55
    fib[0:10]             # a run of terms, as a list: fib(0) .. fib(9)
    fib.first(10)         # the same: the first ten terms from the origin
    for x in fib: ...     # every term from the origin on, without end
    paths(5, 2), paths[5, 2]
    paths[5, 1:6]         # a run along row 5, as a list
    paths.row(5), paths.column(2)        # rows and columns are sequences

Flatten a table by antidiagonals::

    paths.flatten()               # OEIS "upwards": row descending along each
                                  # antidiagonal: (1,1), (2,1), (1,2), (3,1), ...
    paths.flatten("downwards")    # row ascending: (1,1), (1,2), (2,1), ...
    flat_index(2, 1, origin=1)    # 2: where (2, 1) falls in the flat sequence
    pair_at(2, origin=1)          # (2, 1): the inverse

Show terms as text, for the REPL, a write-up or an OEIS submission::

    show(fib)                         # 0 1 1 2 3 5 8 ... as many as fit a line
    show(fib, form="oeis")            # the DATA field: commas, 260 characters
    show(fib, form="indexed", terms=10)
    show(fib, form="bfile", terms=1000)
    show(paths)                       # a 10 by 10 corner: "grid"
    show(paths, form="sheet")         # also "labelled" and "frame"
    text = render(fib, form="oeis")   # the same text, as a string

More in help(seqtab.display).

Indices count from the origin. An index below it is an error, never a count
from the end. Every term is computed once and kept. A term may refer back as
far as it likes, directly or through helper functions: Python's recursion
limit does not stop it.

The term function should return an integer and do nothing else. It may be
started more than once for the same index before that term is finished,
because evaluation pauses a deep chain of references and resumes it later;
in a wide, deep recursion, such as a large table, a term can be started some
dozens of times. So do no printing or heavy work before a term's references.
The restarts are cheap and each term is finished only once, so a recurrence
is never needlessly slow, as naive recursive Fibonacci is.
Do not wrap references to terms in a bare ``except:``, nor catch
``RecursionError`` around them.

Standard library only. Not thread-safe.
"""

import operator
from math import isqrt

__all__ = [
    "Sequence",
    "Table",
    "sequence",
    "table",
    "flat_index",
    "pair_at",
    "UPWARDS",
    "DOWNWARDS",
    "CycleError",
    "show",
    "render",
]

UPWARDS = "upwards"
DOWNWARDS = "downwards"
_DIRECTIONS = (UPWARDS, DOWNWARDS)


def _check_origin(origin):
    if type(origin) is not int or origin not in (0, 1):
        raise ValueError("origin must be 0 or 1, not %r" % (origin,))
    return origin


def _check_direction(direction):
    if direction not in _DIRECTIONS:
        raise ValueError(
            "direction must be %r or %r, not %r" % (UPWARDS, DOWNWARDS, direction)
        )
    return direction


def _index(value, origin, what):
    """Return value as an int at or above origin, or raise."""
    if isinstance(value, bool):
        raise TypeError("%s must be an integer, not a bool" % what)
    try:
        value = operator.index(value)
    except TypeError:
        raise TypeError(
            "%s must be an integer, not %s" % (what, type(value).__name__)
        ) from None
    if value < origin:
        raise IndexError(
            "%s %d is below the origin %d; indices count from the origin, "
            "never from the end" % (what, value, origin)
        )
    return value


def _span(sl, origin, what):
    """Return the range of indices a slice names, checked against origin."""
    if sl.stop is None:
        raise ValueError(
            "a run of terms needs an end; give one, as in [%d:20], "
            "or iterate" % origin
        )
    start = origin if sl.start is None else sl.start
    step = 1 if sl.step is None else sl.step
    start = _index(start, origin, what)
    stop = operator.index(sl.stop)
    step = operator.index(step)
    span = range(start, stop, step)
    if len(span) and min(span[0], span[-1]) < origin:
        raise IndexError(
            "%s %d is below the origin %d" % (what, min(span[0], span[-1]), origin)
        )
    return span


# Antidiagonals. With origin o, the pair (n, k) lies on antidiagonal
# d = (n - o) + (k - o), which holds d + 1 pairs; those before it hold
# d (d + 1) / 2. "Upwards" lists each antidiagonal with the row descending,
# from (o + d, o) to (o, o + d), as the OEIS reads its tables by default;
# "downwards" lists it with the row ascending.


def flat_index(row, column, origin=0, direction=UPWARDS):
    """Return where (row, column) falls when a table is flattened."""
    _check_origin(origin)
    _check_direction(direction)
    row = _index(row, origin, "row")
    column = _index(column, origin, "column")
    d = (row - origin) + (column - origin)
    along = column - origin if direction == UPWARDS else row - origin
    return origin + d * (d + 1) // 2 + along


def pair_at(index, origin=0, direction=UPWARDS):
    """Return the (row, column) at a flat index: the inverse of flat_index."""
    _check_origin(origin)
    _check_direction(direction)
    m = _index(index, origin, "index") - origin
    d = (isqrt(8 * m + 1) - 1) // 2
    along = m - d * (d + 1) // 2
    if direction == UPWARDS:
        return (origin + d - along, origin + along)
    return (origin + along, origin + d - along)


# Evaluation. A term asked for from outside any term function is computed by
# _drive. Inside a term function, a term not yet known is computed by plain
# recursion up to _DIRECT_DEPTH levels, or until Python's stack runs short
# (RecursionError); past that, _Need unwinds the chain and _drive computes the
# needed term first, from a shallow stack, then starts the waiting one again.
# So no chain of references, however long, meets Python's recursion limit,
# whatever helper functions lie between the terms and however deep the stack
# of the code asking for the term. (One limit remains: code that asks for a
# term from within some 50 frames of the recursion limit may, on Python before
# 3.12, make the interpreter abort on a second overflow.)

_DIRECT_DEPTH = 100
_depth = 0  # how many term functions are running
_running = set()  # (map, key) pairs whose term function is running


class _Need(BaseException):
    # BaseException, so that "except Exception" in a term function lets it by.
    # Raised as _Need((owner, key)), with no Python-level __init__, so that it
    # can be raised even when the stack has just run out.
    pass


class CycleError(ValueError):
    """A term was defined, through other terms, by itself."""


def _term(owner, key):
    try:
        return owner._memo[key]
    except KeyError:
        pass
    if _depth == 0:
        return _drive(owner, key)
    if (owner, key) in _running:
        raise CycleError("%s refers to itself" % owner._label(key))
    if _depth >= _DIRECT_DEPTH:
        raise _Need((owner, key))
    try:
        return _evaluate(owner, key)
    except RecursionError:
        # The stack ran short below this term: hand it to the driver.
        raise _Need((owner, key)) from None


def _evaluate(owner, key):
    global _depth
    _running.add((owner, key))
    _depth += 1
    try:
        value = owner._call(key)
    finally:
        _depth -= 1
        _running.discard((owner, key))
    if isinstance(value, bool):
        value = int(value)
    try:
        value = operator.index(value)
    except TypeError:
        raise TypeError(
            "%s is %r, which is not an integer" % (owner._label(key), value)
        ) from None
    owner._memo[key] = value
    return value


def _drive(owner, key):
    global _depth
    waiting = [(owner, key)]
    seen = {(owner, key)}
    try:
        while waiting:
            o, k = waiting[-1]
            if k not in o._memo:
                try:
                    _evaluate(o, k)
                except _Need as need:
                    item = need.args[0]
                    if item in seen:
                        raise CycleError(
                            "%s refers to itself" % item[0]._label(item[1])
                        ) from None
                    waiting.append(item)
                    seen.add(item)
                    continue
            waiting.pop()
    finally:
        _depth = 0
        _running.clear()
    return owner._memo[key]


class _Map:
    def __init__(self, function, origin=0, name=None):
        if not callable(function):
            raise TypeError("define it by a function, not %r" % (function,))
        self.function = function
        self.origin = _check_origin(origin)
        self.name = name or getattr(function, "__name__", None) or "?"
        self._memo = {}

    def __contains__(self, value):
        raise TypeError(
            "'in' would search without end; search a run of terms instead"
        )

    def __repr__(self):
        return "<%s %s, origin %d, %d terms known>" % (
            type(self).__name__,
            self.name,
            self.origin,
            len(self._memo),
        )


class Sequence(_Map):
    """An integer sequence a(n), n = origin, origin + 1, ..., given by a function of n."""

    def _call(self, n):
        return self.function(n)

    def _label(self, n):
        return "%s(%d)" % (self.name, n)

    def __call__(self, n):
        return _term(self, _index(n, self.origin, "index"))

    def __getitem__(self, i):
        if isinstance(i, slice):
            return [_term(self, n) for n in _span(i, self.origin, "index")]
        return self(i)

    def first(self, count):
        """Return the first count terms, from the origin on, as a list."""
        count = operator.index(count)
        if count < 0:
            raise ValueError("count must not be negative")
        return self[self.origin : self.origin + count]

    def __iter__(self):
        n = self.origin
        while True:
            yield _term(self, n)
            n += 1


class Table(_Map):
    """An integer table T(n, k), n and k from the origin on, given by a function of n and k."""

    def __init__(self, function, origin=0, name=None):
        _Map.__init__(self, function, origin, name)
        self._flat = {}

    def _call(self, key):
        return self.function(*key)

    def _label(self, key):
        return "%s(%d, %d)" % ((self.name,) + key)

    def __call__(self, n, k):
        o = self.origin
        return _term(self, (_index(n, o, "row"), _index(k, o, "column")))

    def __getitem__(self, key):
        if not (isinstance(key, tuple) and len(key) == 2):
            raise TypeError(
                "index a table by row and column, as in T[n, k]; "
                "for a whole row use T.row(n)"
            )
        n, k = key
        o = self.origin
        if isinstance(n, slice) and isinstance(k, slice):
            columns = _span(k, o, "column")
            return [[_term(self, (r, c)) for c in columns] for r in _span(n, o, "row")]
        if isinstance(n, slice):
            k = _index(k, o, "column")
            return [_term(self, (r, k)) for r in _span(n, o, "row")]
        if isinstance(k, slice):
            n = _index(n, o, "row")
            return [_term(self, (n, c)) for c in _span(k, o, "column")]
        return self(n, k)

    def row(self, n):
        """Return row n as a sequence in k, with the table's origin."""
        n = _index(n, self.origin, "row")
        return Sequence(lambda k: self(n, k), self.origin, "%s(%d, k)" % (self.name, n))

    def column(self, k):
        """Return column k as a sequence in n, with the table's origin."""
        k = _index(k, self.origin, "column")
        return Sequence(lambda n: self(n, k), self.origin, "%s(n, %d)" % (self.name, k))

    def flatten(self, direction=UPWARDS):
        """Return the table read by antidiagonals as a sequence, with the table's origin.

        "upwards", the default and the OEIS's usual reading, takes each
        antidiagonal with the row descending; "downwards" with it ascending.
        """
        _check_direction(direction)
        if direction not in self._flat:
            o = self.origin
            self._flat[direction] = Sequence(
                lambda m: self(*pair_at(m, o, direction)),
                o,
                "%s read %s" % (self.name, direction),
            )
        return self._flat[direction]

    def flat_index(self, n, k, direction=UPWARDS):
        """Return where T(n, k) falls in self.flatten(direction)."""
        return flat_index(n, k, self.origin, direction)

    def pair_at(self, index, direction=UPWARDS):
        """Return the (n, k) at a flat index of self.flatten(direction)."""
        return pair_at(index, self.origin, direction)

    def __iter__(self):
        """Iterate over the terms read by antidiagonals, upwards."""
        return iter(self.flatten())


def sequence(function=None, *, origin=0, name=None):
    """Make a Sequence; use as @sequence or @sequence(origin=1)."""
    if function is None:
        return lambda f: Sequence(f, origin, name)
    return Sequence(function, origin, name)


def table(function=None, *, origin=0, name=None):
    """Make a Table; use as @table or @table(origin=1)."""
    if function is None:
        return lambda f: Table(f, origin, name)
    return Table(function, origin, name)


from .display import render, show  # noqa: E402  (needs the names above)
