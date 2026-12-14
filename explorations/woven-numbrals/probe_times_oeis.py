"""OEIS probe of the product tables T(n, k) = times_f(n, k, scale(c)), c in 0, 1, 2, 4, 8.

The procedure is probe-times-oeis.md, beside this script. Run from the top of
the clone:

    .venv/bin/python explorations/woven-numbrals/probe_times_oeis.py

Each search is one request to oeis.org with fmt=json, through oeisjson.search.
Responses are kept in ignore/probe-times-oeis/ (git ignores it), keyed by the
query, so a rerun sends only queries not yet answered; delete that folder to
ask the OEIS again. A query that serves several scales is sent once.

The steps per scale: slice 1 (origin 0, flat 15-29), or slice 2 (flat 40-51)
when slice 1 is all below 16; slice 3 (the first 12 terms) when that search
has no hit; slice 4 (origin 1: the first 12, then 10 from flat index 10);
slice 5 (row 4) only when no hit so far meets the numerical bar.

Output: the symmetry check, the queries per scale, and for every hit how its
DATA lines up with our table. Whether a hit is a highly likely candidate also
needs its wording (name, comments, formulas), judged by reading; the script
prints the name and flags the bar's numerical conditions only.

Terms printed from OEIS entries are copyright the OEIS Foundation, Inc., used
under CC BY-SA 4.0.
"""

import hashlib
import http.client
import pathlib

import oeisjson
from oeisjson import search
from ripple import scale, times_f
from seqtab import Table

SCALES = (0, 1, 2, 4, 8)
BUDGET_PER_SCALE = 6
BUDGET_TOTAL = 30
ADDITION_TABLES = {3987, 3986, 3056, 54240, 400710}   # the sums, not the products
SQUARE = 32          # symmetry on n, k from 0 through 31
READ = 400           # terms of each reading compared against a DATA section
CACHE = pathlib.Path("ignore/probe-times-oeis")

sent = []            # every query sent live, in order


def fetch(url):
    """Read a response from the cache, or ask oeis.org and keep the answer."""
    CACHE.mkdir(parents=True, exist_ok=True)
    path = CACHE / (hashlib.sha256(url.encode()).hexdigest()[:16] + ".json")
    if path.exists():
        return path.read_bytes()
    for attempt in range(3):         # a response cut off in transit is asked again
        sent.append(url)             # counted when sent, answered or not
        try:
            body = oeisjson._fetch(url)
            break
        except http.client.IncompleteRead:
            if attempt == 2:
                raise
    path.write_bytes(body)
    return body


def tables(c):
    f = scale(c)
    t0 = Table(lambda n, k: times_f(n, k, f))
    t1 = Table(lambda n, k: times_f(n, k, f), origin=1)
    return t0, t1


def asymmetric(c):
    f = scale(c)
    return [(n, k) for n in range(SQUARE) for k in range(SQUARE)
            if times_f(n, k, f) != times_f(k, n, f)]


def slices(c):
    """The slices of the note, in its order: (label, origin, first flat index, terms)."""
    t0, t1 = tables(c)
    up0 = t0.flatten()
    up1 = t1.flatten()
    first = up0[15:30]
    if max(first) < 16:
        main = ("origin 0, flat 40-51", 0, 40, up0[40:52])
    else:
        main = ("origin 0, flat 15-29", 0, 15, first)
    return {
        "main": main,
        "prefix": ("origin 0, flat 0-11", 0, 0, up0[0:12]),
        "o1 first": ("origin 1, flat 1-12", 1, 1, up1[1:13]),
        "o1 from 10": ("origin 1, flat 10-19", 1, 10, up1[10:20]),
        "row 4": ("row 4, columns 1-12", "row 4", 1, [times_f(4, k, scale(c)) for k in range(1, 13)]),
    }


def readings(c):
    t0, t1 = tables(c)
    return {0: t0.flatten()[0:READ], 1: [None] + t1.flatten()[1:READ],
            "row 4": [times_f(4, k, scale(c)) for k in range(READ)]}


def line_up(data, query, origin, start, reading):
    """Where query sits in data, and how far data agrees with our reading there.

    Returns a list of (j, s, lo, hi, whole): query found at data[j], our flat
    index of data[i] is i + s, data[lo:hi] is the longest agreeing run around
    it, whole tells whether every DATA term agrees.
    """
    out = []
    n = len(query)
    for j in range(len(data) - n + 1):
        if list(data[j:j + n]) != list(query):
            continue
        s = start - j
        def ok(i):
            m = i + s
            return 0 <= m < len(reading) and reading[m] is not None and reading[m] == data[i]
        lo, hi = j, j + n
        while lo > 0 and ok(lo - 1):
            lo -= 1
        while hi < len(data) and ok(hi):
            hi += 1
        out.append((j, s, lo, hi, lo == 0 and hi == len(data)))
    return out


def report_hits(label, origin, start, terms, hits, reading):
    """Print each hit and how it lines up; return whether any met the numeric bar."""
    print("    %s: %s -> %d hit(s)" % (label, ",".join(map(str, terms)), len(hits)))
    met = False
    for h in hits:
        tag = " (addition table)" if h.number in ADDITION_TABLES else ""
        print("      %s offset %d%s: %s" % (h.anumber, h.offset, tag, h.name[:110]))
        for j, s, lo, hi, whole in line_up(h.data, terms, origin, start, reading):
            run = h.data[lo:hi]
            if origin == "row 4":
                print("        at DATA[%d] = column %d: run DATA[%d:%d] of %d, max %d"
                      % (j, j + s, lo, hi, len(h.data), max(run)))
                continue
            kind = ("whole DATA, prefix" if whole and s == origin else
                    "whole DATA, from our flat index %d" % s if whole else
                    "run DATA[%d:%d] of %d" % (lo, hi, len(h.data)))
            bar = len(run) >= 8 and max(run) >= 16 and h.number not in ADDITION_TABLES
            met = met or bar
            print("        at DATA[%d] = our flat %d: %s, run %d, max %d%s"
                  % (j, j + s, kind, hi - lo, max(run), "  [numeric bar met]" if bar else ""))
    return met


def main():
    print("Symmetry, n, k from 0 through %d:" % (SQUARE - 1))
    for c in SCALES:
        bad = asymmetric(c)
        print("  scale(%d): %s" % (c, "T(n,k) = T(k,n) on all %d pairs" % SQUARE ** 2
                                   if not bad else "differs at %d pairs, e.g. %s" % (len(bad), bad[:3])))
    print()
    asked = set()
    for c in SCALES:
        print("scale(%d)" % c)
        sl = slices(c)
        reading = readings(c)
        steps = ["main", "o1 first", "o1 from 10"]   # slices 1 or 2, then 4
        used = 0
        candidates = False
        i = 0
        while i < len(steps):
            key = steps[i]
            label, origin, start, terms = sl[key]
            hits = search(terms, fetch=fetch)
            asked.add(tuple(terms))
            used += 1
            met = report_hits(label, origin, start, terms, hits, reading[origin])
            candidates = candidates or met
            if key == "main" and not hits:
                steps.insert(i + 1, "prefix")     # slice 3: no contiguous hit
            if i == len(steps) - 1 and not candidates and "row 4" not in steps:
                steps.append("row 4")    # step 5: only when no slice met the bar
            i += 1
        print("    queries for this scale: %d of %d" % (used, BUDGET_PER_SCALE))
        print()
    print("Distinct queries: %d of %d. Sent live this run: %d." % (len(asked), BUDGET_TOTAL, len(sent)))


if __name__ == "__main__":
    main()
