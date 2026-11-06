# SOUNDNESS1129 — addendum before repaired runner use

The legal key set, literal emit / swap / left-rotate circuit, naming bijection,
shared letter-action map and physical DFS of SOUNDNESS1127 are unchanged.
No language pruning, learned clauses, or state carried between cribs is added.
A stopped computation is CAPPED / UNKNOWN and never EMPTY.

Exactly two speed levers are authorized here before implementation/use:

1. **Allocation-free matching.** Snapshot current naming domains in fixed-size
arrays; augment using bit iteration and a visited-origin bit set, then compute
the same alternating-graph transitive closure. Every successful augmentation
produces a perfect matching. An edge survives iff its target's matched owner
can reach the glyph in that graph, exactly the previous alternating-cycle
criterion. Removing other edges removes no legal bijection. Failure to find a
perfect matching proves no bijection exists. The ascending bit order and stable
domain-size glyph ordering remain. Arrays and bit sets only replace temporary
vectors and std::function recursion; no match is retained across calls/cribs.

2. **Allocation-free local supports.** Iterate the same domain bits in ascending
order without constructing vectors. Precompute each immutable gate's unique
input-cell list once when constructing the topology, replacing repeated
concatenation/sort/unique on every gate event. Source/map/gate equations and
supports are otherwise identical. Every removed value has no supporting tuple
in its original local constraint, so no legal completion is pruned. These
immutable incidence lists contain no crib values and may safely be reused.

Timing is a correctness-of-budget repair, not a pruning lever. The monotonic
clock is checked at every DFS entry, every32 propagation events, each matching
augmentation and closure row. A clock stop sets stopped and unwinds all changes;
it cannot create EMPTY. Search start follows supplied constraint application,
as1122 did. End-to-end pricing separately includes setup, parsing and I/O.
Full-size empirical cap probes must show overshoot <=0.1 seconds. The OS may
preempt a process; this is a cooperative budget, not a real-time OS guarantee.
No semantic or branch-order changes beyond these two levers are permitted.
