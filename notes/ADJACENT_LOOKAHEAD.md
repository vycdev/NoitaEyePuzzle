# Optional latent-child consistency measurement

The stronger pruning rule is sound in the finite controls but did not
recover the frozen 83-card plant. The stable lazy decoder remains
unchanged. No Eye inference was attempted, and no bounded result is a
cipher exclusion. This lane is frozen as an optional algorithm experiment.

## Why the earlier branches failed

Instrumenting the same 100,000-node seed 8305102 search exactly reproduces
the committed Hall/degree baseline: 122,331 processed trie edges and a
maximum of 51 assigned cards. All 89,452 rejected states fail when an
already assigned ciphertext card lands at a numerical rank outside the
frozen ASCII32 set `{0,33,...,58}`. None fail on an equal-rank class or
Hall condition. Of these failures, 36,542 have 51 assigned cards, 17,432
have 50, 13,782 have 38, and 9,960 have 39.

There is no proven barrier at 45 or 51 cards. These are maxima in an
unfinished depth-first traversal. Early choices affect a returning card's
position only after other cards have rotated and swapped the deck. Broad
ready-card domains make exposed-frontier Hall filtering almost inactive;
the registered later equality windows were not the first failing condition
in this visited part of the tree.

## New exact relation

At each ready edge emitting card A, introduce its immediate child card B
as a latent initial-token variable. For an A-token candidate, the current
token deck fixes A's rank and the complete post-A permutation. The
A-token/B-token pair is compatible exactly when B's post-A rank lies in
its current rank-class domain.

Every unassigned B starts with all unassigned initial tokens; an already
assigned B has its fixed singleton token. If the same ordered A/B pair
appears at several simultaneously exposed frontiers, its matrices are
conjoined. Binary arc consistency removes pairs that have no supporting
token for the other card. Self-card relations use the diagonal. Exact
bipartite matching checks that all exposed and latent unassigned cards can
receive distinct tokens. Matching checks existence only; it does not fit
or commit a completed key. Future equal-rank correlations not represented
by these matrices remain relaxed.

This reaches constraints involving a card before its event becomes an
ordinary ready frontier, including its simultaneous appearances in other
branches. It is therefore stronger than Hall checks over exposed cards
alone. A feasible actual key satisfies every matrix and matching check.

The optimized producer represents contiguous child-rank intervals by XOR
prefix masks of the current doubled token sequence. Rotating shifts each
interval; the top/successor swap toggles the two token bits precisely when
exactly one of ranks 0/1 belongs to the rank set. Disjoint interval images
make XOR equal to their union. This changes construction cost, not the
relation.

## Controlled measurements

All 83-card runs use the unchanged prefix-matched seed 8305102, frozen rank
set, first eight streams, 122 registered suffix columns, and a
100,000-search-node limit. No true key, numeric plaintext, or codebook
fitted to the plant is supplied. The ninth stream is withheld. Its
113-symbol ciphertext shares a 20-symbol prefix with training, so 93
events are beyond that prefix. No candidate was produced to predict it.

| Method | Processed trie edges | Maximum assigned cards | Observed seconds | Outcome |
| --- | ---: | ---: | ---: | --- |
| Instrumented committed baseline | 122,331 | 51 | 7.512 | Unknown |
| Unoptimized latent rule, filtered MRV | 173,005 | 30 | 104.601 | Unknown |
| Interval masks, baseline MRV scores | 210,307 | 51 | 40.566 | Unknown |

Filtered MRV scores the smaller domains produced by the new relation and
therefore visits a different early subtree. The controlled variant keeps
the baseline exposed-domain MRV scores, degree tie-break, and ascending
token order; latent filtering can remove impossible values but cannot
promote another card at the current choice. This does not imply identical
later search states after branches are pruned.

The controlled variant rejects 17,338 states through latent arcs and 970
through latent-card injective matching. It removes 1,654,258 exposed token
candidates. It builds 370,226 matrices, represents 146,277,122 conceptual
token/rank pairs with 10,835,402 interval queries, applies 601,001 arcs,
and performs 4,159,210 arc token tests. Its 44,361 matching calls receive
2,551,318 domain-graph edges in total; this graph-size count is not a count
of recursive matching visits. The observed runtime is still about 5.4
times the baseline. Node reduction or extra processed events alone would
conceal this substantial per-node cost.

The original blind 11-card fixture remains uniquely solvable: latent
filtered MRV exhausts in 6,911 nodes; preserved baseline MRV exhausts in
6,914. Both find the true relative key and predict all 31 withheld ranks,
with 30 symbols beyond the one-symbol shared prefix. The committed
baseline needs 7,629 nodes. The new method's observed 1.04–1.20 seconds is
higher than the earlier approximately 0.8-second baseline. This richer
small fixture does not establish tractability for the common-first
83-card plant.

## Verification and archives

The optional producer leaves the stable files untouched:

```text
python scripts/adjacent_lazy_lookahead.py
```

Its deterministic stdlib controls compare 40 complete small-key searches
against all literal N4/N5 permutations, covering both MRV variants and
common-first normalization. They also check 60 arbitrary binary-relation
projections against complete injective assignments and 20,836 interval
images against materialized permutations. No actual valid literal key is
removed. Default runtime is about 0.3 seconds; output has LF newlines and no
timing fields.

Five optional original measurement records are preserved in
`results/adjacent_lazy_lookahead_attempts.json`, with original temporary
file SHA256 values and source hashes. Elapsed values are transcribed from
their original command stdout; they are measurements on this machine,
not deterministic performance claims. The first latent 83-card record preceded
the interval-mask implementation. Its original JSON and hash remain
preserved, rather than being rewritten to resemble the new producer.

```text
python scripts/adjacent_lazy_lookahead.py --replay-result results/adjacent_lazy_lookahead_attempts.json
```

Replay materializes the two saved unique SAT keys, checks training and
held-out predictions, and verifies that the three unknown records contain
no candidate or negative claim. It does not repeat the large searches.
Optional reproduction, with a separate result path:

```text
python scripts/adjacent_lazy_lookahead.py --mode search --case plant --node-limit 100000 --no-lookahead --output BASELINE.json
python scripts/adjacent_lazy_lookahead.py --mode search --case plant --node-limit 100000 --baseline-mrv --output LATENT.json
```

The meaningful finding is an exact stronger constraint with measurable
cost, plus evidence that the current bottleneck is delayed numerical-rank
coupling along card histories. The 83-card recovery gate remains unpassed.
