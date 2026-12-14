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
