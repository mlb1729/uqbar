---
name: start-exploration
description: Start a new exploration in uqbar with its record, log and starter script. Use when Marc wants to begin exploring a new question, sequence or idea.
---

# Start an exploration

1. Pick a short name for the subject: lowercase letters, digits and single hyphens, as in `collatz-records`. Use Marc's name for it if he gave one.
2. From the top of the clone, run:

   ```sh
   bin/new <name>
   ```

3. It creates `explorations/<name>/` with `README.md` (the record), `log.md` (the log) and `<name>.py` (a starter script that imports the library). If the folder already exists it stops; open that one instead.
4. Write the question into the `## Question` section of `README.md` if Marc has stated it.
5. Next, open a session (the open-session skill): `bin/jam <name>`.
