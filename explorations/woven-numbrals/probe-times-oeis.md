# OEIS probe: `*_f` for five scales

A quick search for existing OEIS entries of the product table `T(n, k) = n *_f k` when `f` is `scale(c)` for `c` in `0, 1, 2, 4, 8`. Generate `T` with the library: `times_f(n, k, scale(c))`. Read tables with `seqtab`, upwards by default. Do not reimplement the antidiagonal reading.

This is a probe, not a classification. The reply lists only highly likely candidates, or says that a scale has none.

## What each scale is

| `c` | `+_f` | Product |
|---|---|---|
| 0 | XOR | carry-less product: the XOR of the shifted copies of the multiplicand |
| 1 | inclusive OR | OR of the shifted copies of the multiplicand |
| 2 | ordinary addition | ordinary product |
| 4 | carry moves two places | product under that sum |
| 8 | carry moves three places | product under that sum |

The addition tables of these same rules are already known and are not this probe: A003987, A003986, A003056, A054240, A400710. A hit on one of those is the sum, not the product.

Hints for the prose, not answers: scale 0 may be described as carryless, carry-less, or XOR multiplication. Nim-multiplication is a different product; the word "nim" alone is not a match. Scale 1 may be described as OR, IOR, or inclusive-or of shifted copies. Scale 2 is the ordinary multiplication table. Scales 4 and 8 may mention base sqrt(2) or cbrt(2), or a carry of two or three places. Wording will be irregular. Compatible wording supports a hit. It is not required.

Marc's expectations, also not answers: scales 0 and 2 should be present, scale 1 probably, scale 4 uncertain, scale 8 probably absent because it is new. If scale 2 produces no candidate, the slices are wrong. Reformulate once inside the budget below. A miss on scale 8 is a finished result.

## Slices

Work per scale, and stop early when the highly likely set is stable. Check symmetry on `n, k` from 0 through 31 before searching. If `T(n, k)` and `T(k, n)` agree there, the upwards and downwards readings agree, and one reading is enough. If they disagree anywhere on that square, say so and split the budget below across `T` and the transpose.

Origin 0. The first five antidiagonals, `n + k` from 0 through 4, are the first 15 flat terms (indices 0 through 14). Those terms stay out of the main search: they are small.

Search these slices, in this order, and skip the rest of the list once the highly likely set for that scale is stable:

1. Origin 0, upwards, flat indices 15 through 29. Fifteen terms, starting at antidiagonal `n + k = 5`.
2. If that window is still all values below 16, use flat indices 40 through 51 instead.
3. If a search returns no contiguous hit, try the first 12 flat terms of the origin-0 upwards reading, as a short prefix for a short DATA section.
4. Origin 1: the table restricted to `n, k >= 1`, upwards. First the first 12 flat terms, then 10 terms starting at flat index 10.
5. A row, only when the antidiagonal slices have produced no highly likely candidate: row 4, columns 1 through 12.

## Budget

At most 6 OEIS queries per scale, 30 in all. One query is one comma-separated list sent to the OEIS search. A refinement is another query. Request JSON (`https://oeis.org/search?fmt=json&q=...`). Read `number`, `name`, `data`, `comment`, and `formula` from that JSON. Do not scrape HTML, and do not spend the budget on natural-language processing of page text. Do not use Superseeker, do not download b-files, and do not fetch the whole encyclopedia.

A small library helper for this JSON search belongs in the toolbox if a few lines will serve the next probe too. One function is enough: terms in, parsed hits out. Choose the module. Tests of the helper must run from a saved fixture, so `make test` does not call oeis.org. The live probe may call the endpoint. Do not build a general OEIS client.

If the first window returns a crowd of accidental hits, spend one query on a deeper 12-term window (flat indices 40 through 51) or on the same window lengthened by 5 terms. That counts toward the 6.

## A highly likely candidate

Keep an entry only when all of these hold:

- Some slice of our table appears as a contiguous run in the entry's DATA, or the entry's DATA is a contiguous run of our table, and the run is at least 8 terms.
- The run contains at least one value that is 16 or greater.
- The entry is not one of the five addition tables named above.
- The name, formula, and comments do not describe a different operation. Silence is allowed. Compatible wording, in any of the irregular forms above, supports the hit.

Report every entry that clears this bar. Several can be the same table at different offsets; say so and list each A-number. Drop near misses. If nothing clears the bar, the result for that scale is none.

## What the reply should contain

For each of the five scales: the candidates, or none. For each candidate: the A-number, which slice matched, the offset (0 or 1), whether the DATA is a prefix, an interior run, or a short piece of our table, and one sentence on the wording. Quote at most 12 matched terms, and mark them as copyright the OEIS Foundation, Inc., used under CC BY-SA 4.0.

State the symmetry check (the square `0..31`) as computed. Do not prove commutativity, associativity, or distributivity.
