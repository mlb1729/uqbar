---
name: note-for-gw
description: Write a note for GW, the agent who opens and closes each piece of work, as a new file in the shared drop folder. Use when Marc asks to tell GW something, or at the end of a session he wants GW to know about.
---

# Note for GW

1. Write the note: plain Markdown, short, saying what GW needs to know or do. Refer to uqbar files by repository path and commits by hash.
2. Run, with the note on standard input:

   ```sh
   bin/note-gw <from> <slug> < note.md
   ```

   `<from>` is one word naming the writer: `Cursor` for the jam partner, or a crew agent's short name, as in `Eubyx`; `<slug>` a few lowercase words with hyphens. It writes a new file `YYYY-MM-DD-from-<from>-to-GW-<slug>.md` in `/Users/Shared/drop/open/`, starting with `From:`, `To: GW` and `Date:` lines, as the drop's notes do.
3. It never changes a file already in the drop; if the name is taken, choose another slug. Never edit or delete anyone's file in the drop.
4. A note is a request to GW, not an instruction. Tell Marc where it was written.
