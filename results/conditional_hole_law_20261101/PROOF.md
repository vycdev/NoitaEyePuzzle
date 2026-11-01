# CIH791 normal form, source contract and exact abstract counts

Written after the nine-control pilot and before larger finite enumeration.
All unit and output names are fixed. N>=2, 1<=A<=N-1. Function products
mean ordinary composition: (fg)(p)=f(g(p)); a deck is a function sites->labels.
Readers and decks are supplied for every computational check. They are unknown
abstract fields only in the counting question. No ciphertext-only recovery is
attempted. Reset is the same initial deck before every body; no marker or nonce.

## Normal form and historical relation

Put S(i)=i+1 mod N, h=0, m=r(a) in {1,...,N-1}, x=m-1, and
T_m=id if m=1, otherwise (0,m-1). Emit D(m) BEFORE replacing D by D U_m,
where U_m=S T_m. This is the pull, pre-cycle convention. Equivalently

    U_m = (S T_m S^-1) S = V_m S,
    V_m = id (m=1), otherwise (1,m).

Thus the post-cycle pull convention uses a swap at (S(h),m), NOT (h,m-1).
In physical label-location convention, every card moves by U_m^-1=T_m S^-1:
first move one position backward, then swap sites (0,m-1). Reflect coordinates
by F(i)=-i mod N. In reflected coordinates b=-m, C(i)=i+1, h=0,

    F U_m^-1 F^-1 = tau_b C,
    tau_b = id (b=-1), otherwise (0,b+1).

This is exactly the historical emit, physical advance+1, then site-attached
identity/single-swap ring action convention. It is a whole-transducer
conjugacy: r maps to F(r), deck becomes D F^-1, and every action conjugates.
It is not a cycle-histogram analogy. For a reflection q, D'(q(p))=D(p),
so emissions and every subsequent deck agree after relabelling at all lengths.

CIH removes the independently chosen site swaps: a reader now determines its
entire action, including the identity case. The old ring definition in the
encoder paragraph of notes/RING_PLAINTEXT_IDENTIFIABILITY_20261027.md ALSO
requires an independent read bank B intersect C(B)=empty and
tau_b(b+1) outside B. The latter condition always holds here, since
tau_b(b+1)=0, and 0 is not a reader. The former holds here IF AND ONLY IF
the original reader set has no cyclic neighbors. CIH does not require it.

Consequently the FULL CIH family is not an exact alias or an unqualified
subfamily of that historical restricted family. It is a deterministic strict
subfamily of the generalized cycle/identity-or-one-swap action FORM; its
independent-bank slice embeds in the pinned historical family. Relative to
the historical family including its bank restriction the label is SEPARATED
(overlap, neither family contains the other across the stated N,A domain).
Two all-length separating invariants/witnesses make that statement precise:

* At N3/A2, readers (1,2) give legal CIH, while the old independent-bank family
  is empty because 2A>N. No coordinate change can make an absent key exist.
* At N4/A2 the old physical C=+1, readers (0,2), both site swaps identity,
  is legal. Both named repeated-unit outputs have exact period4. In any CIH
  key distinct readers have distinct exact repeated-unit periods (proved
  below); hence this old named transducer has no CIH representation at all.

Strictness of the independent-bank slice as a table constraint needs no
search: for the same supplied independent readers, the old law admits all
identity swaps, while CIH with two distinct readers necessarily has at least
one nonidentity swap. More strongly the N4 old example separates transducers.
For a supplied independent frame of size A, the old law has
(1+binomial(N,2)-A)^A legal identity/single-swap tables: identity and every
swap except the A pairs sending the advanced reader to the bank. CIH supplies
one such table when its independent-bank condition is met.

No old ring plaintext-ambiguity counts transfer to this deterministic table.
No equivalence to illegal literal H82 is claimed; H82 remains NOT_BUILT.

## Legality, decoder, repeated units, covariance

