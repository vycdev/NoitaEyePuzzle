# LETTER_TICK1105 soundness, written before controls and screens

The catalogue uses all 351 normalized 1094 banks and two tick sets R={0} and
R={0,1}, in the unchanged A27 order `abcdefghijklmnopqrstuvwxyz `: 702 members.
No alternative source order and no extra quotient is claimed. The sole absorbed
gauge is the inherited common physical translation with conjugated charts; bank[0]
is zero. Different tick sets are retained even if a short packet cannot separate them.

For body b, before character t the integer clock is q=t+k, where k is the number
of earlier source ranks in R. Emit sigma(C_b,t((B[a]+q) mod n)), then set
q <- q+1+[a in R]. The clock and k reset to zero in each body. C_b,t is identity
for t<49 and is the exact fixed 1094 body chart for t>=49; body zero stays
identity. The late chart fixes B+49 and cycles the complement in the inherited
quadratic order. The switch is by output index, as in 1094, not silently moved
to a hidden-clock threshold.

A search node holds each body's (position, integer clock, tick count), a partial
injection from glyph to physical site, and its reverse. A mapped glyph has at
most one source rank at the current clock because each bank and chart is
injective. It forces that rank and the next clock or makes the node impossible.
For unmapped frontier glyphs, candidates are precisely the current occupied
sites, intersected across simultaneous frontiers for that glyph, excluding
already assigned sites. Branch on every candidate. Forced advancement and
intersection never discard a legal completion. Every legal full naming follows
one branch; every complete branch decodes and independently re-encrypts the
packet. Canonical completion of unobserved sites changes no emitted character.
Deduplicate by complete rank text; a time or class cap is UNRESOLVED, never EMPTY.
The hidden tick sequence is therefore carried, not estimated from output index.

For fixed naming the inverse is deterministic: look up the emitted glyph's
physical site, undo the current chart, find its rank in the bank shifted by q,
and update q from that rank. This proves both the full-size inverse and that the
reduced oracle can independently exhaust every naming and every binary tick
sequence. For unary fact cores, free unobserved emissions are existential source
ranks; the separate finite-state checker carries all reachable (clock,tick-count)
states and constrains only the stated equal-glyph occurrences. One shared physical
site per stated glyph is required. Such a core is a necessary condition even when
all other observations are deleted. Its impossibility is consequently a sound
exclusion; deletion witnesses certify minimality only for this fact subproblem.

Minimum bank gap three proves absence of adjacent doubles within a fixed chart:
a tick of one or two cannot take one occupied bank site to another. It does NOT
by itself prove the old t=48/49 chart boundary when q differs from t. That premise
is audited explicitly. Likewise arbitrary natural differing opening bridges can
change tick counts and destroy later equality; exposed source construction must
record any conditioning and the 1054 screen must not assume static-clock facts.

## Pre-Eye legality propagation (synthetic timing correction)

The four original CP timing probes, including two legal plants, cap at15seconds.
Before any Eye access, test the following necessary-domain propagator as a
report-only legality experiment; it is not deployed on the Eye pass. The full
recovery census/price and model are unchanged.
For each body and current physical glyph domain D, retain a directed edge
(t,k)->(t+1,k+bit) exactly when some rank with that bit emits a site in D.
Compute forward reachability from(0,0) and backward reachability from every final
count. An occurrence supports site x exactly when an edge emitting x lies on a
complete path. Intersect these supports across its glyph occurrences and repeat.
Every actual schedule uses such edges throughout, so no legal solution is removed.
An empty path/domain proves impossibility; a fixed point alone is NOT a joint
schedule witness. Surviving domains may constrain the exact CP solver only when
not extracting assumption cores; otherwise independent assumptions retain their
original meaning. Core minimization can use an empty automaton as a sound UNSAT
predicate. Its final core is separately reconstructed in Z3, and each deletion
still needs an actual scalar-checked SAT schedule.

The final legality solver uses a compact but equivalent shared one-hot physical
coordinate encoding. Equal observed early prefixes force equal tick prefixes;
these derived equalities are conditional on ALL prefix fact assumptions during
core extraction. A first49fact SAT witness may supply search hints, never hard
constraints, for the full inversion. A prefix UNSAT is a sound necessary-core
exclusion; prefix SAT alone is never full OPEN. These settings are frozen before
Eye access. Reduced exhaustive projection and minimal-core controls check them.
