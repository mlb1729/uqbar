# Woven numbrals: context for other agents

The exploration models variations on a binary ripple-carry adder. This note is the context agreed for the first piece of work. It is not a claim that the variants have been classified.

## Registers

Operands live in registers represented by integers, in ordinary two's complement.

- Bit 0 is the 1's place. Bit k has weight 2^k. This is Python's numbering.
- A register extends infinitely far to the left. A positive value is filled out with 0s. A negative value is filled out with 1s (sign extension). Zero is all 0s.
- Python's integers already behave this way for non-negative values: they are arbitrary-length and the unwritten bits are 0.

The operator below is specified for non-negative operands. The prototype rejects negatives rather than guessing a two's-complement extension.

## Generalized addition

A variant adder is ordinary addition except in how a carry-out is turned into the next cycle's carry-in. That rule is a function f. The operation `+_f` on non-negative integers is

```
X +_f Y =
    if X * Y == 0
        then X + Y
        else (X XOR Y) +_f f(X AND Y)
```

`X * Y == 0` is the test actually used: one of them is 0, and `X + Y` is then the other one (or 0 if both are). XOR and AND are bitwise. AND is the set of bit positions that produced a carry. f turns that pattern into the carry-in of the next ripple cycle. The same two arguments are then added under `+_f` again.

`f(z) = 2*z` is ordinary binary addition. The integer sum is unchanged by a cycle, because

```
X + Y = (X XOR Y) + 2 * (X AND Y)
```

and when one operand is 0 the sum is the other one. If the AND is already 0, the next cycle is given a 0 carry and returns the XOR, which equals the sum. If the AND is nonzero, that cycle moves the lowest doubled bit at least one place left, and both operands stay between 0 and the original sum, so only finitely many such cycles can occur.

Two further rules collapse in closed form:

- `f(z) = 0` yields XOR. The carry-in is wiped out, and the next cycle returns the XOR (or, if one operand was already 0, the other one, which is the XOR).
- `f(z) = z` yields inclusive OR. The XOR and the AND of the same pair are disjoint, so the following cycle feeds a 0 carry into f and returns their bitwise combination, which is the OR.

## The first family

The first checks use `f(z) = c * z` and the OEIS table of the operation, read by antidiagonals, origin 0. Each operation is commutative, so the upwards and downwards readings agree.

| Rule | Operation | OEIS |
|---|---|---|
| `f(z) = 0` | XOR | A003987 |
| `f(z) = z` | inclusive OR | A003986 |
| `f(z) = 2*z` | ordinary sum | A003056 |
| `f(z) = 4*z` | carries move two places left | A054240 |
| `f(z) = 8*z` | carries move three places left | A400710 |

A054240 is addition in base sqrt(2): a carry is shifted two places instead of one. A400710 shifts a carry three places, the same rule in base cbrt(2). In both entries the published recurrence is the definition of `+_f` above. Terms copied from these entries are copyright the OEIS Foundation, Inc., and used here under CC BY-SA 4.0.

## Where the code is

- `plusf.py` defines `plus_f`, `scale`, and `FIRST_RULES`.
- `woven-numbrals.py` is the jam script. It builds `xor_table`, `ior_table`, `sum_table`, `shift2_table`, and `shift3_table`.
- `test-plan.md` and `check_tables.py` print a small corner of each table and compare a prefix of the antidiagonal reading with the OEIS DATA sections.

## Not in this note

Other carry rules, negative operands, and whatever "woven" is to mean beyond this adder. Those wait on later instructions.