U_m(0)=m, including m=1 where T=id. After emitting c=D(m), D'(0)=c.
Since D' is bijective and 0 is not readable, no next supported unit emits c.
At every state, distinct readers emit distinct labels, so decoding is unique
on supported units: find the current site of the label, require that site in
R, read the corresponding unit, then use the same update. Both enciphering
and decoding are deterministic on all A-star input words.

At reset only D[R] is admitted. With A=N-1 this excludes exactly D(0).
Thereafter the readable cards are exactly all labels except the previous
one. Induction proves that the saturated ciphertext language is the empty
word plus all finite no-double strings whose first label is not reset D(0).
For length l its cardinality is (N-1)^l, including l=0. The reset exception
is essential; its flat-label admission probability is (N-1)/N.

For A<N-1 there are additional unreadable sites. R union {0} is generally
NOT a closed invariant bank. Example N4/R={1}: repeated input emits
1,2,3,0 under identity reset, even though that initial reader/hole pair has
only two cards. The language is exactly the supplied-key legal-read language,
with A^l distinct ciphertext words of length l, a subset of no-double words.
Under a declared flat independent no-double NEXT-LABEL reference at a known
state, one next step is admitted with probability A/(N-1). This is a
conditional reference count, not independent information about an unknown
key shared by many positions. In particular no product of 867 iid terms is
credited as observed key information or as source evidence.

For m>1, the cycles of U_m are

    (0,m,m+1,...,N-1) and (1,2,...,m-1).

For m=1, U_m is the full N-cycle (0,1,...,N-1). A one-site cycle is allowed;
the second cycle is absent when m=1. The reader m is in the first cycle,
of length L_m=N-m+1. Because D is bijective, infinite repetition of this
unit has EXACT output period L_m (no smaller period), with L_m distinct
labels per period. The full action order is lcm(N-m+1,max(1,m-1)); that need
not equal the observable repeated-unit period. Distinct named readers thus
have distinct observable periods, independent of D and of coordinate naming.

For arbitrary decks D,E on the same sites, let P=E D^-1, a permutation of
OUTPUT labels. After any common input word w the cumulative action K_w is
the same: D_w=D K_w and E_w=E K_w=P D_w. Corresponding outputs satisfy
c_E=P(c_D), and E_w D_w^-1=P. This proves full-state common-right-action
output covariance (the198 property) for every supported common suffix.
It does not infer matching states from equal output prefixes or from different
unit sequences. P relabels outputs, not unit names.

## Exact counting and observable quotient

Hold N,A, S,h and the named unit/output alphabets fixed. Deck choices: N!.
Ordered injections of A units into N-1 non-hole sites: (N-1)_A=
(N-1)!/(N-1-A)!. Actions: ONE determined table, zero independent action bits.
Thus raw abstract named keys number K=N! (N-1)_A. If readers are public and
supplied, the raw count is only N!. No seed sampler is specified or counted.

If instead an arbitrary conjugate N-cycle and a hole on the same NAMED
coordinate set are unknown, there are (N-1)! * N = N! frames. Raw objects
therefore number (N!)^2 (N-1)_A. Simultaneous coordinate relabelling by q
maps (S,h,r,D) to (q S q^-1,q(h),q r,D q^-1). This gauge acts freely, since
bijective D forces q=id if D q^-1=D. Every frame has a UNIQUE normalization
q(S^i(h))=i to the natural cycle/hole. Quotienting exactly this coordinate
gauge divides by N!, returning K. There is no residual fixed-natural-frame
coordinate gauge: a permutation commuting with S and fixing h is identity.
Do NOT independently count an arbitrary cycle, an arbitrary coordinate
permutation AND a hole; that would double count the same frames.

