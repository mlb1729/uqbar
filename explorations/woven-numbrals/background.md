# Woven numbrals: context for other agents

The exploration models variations on a binary ripple-carry adder. This note is the context so far: the general operator, the first family of scalings, and the skip-chain carry rule. It is not a claim that the variants have been classified.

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

## Skip chains

A later carry rule does not scale `z`. It rewires bits. `phi` sends the carry-out of bit position `n` to exactly one carry-in position `phi(n)`, and different positions go to different places. A position `phi` never hits has no incoming wire, so its carry-in is 0. Those positions are the anchors. An anchor still sends its own carry-out along `phi`.

The `j`-th anchor, for `j = 1, 2, 3, ...`, is bit `2^(j-1) - 1`: 0, 1, 3, 7, 15, and so on. The chain that begins there steps by `2^j`: 2, then 4, then 8, then 16, and so on. So bit 0 carries to 2, 4, 6, ...; bit 1 carries to 5, 9, 13, ...; bit 3 carries to 11, 19, ...; bit 7 carries to 23, 39, .... Ordinary addition is the one-anchor case `phi(n) = n + 1`. The rule `f(z) = 4*z` is `phi(n) = n + 2`, whose anchors are bits 0 and 1.

For `n >= 0`, let `m = n + 1` and let `s = m AND -m`, the least set bit of `m`. Then

```
phi(n) = m + 2*s - 1
```

which is `n + 2*s`. If `s = 2^v`, then `n` lies on the chain anchored at `2^v - 1` with step `2^{v+1}`.

This `phi`, shifted by one, is OEIS A100710 (offset 1): `phi(n) = A100710(n+1)`. The entry's formula `a(m) = 2*(m AND -m) + m - 1` is the same expression. Its missed positive values 1, 3, 7, 15, ... are these anchors apart from 0, which lies outside that entry's positive domain. Terms from the entry are copyright the OEIS Foundation, Inc., and used here under CC BY-SA 4.0.

The carry rule `f` scatters `z`: the bit at position `n` in `z` moves to position `phi(n)` in `f(z)`, and every other bit of `f(z)` is 0. Because `phi` never collides, the set bits of `f(z)` are exactly those images. A walk over the set bits of `z` is enough.

`woven` is the table `T(n, k) = n +_f k` under this `f`, origin 0. The corner `n, k` from 0 through 7 is:

```
   0  1  2  3  4  5  6  7
0  0  1  2  3  4  5  6  7
1  1  4  3  6  5 16  7 18
2  2  3 32 33  6  7 36 37
3  3  6 33 36  7 18 37 48
4  4  5  6  7 16 17 18 19
5  5 16  7 18 17 20 19 22
6  6  7 36 37 18 19 48 49
7  7 18 37 48 19 22 49 52
```

The largest entry there is 52. By `n` or `k` equal to 9 the values already reach 2052. Two OEIS subsequence searches on 2026-12-13 found no hit: antidiagonals 4 through 6 as `4,6,32,6,4,5,5,33,33,5,5,6,16,6,36`, and row 2 of this corner as `2,3,32,33,6,7,36,37`. That is not a proof of absence.

## Where the code is

- `plusf.py` defines `plus_f`, `scale`, and `FIRST_RULES`. The library `ripple` now also provides `plus_f` and `scale`.
- `woven-numbrals.py` is the jam script. It builds the five scaled tables, and defines `phi`, `f`, `phi_seq`, `f_seq`, and `woven`.
- `test-plan.md` and `check_tables.py` are the first batch, the five scalings.
- `test-plan-skip.md` and `check_skip.py` are the skip-chain checks. They assume the first batch has already passed.

## Not in this note

Negative operands, any other wiring `phi`, and whatever "woven" is to mean beyond this adder.
