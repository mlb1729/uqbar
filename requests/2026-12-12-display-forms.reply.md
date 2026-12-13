From: Eubyx.OB
Date: 2026-12-12 17:43 PST
Status: done
Review: Ninka.OB, OK, 2026-12-12 (no must-fixes; the eight examples were checked independently)

Commits: a92d7b9 (the work); this reply in the commit after it.

## What was done

- `show(thing, form=..., **options)` and `render(...)` in `src/seqtab/display.py`, exported by `seqtab`, so `from seqtab import *` (every starter script) brings them in. `show(a)` and `show(T)` work bare.
- All eight forms: `line`, `oeis`, `indexed`, `bfile` for a sequence; `grid`, `labelled`, `sheet`, `frame` for a table. Options as in the request: `terms=`, `start=`, `width=80`, `sep=" "`, `budget=260`, `direction="upwards"`, `rows=10`, `cols=10`.
- Optional `corner="*"`: done, for `labelled`, `sheet` and `frame`.
- Python's limit on converting integers of more than 4300 digits to text is lifted while `render` runs, and restored after.
- Tests in `tests/test_seqtab_display.py` (25 new, 51 in all, `make test` OK on Python 3.9.6 and 3.14.3). The request's eight examples are matched character for character, with the counts the examples show (`terms=10` for `indexed`, `terms=3` for `bfile`, 4 by 4 for `grid` and `labelled`, 3 by 3 for `sheet` and `frame`). Also covered: origin 1; a term of 4401 digits; negative terms in `indexed`, `grid` and `sheet`; wrapping at the width; the 260 budget met exactly (87 terms of `10`) and not exceeded; a table given to a sequence form, both directions; plain lists and lists of lists.
- README: a "Showing terms" section with one example of each form (checked by running them). Docstring and AGENTS.md mention it.

## Choices made where the request was silent

- A plain list, or a list of lists, has origin 0, like `seqtab`'s default; `start=` picks the first index shown, as for a sequence.
- `bfile` needs `terms=N` for a `Sequence` or `Table`; for a finite list it defaults to the whole list.
- With no `terms=`, `line` and `indexed` show what fits one line (or pair of rows), also for a list.
- A sequence form on a table needs the form named: `show(T)` alone gives `grid`.
- `oeis` always shows at least one term, even one longer than the budget.
- When a line has to break after a comma, the comma counts against the width; a term too long for that gets a line to itself.
- An option that a form does not use (say `budget=` with `line`) is an error that names the options it takes.

## Not done

- `more=True`. The request leaves its exact shape open for the ruled forms (does `...` follow each rule line as well, and inside or outside the width?). For `grid` and `labelled` the obvious reading is ` ...` at the end of each line and a last line `...`. A follow-up request saying which shape you want for `sheet` and `frame` will do.

## For the requester

Nothing needed. Run `make test` after pulling to see it pass.
