# Fixed-toy quantifiers and proof obligations

This is step356, fixed N6/A2 only. Quantify over all16 ordered pairs of binary
length-two prefixes from the identity reset, and every shared finite/infinite
binary continuation. No source probability or family weight is assigned.
The literal state is (D,h,p), retaining the complete site-to-face permutation,
the history tuple including its length (at most3), and p=-1 for absence.
There is no simultaneous-face quotient, suppressed face register, or phase
quotient. The reference S is metadata: U0 and U1 are already the complete
persistent actions. Applying S again would be a different encoder.

Composition is right to left. The temporary exclusion T swaps the previous
face's reader site with spare2 when that face is at a reader; it is identity
when absent or outside the readers. J_h maps reader a to (sum(h)-a) mod2.
Emit D T J_h(a), restore T, then D'=D U_a and p'=emitted face. Append a to h.

Let sigma=E D^-1. Common right actions preserve sigma exactly, including
noncommuting actions: (E U)(D U)^-1=E D^-1. Its direction is faces of D to
faces of E, not the relative site permutation D^-1 E.

Define C by equal history tuples and compatible previous faces:
q=sigma(p) when present, both absent when absent. Exactly one absent fails C.
For pairs in C, the previous face occupies the same physical site in both
decks, so both T and J agree. Emissions satisfy y=sigma(x), next previous
faces are compatible, histories stay equal, and common right actions preserve
sigma. Thus C is closed and gives one fixed output bijection on the ENTIRE
continuation tree. If histories agree and both guards are inactive, the next
emissions already obey sigma; after that emission the pair enters C. This
also handles two absent registers. No claim follows from synchronized
histories alone when previous faces are incompatible.

The literal pair graph has exactly one edge per input per reachable node.
Seeds are the16 prefix pairs, independently reconstructed from reset.
Completeness follows from verified seed coverage, reachability of every node,
and independently checked closure under both transitions. A non-C directed
cycle reachable from a seed refutes uniform finite entrance into C. If there
is no such cycle, the rank is0 on C and1+max(successor ranks) elsewhere;
checking this equation on every edge certifies the exact maximum entrance
time. Non-C SCCs are computed by independent Kosaraju and Tarjan algorithms.

Raw deck-map settling is distinct from existence of some realized output map.
For finite output sequences x,y, a fixed partial injection exists iff their
pairwise equality kernels coincide. Incremental forward/reverse dictionaries
and an independent pairwise kernel test check this separately.

For each cyclic non-C SCC, inspect the outputs of EVERY internal edge. If
their union is consistent with one injection, extend it to a full permutation;
that permutation covaries every path remaining in that SCC. If inconsistent,
strong connectivity joins two incompatible edges into one closed walk. The
literal walk returns both full decks, both histories and both previous faces;
its physical permutation order is1, so no unlifted quotient cycle is used.
Repeating the walk repeats incompatible arrows after every finite burn-in,
and genuinely refutes eventual realized-map settling for that infinite word.

Conversely, if every cyclic non-C SCC has a verified internal-edge bijection,
EVERY infinite path eventually stays in one SCC of the finite condensation
DAG, or enters C. A transient acyclic singleton cannot contain an infinite
tail. Thus every infinite word has some finite, word-dependent settling time
and a fixed output bijection on its remaining realized tail. This is an
infinite conclusion from a complete graph and verified all-edge closure,
not from finitely many conflict-free words. It does not provide a common
uniform realized-map burn-in or one map valid across all continuations.

The graph cap is frozen after the pilot at200000 states,1GiB graph storage,
4500 measured seconds for N6 construction. A conservative literal bound is
4^2 * (1+2+4+8)^2 * (6+1)^2 =176400. The deck bound follows from the two
disjoint involutions; all other coordinates are deliberately overcounted.
JSON graph/state/edge storage is bounded by2048 bytes per node at this cap,
including two edges and reachability certificates (361267200 bytes at the
finite bound). A cap or failed closure yields UNKNOWN, never completeness.

Controls include K0, guard-off LF4, complete-state face relabellings, absent
and incompatible previous faces, and a separately labelled N3 noncommuting
control. These exercise machinery, not alternative N6 candidates. A previous
face may not be discarded merely because decks and histories return.

N7 is optional only with an exact reference definition. The allowed
TEMPLATES.json contains tables/counts, not N7 action arrays. The allowed note
and theory specify only the N6 arrays. Inventing N7 actions or opening the
historical physical implementation would violate this task's exact-input
rule. N7 is therefore definition-blocked, not a failed/capped N6 result.
