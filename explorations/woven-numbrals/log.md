# Log: woven-numbrals

Dated entries, oldest first; add each new one at the end. Mark every claim
**Proved**, **Computed** or **Conjectured** (see explorations/README.md).

## 2026-12-12 15:57

Started.

## 2026-12-13 17:31

Wrote the context note, the prototype of +_f, and the first checks.

**Proved:** for non-negative integers, f(z) = 0 is XOR, f(z) = z is inclusive OR, and f(z) = 2*z is ordinary addition. Arguments in background.md. A054240 and A400710, as defined by the carry-shift recurrences in those entries, are +_f for f(z) = 4*z and f(z) = 8*z.

**Computed:** .venv/bin/python explorations/woven-numbrals/check_tables.py. Both antidiagonal readings match the OEIS DATA prefixes: A003987 (105 terms), A003986 (94), A003056 (91), A054240 (82), A400710 (91). On n, k from 0 through 5, the XOR, OR, and sum tables match n XOR k, n OR k, and n + k. OEIS terms used there are under CC BY-SA 4.0.

## 2026-12-13 17:40

Asked Eubyx to implement +_f in the library, with tests, as specified in background.md and test-plan.md. The request is requests/2026-12-13-plus-f.md. The session sketch stays in place until that library version can be reviewed.

## 2026-12-13 17:51

Validated Eubyx's library version of +_f, commit 47b9a32, reply e7e48f4 (Ninka.OB, OK, no must-fixes).

**Computed:** make test, 68 tests, OK. An independent check, not their test file: the OEIS prefixes in tests/test_ripple.py match check_tables.py term for term; ripple.plus_f matches the session sketch for n, k from 0 through 20 on all five rules; XOR, OR and ordinary sum match on n, k from 0 through 31; plus_f(3, 1, scale(4)) is 6; antidiagonal 2 of the 4*z table is 2, 4, 2, as in A054240. Command: .venv/bin/python with that comparison, from the top of the clone, after git pull of e7e48f4.

The exploration sketch, background.md and the display forms were left unchanged. bin/jam still loads the sketch.

## 2026-12-13 18:53

Checked the proposed phi for the skip chains.

**Proved:** for n >= 0, with m = n+1 and s = m AND -m (the least set bit of m, a power of two), phi(n) = m + 2*s - 1, which is the same as n + 2*s. If s = 2^v, then n = (2^v - 1) + k*2^{v+1} for some k >= 0, so n lies on the chain anchored at 2^v - 1 whose step is 2^{v+1} = 2*s. Thus phi(n) is one step along that chain. The j-th anchor is 2^{j-1}-1 and the j-th step is 2^j. Positions with no incoming wire are exactly those anchors.

The phrase "the fourth chain skips 8" does not match the rest: twice the previous step of 8 is 16, and 7 carries to 23 = 7+16. The formula gives 16.

**Computed:** for n from 0 through 499, phi(n) as above stays on these chains, and the positions below 500 with no incoming wire are 0, 1, 3, 7, 15, 31, 63, 127, 255. Checked with .venv/bin/python from the top of the clone.

## 2026-12-13 19:01

Added phi and f to the jam script.

**Computed:** f(z) places each set bit n of z at bit phi(n), and nowhere else, for every z from 0 through 4095. Checked by .venv/bin/python from the top of the clone, loading explorations/woven-numbrals/woven-numbrals.py. The OEIS-style one-line displays (form="oeis", width=None, budget 260) begin:

phi: 2,5,4,11,6,9,8,23,10,13,12,19,14,17,16,47,... (88 terms)

f: 0,4,32,36,16,20,48,52,2048,2052,2080,2084,... (61 terms)

## 2026-12-13 19:20

**Proved:** phi(n) = A100710(n+1) for every n >= 0. A100710 has offset 1 and formula a(m) = 2*(m AND -m) + m - 1 (its A006519 form). Substituting m = n+1 is our formula phi(n) = m + 2*s - 1. Terms from that entry are copyright the OEIS Foundation, Inc., under CC BY-SA 4.0. The entry's missed values 1, 3, 7, 15, ... are our anchors apart from 0, which is outside its positive domain.

**Computed:** the DATA prefix of A100710, 71 terms, equals phi(0) through phi(70). The same run built woven(n, k) = plus_f(n, k, f) for n, k from 0 through 7 (largest entry 52) and through 9 (largest entry 2052). Loaded explorations/woven-numbrals/woven-numbrals.py with .venv/bin/python from the top of the clone. The corner through 7 is:

   0  1  2  3  4  5  6  7
0  0  1  2  3  4  5  6  7
1  1  4  3  6  5 16  7 18
2  2  3 32 33  6  7 36 37
3  3  6 33 36  7 18 37 48
4  4  5  6  7 16 17 18 19
5  5 16  7 18 17 20 19 22
6  6  7 36 37 18 19 48 49
7  7 18 37 48 19 22 49 52