In fact for A>=2 this K is ALSO the exact number of distinct all-length
named transducers with universal A-star input support. Proof: equality of
transducers gives equality of repeated-unit output periods, hence each
reader m=N-L_m+1 is identified. With the readers now identical, take the
smallest m and a larger n. The cycle of U_m through the reader covers
C={0,m,...,N-1}. The other cycle (1,...,n-1) of U_n intersects C in the
nonempty set {m,...,n-1} and includes every site 1,...,m-1. Thus the group
generated by these two actions is transitive on ALL sites. A finite
permutation semigroup contains generator inverses as positive powers, so
every site is visited at a reader after some input prefix. Equality of all
emissions therefore forces D=E at every site. This proves injectivity of
the fixed-frame key-to-named-transducer map, not just a finite-word test.

The A=1 boundary is different. For reader m, only its cycle of length
N-m+1 is observed; the other m-1 sites have (m-1)! invisible deck orderings.
Different m remain distinct by period. Exact distinct transducers number
sum_{m=1}^{N-1} N!/(m-1)!, while raw keys number N!(N-1).
At N4/m3, identity deck and (0,2,1,3) are an explicit all-length alias.
It is not a residual coordinate gauge in the fixed natural frame.

These quotient statements concern ALL possible NAMED input words. A specified
grammar may prevent the required probe words, increasing observational
equivalence; unspecified grammar quotients are UNMEASURED. Ciphertext without
known unit sequences is a different relation, so these proofs do not establish
unique plaintext, recovered keys, or a tractable Eye search. Unit-name
permutations change plaintext interpretation and are not divided out.

## Source/grammar contract and explicit cost conventions

1. A fixed set of at most82 units at N83, each supported everywhere, fits
   this law exactly. All A-star words, including repeated units, are allowed;
   the machine alone prevents output doubles. No extra grammar is required.
   A27/A30 can mean explicitly normalized letter alphabets, or a supplied
   small dictionary, but the dictionary/source premise must actually exist.
2. An83-nominal-unit grammar with at most82 next units does NOT fit this
   frozen fixed-reader injection if all83 nominal units are ever used.
   Conditional support does not create83 fixed non-hole reader sites.
   If one unit is globally dead it reduces to at most82 nominal used units.
   State-dependent reader reassignment or noninjective readers that are
   never colegal are different laws. The own-label/forbid-last-label grammar
   in789 proves a general cap qualification; it is not this CIH machine.
3. Ordinary prose with an unbounded nominal WORD vocabulary does not fit
   a fixed <=82-word, one-label-per-word CIH key. An independently supplied
   restricted source, or an explicit token/code/grammar transformation,
   would be needed. Letter-level encoding changes the unit contract and can
   fit a declared27/30-unit normalization, without implying word-source fit.
   The inherited789 nine-book census has954,696 unfiltered1027-word windows,
   minimum295 types and no <=83 window; it is neither rerun nor generalized.

For counts above, unit names are public abstract symbols, costing0 additional
key bits. If an ordered dictionary of A distinct words is chosen from an
agreed public universe of V words, choosing it costs log2((V)_A) abstract
description bits. Alternatively a concrete literal UTF8 dictionary convention
uses32 bits for A, then a32-bit byte length and the bytes per entry: cost
32+32A+8 sum_i bytes(word_i). These are explicit alternatives, not added to
each other. No dictionary is supplied or measured here.

For a general deterministic finite grammar with supplied Q state names and
B unit names, a deliberately redundant fixed-length description may store
QB support-mask bits, QB transition destinations of ceil(log2 Q) bits,
and one reset state of ceil(log2 Q) bits. Cost:

    QB + (QB+1) ceil(log2 Q) bits,

plus a declared parameter/header and dictionary convention if needed.
Forbidden-transition slots are still encoded by this upper description;
minimal grammar information can be much smaller. A fixed public grammar
program costs0 KEY bits, but still imposes a source restriction whose held-out
acceptance must be measured. An unspecified grammar has cost UNMEASURED,
not0, not an inferred entropy reduction. The own-label exclusion grammar's
simple program does not make it a CIH key or supply missing fixed readers.

This mathematical description reduces independent ACTION specification,
not actual unknown key bits: removed Eye key bits0, family points moved0,
gate credit0. It licenses no cohort, fitted source, solver or Windows burst.
