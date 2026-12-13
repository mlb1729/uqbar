"""Display forms: show() prints a sequence or table as text, render() returns it.

    show(thing, form=..., **options)      print the text
    render(thing, form=..., **options)    return the same text as a string

``thing`` is a Sequence, a Table, a plain list of integers (a finite run,
origin 0) or a list of such lists (a finite table, origin 0). A sequence or
table carries its own origin. Every option has a default, so show(a) and
show(T) work bare.

Forms for a sequence (options: terms=, start=, and those named):

    "line"      the default: terms separated by spaces, as many as fit one
                line; terms=N wraps N terms onto as many lines as needed.
                sep="," gives commas alone.
    "oeis"      the DATA field of an OEIS submission: commas alone, as many
                terms as fit budget=260 characters (line breaks not
                counted), broken after a comma at the width; width=None
                gives one unbroken line.
    "indexed"   n above a(n), columns aligned; one pair of rows, or with
                terms=N as many pairs as needed, separated by blank lines.
    "bfile"     one line "n a(n)" per term; terms=N is required unless the
                input is a finite list.

terms= is how many terms; start= the first index shown (default the origin).
A table given to a sequence form is read by antidiagonals, upwards by
default; direction="downwards" for the other.

Forms for a table (options: rows=10, cols=10; fewer columns are shown when
the width would be exceeded):

    "grid"      the default: the values alone, right-aligned in columns.
    "labelled"  the same with row and column indices; corner="*" puts a
                symbol in the top-left place.
    "sheet"     a plain-text spreadsheet: equal cells, every one bordered.
    "frame"     the same cells, ruled only around the labels.

"sheet" and "frame" never begin a line with a space; use them where leading
spaces may be lost.

Every form: width=80 is the line budget, read in a fixed-width font. A term
is never split; a term too long for the budget gets a line to itself.
Integers of any size print in full: Python's limit on converting very large
integers to text is lifted while the text is made.
"""

import operator
import sys

from . import UPWARDS, Sequence, Table, _check_direction, _index, pair_at

__all__ = ["show", "render"]

SEQUENCE_FORMS = ("line", "oeis", "indexed", "bfile")
TABLE_FORMS = ("grid", "labelled", "sheet", "frame")

_DEFAULTS = {
    "terms": None,
    "start": None,
    "width": 80,
    "sep": " ",
    "budget": 260,
    "direction": UPWARDS,
    "rows": 10,
    "cols": 10,
    "corner": "",
}

_RUN = {"terms", "start", "direction"}
_GRID = {"rows", "cols", "width"}
_OPTIONS = {
    "line": _RUN | {"width", "sep"},
    "oeis": _RUN | {"width", "budget"},
    "indexed": _RUN | {"width"},
    "bfile": _RUN,
    "grid": _GRID,
    "labelled": _GRID | {"corner"},
    "sheet": _GRID | {"corner"},
    "frame": _GRID | {"corner"},
}


def show(thing, form=None, **options):
    """Print thing in a display form; see render, and help(seqtab.display)."""
    print(render(thing, form, **options))


def render(thing, form=None, **options):
    """Return thing in a display form, as text with no final line break.

    Forms for a sequence: "line" (the default), "oeis", "indexed", "bfile".
    Forms for a table: "grid" (the default), "labelled", "sheet", "frame".
    help(seqtab.display) describes each and its options.
    """
    is_table = _is_table(thing)
    if form is None:
        form = "grid" if is_table else "line"
    if form not in _OPTIONS:
        raise ValueError(
            "form must be one of %s, not %r"
            % (", ".join(repr(f) for f in SEQUENCE_FORMS + TABLE_FORMS), form)
        )
    unknown = sorted(set(options) - _OPTIONS[form])
    if unknown:
        raise TypeError(
            "form %r takes no option %s; it takes %s"
            % (form, ", ".join(unknown), ", ".join(sorted(_OPTIONS[form])))
        )
    opts = dict(_DEFAULTS)
    opts.update(options)
    _check_width(opts["width"])
    with _all_digits():
        if form in TABLE_FORMS:
            if not is_table:
                raise TypeError(
                    "form %r is for a table; for a sequence use one of %s"
                    % (form, ", ".join(repr(f) for f in SEQUENCE_FORMS))
                )
            return _render_table(form, _grid_source(thing), opts)
        return _render_run(form, _run_source(thing, opts["direction"]), opts)


