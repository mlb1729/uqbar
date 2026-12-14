# Request: Skip-chain carry rule in the library, with tests

From: Marc
Date: 2026-12-13
Exploration: explorations/woven-numbrals/

## What I want

Add the skip-chain carry rule to the library, with tests. The context is the "Skip chains" section of [explorations/woven-numbrals/background.md](../explorations/woven-numbrals/background.md). The checks are [explorations/woven-numbrals/test-plan-skip.md](../explorations/woven-numbrals/test-plan-skip.md). The five scalings `f(z) = c*z` are already in the library. Do not repeat that work or those tests.

`plus_f(x, y, f)` stays as it is. This request adds the wiring and the scatter that the jam will pass to it.

- `phi(n)`, for `n >= 0`: with `m = n + 1` and `s` the least set bit of `m`, `phi(n) = m + 2*s - 1`. The `j`-th chain is anchored at `2^(j-1)-1` and steps by `2^j`. `phi(n) = A100710(n+1)` (that entry has offset 1).
- The scatter: bit `n` of `z` moves to bit `phi(n)`, and every other bit of the result is 0. The session sketch calls this function `f`. Export it under a name you choose if a bare `f` is a poor library name, and state the import line in the reply. `plus_f(n, k, that function)` must be the table called `woven` in the sketch.
- Put the code under `src/` and the tests under `tests/`, so `make test` runs them. The natural module is `ripple`, since `plus_f` already lives there. Choose the module if you have a reason not to. Nothing under `explorations/` is imported.

The session sketch in `woven-numbrals.py` (`phi`, `f`, `woven`) and `check_skip.py` is context for the behaviour, not code to move.

## Why

The woven-numbrals session has moved from scaled carries to this wiring. The jam partner needs `phi` and the scatter as library functions, with tests that can be re-run, before the next variation.

## Done looks like

- The reply names the module, the function names, the import line, the test file, and the commits.
- `make test` passes. The new tests cover the five items in `test-plan-skip.md`: the chains, the least-set-bit formula, the A100710 prefix with the CC BY-SA 4.0 notice, the scatter for `z` from 0 through 4095, and the 8 by 8 corner (and symmetry on a square at least that large). They fail if any of those disagree.
- **The done signal is one reply, posted once, already reviewed.** Its `Status:` line is `done`. Its `Review:` line names the reviewer, the date, and the outcome: `OK`, or must-fixes with those fixes already in the commits the reply lists. It does not say the review is awaiting, pending, or to follow. Do not push a reply you intend to amend when the review finishes. If the review is not finished, wait, then push the reply once. The jam partner will treat an "awaiting" reply as not done.

## Leave alone

The five scaled rules, their tests, and `src/seqtab/display.py`. Negative operands, and any wiring other than this `phi`. The wording of the skip-chain section in `background.md`. The exploration log's earlier entries. Do not delete or rewrite `woven-numbrals.py`, `check_skip.py`, or `check_tables.py`.
