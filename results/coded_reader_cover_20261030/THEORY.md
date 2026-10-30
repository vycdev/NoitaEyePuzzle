# Kills first, step717

Post hoc mechanism: the task supplied the Eye constants,705 P5/K0 main counts,
and the nearby null medians92/65 before this theory. No result here is a holdout.

Order of kills: FACTORY_FAULT on any705 numerical disagreement; universal
no-double and code/deck roundtrip; proof GAP_KILL; prior closure/scope review;
pilot NO_DOUBLE_KILL, paired median J loss>10 MAP_KILL, median S2 outside45..95
BAND_KILL, J5 less than half K0 at exact paired p<.01 FLOOR_KILL. Mechanism
selection additionally requires a paired early occupancy drop against P5_BASE
at exact one-sided sign p<.01. The declared first-match finalizer applies later.

## Composition and parser-conditioned support

Permutations are functions: (p q)(x)=p(q(x)). A digit d emits D(r_d), then
D<-D U_d. Thus chronological actions w1,w2 give D U_w1 U_w2; a site traced
back through that product encounters the rightmost action first.

Let delta(q,d) be the code-trie transition, resetting to root upon completing
a real letter. Dummy leaves are illegal; a finite frame may end at a proper
legal prefix. After a legal fork a/b from the same parser state, let q,q' be
the two resulting parser states. For two possibly unequal parser states define

Q_L(q,q') = union { U_w(r_c): 0<=|w|<L, w c is a legal digit path from BOTH
q and q' }. Include only emissions actually inside both finite frames when
framing is part of the conditioning. With V=U_a^-1 U_b, no equality on ANY
such common path through lag L iff Q_L(q,q') is contained in supp(V).
Proof: injectivity of D reduces equality to U_a U_w(r_c)=U_b U_w(r_c).
The pair automaton enumerates precisely these words. Distinct possible fork
contexts have separate Q sets; union over them only if demanding suppression
in every context. An empty intersection is vacuous, not empirical suppression.

685/709 quantify over ALL digit words and next readers. Their Q1 contains R;
the parser-conditioned Q1 contains only readers of jointly legal next digits,
which can be smaller or empty. Hence |Q|>=A need not hold in this restricted
claim. The support upper bound |supp(V)|<=2(k_a+k_b)<=4m still holds. Full-word
coverage remains a sufficient stronger certificate, used for these machines.
Equal future letters at unequal phases need not yield a common digit string:
there the exact comparison is U_a U_x(r_c)=U_b U_y(r_e); the single fixed-set
criterion cannot be silently applied.

For any decks E=sigma D, E U_w=sigma D U_w. All three shapes therefore have
settling s=0 from the first common digit, including inside codewords. This is
label covariance, not equality of decks, parser synchronization, or covariance
on unaligned letter-indexed streams.

## Three shapes and exact admissibility

All keys require permutations on83, distinct fixed readers, universal
U_d(r_e)!=r_d, and a transitive action group (orbit of0 under all generators
has83 sites). At prime83 transitivity also excludes nontrivial common blocks.
Digit recovery finds the emitted label among D(R), uniquely, applies the
decoded digit action, then parses the recovered prefix code. No output guard
or ciphertext-dependent source rejection is allowed.

COVER1: for every x in R, U_d(x) are pairwise distinct over d. Equivalently
V_ab moves all R for every fork. This proves lag1 suppression on all common
digit continuations, stronger than the parser condition. It alone proves no
specific forbidden within-body gap beyond separately checked gap1.

COVERL: COVER1 plus a declared finite optimization of full-word Q2,Q3,Q4
coverage in relative moved sets, measured per key, including minimum over
forks. Full coverage at L is a certificate; less than full is not zero-return
proof. The largest attained coverage in the frozen constructive candidate
menu is reported. It is NOT claimed globally optimal over all permutations
at distance m: finding that global optimum would be a different problem.

Both use U_d=S T_d, each T represented by exactly m sequential transpositions,
with the original .015673386 cross-class preference for free swaps. Forcing
reader coverage by construction conditions/biases the key prior relative to
unconditioned K0; it must not be called the original K0 law. Any deterministic
constructive candidates, rejection counts, and selected finite maxima are key
generation, before source output measurements. No key bits are inferred.

TOWER: disjoint bands B0=R,B1,...,BH, equal size A; U_d(Bj)=B(j+1) for
0<=j<H, with pairwise distinct images U_d(x) over digits on every such band
(a Latin square for each band). The remaining domain BH plus off-tower sites
maps bijectively to B0 plus off-tower sites. Require the same universal
no-double and transitivity checks. For a common word of length k<H, U_w(R)
lies in Bk under the composition above, despite reversed evaluation order:
every factor advances any band by one. Relative fork permutations move all
B0..B(H-1), so lags1..H are suppressed. At lag H+1 exit dependence decides;
designed onset ell=H+1 means a fixed-site exit is actually reachable, not just
that the certificate expired. Off-tower digit dependence contributes extra
support and can reduce natural S2. Latin squares are not presumed non-abelian:
isotopes of a cyclic square may retain aggregate rejoining. Noncommuting
actions and exact two-word product collisions must be measured separately.

## Strict-tower gap kill, before the Eye table

For two emissions g ticks apart in ONE body the reader address in the earlier
deck is U_a U_w(r_b), with g actions, versus r_a in B0. For1<=g<=H the
former lies in Bg, disjoint from B0, regardless of digits, parser or plaintext.
Thus gaps1..H=ell-1 are forbidden. No claim for g>=ell follows without further
exit conditions. A tower with onset ell>=3 is GAP_KILL if the Eye has gap2;
all ell in2..13 will be compared to the counts2..12. H=1/onset2 forbids only
already-known adjacent doubles and is not a genuinely long-delay tower.
This proof kill carries no percentile, weight, or exclusion beyond its shape.

Nearest closed rows:490 T1–T3 (reader/support cost and full-rail counterexample);
504 conveyor sufficient condition;552 full-graph versus single-suffix scope;
650-BATCH cross-phase failure;701 aggregate-closure collisions. A strict tower
is a stronger geometry than the full-graph support condition, so killing it
does not kill arbitrary conveyors. COVER1/COVERL are immediate right-action
decks, unlike650's phase memory and701's content-clocked aggregate commits.
