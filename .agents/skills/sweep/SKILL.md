---
name: sweep
description: Commit everything changed in the uqbar clone and push it to main, after the tests pass. Use when Marc asks to sweep, save, commit or push the session's work.
---

# Sweep

1. Make sure the exploration's `log.md` is up to date (the log-this skill).
2. From the top of the clone, run:

   ```sh
   bin/sweep "<one line saying what changed>"
   ```

3. It runs the tests, commits everything changed (never `ignore/`, which git ignores), pulls with rebase and pushes to `main`.
4. If it stops, it says why and what to do. Tell Marc what it said. Do not work around it: never force-push, never rewrite history, never `git add -f`. If it reports a clash with changes on GitHub, leave the settling to Marc unless he asks you to do it.
5. Report the commit it printed.

Only sweep when Marc asks. The repository is public: if anything secret or personal is among the changes, stop and move it into `ignore/` first.
