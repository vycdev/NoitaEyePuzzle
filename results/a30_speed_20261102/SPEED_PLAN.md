# Frozen speed plan — before any new engine timing

Prototype each of the four following candidates on the first B3 PLANT shard
and its middle (j=3) shard from939, precisely the same half-open rank ranges.
Run the old final939 engine on those ranges in the same process session.
Two short shards per candidate; no acceptance or scientific settings change.
Selection: at least1.5x aggregate paired words/second over baseline. If none,
stop NO_SPEEDUP. A passing candidate is tested on all six rules and16original
shards/rule; retain old packages for any failed control or<1.5x final speed.

1. LAZY: prune stable-order keyword DFS nodes with a partial decoder. Expected
5–100x when a first illegal reader depends on only1–3keyword symbols. A partial
emission is evaluated only if every action needed on that face path is known;
otherwise stop that body as UNKNOWN. A proved illegal reader rejects every
completion of that node. Exact DP subtree counts intersect the requested rank
interval, so skipped words remain fully accounted and tied words remain present.

2. LAZY_ALL: same but continue to other bodies when a body needs an unbound
symbol. Expected additional1–3x on opening differences. Legality is the
conjunction of nine reset bodies; UNKNOWN never rejects. Complete accepted
leaves are independently fully decoded in the unchanged physical model.

3. MEMO: ordinary complete-word DFS plus per-label failed-dependency cache.
Expected2–20x. Record exactly which word entries a failed chronological decode
consulted; cache failures by their values. Replay is valid only at the same
route/affine label and packet. Unconsulted entries cannot affect that failure.
No accepted result is cached or omitted; every accepted nominal key is emitted.
This is memoization, not an unproved alias-group quotient.

4. FAST_LEAF: precompute ciphertext predecessor times and initial shifts; skip
the first four keyword-independent emissions and use direct action indexing.
Expected1.2–2x. Predecessor times depend only on ciphertext, and the first four
emissions have no keyword dependence. Every later physical action and bank
check stays identical. This changes evaluation cost only, never accepted keys.

Also considered: an alias-orbit quotient (not used without a proved group
acting on stable-route and affine labels), bitsliced batches (divergent depths
and indirect face paths make a win uncertain), CDCL/CP with blocking clauses
(completeness possible, but encoding 1027 state paths dominates setup). They
are alternatives, not claims of implemented or timed prototypes.

All prototypes and verification are serial; count every build, setup, control,
replay and timing in MACHINE.jsonl. Only new random seeds942000000..942999999.
No new gate cohort or Eye input is generated/read/hashed.

## Pre-frozen refinement after first prototype round

PROTOTYPES_ROUND1.json preserves all first timings: mode1=2.4243x,
mode2=2.2907x, mode3=1.8326x, mode4=.8793x. Mode2 physically rejects both
131072-key shards at the root, while the native bridge repeatedly builds
large ctypes label arrays. Before a second timed round, add a packet cache
holding a strong reference plus a deep copied equality snapshot; reuse ctypes
arrays only if the input still equals that snapshot. A mutated packet rebuilds
its arrays. Count and report setup separately and include cache lookup in the
search wall timer. Test the original engine with the SAME cache, and report
both this paired ratio and old recorded-rate ratios. Expected extra10–100x
for root-pruned ranges, smaller for deep-pruned ones. This changes no native
input bytes or output acceptance; packet equality prevents stale input use.
Final selection is the aggregate paired ratio in round2, including one cached
lookup per shard, with preparation time separately charged. This is a timing
refinement after an already passing first round, not a contradiction or regrade.

## Frozen combination refinement before six-rule controls/timings

Round2 selects LAZY_ALL at4.6125x paired B3 speed. Combine it with two exact
memoizations before Stage2. First, retain the unchanged DP counts and cumulative
label offsets between calls, invalidating on ANY fixed-symbol/domain/label
change. Binary search locates the first intersecting label; every subtree still
uses the original stable-order DP and half-open ranks. Expected2–10x additional
on late short shards by removing repeated prefix-label traversal.

Second, H3 action tables factor exactly through the 1728-value function
c(w)=(w0 mod3,w1 mod3,w2 mod3,w3 mod4,w4 mod4,w5 mod4), at a FIXED route and
affine label. Evaluate the deterministic decoder on those action signatures,
then prune keyword prefixes only when no accepted signature extends them.
Emit EVERY original stable-order keyword in the requested rank interval, with
its cached text. This is function memoization and full preimage enumeration,
not an alias-orbit quotient or a claim that modular shifts act on the legal
stable-word domain as a group. The proof follows directly from all six uses
(a+w[k]) mod3/4 in H3 and the otherwise word-independent initial deck for a
fixed route. Include fixed-symbol residues when building the compatibility
trie. Expected10–100x for H3. Cap checks during signature preparation prevent
partial tables from being interpreted as absence. Controls must verify exact
key identities as well as texts and random rank partitions. No new timing has
yet used either refinement. Stage2 failures keep the corresponding old package.

## Frozen second-engine plan, after V1 sixteen-shard diagnostics

V1 is preserved under generated/v1/ plus compact V1_*.json receipts. Its
conservative rate ratios are T1=1.354,H2=1.635,B3=1.395,L1=1.662,B2=1.237,
H3=30.472. Overall remaining-gate forecast improves only1.284x when rules
below1.5x retain old engines. No acceptance or exactness argument failed.

Replace stable-order *binding* inside fully covered rank subtrees with
reader-driven keyword binding. First decompose each requested original rank
interval into disjoint complete nodes of the original DP keyword trie. At each
node, the stable prefix and supplied symbols are bound. Decode to a proved
illegal reader or first missing action dependency. Choose a missing symbol
and enumerate ALL values compatible with already-bound stable-order neighbors,
including strict increments at every descent of column IDs. This partitions
the node's complete keyword set by symbol value. If all bodies complete before
all symbols are bound, still enumerate all remaining compatible symbols and
emit every full key. If no branch is capped, add the ORIGINAL exact DP node
size to logical coverage. Never count a partly explored node as complete.

Proof: interval decomposition is a disjoint exact cover; assignment by a
chosen unbound coordinate is another disjoint cover. Stable-order inequalities
w[col[i+1]]>=w[col[i]]+[col[i]>col[i+1]] give exact chain feasibility. An illegal
reader depends only on consulted/bound coordinates, and UNKNOWN never rejects.
Every complete stable word appears once; every legal word and its full text is
emitted. Enumeration order may change; accepted key/text SETS must not.
Expected5–100x versus V1 on deep-coordinate bottlenecks. Keep the already proved
H3 action-signature path. Prototype on both original B3 shards before new
record timings. Then repeat all Stage2 controls/replays and96Stage3 shards.
No new gate cases; old settings/seeds/books/nulls/rank ranges remain frozen.