# Large integers. Python 3.11 and later refuse by default to convert an
# integer of more than 4300 digits to text; lift that while rendering.

_get_limit = getattr(sys, "get_int_max_str_digits", None)


class _all_digits:
    def __enter__(self):
        if _get_limit is not None:
            self._old = _get_limit()
            sys.set_int_max_str_digits(0)

    def __exit__(self, *exc):
        if _get_limit is not None:
            sys.set_int_max_str_digits(self._old)


def _check_width(width):
    if width is None:
        return
    if isinstance(width, bool) or operator.index(width) < 1:
        raise ValueError("width must be a positive integer or None, not %r" % (width,))


def _count(value, what):
    if value is None:
        return None
    if isinstance(value, bool):
        raise TypeError("%s must be an integer, not a bool" % what)
    value = operator.index(value)
    if value < 0:
        raise ValueError("%s must not be negative" % what)
    return value


def _integer(value):
    if isinstance(value, bool):
        return int(value)
    try:
        return operator.index(value)
    except TypeError:
        raise TypeError("%r is not an integer" % (value,)) from None


# Inputs.


def _is_table(thing):
    if isinstance(thing, Table):
        return True
    if isinstance(thing, Sequence):
        return False
    if isinstance(thing, (list, tuple)):
        rows = [isinstance(x, (list, tuple)) for x in thing]
        if rows and all(rows):
            return True
        if any(rows):
            raise TypeError("a list must hold integers alone or lists alone")
        return False
    raise TypeError(
        "show a Sequence, a Table, a list of integers or a list of lists, "
        "not %s" % type(thing).__name__
    )


class _Run:
    """Terms by index: origin, term(n), and end (one past the last, or None)."""

    def __init__(self, origin, term, end):
        self.origin, self.term, self.end = origin, term, end

    def items(self, start, count):
        n = start
        while (count is None or n - start < count) and (self.end is None or n < self.end):
            yield n, self.term(n)
            n += 1


def _run_source(thing, direction):
    _check_direction(direction)
    if isinstance(thing, Sequence):
        return _Run(thing.origin, thing, None)
    if isinstance(thing, Table):
        return _Run(thing.origin, thing.flatten(direction), None)
    if _is_table(thing):
        flat = []
        while True:
            r, c = pair_at(len(flat), 0, direction)
            if r >= len(thing) or c >= len(thing[r]):
                break
            flat.append(_integer(thing[r][c]))
    else:
        flat = [_integer(x) for x in thing]
    return _Run(0, flat.__getitem__, len(flat))


def _grid_source(thing):
    """Return (origin, value(r, c), rows or None, cols or None)."""
    if isinstance(thing, Table):
        return thing.origin, thing, None, None
    widths = [len(row) for row in thing]
    return 0, lambda r, c: _integer(thing[r][c]), len(thing), min(widths)


# Sequence forms.


def _render_run(form, run, opts):
    start = run.origin if opts["start"] is None else _index(opts["start"], run.origin, "start")
    terms = _count(opts["terms"], "terms")
    width = opts["width"]
    infinite = run.end is None and terms is None

    if form == "bfile":
        if infinite:
            raise ValueError('form "bfile" needs terms=N')
        return "\n".join("%d %s" % (n, x) for n, x in run.items(start, terms))

    if form == "oeis":
        budget = _count(opts["budget"], "budget")
        if infinite and budget is None:
            raise ValueError('form "oeis" with budget=None needs terms=N')
        strings = []
        used = -1
        for _, x in run.items(start, terms):
            s = str(x)
            if budget is not None and strings and used + 1 + len(s) > budget:
                break
            strings.append(s)
            used += 1 + len(s)
        return _wrap(strings, ",", width)

    if form == "line":
        sep = opts["sep"]
        if not isinstance(sep, str) or not sep:
            raise ValueError("sep must be a non-empty string")
        if terms is None:
            if width is None and run.end is None:
                raise ValueError("with width=None, give terms=N")
            line = None
            for _, x in run.items(start, None):
                s = str(x)
                if line is None:
                    line = s
                elif width is None or len(line) + len(sep) + len(s) <= width:
                    line += sep + s
                else:
                    break
            return line or ""
        return _wrap([str(x) for _, x in run.items(start, terms)], sep, width)

    # indexed
    if width is None and infinite:
        raise ValueError("with width=None, give terms=N")
    labels = ("n", "a(n)")
    lw = max(len(s) for s in labels)
    pairs, cols, used = [], [], lw
    for n, x in run.items(start, terms):
        col = (str(n), str(x))
        w = max(len(col[0]), len(col[1]))
        if cols and width is not None and used + 1 + w > width:
            pairs.append(cols)
            if terms is None:
                cols = []
                break
            cols, used = [], lw
        cols.append(col)
        used += 1 + w
    if cols:
        pairs.append(cols)
    blocks = []
    for cols in pairs:
        ws = [max(len(a), len(b)) for a, b in cols]
        blocks.append(
            "\n".join(
                labels[i].ljust(lw) + " " + " ".join(c[i].rjust(w) for c, w in zip(cols, ws))
                for i in (0, 1)
            )
        )
    return "\n\n".join(blocks)


