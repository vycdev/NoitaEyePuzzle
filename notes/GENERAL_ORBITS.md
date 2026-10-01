# Arbitrary fixed-hold base: necessary orbit support relaxation

The four-heavy-label orbit bound requires at least 18 plaintext code positions
for every allowed hold. It does **not** exclude a 27-code arbitrary base and
does not recover an Eye key or plaintext. It does narrow several specified
cycle partitions without any motif equality assumption.

## Model and orbit counts

The transition emits the selected card, swaps it with a fixed distinguished
hold, then applies one fixed permutation `B`, with `B[h]=h`. The nine bodies
reset to one common unknown deck, gauged to identity together with the base,
hold, and plaintext codes. A common arbitrary set of nonheld plaintext code
positions is allowed. The other 82 coordinates may have any disjoint cycle
partition, including additional fixed points.

Only the marker is removed from each message; all 1027 body events are used.
Every nonheld coordinate appears in the literal hold-swapping frame for
every candidate hold except the forbidden hold 66. All 83 holds are checked.
This work imports no holdswap helper and uses no motif/equal-plaintext
equations or character assignments.

For frame label `x`, `T_x` contains all observed step numbers. If `x` is in a
cycle of length `L`, its decoded cycle addresses are a translation of
`T_x modL`. Distinct coordinate labels have distinct addresses within that
cycle. Consequently the plaintext support in the cycle is at least
`|T_x modL|`. Supports in disjoint cycles add.

The initial relaxation assigns a cycle of length `L` the cost

`g[L] = L-th-smallest |T_x modL| among all 82 nonheld labels`.

Choosing `L` actual distinct labels cannot make their maximum single-label
count smaller than this quantile. A knapsack over cycle lengths totaling 82
gives a necessary bound. It may select the same favorable labels again in
different relaxed cycles, so it need not describe a possible base.

## Four-label strengthening

For each hold the four labels with largest `|T_x|` are designated heavy,
breaking ties by numeric label. For hold 0 these are 57,60,75,8. Any designation
would give a valid necessary bound; this choice is deterministic capacity
analysis, not a source-selected cipher key.

A DP state is `(covered positions, assigned heavy-label mask)`. A proposed
cycle of length `L` gets an exact subset `H` of those heavy labels. Its cost
is the maximum of:

1. The exact minimum union of the translated `T_x modL` for `x in H`, with
   distinct addresses and one address fixed to zero only by cycle rotation
   gauge.
2. The `(L-|H|)`-th-smallest residue count among the 78 nonheavy labels, or 0
   when the cycle contains no nonheavy labels.

The DP covers all 82 positions and assigns each heavy label exactly once.
The heavy-subset union primitive handles at most four labels, with finite
translation enumeration, safe union pruning, and lower/upper bound equality
shortcuts. It uses no timeout or numerical optimizer.

The cost is necessarily no greater than the actual support in any cycle
with the given heavy subset. Summing these costs and minimizing over every
cycle partition therefore remains a necessary lower bound. It deliberately
permits the same nonheavy labels to be selected in different relaxed cycles,
and omits their pairwise union and address constraints. Those omissions can
only weaken the result.

## Results

The original quantile bound is 16 or 17, depending on the candidate hold.
The four-heavy DP bound is 18 for all 82 nonforbidden holds. Thus supports
of size<=17 are excluded in this stated model, while size 27 remains unresolved.

For hold 0 the minimizing relaxed partition is:

| Cycle length | Heavy labels assigned | Relaxed support cost |
|---:|---|---:|
| 3 | 57,60,75 | 3 |
| 79 | 8 | 15 |

The sum 18 is an optimum of the relaxation, not a witness that these label
assignments or a full 18-code cipher can actually fit the data. Most labels
in the large cycle contribute only individual residue counts here; exact
translated unions of their combined outputs could be much larger.

Minimizing over all candidate holds gives stronger necessary bounds for
several fixed cycle partitions:

| Nonheld cycle lengths | Necessary common support |
|---|---:|
| 82 | 36 |
| 41+41 | 36 |
| 27+27+28 | 35 |
| 20+20+21+21 | 35 |
| 2+2+78 | 18 |

These statements constrain the specified partitions, not every arbitrary
permutation. In particular, a 27-code model with two 41-cycles is excluded,
while the general arbitrary-base model is not excluded by this probe.
No bound is interpreted as a blanket statement about natural text, whose
encoding may use different numbers of codes.

The JSON preserves each hold's heavy time sets, the complete 82-by16 cycle
cost matrix, the optimizing relaxed partition, and the five selected
partition bounds. The transcription SHA-256 is frozen from
`data/derived/messages.json`.

## Controls and reproduction

Seed 8302702 generates a shuffled arbitrary permutation fixing an unknown
hold, a shuffled common initial deck, and 27 arbitrary code positions chosen
to intersect every orbit. Its true cycle partition is 2+3+77. The nine random
plaintext sequences use the actual Eye body lengths. Literal gauge/frame
checks pass all 1027 outputs, all 82 nonheld coordinates are observed, and the
actual support is 27. Every cycle's relaxed cost is checked against its true
code support. The global necessary bound 19 correctly permits that key.
This is a known-key soundness control; no unknown-key recovery is claimed.

The exact translated-union primitive is independently checked against
ordinary set enumeration in 126 small cases. Twenty small random cycle-cost
tables compare the DP with explicit unordered cycle-partition and heavy-mask
enumeration. All controls pass.

```text
python scripts/general_orbit_probe.py
```

The stdlib computation takes about twelve seconds on the current host and
writes `results/general_orbit_probe.json` with explicit UTF-8/LF bytes.
No dependency, game execution, GUI, Git mutation, source manifest edit,
shared test-runner edit, or external posting is used.
