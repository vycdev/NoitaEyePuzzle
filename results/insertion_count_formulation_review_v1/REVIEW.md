# Cumulative-count formulation review

## Finding

Section 4.3's suggestion to represent a card's position as cumulative side counts is already present in the saved fixed-insertion formulation. It is a useful encoding/propagation direction, but it supplies no new observable or independent constraint family. The external document itself presents this as a proposed search reformulation conditioned on the mechanism being correct, not as a proved exclusion or mechanism result ([public FINDINGS.md §4.3](https://github.com/trapperl/noita-eye-puzzle/blob/main/FINDINGS.md#L201-L213)).

The local formulation splits the deck at insertion rank `k`. For a first occurrence of label `c`, let `U_e` be the same-side labels that have not yet been emitted in that reset body, including `c`. Let `O_L` be the unknown left order from outer edge toward the pivot, and `O_R` the right order from outer edge toward the pivot. Define

```text
q_e = |U_e n prefix(O_side, c)|
rank_e = q_e                    if c is left
rank_e = N - 1 - q_e            if c is right
```

These are exactly cumulative counts of labels on one side of `c`. They are the subset-rank constraints used by `insertion_first_order_v1/solver.py`, and attempt 04 enumerates left/right palettes and orders from those counts without card-by-time positions.

For a repeated nonpivot output, the saved affine theorem gives

```text
rank_e = k + 1 + |S_e| - S_{s?S_e} L_s - (|S_e|+2)L_c
```

where the set `S_e` is determined by the output history and owner routing. The immediate pivot repeat has rank `k`. These repeated ranks depend on side bits and history, not on the unknown order of never-emitted labels. This is the other half of the cumulative-count representation already present locally.

There is a useful exact bridge when known plaintext is available. If a plaintext symbol `a` first occurs at event `e` and repeats at `f`, its stationary rank must satisfy both equations:

```text
K[a] = q_e                         (first event, left)
K[a] = N - 1 - q_e                 (first event, right)
K[a] = k+1+|S_f|-SL_s-(|S_f|+2)L_c  (repeat event)
```

Eliminating `K[a]` makes `q_e` equal to the repeated affine expression on the left, or `N-1` minus it on the right. This is a stronger propagation constraint than merely requiring first-event ranks to belong to an allowed palette. It combines the existing first-order and repeated-rank equations directly; it does not add information beyond the exact fixed-insertion model or its literal replay. The current known-plaintext solver already enforces the same relationship through its exact rank bindings and replay propagation, though it does not expose this subset-count equality as a separate propagator.

## Evidence

`equivalence_check.py` generated 45 synthetic configurations for `N=3..7`, including `k=0`, `k=N-1`, and interior `k`, with three reset bodies per configuration. It checked 506 first-occurrence subset-count ranks and 2,599 affine repeated-event ranks against literal insertion replay; all matched. This confirms the equations for the tested synthetic cases, not the external mechanism claim or any real-message model.

The known-plaintext exact solver is already variable in both deck size and insertion depth. The previously saved generalized synthetic run reports 20/20 matches with literal replay, including endpoint cases `N=7,k=0`, `N=7,k=6`, `N=83,k=0`, and `N=83,k=82`. Attempt 04's `search(case, ...)` is likewise generic in `n,k`: its operative formulas use the supplied `n,k`, and its side counts permit empty left or right sides. Its saved full-size inputs happen to use `N=83,k=41`.

## Interface and limits

Attempt 04 has no command-line parser. Its JSON entry shape is:

```json
{
  "index": 0,
  "seed": 2026100840,
  "n": 83,
  "k": 41,
  "inventory_m": 20,
  "sidebit_labels": [0, 1],
  "selected_sidebits": [1, 0],
  "cipher_bodies": [[22, 23], [22, 24]]
}
```

`sidebit_labels` must be exactly `0..n-1` except the common first pivot, and `selected_sidebits` aligns one-for-one with those labels. The bodies must be nonempty integer-label sequences in range and share the same first pivot. The selected left bits must sum to `k`; right count must be `n-k-1`; `0 <= k < n`. `inventory_m` is the maximum anonymous palette support. The callable is `search(case, per_palette_cap=10000, total_side_cap=2000000, max_extra_per_side=2)` in `results/insertion_first_order_v1/attempt_04/solver.py`. It does not accept plaintext, a planted deck, or a planted rank palette.

The current attempt 04 palette menu checks at most two additional ranks per side. If `m-|R|` is larger, a no-match result is explicitly menu-limited; it cannot be called an exhaustive exclusion. Per-palette and per-side node caps also produce unknown outcomes. Generality in `n,k` does not remove those search limits.

## Scope

This review uses the public design text, local solver/design code, and generated synthetic artifacts only. It makes no claim about actual ciphertext, plaintext, an unknown key, or a mechanism family exclusion.
