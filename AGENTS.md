# Notes for agents working in uqbar

uqbar is Marc LeBrun's workbench for mathematical explorations, at first integer sequences and the [OEIS](https://oeis.org). It holds reusable Python libraries in `src/`, with tests in `tests/`, and one folder per exploration in `explorations/`. [README.md](README.md) explains everything below at more length.

## This repository is public

Everything you commit is published. Never put in it a password, key or token, anything personal, an email address, an account name, or a host name. Keep private scratch in `ignore/`: git ignores that folder entirely and the sweep never touches it.

## Who does what

- **Marc** conducts the sessions.
- **The jam partner**, which is probably you if you are reading this in Cursor, works with Marc in a session. It writes freely under `explorations/`, runs things, keeps the exploration's log, and sweeps when Marc asks. It changes `src/` only in small ways Marc asks for on the spot.
- **Eubyx**, an agent of Marc's crew, is custodian between sessions. After a sweep it moves code that has earned reuse into a library in `src/` with tests, keeps each exploration's record current, and takes larger jobs by written request.
- **GW**, another agent of Marc's, opens and closes each piece of work.

The jam partner and Eubyx talk through this repository: requests and replies in `requests/`, logs in `explorations/`.

## Where you may write

- Anywhere under `explorations/`, and in `ignore/`.
- New files in `requests/`, made with `bin/ask`.
- `src/` and `tests/`: only the small changes Marc asks for on the spot. Anything bigger goes to Eubyx as a request.
- Nothing else without Marc's say-so: not `bin/`, the `Makefile`, this file, the READMEs, or `.agents/`.

## Commands

Run them from the top of the clone. Each also works from a bare Terminal.

| Command | What it does |
|---|---|
| `make setup` | Once per clone: creates `.venv/` and makes `src/` importable. Needs Python 3.9 or newer. |
| `make test` | Runs every test; ends with `OK`. |
| `bin/new <name>` | Starts an exploration: `explorations/<name>/` with `README.md` (the record), `log.md` and `<name>.py`, a starter script. |
| `bin/jam <name>` | Opens a session: runs `<name>.py`, then leaves you in the Python REPL with what it defined. After an edit, leave the REPL and run it again. |
| `bin/log <name> "<entry>"` | Adds a dated entry at the end of the exploration's `log.md`. |
| `bin/ask <slug>` | Creates a request for Eubyx from the form, to fill in and sweep. |
| `bin/requests` | Lists the open requests. |
| `bin/sweep "<message>"` | Runs the tests, commits everything changed, and pushes to `main`. If it can't finish cleanly it stops and says what to do. |
| `bin/note-gw <from> <slug>` | Writes a note for GW (text on standard input) as a new file in `/Users/Shared/drop/open/`. `<from>` is `Cursor` for the jam partner, or a crew agent's short name. |

Set a commit identity in your clone before the first sweep (README, "Sharing `main`"). Never force-push, never rewrite history, and never `git add -f` anything in `ignore/`.

## Keep the log as you go

In a session, append dated entries to the exploration's `log.md` as things happen (`bin/log`), not all at the end. Mark every claim in an entry as one of:

- **Proved:** with the proof, or where it is.
- **Computed:** with the range checked and the command or script that checked it.
- **Conjectured:** with the evidence.

"Computed for n up to 10^6" is not "proved". Cite sources; content taken from the OEIS is under CC BY-SA 4.0 and must say so where it is used.

## Leaving a request for Eubyx

When a job is bigger than a quick change, for example a new library function, a faster algorithm, or tidying an exploration's code into `src/`: run `bin/ask <slug>`, fill in the file it makes in `requests/`, and push it with `bin/sweep "Request: <slug>"`. Eubyx answers with commits and a `.reply.md` file beside the request. See [requests/README.md](requests/README.md).

## The libraries

`src/seqtab`: integer sequences and tables defined by a function, memoised, with flattening by antidiagonals, and `show` and `render` to print them as text (README, "Showing terms"). Each starter script imports it with `from seqtab import *`. Its docstring shows how to use it: `import seqtab; help(seqtab)` in a session.

`src/ripple`: generalized ripple-carry addition, `plus_f(x, y, f)`, the rule `scale(c)` for `f(z) = c * z`, the skip-chain rule `skip_chain` with its wiring `phi`, and the product `times_f(x, y, f)` built on `plus_f` (README, "Generalized addition"). Import it with `from ripple import plus_f, scale`, `from ripple import plus_f, phi, skip_chain` or `from ripple import plus_f, times_f`.

`src/oeisjson`: `search(terms)` asks the OEIS for entries whose DATA contains the terms, with `fmt=json`, and returns them parsed (README, "Searching the OEIS"). Import it with `from oeisjson import search`. Each call is one request to oeis.org; tests must not make one.

## Skills

`.agents/skills/` holds skills that wrap the commands above: start an exploration, open a session, sweep, ask mars (leave a request for Eubyx), log this, and note for GW.
