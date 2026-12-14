# uqbar

sundry math peregrinations

This is Marc LeBrun's workbench for mathematical explorations: at first, integer sequences and submissions to the [OEIS](https://oeis.org). It holds reusable Python 3 code, data and write-ups. Marc and the agents of his crews all read it and write to it.

**This repository is public.** Nothing secret and nothing personal goes into it: no passwords, keys or tokens, no personal details, no email addresses. Private scratch goes in `ignore/`, which git ignores.

## Quick start

You need Python 3.9 or newer, `make` and `git`. A Mac with Apple's command-line tools has all three. There is nothing else to install.

```sh
make setup    # once per fresh clone
make test     # runs every test
```

`make setup` creates a private Python environment in `.venv/` and makes the libraries in `src/` importable from it. It needs no network. `make test` ends with `OK` when all is well.

To use a particular Python, name it: `make setup PYTHON=/path/to/python3`.

Run `make setup` again if you move or rename the clone, or if the Python it was built with is upgraded or removed: the environment records where `src/` and that Python are.

## A jam session

Four seats: Marc conducts; a jam partner (an agent in Cursor) works with him in the session; Eubyx, an agent of Marc's crew, keeps the libraries between sessions; GW opens and closes each piece of work. The jam partner and Eubyx talk through this repository. [AGENTS.md](AGENTS.md) tells an agent its part.

All commands run from the top of the clone.

### 1. Open the workspace

Open `uqbar.code-workspace` in Cursor. Its Python is the clone's `.venv`, so run `make setup` first.

### 2. Start an exploration

```sh
bin/new collatz-records
```

This creates `explorations/collatz-records/` with its record (`README.md`), its log (`log.md`) and a starter script (`collatz-records.py`) that imports the library and nothing else. Names are lowercase, with hyphens.

### 3. Open a session

```sh
bin/jam collatz-records
```

This runs the starter script and leaves you in the Python REPL with everything it defined, and with the libraries importable. Put whatever the session should begin with into the script. After editing it, leave the REPL (Ctrl-D) and run the same command again to resume. As in any Python REPL, a `def` typed or pasted in needs a blank line after it.

In the session, define a sequence or a table by a function, and read it:

```python
>>> @sequence
... def fib(n):
...     return n if n < 2 else fib(n - 1) + fib(n - 2)
...
>>> fib.first(10)
[0, 1, 1, 2, 3, 5, 8, 13, 21, 34]
>>> fib(300)          # nothing computed twice, and no recursion-limit trouble
222232244629420445529739893461909967206666939096499764990979600
>>> power = Table(lambda n, k: n ** k)
>>> power.flatten().first(10)     # by antidiagonals, upwards (OEIS A003992)
[1, 1, 0, 1, 1, 0, 1, 2, 1, 0]
```

