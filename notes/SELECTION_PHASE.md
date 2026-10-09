# October 9 selection test: frozen design

This is Step 1 of the replacement goal. The historical search is unknown;
the question is robustness to three explicit, nested reconstructions, not a
claim to recover every test any researcher ever considered. No new cipher is
proposed. All nine public records have already been exposed.

## Inputs and nulls

Use only `data/derived/messages.json`, with its existing orthodox 0..82 values
and triangle row-pair metadata. Read original values only after the source and
this specification have been frozen. A row means the numerical triangles in
one physical pair of eye rows, in their existing order. The large family also
tests up-pointing and down-pointing triangles as separate numerical rows.
Raw orientation digits are not a second alphabet in this experiment.

Each null applies one uniform permutation of labels 0..82 everywhere. This
preserves lengths, every equality/isomorphism, all shared headers, adjacency
inequalities, row boundaries and prefix-tree topology. Run two policies:
unrestricted labels, and fixing every label occurring as a leading marker.
The latter keeps markers fixed everywhere, not just at their first positions.
These nulls test numerical labeling conditional on structure; they do not test
whether the shared structure or an 83-symbol cipher arose by chance.

## Frozen operations and framing

Five operations are allowed: sum; signed consecutive-difference sum; alternating
sum starting positive; bitwise XOR; and absolute consecutive-difference sum.
The signed difference telescopes, intentionally retaining that plausible test.
Difference sums on one-element streams are zero and carry no information.

Four framing choices independently retain/remove the original marker at index0
and the original first body symbol at index1. Make those removals first, then
read forwards or backwards. Row membership follows retained original indices.
For message subsets concatenate selected framed messages in canonical message
order, then apply the operation. Include every nonempty subset; group results
by subset size. Thus all 511 subsets are tested, not only the observed three.

For a prefix trie, sum/XOR uses every distinct labeled edge once. Alternating
sign is positive at depth1 and alternates with depth. Signed/absolute differences
use child label minus parent label; the root's numeric reference is zero.
No insertion-order traversal or post-observation ordering choice is permitted.

## Three nested search families

SMALL: forward full-message sums, all nine in one group, paired with the
marker-omitted all-message prefix-trie sum. This contains the published event.
Also include the unpaired group. Every modulus 2..257 is searched.

MEDIUM adds all 4 framings x 2 directions x 5 operations. For each combination:
(a) nine individual-message features; (b) all numerical rows pooled;
(c) rows separately within each of the nine messages; (d) all concatenated
message subsets grouped by cardinality1..9. Each group is tested alone and
paired with that combination's all-message trie feature. Additionally test
all pairwise differences between the nine message-operation values for the
three linear operations; for XOR use pairwise XOR. Absolute differences are
already a separate operation and are not recursively combined here.

LARGE adds, for full and marker-omitted framing, both directions and all five
operations: (a) prefix-trie features for every nonempty message subset, grouped
by cardinality, alone and paired with the all-message trie; (b) the up/down
numerical row groups, pooled and within messages. It also adds all-message
and all-message-trie groups at reading-start offsets0..6, both directions and
all five operations, trimming after direction selection. The four medium
framings remain included. This is a specified generous family, not the full
Cartesian product of every conceivable transformation.

Deduplicate exact feature expressions within each group, modulo global sign
for linear features and parity for XOR. Remove constant expressions under the
selected null policy before counting them. In particular, zero telescoping
differences and duplicates of shared rows cannot count as independent-looking
closures. Keep other dependencies; the permutation maximum handles them.
If a paired trie duplicates a feature in its group, do not add its score twice.

## Common score and target

For n nonconstant distinct features, k zero residues modulo m, use
`I(n,k,q) = -log Pr[Binomial(n,q) >= k]`, with I=0 when k=0.
For linear/absolute operations q=1/m. For XOR q is the fraction of integers
0..127 divisible by m, including zero. A closing nonconstant paired trie adds
`-log(q)`; a nonclosing or duplicate trie adds nothing. The group requires
at least one closing feature. These are **ranking scores, not p-values**:
uniform residues and independent features are not assumed in the inference.
All significance comes from the complete maximum under relabeling.

The comparison target is fixed at `I(9,3,1/101) + log(101)`: three of nine
full-message sums plus the marker-omitted all-message trie closing modulo101.
Check that this published event reproduces, without replacing the target by
any more favorable observed statistic. Report each family's observed maximum
and the fraction of null corpora whose maximum reaches this target.

Report three modulus policies: all integers2..257; primes in that interval;
and fixed101. Fixed101 is the most favorable conditional interpretation of
the independently observed wand rule `Random(0,100) < 83`. It is not proof the
author used that rule for the Eyes, or an assigned Bayesian prior probability.
All three policies retain the same statistic/framing selection within a family.

## Budgets, decisions and controls

For each label policy use 20,000 null corpora, C++ mt19937_64 seeds
20261009101 and 20261009102 respectively, uniform Fisher-Yates via bounded
rejection sampling. Use identical nulls for every family/modulus comparison.
Record exceedance counts, add-one randomization estimates and 95% Wilson
intervals; preserve joint tallies for nesting checks. There is no adaptive
extension or new family after results. A 30-minute compute cap means
UNDETERMINED; partial counts must not be called the completed test.

For each modulus policy the broad-family verdict is SURVIVES if the upper
Wilson bound is below0.05 in both label policies; DOES NOT SURVIVE if the lower
bound is above0.05 in both; otherwise UNDETERMINED. Overall SURVIVES requires
the unrestricted-all-moduli result to survive. Overall DOES NOT SURVIVE
requires failure even with fixed101. Other cases are UNDETERMINED due to
prior/null sensitivity. Report smaller-family outcomes without selecting one
as the final answer. These judgments concern the frozen families only.

Before real input access: freeze implementation, this note and settings;
check transformations on explicit tiny sequences and compare compiled scores
and maxima with an independent Python brute-force evaluator for every
permutation of a small synthetic alphabet. This is code correctness, not
unknown-key recovery. Failures prohibit actual execution until disclosed and
repaired. One independent reviewer then checks the result and implementation;
further review only if that review finds a problem.

Root alone owns the new scripts and `results/selection_phase_v1/`. Generated
feature packets, binaries and bulk null maxima remain in ignored generated/;
commit their sizes, SHA-256 hashes and regeneration commands. No other corpus,
private fixture, solver or source review is part of this step.
