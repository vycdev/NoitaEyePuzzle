# Unknown body order: phase-residue factor design (synthetic only)

Status: design and synthetic controls only. No message values, saved Eye representation, ninth body, scratch material, or prior actual-data witness was read. This artifact records no new actual-data rejection.

## Necessary bound

For width `B`, one global phase-zero block contains exactly `B` consecutive input symbols: the concatenated digit stream has three digits per symbol and a block has `3B` digits. A block starting at global symbol index `kB` is therefore a `B`-symbol window. The decoder splits those `3B` digits into three rows of length `B` and zips the rows. The output for a window depends only on the per-body digit-slot axes of bodies appearing in that window.

For each body `b`, width `B`, prefix residue `r in 0..B-1`, and one of its six digit-slot axes `a`, form all `B`-symbol windows wholly contained in that body whose local start `t` satisfies `t + r == 0 (mod B)`. Decode each window by the registered phase-zero rule and let `F[b,B,r,a]` be the number of distinct outputs in this body-only group. Cache the factor as `f[b,B,r] = min_a F[b,B,r,a]`.

In any body order `pi`, the start residue for body `b` is determined solely by its prefix set `S`: `r = (sum(length[x] for x in S)) mod B`. The full output group for body `b` contains every wholly-contained window used by `f[b,B,r]`; adding any other outputs cannot reduce support. Thus every axis assignment and order obeys

`full shared-codebook support >= Lsolo(pi,B) = max_b f[b,B, prefix_length(pi,b) mod B)`.

This is a necessary bound only. It deliberately ignores groups spanning two or more bodies, so it can be weaker than the existing 1-to-3-body factor gate. It remains valid when global blocks cross body boundaries because it uses a subset of complete global blocks and never resets a block at a body boundary.

## Exact order minimization without 8! scans

Compute the minimum of `Lsolo(pi,B)` over all body orders with a bottleneck subset dynamic program. Let `dp[0]=0`; for every subset `S` and body `b` outside it, update

`dp[S union {b}] = min(dp[S union {b}], max(dp[S], f[b,B, sum(length[x] for x in S) mod B))`.

The prefix residue depends only on the subset, not the order used to reach it, so this recurrence exactly minimizes over all `8!` orders. A value above a codebook cap would be an order-independent rejection for that width. A value at or below the cap is inconclusive. The factor cache has `8 * B * 6` entries per width; the DP has 256 states and at most 8 outgoing transitions per state. No order repeatedly scans the concatenated message stream.

For first-eight token lengths no greater than 136, this particular singleton-group bound can only be informative for `B <= 136`: wider windows cannot fit wholly in any body, so all its factors are zero. Widths 2 through 136 are a genuinely cross-body framing interval (body boundaries can split width-B windows); width 1 is included as a check but is only the trivial coordinate-relabeling case. This bound does not cover larger widths unless multi-body factors are added.

## Verification plan and limits

The frozen synthetic control uses four generated bodies, all 24 body orders, widths 2 through 5, and every `6^4` axis assignment. It checks that (1) the cached factors equal direct singleton-group enumeration, (2) the subset DP equals the exhaustive minimum over all 24 orders, and (3) the singleton bound never exceeds the exact minimum global output support over all axes for a fixed order. It also verifies that the controls include windows crossing body boundaries. These checks validate the recurrence and factor indexing; they do not establish usefulness on the Eye messages.

The existing ledger reports a fixed-order all-width minimum bound of 53 and a fixed-order width-1 screen. The width-1 factor is intrinsically order-invariant, but this document does not record an expanded actual-data result. A separately approved run must freeze the actual input source, axis/width menus, and implementation before evaluating the order-minimized factors. No previously tested transform should be relabeled as a new test.
