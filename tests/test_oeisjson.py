"""Tests for oeisjson.search, from a saved response: no network.

The fixture, tests/oeisjson_fixture.json, is the OEIS's JSON answer of
2026-12-14 to the search 16,15,12,7,0,0,8,14,18,20,20,18, cut down to the
fields that search reads and to the first comments and formula. It is from
OEIS A004247 and is copyright the OEIS Foundation, Inc., used under
CC BY-SA 4.0.
"""

import json
import pathlib
import unittest
import urllib.parse

from oeisjson import SEARCH_URL, Hit, search

FIXTURE = pathlib.Path(__file__).with_name("oeisjson_fixture.json")
TERMS = [16, 15, 12, 7, 0, 0, 8, 14, 18, 20, 20, 18]


class Recorder:
    """A stand-in for oeis.org: records each URL and returns a fixed body."""

    def __init__(self, body):
        self.body = body
        self.urls = []

    def __call__(self, url):
        self.urls.append(url)
        return self.body


def query_of(url):
    base, _, query = url.partition("?")
    return base, urllib.parse.parse_qs(query)


class TestParse(unittest.TestCase):
    def setUp(self):
        self.fetch = Recorder(FIXTURE.read_bytes())
        self.hits = search(TERMS, fetch=self.fetch)

    def test_one_hit_with_its_fields(self):
        self.assertEqual(len(self.hits), 1)
        h = self.hits[0]
        self.assertIsInstance(h, Hit)
        self.assertEqual(h.number, 4247)
        self.assertEqual(h.anumber, "A004247")
        self.assertTrue(h.name.startswith("Multiplication table read by antidiagonals"))
        self.assertEqual(h.offset, 0)
        self.assertEqual(len(h.comment), 2)
        self.assertEqual(len(h.formula), 1)

    def test_data_is_ints_and_contains_the_terms(self):
        data = self.hits[0].data
        self.assertIsInstance(data, tuple)
        self.assertTrue(all(type(t) is int for t in data))
        self.assertEqual(data[:5], (0, 0, 0, 0, 1))
        runs = [i for i in range(len(data)) if list(data[i:i + len(TERMS)]) == TERMS]
        self.assertEqual(runs, [40])

    def test_one_request_with_fmt_json_and_the_terms(self):
        self.assertEqual(len(self.fetch.urls), 1)
        base, query = query_of(self.fetch.urls[0])
        self.assertEqual(base, SEARCH_URL)
        self.assertEqual(query["fmt"], ["json"])
        self.assertEqual(query["q"], [",".join(map(str, TERMS))])
        self.assertNotIn("start", query)
        self.assertIn("q=16,15,12", self.fetch.urls[0])   # commas left readable

    def test_str_body_as_well_as_bytes(self):
        text = FIXTURE.read_text(encoding="utf-8")
        self.assertEqual(search(TERMS, fetch=Recorder(text)), self.hits)


class TestShapes(unittest.TestCase):
    def test_no_hits(self):
        for body in (b"null", b"[]", b'{"results": null}', b'{"results": []}'):
            self.assertEqual(search([1, 2, 3], fetch=Recorder(body)), [], body)

    def test_older_results_wrapper(self):
        entries = json.loads(FIXTURE.read_text(encoding="utf-8"))
        wrapped = json.dumps({"count": 1, "results": entries})
        self.assertEqual(search(TERMS, fetch=Recorder(wrapped))[0].number, 4247)

    def test_missing_optional_fields(self):
        body = json.dumps([{"number": 45, "data": "0,1,-1,2", "name": "x"}])
        h = search([0, 1], fetch=Recorder(body))[0]
        self.assertEqual((h.anumber, h.data, h.offset), ("A000045", (0, 1, -1, 2), 0))
        self.assertEqual((h.comment, h.formula), ((), ()))

    def test_offset_takes_the_first_number(self):
        body = json.dumps([{"number": 1, "data": "1", "name": "x", "offset": "1,2"}])
        self.assertEqual(search([1], fetch=Recorder(body))[0].offset, 1)


class TestArguments(unittest.TestCase):
    def test_start_is_sent(self):
        fetch = Recorder(b"null")
        search([1, 2, 3], start=10, fetch=fetch)
        self.assertEqual(query_of(fetch.urls[0])[1]["start"], ["10"])

    def test_negative_terms_are_sent(self):
        fetch = Recorder(b"null")
        search([-1, 0, 2], fetch=fetch)
        self.assertEqual(query_of(fetch.urls[0])[1]["q"], ["-1,0,2"])

    def test_bad_arguments(self):
        never = Recorder(b"null")
        with self.assertRaises(ValueError):
            search([], fetch=never)
        with self.assertRaises(TypeError):
            search([1, True], fetch=never)
        with self.assertRaises(TypeError):
            search([1, "2"], fetch=never)
        with self.assertRaises(ValueError):
            search([1], start=-1, fetch=never)
        self.assertEqual(never.urls, [])


if __name__ == "__main__":
    unittest.main()
