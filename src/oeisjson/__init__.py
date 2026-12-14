"""Search the OEIS by terms and read the results as JSON.

One function, search(terms): it sends the terms, as one comma-separated
list, to the OEIS search with fmt=json, and returns the parsed hits. A hit
is an entry whose DATA contains the terms as a contiguous run (the OEIS's own
matching). Nothing else: no Superseeker, no b-files, no browsing or login.

Use it::

    from oeisjson import search

    hits = search([16, 15, 12, 7, 0, 0, 8, 14, 18, 20, 20, 18])
    for h in hits:
        print(h.anumber, h.offset, h.name)    # A004247 0 Multiplication table ...
        h.data[:5]                             # (0, 0, 0, 0, 1): the DATA, as ints

Each hit is a Hit, a named tuple with the fields

    number    the entry's number, an int (4247)
    anumber   the same as a string ("A004247")
    name      the entry's name
    data      its DATA, as a tuple of ints
    offset    the index of the first DATA term (the first number of OFFSET)
    comment   its comments, a tuple of strings (empty if none)
    formula   its formulas, a tuple of strings (empty if none)

The OEIS returns at most 10 hits per request; start=10 asks for the next 10.
Every call is one request to oeis.org. Pass fetch= to read from elsewhere:
fetch(url) must return the response body, as bytes or str. The tests do
that, with a saved response, so they need no network.

Content taken from the OEIS is copyright the OEIS Foundation, Inc. and is
made available under CC BY-SA 4.0; say so wherever it is used.

Standard library only.
"""

import json
import urllib.parse
import urllib.request
from collections import namedtuple

__all__ = ["search", "Hit", "SEARCH_URL"]

SEARCH_URL = "https://oeis.org/search"

Hit = namedtuple("Hit", "number anumber name data offset comment formula")


def _fetch(url, timeout=30):
    request = urllib.request.Request(url, headers={"User-Agent": "uqbar-oeisjson"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def _hit(entry):
    offset = str(entry.get("offset", "0")).split(",")[0].strip()
    data = entry.get("data", "")
    return Hit(
        number=int(entry["number"]),
        anumber="A%06d" % int(entry["number"]),
        name=entry.get("name", ""),
        data=tuple(int(t) for t in data.split(",") if t.strip()),
        offset=int(offset) if offset else 0,
        comment=tuple(entry.get("comment") or ()),
        formula=tuple(entry.get("formula") or ()),
    )


def search(terms, start=0, fetch=None):
    """Return the OEIS entries whose DATA contains terms as a contiguous run.

    terms is a non-empty sequence of integers, sent as one comma-separated
    list. start skips that many hits (the OEIS pages by 10). fetch, if
    given, is called with the URL and returns the body instead of oeis.org.
    No hits gives [].
    """
    terms = list(terms)
    if not terms:
        raise ValueError("search needs at least one term")
    for t in terms:
        if isinstance(t, bool) or not isinstance(t, int):
            raise TypeError("terms must be integers, not %r" % (t,))
    if isinstance(start, bool) or not isinstance(start, int) or start < 0:
        raise ValueError("start must be a non-negative integer")
    query = {"fmt": "json", "q": ",".join(str(t) for t in terms)}
    if start:
        query["start"] = str(start)
    url = SEARCH_URL + "?" + urllib.parse.urlencode(query, safe=",")
    body = (fetch or _fetch)(url)
    if isinstance(body, bytes):
        body = body.decode("utf-8")
    parsed = json.loads(body)
    if isinstance(parsed, dict):      # an older form: {"results": [...] or null}
        parsed = parsed.get("results")
    return [_hit(entry) for entry in parsed or ()]
