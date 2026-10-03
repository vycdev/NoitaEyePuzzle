# Initial-order-independent fixed-shuffle return bound

No key or plaintext is recovered. Under the already declared ASCII-minus-32
rank book, an observed `A–B–A` with A different from B excludes some fixed
shuffles for **every initial deck**, rather than only the six orders in the
earlier [screen](ROTATION_SHUFFLE.md).

The operation emits `D[p]`, rotates left by p, then sets
`new[i] = rotated[B[i]]`. Write `h = B⁻¹(0)`. After A is emitted, its position
is h, independently of the initial deck and first rank. A middle rank q
emits another card exactly when `q != h`. After that update, A's position is
`r = B⁻¹((h-q) mod 83)`. Therefore a local A–B–A exists exactly when q and r
are allowed by the rank and normalization policy.

The inherited first-eight premise is West2 body positions 20–22, values
`[12,21,12]`, already verified by the
[normalization experiment](ADJACENT_NORMALIZATION.md). This experiment reads
that pinned prose; it does not reopen or reverify the raw corpus.

| Policy | Ranks | Forbidden pairs | Excluded among the original 337 shuffles |
| --- | --- | --- | ---: |
| Letters only | 33–58 | No rank 0 | 65 |
| Collapsed spaces | 0, 33–58 | Consecutive 0,0 | 39 |
| Unrestricted spaces | 0, 33–58 | None | 7 |

For swapping slots 0 and d, the return pair is either `(0,0)` or two
nonzero ranks summing to d modulo 83. Letter-pair sums range from 66 to 116.
Thus d=34–65 fails under either policy forbidding `(0,0)`. With repeated
spaces allowed, those swaps instead force `(0,0)` and are not excluded.

For moving the selected top card to slot d, the return rank is `d-1` when
q=0; `d-q-1` when 0<q<d; and `83+d-q` when q>d. Selecting q=d would emit A
in the middle and is forbidden. This excludes d=34–66 for letters-only text,
and d=60–66 under both space policies. These seven operators fail even when
repeated spaces are allowed. Every second-card move passes this local test.

The sole scalar certificate checked all 337 declared, deduplicated shuffles
and all 83 middle ranks: 27,971 recurrence comparisons against literal deck
updates. It separately compared all 1,011 shuffle/policy support sets with a
materialized implementation. Both calculations agreed. The source menu's
`move_top_to_1` is identical to its retained name `swap_top_1`.
The run exited 0 (`6d9287`) and ROOT accepted its receipt (`21b048`).

Passing proves only isolated local support. Different observations can need
incompatible rank choices or keys. The result does not reject arbitrary
codebooks, arbitrary fixed shuffles, other operations or all possible Eye
mechanisms. It supplies no common key, complete rankwords or plaintext.

The saved certificate is `results/rotation_shuffle_aba_certificate.json`,
SHA256 `ec9c369e394f231b0f769440ae6191a7b09c59f1f67e7fce0c0a3ad06dbc240d`.
It records every shuffle, supported pair and source commitment. The source
uses only the standard library and opens source/prose files, with no model,
private/ninth input, cache, old numerical receipt or solver access. The
published menu functions are checked for exact AST identity before execution.

To reproduce in a fresh disposable checkout, create its `scratch` directory
and run:

```text
python scripts/rotation_shuffle_aba_probe.py --run --source-sha256 7250ce153c9e5eea3325ea391065b9e6fad667e9edcb4bd9bc3074dff94977de
```

The command preserves exclusive STARTED/result/failure files and refuses an
existing attempt. It is an optional scientific run, excluded from the default
rebuild. Ordinary reproduction verification checks the saved result's bytes.
