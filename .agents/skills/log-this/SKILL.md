---
name: log-this
description: Append a dated entry to a uqbar exploration's log, with each claim marked proved, computed or conjectured. Use as the session goes, whenever something is found, tried, ruled out or decided, or when Marc says "log this".
---

# Log this

1. Write the entry: what was done or found, in a few lines. Mark every claim:
   - **Proved:** give the proof or where it is.
   - **Computed:** give the range checked and the command or script that checked it.
   - **Conjectured:** give the evidence.

   Notes that are not claims (what was tried, what is next) need no mark.
2. From the top of the clone, run:

   ```sh
   bin/log <name> "<entry>"
   ```

   or, for several lines, `bin/log <name>` with the entry on standard input. It appends the entry under the date and time at the end of `explorations/<name>/log.md`.
3. Never edit or reorder earlier entries; correct one with a new entry.

Cite sources. Content from the OEIS is under CC BY-SA 4.0 and must say so where it is used.