def _wrap(strings, sep, width):
    """Join strings by sep, breaking lines after sep (its trailing spaces dropped)."""
    end = sep.rstrip()
    lines, line = [], None
    for i, s in enumerate(strings):
        if line is None:
            line = s
            continue
        tail = 0 if i == len(strings) - 1 else len(end)
        if width is None or len(line) + len(sep) + len(s) + tail <= width:
            line += sep + s
        else:
            lines.append(line + end)
            line = s
    if line is not None:
        lines.append(line)
    return "\n".join(lines)


# Table forms.


def _render_table(form, source, opts):
    origin, value, nrows, ncols = source
    rows = _count(opts["rows"], "rows")
    cols = _count(opts["cols"], "cols")
    if nrows is not None:
        rows = min(rows, nrows)
    if ncols is not None:
        cols = min(cols, ncols)
    if rows == 0 or cols == 0:
        return ""
    width = opts["width"]
    corner = opts["corner"]
    if not isinstance(corner, str) or "\n" in corner:
        raise ValueError("corner must be a string on one line")

    rlabels = [str(origin + r) for r in range(rows)]
    clabels = [str(origin + c) for c in range(cols)]
    cells = [[str(value(origin + r, origin + c)) for c in range(cols)] for r in range(rows)]

    while True:
        text, length = _layout(form, rlabels, clabels[:cols], [row[:cols] for row in cells], corner)
        if width is None or length <= width or cols == 1:
            return text
        cols -= 1


def _layout(form, rlabels, clabels, cells, corner):
    """Return (text, length of its longest line)."""
    ncols = len(clabels)
    if form in ("grid", "labelled"):
        ws = [max(len(row[c]) for row in cells) for c in range(ncols)]
        if form == "labelled":
            ws = [max(w, len(clabels[c])) for c, w in enumerate(ws)]

        def line(row):
            return " ".join(s.rjust(w) for s, w in zip(row, ws))

        if form == "grid":
            lines = [line(row) for row in cells]
        else:
            lw = max(len(corner), max(len(s) for s in rlabels))
            lines = [corner.rjust(lw) + "  " + line(clabels)]
            lines += [r.rjust(lw) + "  " + line(row) for r, row in zip(rlabels, cells)]
        return "\n".join(lines), max(len(s) for s in lines)

    w = max([3, len(corner) + 1] + [len(s) + 1 for s in rlabels + clabels])
    w = max([w] + [len(s) + 1 for row in cells for s in row])
    if form == "sheet":
        rule = "+" + "+".join(["-" * w] * (ncols + 1)) + "+"
        lines = [rule]
        for head, row in [(corner, clabels)] + list(zip(rlabels, cells)):
            lines += ["|" + "|".join(s.rjust(w) for s in [head] + row) + "|", rule]
    else:
        rule = "+" + "-" * w + "+" + "-" * (ncols * w + ncols - 1)
        lines = [rule, "|" + corner.rjust(w) + "|" + " ".join(s.rjust(w) for s in clabels), rule]
        lines += ["|" + r.rjust(w) + "|" + " ".join(s.rjust(w) for s in row) for r, row in zip(rlabels, cells)]
    return "\n".join(lines), len(lines[0])
