# woven-numbrals

Started: 2026-12-12. Last updated: 2026-12-14.

## Question

How does the generalized ripple-carry sum `+_f` behave, beginning with the carry rules `f(z) = 0`, `z`, `2*z`, `4*z`, and `8*z`?

## Status

`phi`, the skip-chain scatter, and the table `woven` are in the session. A library version with tests is requested in [requests/2026-12-13-skip-chains.md](../../requests/2026-12-13-skip-chains.md). The corner `n, k` from 0 through 7 is the one recorded in the log.

Generalized multiplication `*_f` is specified in [background.md](background.md). The library function is `times_f` (commit `73aa603`). An OEIS probe of the products for `scale(0)`, `scale(1)`, `scale(2)`, `scale(4)`, and `scale(8)` is requested in [requests/2026-12-14-times-oeis.md](../../requests/2026-12-14-times-oeis.md). The procedure is [probe-times-oeis.md](probe-times-oeis.md).

## Proved

For every pair of non-negative integers, `f(z) = 0` is XOR, `f(z) = z` is inclusive OR, and `f(z) = 2*z` is ordinary addition. The arguments are in [background.md](background.md).

A054240 and A400710, as defined by the carry-shift recurrences in those entries, are `+_f` for `f(z) = 4*z` and `f(z) = 8*z`.

When `f(z) = 2*z`, `*_f` is ordinary multiplication. The argument is in [background.md](background.md), Generalized multiplication.

## Computed

`check_tables.py` compared both antidiagonal readings with the OEIS DATA prefixes: A003987 (105 terms), A003986 (94), A003056 (91), A054240 (82), A400710 (91). On the corner `n, k` from 0 through 5, the XOR, OR, and sum tables match `n XOR k`, `n OR k`, and `n + k`.

```sh
.venv/bin/python explorations/woven-numbrals/check_tables.py
```

## Conjectured

## Sources

OEIS A003987, A003986, A003056, A054240, A400710. Terms taken from those entries are copyright the OEIS Foundation, Inc., and used under CC BY-SA 4.0.

## Log
In [log.md](log.md).
