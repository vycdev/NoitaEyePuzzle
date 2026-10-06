# Unknown body clock offset bound — v1

## Scope and status

Research only; no actual first-eight or ninth input was opened or hashed. The assigned unknown-offset variation is distinct from the common-reset rotor test: each body gets an arbitrary additive clock offset, while the rotor bijection and Q are shared.

## Necessary-bound idea

For a fixed pair of bodies, set the first offset to zero by absorbing it into Q and enumerate the relative offset d in Z/83. For each label a, combine its negative occurrence-phase sets as T_a(d)=R_0a union (R_1a-d), where R_ba={-i mod 83: label a occurs at position i in body b}. For a fixed label menu A, the minimum size of the union of translated T_a(d), over distinct assigned coordinates (normalizing the first coordinate to zero), is a necessary support lower bound for that d. The minimum over all 83 relative offsets remains valid when the body offset is unknown. This is a bound only; it does not construct x or q.

## Frozen candidate actual protocol (await parent authorization)

Use the first two bodies in the published row order. Rank labels by |R_0a|+|R_1a| descending, then label ascending; freeze the top four. Compute the exact minimum bound over all 83 relative offsets for the first three and first four labels. Run each width with a 55-second cap; any cap is UNKNOWN. Exclusion criterion: a completed lower bound greater than 30 excludes Q size at most 30 for this body pair and its arbitrary relative offset. Do not retune after opening data.

Estimated tuple count: 551,286 for width three and 44,102,880 for width four. Width four may need a tighter implementation/cap; timeout would not imply exclusion.

## Synthetic controls

`controls.py` checks the optimized normalized-coordinate enumerator against a literal injective-coordinate oracle on all 4,096 pairs of two-label set families for n=3, and on seeded n=5 families for all five offsets and a final offset minimum. Seed 2026100606. A small planted-support control checks the bound is no larger than a constructed support. Run result: PASS. These controls establish the enumeration identity on small moduli, not the actual Noita model.

## Source pins and restricted reads

Before reading, recorded SHA-256 pins:

- `scratch/luna_breadth_brief_v3.md`: EA60E081B311247C8A96D982B7D82A8765519D1CB4B46B5A2FA97C9BD5DB9806
- `scripts/clocked_rotor_union.py`: 0E8D4377BADC25ADB49B5023B10BF8CB24E5289031BBC32C97310960F73ECCE4
- `results/clocked_split_checkpoint_v1/REVIEW_RESULT.json`: 9041C76A7A5BA3F93480D45EAD6E6889EA25AB1D337C0D

The brief says the prior common-reset exclusion is out of scope for arbitrary body offsets. No additional notes/scripts searches were needed.


## Discrimination calibration

Before considering any actual run, eight seeded null surrogates were generated with eight body lengths exactly matching the published first-eight lengths and labels drawn uniformly from 0..82 (seed 2026100607). For each surrogate, the frozen first-pair top-four rule was evaluated at only d=0. Since the target statistic minimizes over all offsets, each d=0 bound is an upper bound on the eventual minimum. All eight width-four scores were 12–17 (width-three 11–15), far below K=30. This demonstrates poor exclusion power for typical streams at these lengths; it does not establish the actual statistic. Do not spend an actual-input run on this pair-only top4 menu as presently formulated.

A stronger candidate would couple all eight body offsets under one shared Q and x. A direct relative-offset grid has 83^7 settings before coordinate assignments and is not a bounded test. A useful next step must first exploit additional cycle constraints or derive a compact pairwise/multi-body relaxation whose null calibration exceeds 30 with acceptable cost. No such stronger bound is established here.
