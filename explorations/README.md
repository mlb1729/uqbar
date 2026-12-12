# Explorations

One folder per exploration, named in lowercase with hyphens for its subject. This is where the durable record of each exploration lives: its mathematical background, its notes, its log and its write-ups. All of it is public.

Start one with `bin/new <name>` and open a session on it with `bin/jam <name>`, both from the top of the repository. The [README](../README.md) shows the whole routine.

## What goes in an exploration's folder

- `README.md`: the record itself. What the question is, where it stands, and what is known. `bin/new` starts it from the skeleton below. Eubyx keeps it current from the log.
- `log.md`: the log. Dated entries, oldest first, each new one added at the end as the work goes (`bin/log`). Earlier entries are never edited; a correction is a new entry.
- `<name>.py`: the starter script, which `bin/jam` runs before handing over the REPL. It begins by importing the library; add to it whatever the session should start with.
- Further notes and write-ups, in Markdown, as the work needs them.
- `data/`: data files, each with a line in the README saying where it came from and how to regenerate it.
- One-off scripts that produced the results. Run them with `.venv/bin/python` from the top of the repository, so they can import the libraries in `src/`. Code worth reusing moves to `src/`, with tests.

## Keep three things apart

Every claim in a record or a log is marked as one of these.

- **Proved:** give the proof, or cite where it is.
- **Computed:** checked by computation. Give the range checked and the script or command that checked it, so anyone can run it again.
- **Conjectured:** believed but not proved. Say on what evidence.

A claim moves from one heading to another only when its status really changes. "Computed for n up to 10^6" is not "proved".

## Sources

Cite what you use: OEIS A-numbers, papers, books, correspondence that is already public. Content taken from the OEIS is copyright the OEIS Foundation, Inc. and is made available under CC BY-SA 4.0; say so next to it.

## Skeleton for an exploration's README

```markdown
# <Title>

Started: YYYY-MM-DD. Last updated: YYYY-MM-DD.

## Question

## Status
One or two lines: where things stand today.

## Proved

## Computed

## Conjectured

## Sources

## Log
In [log.md](log.md).
```
