---
name: ask-mars
description: Leave a written request for Eubyx, the crew agent who keeps uqbar's libraries, and push it. Use when a job is bigger than a quick change in the session, for example a new library function, a faster algorithm, or moving an exploration's code into src/ with tests.
---

# Ask mars (leave a request for Eubyx)

1. Choose a short slug for the job, as in `faster-flatten`.
2. From the top of the clone, run:

   ```sh
   bin/ask <slug>
   ```

   It creates `requests/YYYY-MM-DD-<slug>.md` from the form.
3. Fill in every section: what you want, why, what "done" looks like, and what to leave alone. Name the files, functions and sequences involved. Write `From:` as `Marc` or as the jam partner, whichever is asking. Nothing secret or personal: the repository is public.
4. Show Marc the request, then push it with the sweep:

   ```sh
   bin/sweep "Request: <slug>"
   ```

5. Eubyx answers later with commits and a `<same name>.reply.md` beside the request. `bin/requests` lists the requests still open.
