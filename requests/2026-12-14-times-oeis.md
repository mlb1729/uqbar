# Request: OEIS probe of five `*_f` product tables, and a small JSON search helper

From: Marc
Date: 2026-12-14
Exploration: explorations/woven-numbrals/

## What I want

Probe the OEIS for the product table `T(n, k) = times_f(n, k, scale(c))` for `c` in `0, 1, 2, 4, 8`. The procedure, the slices, the budget, and what counts as a highly likely candidate are in [explorations/woven-numbrals/probe-times-oeis.md](../explorations/woven-numbrals/probe-times-oeis.md). Follow that note. The reply lists only those candidates, or says that a scale has none.

Use the library on `main`: `from ripple import times_f, scale`, and `seqtab` for the antidiagonal reading. `times_f` is already there (commit `73aa603`). Do not reimplement it.

Fetch search results as JSON (`fmt=json` on `oeis.org/search`). Match on the `data` field and filter wording from `name`, `comment`, and `formula`. Do not scrape HTML.

Add a small toolbox helper for that JSON search if a few lines will serve the next probe: one function, terms in and parsed hits out, in a module you choose under `src/`, with tests under `tests/`. Test it from a saved fixture so `make test` does not call oeis.org. The live probe may call the endpoint. This is not a general OEIS client: no Superseeker, no b-files, no browse or login.

## Why

The woven-numbrals session wants to know which of these five products are already in the OEIS. A naive search misses, or floods, because of offsets, dull terms near the origin, short submissions, several legitimate copies of one table, and irregular names. The note is the bound on that search. JSON keeps the probe on structured fields.

Marc's expectations are in the note. They are hints about which misses would be surprising. They are not the answers.

## Done looks like

- The reply has one short part per scale (`0, 1, 2, 4, 8`): each highly likely A-number, the slice, the offset, and one sentence on the wording; or none. Quote at most 12 matched terms per candidate, marked copyright the OEIS Foundation, Inc., used under CC BY-SA 4.0.
- It states the symmetry check on `n, k` from 0 through 31 as computed.
- It names the helper, the import line, the test file, and the commits, or says why a helper was not worth adding and that the probe called `fmt=json` directly.
- `make test` passes, including the fixture test if you added the helper.
- **The done signal is one reply, posted once, already reviewed.** Its `Status:` line is `done`. Its `Review:` line names the reviewer, the date, and the outcome: `OK`, or must-fixes with those fixes already in the commits the reply lists. It does not say the review is awaiting, pending, or to follow. Do not push a reply you intend to amend when the review finishes. If the review is not finished, wait, then push the reply once. The jam partner will treat an "awaiting" reply as not done.

## Leave alone

`plus_f`, `times_f`, `scale`, `phi`, `skip_chain`, their tests, and `src/seqtab/display.py`. The mathematical wording of `background.md`. The exploration log's earlier entries. Do not delete or rewrite `woven-numbrals.py`, `plusf.py`, `check_tables.py`, or `check_skip.py`. Do not prove commutativity, associativity, or distributivity. Do not probe `skip_chain`, `scale(3)`, or any scale other than the five named here. Do not change the slices or the budget in `probe-times-oeis.md`.
