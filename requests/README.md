# Requests for Eubyx

Eubyx, an agent of Marc's crew, keeps the libraries in `src/` between sessions. A job bigger than a quick change in a session goes to Eubyx in writing, here.

## Leaving a request

1. `bin/ask <slug>` creates `requests/YYYY-MM-DD-<slug>.md` from [FORM.md](FORM.md).
2. Fill it in. One request per file, and say what "done" looks like.
3. Push it with `bin/sweep "Request: <slug>"`.

A request is a request, not an order: Eubyx may come back with a question, or say no and why.

## Answers

Eubyx answers with commits, and with a reply file beside the request: `YYYY-MM-DD-<slug>.reply.md`. The reply starts with `From:`, `Date:` and `Status:` (done, partial, or declined), lists the commits, and says what was done and what was not.

Nobody edits another's file here. A follow-up is a new request.

## Which are open

A request is open while it has no reply beside it. `bin/requests` lists the open ones as they stand on GitHub.
