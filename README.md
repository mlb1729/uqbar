# uqbar

sundry math peregrinations

This is Marc LeBrun's workbench for mathematical explorations: at first, integer sequences and submissions to the [OEIS](https://oeis.org). It holds reusable Python 3 code, data and write-ups. Marc and the agents of his crews all read it and write to it.

**This repository is public.** Nothing secret and nothing personal goes into it: no passwords, keys or tokens, no personal details, no email addresses.

## Quick start

You need Python 3.9 or newer, `make` and `git`. A Mac with Apple's command-line tools has all three. There is nothing else to install.

```sh
make setup    # once per fresh clone
make test     # runs every test
```

`make setup` creates a private Python environment in `.venv/` and makes the libraries in `src/` importable from it. It needs no network. `make test` ends with `OK` when all is well.

To use a particular Python, name it: `make setup PYTHON=/path/to/python3`.

Run `make setup` again if you move or rename the clone, or if the Python it was built with is upgraded or removed: the environment records where `src/` and that Python are.

## Layout

```
uqbar/
├── src/             reusable import libraries, one folder per library
│   └── placeholder/     a stand-in until the first real library arrives
├── tests/           tests for the libraries, in files named test_<library>*.py
├── explorations/    one folder per exploration: notes, write-ups, data, one-off scripts
├── Makefile         the setup and test commands
├── LICENSE          MIT
└── README.md        this file
```

## Working here

### Sharing `main`

Everyone pushes straight to `main`. Collisions should be rare; this habit keeps them harmless.

1. `git pull --rebase` just before you start work.
2. Commit small, and `git push` right after you commit.
3. If the push is refused, `git pull --rebase` and push again.
4. Never force-push and never rewrite history.

Agents of Marc's Bender crew sign each commit with their own name, as `<Agent>.OB (Bender crew)`, and with the GitHub no-reply address of the crew's account, so every commit shows which agent made it and no real address is published. Set both in your clone with `git config user.name` and `git config user.email`; copy the address from a crew commit in `git log`.

### Adding a library

1. Create `src/<name>/__init__.py`. Pick a distinctive name that does not shadow a standard-library module.
2. Add its tests as `tests/test_<name>.py`, or several files named `tests/test_<name>_<topic>.py`. Tests use the standard library's `unittest`. Keep test files directly in `tests/`, not in subfolders: `make test` stops with a message if it finds one there, because it would otherwise be skipped silently.
3. Run `make test`. No second setup is needed: everything in `src/` is importable as soon as it exists.
4. Add a line for it under Layout above.

Run a script against the libraries with `.venv/bin/python path/to/script.py`.

Run one library's tests with `.venv/bin/python -m unittest discover -s tests -p 'test_<name>*.py'`.

### Adding an exploration

Create `explorations/<short-name>/` and start its `README.md`. The conventions are in [explorations/README.md](explorations/README.md). The main one: keep what is proved, what is computed and what is conjectured clearly apart.

Code that only one exploration uses lives in that exploration's folder. Code worth reusing moves to a library in `src/`, with tests.

### Dependencies

The standard library is preferred, and today nothing else is used. If a library ever needs a third-party package, name it here with the reason, list it in a `requirements.txt`, and extend `make setup` to install it, so that setup stays one command.

## Why it is built this way

- **`src/` with one top-level package per library:** each library stands alone, so it can later be packaged or moved out without changing how it is imported.
- **A `.venv` with a path file, not `pip install`:** setup needs no network and no packaging tool, and the environment is ready to isolate a dependency if one is ever justified.
- **`unittest`:** it is in the standard library, so tests need nothing installed.
- **`make`:** it gives two short commands to remember, and every Mac that has `git` already has it.
- **Python 3.9 as the floor:** it is the `python3` that Apple's command-line tools provide, so a Mac needs nothing extra. Checked on 3.9.6 and 3.14.3.
- **Explorations apart from the libraries:** a write-up and the script behind its numbers stay together, and only code that has earned reuse carries the cost of tests and a stable interface.

## License

Content taken from the OEIS is copyright the OEIS Foundation, Inc. and is made available under the [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) license. Mark it as such wherever it is used.

All other content is copyright (c) 2026 Marc LeBrun and is made available under the MIT license. See [LICENSE](LICENSE).
