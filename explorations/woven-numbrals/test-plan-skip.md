# Test plan: skip-chain carry rule

Checks for `phi`, the scatter `f`, and the table `woven`. The five scalings in [test-plan.md](test-plan.md) are assumed already run. Do not repeat them.

From the top of the clone:

```sh
.venv/bin/python explorations/woven-numbrals/check_skip.py
```

The script exits 0 only if every comparison matches. A mismatch names what disagreed.

## What it checks

`phi` and `f` are the functions in `woven-numbrals.py`. `woven(n, k)` is `plus_f(n, k, f)` with that `f`, origin 0.

1. **Chains.** For each anchor `2^(j-1)-1` and step `2^j`, with `j` from 1 through 6, eight steps of `phi` from the anchor land on `anchor + t * step`.
2. **Formula.** For `n` from 0 through 199, `phi(n)` equals `2*s + (n+1) - 1`, where `s` is the least set bit of `n+1`. This is A100710 at index `n+1` (that entry has offset 1).
3. **A100710 prefix.** `phi(0)` through `phi(70)` equal the 71-term DATA prefix stored in the script. Those integers are copyright the OEIS Foundation, Inc., and are included under CC BY-SA 4.0.
4. **Scatter.** For every `z` from 0 through 4095, the set bits of `f(z)` are exactly `phi(n)` for the set bits `n` of `z`, and no others. `f(0)` is 0.
5. **Corner.** `woven(n, k)` for `n, k` from 0 through 7 equals the corner in [background.md](background.md). The table is symmetric on `n, k` from 0 through 15.

## Not in this plan

The five rules `f(z) = c*z`, their OEIS tables, and any claim that `woven` is absent from the OEIS.
