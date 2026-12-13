# Request: Display forms for sequences and tables

From: Marc
Date: 2026-12-12
Exploration: none

## What I want

Two calls, importable by every starter script:

- `show(thing, form=..., **options)` prints the text.
- `render(thing, form=..., **options)` returns the same text as a string.

`thing` is a `Sequence`, a `Table`, a plain list of integers (a finite run), or a list of such lists (a finite table). A sequence or table carries its own origin; it is never passed to these calls. Every option has a default, so `show(a)` and `show(T)` work bare.

Assumptions that hold for every form: the text is read in a fixed-width font; a line has a budget of 80 characters (`width=80`); a term is never split across lines, and a term longer than the budget gets a line to itself; integers of any size print in full, as the defined behaviour (lift Python's limit on converting very large integers to text); Marc avoids huge terms, so nothing more is wanted for them; negative terms keep their sign and alignment allows for it.

### Forms for a sequence

Examples use the squares, origin 0.

1. **`"line"`, the default** — for general communication. Terms separated by single spaces, nothing else. With no count given, as many terms as fit one line; with `terms=N`, N terms wrapped onto as many lines as needed. No line begins with a space. `sep=","` gives commas alone, for program code.

   ```
   0 1 4 9 16 25 36 49 64 81 100 121 144 169 196 225 256 289 324 361 400 441 484
   ```

2. **`"oeis"`** — for the DATA field of an OEIS submission. Commas alone. As many terms as fit a budget of 260 characters in all (`budget=260`), not counting line breaks; broken after a comma so that no line exceeds the width. `width=None` gives one unbroken line.

   ```
   0,1,4,9,16,25,36,49,64,81,100,121,144,169,196,225,256,289,324,361,400,441,484,
   529,576,625,676,729,784,841,900,961,1024,1089,1156,1225,1296,1369,1444,1521,
   ```
   (and so on, to the budget; the last line ends with a term, not a comma)

3. **`"indexed"`** — index above, term below, columns aligned. Each column is as wide as the wider of its two entries, right-aligned, columns separated by one space. The two rows are labelled `n` and `a(n)` at the left, so that no line begins with a space. When the pair of rows would exceed the width it continues as further pairs, separated by a blank line. With no count given, one pair of rows.

   ```
   n    0 1 2 3  4  5  6  7  8  9
   a(n) 0 1 4 9 16 25 36 49 64 81
   ```

4. **`"bfile"`** — nice to have. One line per term, index then term, separated by one space, in the shape of an OEIS b-file. `terms=N` is required.

   ```
   0 0
   1 1
   2 4
   ```

Options common to these: `terms=` (how many), `start=` (first index shown, default the origin).

Given a table, each of these forms applies to its flattening by antidiagonals, upwards by default (`direction="downwards"` for the other).

### Forms for a table

Examples use the multiplication table, origin 1. The corner shown is `rows=` by `cols=`, default 10 by 10, with fewer columns when the width would be exceeded. All columns are right-aligned.

5. **`"grid"`, the default** — the values alone. Each column as wide as its widest value; one space between columns.

   ```
   1 2  3  4
   2 4  6  8
   3 6  9 12
   4 8 12 16
   ```

6. **`"labelled"`** — the same with the row and column indices shown, set off only by spacing.

   ```
      1 2  3  4
   1  1 2  3  4
   2  2 4  6  8
   3  3 6  9 12
   4  4 8 12 16
   ```

7. **`"sheet"`** — a plain-text spreadsheet. Every cell has the same width: at least 3, and wide enough for the widest value or label with one space to its left. Every cell is bordered, the left edge and the top included, so every line begins with `+` or `|` and none with a space.

   ```
   +---+---+---+---+
   |   |  1|  2|  3|
   +---+---+---+---+
   |  1|  1|  2|  3|
   +---+---+---+---+
   |  2|  2|  4|  6|
   +---+---+---+---+
   |  3|  3|  6|  9|
   +---+---+---+---+
   ```

8. **`"frame"`** — the same cells, but the only rules are the ones around the label cells; among the values, spaces. Again every line begins with `+` or `|`.

   ```
   +---+-----------
   |   |  1   2   3
   +---+-----------
   |  1|  1   2   3
   |  2|  2   4   6
   |  3|  3   6   9
   ```

Forms 7 and 8 are the ones to use where leading spaces may be lost; forms 5 and 6 can begin a line with a space when a column's values differ in width.

Optional, not needed in a first pass — do them only if they cost little, otherwise leave them for a later request: `corner="*"` puts a symbol for the operation in the top-left cell; `more=True` marks that the table continues, with `...` after the last column and as a last line.

## Why

Marc reads results in the REPL and pastes them into emails, write-ups and OEIS submissions. These are the shapes he uses; today he makes them by hand.

## Done looks like

- In a session, `show` and `render` are available without a further import, and `show(a)`, `show(T)` work with no options.
- The examples above are tests, matched character for character.
- Tests also cover: origin 1; a term of more than 4300 digits; a negative term in an aligned form; wrapping at the width; the 260-character budget, met and not exceeded; a table given to a sequence form; plain lists as input.
- The README's quick reference lists the forms with one example each.

## Leave alone

Markdown tables; triangles read by rows; what a sequence shows when its bare name is typed in the REPL; any OEIS field other than the data. Marc will ask for other variations as he meets them.
