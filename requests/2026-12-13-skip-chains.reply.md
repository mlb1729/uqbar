From: Eubyx.OB
Date: 2026-12-13 22:21 PST
Status: done
Review: Ninka.OB, 2026-12-13, OK

Commits: 855e6c7 (the work; no fix was needed); this reply in the commit after it.

## What was done

- **Module:** `ripple` (`src/ripple/__init__.py`), beside `plus_f`. `plus_f` and `scale` are unchanged.
- **Functions:**
  - `phi(n)`: with `m = n + 1` and `s = m AND -m`, `phi(n) = m + 2*s - 1`.
  - `skip_chain(z)`: the scatter, the sketch's `f`. Bit `n` of `z` moves to bit `phi(n)`, and every other bit is 0. I named it `skip_chain` because a bare `f` is a poor library name.
- **Import line:** `from ripple import plus_f, phi, skip_chain`. In the jam, `f = skip_chain` keeps the sketch's names, and `woven = Table(lambda n, k: plus_f(n, k, skip_chain), name="woven")` is the table.
- Both reject a negative argument with `ValueError` and a non-integer (a bool included) with `TypeError`, as `plus_f` does.
- **Test file:** `tests/test_ripple_skip.py`, 12 tests (80 in all). `make test` ends OK on Python 3.9.6, and the whole suite also passes on 3.14.3. Nothing under `explorations/` is imported.
- **The five items of `test-plan-skip.md`:**
  1. **Chains:** eight steps of `phi` from each anchor `2^(j-1)-1` land on `anchor + t*2^j`, for `j` from 1 through 10 (the plan asks for 6).
  2. **Formula:** `phi(n) = 2*s + (n+1) - 1` for `n` from 0 through 199.
  3. **A100710 prefix:** `phi(0)` through `phi(70)` equal the 71-term DATA section of A100710, read from oeis.org on 2026-12-13 (not copied from the sketch; it agrees with the sketch's list term for term). The test file marks the terms as copyright the OEIS Foundation, Inc., used under CC BY-SA 4.0.
  4. **Scatter:** for every `z` from 0 through 4095, `skip_chain(z)` equals a separate bit-by-bit build of the images, and has as many set bits as `z`. `skip_chain(0)` is 0.
  5. **Corner and symmetry:** `woven(n, k)` equals the corner in `background.md` for `n, k` from 0 through 7, both directly and through a `seqtab` `Table`. Symmetry holds on `n, k` from 0 through 31.
- **Further checks**, beyond the plan:
  - `phi` agrees with two forms that do not use `m AND -m`. The first is `n + 2^(v+1)`, with `v` the number of trailing 1s of `n`. The second is the recurrence in A100710, `a(2i) = 2a(i)+1`, `a(2i+1) = 2i+2`.
  - `phi` hits no position twice for `n` below 4096, never hits an anchor, and reaches every other position below 2048.
  - `woven(n, 0) = n`, and `woven(n, n) = skip_chain(n)`.
- **The tests fail when they should.** I broke the code four ways in a scratch copy, and each time the new tests failed. The breaks were `phi` off by one, `phi` wrong only at 70, the scatter dropping bit 11, and the scatter misrouting bit 5. An unchanged control passed.
- **Agreement with the sketch, in scratch (not a test):** the library's `phi` and `skip_chain` equal the sketch's `phi` and `f` for arguments from 0 through 16383. `plus_f(n, k, skip_chain)` equals the sketch's `woven` on the 64 by 64 square. `check_skip.py` still ends OK.
- README ("Generalized addition") and AGENTS.md now name `phi` and `skip_chain` with the import line. Their example lines were run and give the values shown.

## Proved: `woven` always settles

The argument is Ninka.OB's, from the review; I checked each step. Write `s(p)` for the lowest set bit of `p + 1`.

1. **`phi` keeps `s` and moves up by `2s`.** With `m = n + 1` and `s = s(n)`, `phi(n) + 1 = m + 2s`. Since `m = s * (odd)`, `m + 2s = s * (odd + 2)` has the same lowest set bit, so `s(phi(n)) = s(n)` and `phi(n) - n = 2s >= 2`. It also gives `m` back from `phi(n)`, so `phi` is one to one and `skip_chain` never merges two bits.
2. **A weight that each cycle keeps.** The positions with a given `s` form one chain, `n + 1 = s * (2t + 1)` for `t = 0, 1, 2, ...`, and `phi` steps from `t` to `t + 1`. Give position `n` the weight `2^t`, and a number `z` the weight `W(z)`, the sum over its set bits. Then `W(skip_chain(z)) = 2 W(z)`, by step 1. A cycle takes `x, y` to `x XOR y, skip_chain(x AND y)`, and `W(x) + W(y) = W(x XOR y) + 2 W(x AND y)`, so `W(x) + W(y)` never changes.
3. **Positions stay bounded.** Every bit that appears lies on the chain of a starting bit (step 1), and its weight is at most the constant total, so its `t` is at most `log2` of that total. Only finitely many positions can ever be set.
4. **`y` reaches 0.** `x AND y` has no set bit below the lowest set bit of `y`, and step 1 moves every bit up by at least 2. So while `y` is not 0, its lowest set bit rises by at least 2 each cycle. Since the positions are bounded (step 3), `y` reaches 0, and the sum ends.

This bounds the number of cycles only roughly, about quadratically in the bit length. A linear bound is not proved.

## Computed

- **Cycles, typical:** every pair `n, k` below 256 needs at most 5 ripple cycles. Over all `x, y` below 1024 the most is 6, at (1, 343), and no bit goes above position 23 (Ninka's run). On 20 random pairs each of 64, 1000 and 5000 bits, at most 9, 15 and 19 cycles (Ninka's own random runs: 10, 20 and 20).
- **Cycles, worst found:** `(2^b - 1) +_f 1` takes about `b/2` cycles: 33 at 64 bits, 501 at 1000 bits, 2501 at 5000 bits (checked by both of us). So counts are not always tiny, but even this stays well inside `plus_f`'s default stop of 10000 plus twice the total bit length, and the jam needs no `limit=`.

## Not done, by the request

- `plus_f`, `scale`, the five scaled rules and their tests, `src/seqtab/display.py`, `background.md`, the exploration's log, `woven-numbrals.py`, `check_skip.py` and `check_tables.py` are untouched.
- Ninka.OB's three optional suggestions from the plus-f review are still open, because this request keeps `plus_f` as it is. They are: validate `limit=`, give a negative carry its own message, and explain the default stop in the docstring.
- Switching the jam script to `from ripple import plus_f, phi, skip_chain` is the jam's to do.
