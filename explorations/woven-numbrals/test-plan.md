# Test plan: first variant addition tables

Check `plus_f` on the five rules in `plusf.FIRST_RULES` by printing a small corner of each table and comparing the antidiagonal reading with the OEIS.

From the top of the clone:

```sh
.venv/bin/python explorations/woven-numbrals/check_tables.py
```

The script exits 0 only if every comparison matches. A mismatch names the OEIS entry, the flat index, and the two values.

## What it generates

For each rule, a 6 by 6 corner of `T(n, k) = n +_f k` with `n, k` from 0 through 5, labelled, via `show`. The five rules are

| Table | Rule | Compared with |
|---|---|---|
| `xor` | `f(z) = 0` | A003987, and with `n XOR k` on this corner |
| `ior` | `f(z) = z` | A003986, and with `n OR k` on this corner |
| `sum` | `f(z) = 2*z` | A003056, and with `n + k` on this corner |
| `shift2` | `f(z) = 4*z` | A054240 |
| `shift3` | `f(z) = 8*z` | A400710 |

## What it compares

The OEIS check is the start of `T` read by antidiagonals, upwards (row descending). The stored prefix is the DATA section of that entry as published, which may end in the middle of an antidiagonal. Those integers are copyright the OEIS Foundation, Inc., and are included under CC BY-SA 4.0.

Upwards and downwards are also compared with each other on that same prefix. They must agree: each of these operations is commutative, so each antidiagonal reads the same forwards and backwards.

The corner checks for XOR, OR, and ordinary sum are only on `n, k` from 0 through 5. They sit beside the proofs in [background.md](background.md); they do not extend those proofs.