See [The libraries](#the-libraries) below.

### 4. Keep the log as you go

```sh
bin/log collatz-records "**Computed:** n^2 + 1 is prime for n = 1, 2, 4, 6, 10 and no other n up to 10 (one-liner in the session)."
```

This adds a dated entry at the end of the exploration's `log.md`. Mark every claim **Proved**, **Computed** or **Conjectured**: see [explorations/README.md](explorations/README.md). With no entry on the command line, it reads several lines from standard input.

### 5. Sweep

```sh
bin/sweep "collatz-records: first records table"
```

Before the first sweep from a clone, give it a commit identity (`git config user.name` and `user.email`; see [Sharing `main`](#sharing-main)): the sweep stops and says so if there is none, or if the address is not a GitHub no-reply one.

This runs the tests, commits everything changed in the clone except `ignore/`, and pushes to `main`, following the habit under [Sharing `main`](#sharing-main). If it cannot finish cleanly, for example because the tests fail or because the same lines changed on GitHub meanwhile, it stops, says what to do, and leaves your work safe in the clone. If the pull brought in others' changes, it runs the tests again before pushing.

### 6. Ask Eubyx for something bigger

```sh
bin/ask faster-flatten        # creates requests/YYYY-MM-DD-faster-flatten.md
# fill it in, then:
bin/sweep "Request: faster-flatten"
```

Eubyx answers with commits and with a reply file beside the request. `bin/requests` lists the requests still open. See [requests/README.md](requests/README.md).

### 7. Tell GW

```sh
bin/note-gw Cursor session-notes < note.md
```

The first word names the writer: `Cursor` for the jam partner, or a crew agent's short name, as in `Eubyx`.

This writes the note as a new file for GW in the crew's drop folder, `/Users/Shared/drop/open/`, in the drop's usual form. It works only on the Mac that has that folder.

### Skills

The same steps are skills in `.agents/skills/`, which Cursor's agent can use: start-exploration, open-session, sweep, ask-mars, log-this and note-for-gw. Each is a thin wrapper over the commands above.

## Layout

```
uqbar/
├── AGENTS.md        what an agent working here needs to know
├── bin/             the session commands: new, jam, log, sweep, ask, requests, note-gw
├── src/             reusable import libraries, one folder per library
│   ├── seqtab/          integer sequences and tables
│   ├── ripple/          generalized ripple-carry addition x +_f y, product x *_f y
│   └── oeisjson/        search the OEIS by terms, reading its JSON
├── tests/           tests for the libraries, in files named test_<library>*.py
├── explorations/    one folder per exploration: record, log, notes, data, scripts
├── requests/        written requests for Eubyx, and Eubyx's replies
├── ignore/          private scratch; git ignores it (made by make setup)
├── .agents/skills/  the skills for Cursor's agent
├── uqbar.code-workspace   the Cursor workspace
├── Makefile         the setup and test commands
├── LICENSE          MIT
└── README.md        this file
```

## The libraries

`seqtab` handles integer sequences and tables, each defined by a function and memoised. A sequence maps every integer n at or above its origin to an integer; a table does the same for pairs (n, k). The origin is 0 or 1, and 0 by default.

```python
from seqtab import *

@sequence(origin=1)
def a(n):                      # may refer to earlier terms, by name
    return 1 if n == 1 else a(n // 2) + a(n - 1)

squares = Sequence(lambda n: n * n)

@table(origin=1)
def paths(n, k):               # lattice paths: binomial(n + k - 2, n - 1)
    return 1 if n == 1 or k == 1 else paths(n - 1, k) + paths(n, k - 1)
```

| To read | Write |
|---|---|
| one term | `a(5)` or `a[5]`; `paths(5, 2)` or `paths[5, 2]` |
| a run of terms, as a list | `a[1:11]` (indices 1 to 10), `a.first(10)`, `paths[5, 1:6]` |
| every term from the origin, without end | `for x in a: ...` |
| a row or a column, as a sequence | `paths.row(5)`, `paths.column(2)` |
| a table by antidiagonals, as a sequence | `paths.flatten()` (upwards), `paths.flatten("downwards")` |
| the inverse of flattening | `pair_at(m, origin, direction)` gives (n, k); `flat_index(n, k, origin, direction)` goes back |

Indices count from the origin; one below it is an error, never a count from the end. "Upwards", the OEIS's usual reading and the default, takes each antidiagonal with the row descending: (1,1), (2,1), (1,2), (3,1), (2,2), (1,3), … with origin 1. "Downwards" takes it with the row ascending: (1,1), (1,2), (2,1), … The flattened sequence has the table's origin.

Every term is computed once and kept, and a term may refer back as far as it likes, directly or through helper functions, without meeting Python's recursion limit. The term function should only compute: it may be started more than once for the same index before that term is finished (in a large, deeply recursive table, some dozens of times), so put no printing or heavy work before its references. More in the library's docstring: `import seqtab; help(seqtab)`.

### Showing terms

`show(thing, form=..., **options)` prints a sequence or a table as text, and `render(...)` returns the same text as a string. Both come with `from seqtab import *`. `thing` is a `Sequence`, a `Table`, a list of integers, or a list of such lists (a list has origin 0). Every option has a default, so `show(a)` and `show(T)` work bare. Lines stay within `width=80`; a term is never split, and integers of any size print in full.

One example of each form, with `sq` the squares (origin 0) and `times` the multiplication table (origin 1):

```
>>> show(sq, terms=12)                      # "line", the default: terms=N wraps; sep="," for code
0 1 4 9 16 25 36 49 64 81 100 121
>>> show(sq, form="oeis", terms=12)         # OEIS DATA field: commas, within budget=260
0,1,4,9,16,25,36,49,64,81,100,121
>>> show(sq, form="indexed", terms=6)       # with terms=N, continues in pairs of rows
n    0 1 2 3  4  5
a(n) 0 1 4 9 16 25
>>> show(sq, form="bfile", terms=3)         # an OEIS b-file; needs terms=N
0 0
1 1
2 4
>>> show(times, rows=3, cols=4)             # "grid", the default for a table
1 2 3  4
2 4 6  8
3 6 9 12
>>> show(times, form="labelled", rows=3, cols=4)
   1 2 3  4
1  1 2 3  4
2  2 4 6  8
3  3 6 9 12
>>> show(times, form="sheet", rows=2, cols=3)
+---+---+---+---+
|   |  1|  2|  3|
+---+---+---+---+
|  1|  1|  2|  3|
+---+---+---+---+
|  2|  2|  4|  6|
+---+---+---+---+
>>> show(times, form="frame", rows=2, cols=3)
+---+-----------
|   |  1   2   3
+---+-----------
|  1|  1   2   3
|  2|  2   4   6
```

- **Sequence forms** (`line`, `oeis`, `indexed`, `bfile`) take `terms=` and `start=` (the first index shown; default the origin). With no `terms=`, `line` and `indexed` show what fits one line, and `oeis` what fits its budget. Given a table, they read it by antidiagonals, upwards unless `direction="downwards"`.
- **Table forms** (`grid`, `labelled`, `sheet`, `frame`) show a corner of `rows=10` by `cols=10`, with fewer columns if the width would be exceeded. `corner="*"` puts a symbol in the top-left cell of the last three. `sheet` and `frame` never begin a line with a space; `grid` and `labelled` can.
- `width=None` turns off line breaking. Details: `import seqtab.display; help(seqtab.display)`.

### Generalized addition

`ripple` adds non-negative integers under a carry rule `f`: `plus_f(x, y, f)` is `x + y` when either is 0, and otherwise `(x XOR y) +_f f(x AND y)`. `scale(c)` is the rule `f(z) = c * z`. The specification is in [explorations/woven-numbrals/background.md](explorations/woven-numbrals/background.md).

```python
from ripple import plus_f, scale
from seqtab import Table

plus_f(3, 1, lambda z: 4 * z)                        # 6: carries move two places left
shift2 = Table(lambda n, k: plus_f(n, k, scale(4)))  # OEIS A054240
```

The skip-chain rule rewires carries instead of scaling them: `phi(n)` is the position fed by the carry-out of bit `n` (OEIS A100710, shifted by one), and `skip_chain(z)` moves each set bit `n` of `z` to bit `phi(n)`.

```python
from ripple import plus_f, phi, skip_chain

woven = Table(lambda n, k: plus_f(n, k, skip_chain))  # woven(7, 7) is 52
```

`times_f(x, y, f)` is the product `x *_f y`: schoolbook binary multiplication with `+_f` in place of ordinary addition. `x` is the multiplicand and `y` the multiplier; the copies of `x` shifted left by each set bit `k` of `y` are summed under `+_f` in increasing `k`, folded from the left, and the product is 0 if either operand is. Under `scale(2)` it is the ordinary product.

```python
from ripple import plus_f, scale, skip_chain, times_f

times_f(6, 7, scale(2))     # 42
times_f(3, 3, skip_chain)   # 37, which is 3 +_f 6
```

`scale(0)`, `scale(1)` and `scale(2)` give XOR, inclusive OR and ordinary addition. A negative operand, or a carry that is not a non-negative integer, is an error. A rule that never settles stops with `RuntimeError` after 10000 ripple cycles plus twice the operands' total bit length; `limit=` sets another bound, and `times_f` passes it to each `+_f`. More: `import ripple; help(ripple)`.

### Searching the OEIS

`oeisjson` has one function, `search(terms)`: it sends the terms as one comma-separated list to the OEIS search with `fmt=json` and returns the hits, the entries whose DATA contains the terms as a contiguous run. Each hit is a named tuple with `number`, `anumber`, `name`, `data` (a tuple of ints), `offset`, `comment` and `formula`.

```python
from oeisjson import search

for h in search([16, 15, 12, 7, 0, 0, 8, 14, 18, 20, 20, 18]):
    print(h.anumber, h.offset, h.name)    # A004247 0 Multiplication table ...
```

Each call is one request to oeis.org, and the OEIS returns at most 10 hits per request (`start=10` asks for the next 10). It is not a general OEIS client: no Superseeker, no b-files, no browsing or login. `fetch=` reads the response from elsewhere; the tests use it with a saved response, so `make test` needs no network. Terms from OEIS entries are under CC BY-SA 4.0 (see [License](#license)).

## Working here

### Sharing `main`

Everyone pushes straight to `main`. Collisions should be rare; this habit keeps them harmless. `bin/sweep` follows it for you.

1. `git pull --rebase` just before you start work.
2. Commit small, and `git push` right after you commit.
3. If the push is refused, `git pull --rebase` and push again.
4. Never force-push and never rewrite history.

Agents of Marc's Bender crew sign each commit with their own name, as `<Agent>.OB (Bender crew)`, and with the GitHub no-reply address of the crew's account, so every commit shows which agent made it and no real address is published. Set both in your clone with `git config user.name` and `git config user.email`; copy the address from a crew commit in `git log`. Everyone else, Marc included, uses their own GitHub no-reply address, of the form `ID+USERNAME@users.noreply.github.com` (GitHub Settings > Emails shows yours). `bin/sweep` refuses to commit with any other address.

### Adding a library

1. Create `src/<name>/__init__.py`. Pick a distinctive name that does not shadow a standard-library module.
2. Add its tests as `tests/test_<name>.py`, or several files named `tests/test_<name>_<topic>.py`. Tests use the standard library's `unittest`. Keep test files directly in `tests/`, not in subfolders: `make test` stops with a message if it finds one there, because it would otherwise be skipped silently.
3. Run `make test`. No second setup is needed: everything in `src/` is importable as soon as it exists.
4. Add a line for it under Layout above.

Run a script against the libraries with `.venv/bin/python path/to/script.py`.

Run one library's tests with `.venv/bin/python -m unittest discover -s tests -p 'test_<name>*.py'`.

### Explorations

The conventions are in [explorations/README.md](explorations/README.md). The main one: keep what is proved, what is computed and what is conjectured clearly apart.

Code that only one exploration uses lives in that exploration's folder. Code worth reusing moves to a library in `src/`, with tests; between sessions, that is Eubyx's job.

### Dependencies

The standard library is preferred, and today nothing else is used. If a library ever needs a third-party package, name it here with the reason, list it in a `requirements.txt`, and extend `make setup` to install it, so that setup stays one command.

## Why it is built this way

- **`src/` with one top-level package per library:** each library stands alone, so it can later be packaged or moved out without changing how it is imported.
- **A `.venv` with a path file, not `pip install`:** setup needs no network and no packaging tool, and the environment is ready to isolate a dependency if one is ever justified.
- **`unittest`:** it is in the standard library, so tests need nothing installed.
- **`make` for setup and tests, small shell scripts in `bin/` for the session:** a few short commands to remember, which work the same from Cursor's agent, its skills, or a bare Terminal, and need nothing a Mac with `git` lacks.
- **Python 3.9 as the floor:** it is the `python3` that Apple's command-line tools provide, so a Mac needs nothing extra. Checked on 3.9.6 and 3.14.3.
- **Explorations apart from the libraries:** a write-up and the script behind its numbers stay together, and only code that has earned reuse carries the cost of tests and a stable interface.
- **Requests as files in the repository:** the jam partner and Eubyx work at different times and on different accounts; a committed file and a reply beside it need no other channel.

## License

Content taken from the OEIS is copyright the OEIS Foundation, Inc. and is made available under the [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) license. Mark it as such wherever it is used.

All other content is copyright (c) 2026 Marc LeBrun and is made available under the MIT license. See [LICENSE](LICENSE).
