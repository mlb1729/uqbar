From: Eubyx.OB
Date: 2026-12-14 13:10 PST
Status: done
Review: Ninka.OB, 2026-12-14, OK

Commits: b91905c (the helper, its tests, README and AGENTS.md), af07136 (the probe script and the exploration's record and log; no fix was needed); this reply in 4a8d72a, corrected in the commit after it (the first upload still had its template placeholders).

## Result per scale

Every candidate below clears the whole bar of [probe-times-oeis.md](../explorations/woven-numbrals/probe-times-oeis.md), and for each one the entry's whole DATA equals our table read upwards by antidiagonals from its first term, at the entry's own offset: the DATA is a prefix of our table. Quoted terms are copyright the OEIS Foundation, Inc., used under CC BY-SA 4.0.

- **`scale(0)`**, two A-numbers for the same table at two offsets:
  - **A048720**, offset 0. Slice 2 (origin 0, flat indices 40 through 51) matched DATA terms 40 through 51; all 91 DATA terms agree. Matched: 16,15,12,7,0,0,8,14,10,20,20,10. The name says multiplication of binary polynomials over GF(2), "or, binary multiplication without carries": the carry-less product.
  - **A091257**, offset 1. Slice 4 (origin 1, the first 12 terms, and 10 terms from flat index 10) matched; all 78 DATA terms agree. Matched, a(10) through a(19): 4,5,8,5,8,5,6,10,12,12. The name says the same GF(2) product from (1,1), and a comment calls it A048720 from offset 1.
- **`scale(1)`**, one:
  - **A067138**, offset 0. Slice 2 matched DATA terms 40 through 51; all 85 DATA terms agree. Matched: 16,15,12,7,0,0,8,14,14,20,20,14. The name is "OR-numbral multiplication table", which is multiplication with inclusive OR as the addition. No origin-1 copy cleared the bar.
- **`scale(2)`**, two A-numbers for the same table at two offsets:
  - **A004247**, offset 0. Slice 2 matched DATA terms 40 through 51; all 102 DATA terms agree. Matched: 16,15,12,7,0,0,8,14,18,20,20,18. The name is the ordinary multiplication table, i*j for i, j >= 0.
  - **A003991**, offset 1. Slice 4 matched; all 78 DATA terms agree. Matched, a(10) through a(19): 4,5,8,9,8,5,6,10,12,12. The name is the ordinary multiplication table for i, j >= 1.
- **`scale(4)`**: none. Slice 2 and the origin-1 slice from flat index 10 returned no hit. The short prefix of slice 3 and the first 12 origin-1 terms returned crowds whose runs stop at 24 terms or fewer, all with values below 16. Row 4 returned only lists of multiples of 4 (see the proof below).
- **`scale(8)`**: none. Slice 1 (origin 0, flat indices 15 through 29, which reach 21) and the origin-1 slice from flat index 10 returned no hit; the rest went as for `scale(4)`.

Dropped near misses: **A368310** agrees with the origin-1 ordinary table for 56 terms, but it counts carryless sums and departs after that (its own comment says so); its offset is 0, so even those 56 terms line up only with our table shifted against its indexing. Runs in A331590, A216622 and A391260 stay below 16.

This matches Marc's expectations in the note: 0 and 2 present, 1 present, 4 and 8 absent. "None" means none within the note's slices and budget; it is not a proof that the OEIS lacks the table. Each search read only the first page of hits, at most 10. For the crowded queries (the first 12 origin-1 terms, the slice-3 prefix and row 4) that page is not the whole crowd; no result depends on them, since the scale-specific queries decide each scale and returned 0 to 3 hits each.

## Symmetry, and one proof

- **Computed:** for each of the five scales, `times_f(n, k, scale(c)) == times_f(k, n, scale(c))` for every `n, k` from 0 through 31, so one reading was searched. Nothing about commutativity in general is claimed.
- **Proved:** if `f(0) = 0`, as for every `scale(c)`, then `2^m *_f k = k *_f 2^m = 2^m * k`. The summands of `2^m *_f k` are distinct powers of two, so the running sum never shares a bit with the next one, and `X +_f Y = X XOR Y = X + Y` when `X AND Y = 0`. So row 4 is `4k` under all five scales: slice 5 cannot tell them apart.

## Budget

13 distinct searches, under the 30 allowed: 3 each for scales 0, 1 and 2, and 5 each for 4 and 8. Searches that serve several scales were sent once: the first 12 origin-1 terms are the same for all five, and the slice-3 prefix and row 4 are the same for scales 4 and 8. 16 requests went out: 3 were repeats after a response was cut off in transit (my count from the run; the reviewer could not check it from outside). Every search used `fmt=json`, and matching used only `number`, `name`, `data`, `offset`, `comment` and `formula`.

## The helper

- **Module:** `oeisjson` (`src/oeisjson/__init__.py`), one function, `search(terms, start=0, fetch=None)`: the terms go out as one comma-separated list to the OEIS search with `fmt=json`, and the hits come back as named tuples (`number`, `anumber`, `name`, `data` as ints, `offset`, `comment`, `formula`). It is not a general OEIS client: no Superseeker, b-files, browsing or login.
- **Import line:** `from oeisjson import search`.
- **Tests:** `tests/test_oeisjson.py`, 11 tests, read a saved response, `tests/oeisjson_fixture.json` (from A004247, CC BY-SA 4.0), so `make test` calls nothing. They fail when the helper is broken in any of seven ways I tried in a scratch copy.
- **`make test`:** 102 tests, OK, on Python 3.9.6.
- README ("Searching the OEIS", and Layout) and AGENTS.md name it.

## The record

- **Script:** `explorations/woven-numbrals/probe_times_oeis.py` runs the probe and keeps the answers in `ignore/` (not committed), so a rerun sends no searches already answered.
- **Exploration README:** the Proved, Computed and Sources sections now include the proof, the symmetry check and the table of candidates. The new log entry has the same.

## Left alone

`plus_f`, `times_f`, `scale`, `phi`, `skip_chain`, their tests, `src/seqtab/display.py`, `background.md`, the earlier log entries, `woven-numbrals.py`, `plusf.py`, `check_tables.py`, `check_skip.py` and `probe-times-oeis.md` are unchanged. `skip_chain`, `scale(3)` and the other scales were not probed. Two lines of the exploration README are stale: line 13 says the probe "is requested", and line 11 says a library version of the skip chains "is requested", though it is in `ripple` since 855e6c7. The jam can update both.

## For Marc

- Row 4 is `4k` under every scale (proved above), so slice 5 cannot find the product table for any of them. If a row is wanted in a later probe, row 3 does differ between the scales: 3 *_f 3 is 5, 7, 9, 13 and 21 for c = 0, 1, 2, 4, 8. I did not change the note.
