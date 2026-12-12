---
name: open-session
description: Open, or reopen after an edit, a Python session on a uqbar exploration, with its starter script loaded and the libraries importable. Use when Marc wants to start working on an exploration interactively.
---

# Open a session

1. From the top of the clone, in a terminal Marc can see and type in, run:

   ```sh
   bin/jam <name>
   ```

   It runs `explorations/<name>/<name>.py` and leaves Marc in the Python REPL with everything that script defined, and with the libraries in `src/` importable.
2. To pick up an edit to the script: leave the REPL (Ctrl-D, or `exit()`) and run the same command again.
3. If it says to run `make setup`, run that once and try again.

To compute something yourself without the REPL, run the script or a one-liner with the same Python, from the top of the clone:

```sh
.venv/bin/python explorations/<name>/<name>.py
.venv/bin/python -c 'from seqtab import *; print(Sequence(lambda n: n * n).first(10))'
```

Log what you find as you go (the log-this skill).