## 2026-12-13 19:34

**Computed:** two OEIS subsequence searches on 2026-12-13 returned no results. The antidiagonals from the 4th through the 6th, upwards, as 4,6,32,6,4,5,5,33,33,5,5,6,16,6,36; and row 2 of the corner, 2,3,32,33,6,7,36,37. Queries were seq: searches on oeis.org. This does not prove the table is absent under every reading.

## 2026-12-13 22:19

Asked Eubyx to add phi and the skip-chain scatter to the library, with the checks in test-plan-skip.md. The request is requests/2026-12-13-skip-chains.md. The done signal asked for is one reply whose Review line already records the reviewer and the outcome, not a reply that still says the review is awaiting.

**Computed:** .venv/bin/python explorations/woven-numbrals/check_skip.py exited 0. Chains j from 1 through 6, eight steps; the least-set-bit formula for n from 0 through 199; A100710's 71-term DATA prefix against phi(0) onward (CC BY-SA 4.0); f(z) for z from 0 through 4095; the corner n, k from 0 through 7; symmetry for n, k from 0 through 15.

## 2026-12-14 11:32

Extended background.md with the requirement for generalized multiplication *_f. In X *_f Y, X is the multiplicand and Y is the multiplier. If either operand is 0, the product is 0. Otherwise the product is the left fold, in increasing bit index k, of the summands s_k under +_f: s_k is X shifted left k places when bit k of Y is set, and 0 otherwise. That fold is the required output. An implementation may use any method that matches it, including a left shift, multiplication by a power of two, or shifting a running sum. Proved: when f(z) = 2*z, *_f is ordinary multiplication, because +_f is then ordinary addition (background.md, Generalized addition) and this fold is the schoolbook expansion of X*Y. Not claimed for a general f: commutativity or associativity of *_f, or agreement of a different parenthesization. No implementation yet.

## 2026-12-14 11:47

Deferred the algebra of *_f. It is expected that *_f commutes and associates whenever +_f does, and that *_f distributes over +_f. Those arguments are not part of this session. The required value remains the left fold in background.md. One sentence to that effect is in the Generalized multiplication section.

Asked Eubyx for a library implementation of *_f, in requests/2026-12-14-times-f.md. The sanity check requested there is: with scale(2), the product agrees with ordinary multiplication for every pair of operands from 0 through 64 inclusive.

## 2026-12-14 12:59

Defined a bounded OEIS probe of the product tables T(n, k) = n *_f k for scale(0), scale(1), scale(2), scale(4), and scale(8). The procedure is probe-times-oeis.md: slices that skip the first five antidiagonals, a second reading with origin 1, at most 6 queries per scale, and a bar for a highly likely candidate. Expectations recorded there are hints, not answers. Asked Eubyx in requests/2026-12-14-times-oeis.md to run the probe and, if a few lines will serve, to add a toolbox helper that reads OEIS search results as JSON (fmt=json) so the probe does not scrape HTML. Tests of that helper are to use a saved fixture, so make test does not call oeis.org.

## 2026-12-14 13:05

Eubyx ran the OEIS probe of requests/2026-12-14-times-oeis.md, following probe-times-oeis.md, with the new library helper oeisjson.search (fmt=json).

**Computed:** for c in 0, 1, 2, 4, 8, T(n, k) = times_f(n, k, scale(c)) equals T(k, n) for n, k from 0 through 31, so one antidiagonal reading served. Slice 1 (flat 15-29) is all below 16 for c = 0, 1, 2, 4, so slice 2 (flat 40-51) was searched for those; c = 8 used slice 1. 13 distinct searches in all (16 requests, 3 of them repeats after a response was cut off in transit), at most 5 per scale. Highly likely candidates, each with its whole DATA equal to the table read upwards: c = 0, A048720 (offset 0) and A091257 (offset 1); c = 1, A067138 (offset 0); c = 2, A004247 (offset 0) and A003991 (offset 1); c = 4 and c = 8, none. Dropped: A368310 (56 terms agree with the origin-1 ordinary table, but it counts carryless sums and departs after that), and runs whose values stay below 16. Names and data from those entries are copyright the OEIS Foundation, Inc., used under CC BY-SA 4.0. Script: .venv/bin/python explorations/woven-numbrals/probe_times_oeis.py (answers kept in ignore/).

**Proved:** if f(0) = 0, then 2^m *_f k = k *_f 2^m = 2^m * k: the summands of 2^m *_f k are distinct powers of two, and X +_f Y = X XOR Y = X + Y when X AND Y = 0. So row 4 is 4k under all five scales, and slice 5 (row 4) cannot tell them apart; for c = 4 and 8 it found only lists of multiples of 4.
