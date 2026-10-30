# Exact conditional run theory, step 371

All indices exclude the initial external marker. A deck D maps sites to faces;
the update is D <- D U_a, with complete pull permutation U_a. The guard is
temporary and undone before that update. K0 uses r_a; LF4 uses
r_((h0+h1+h2-a) mod A), with initially three zeros. The spare e is outside the
whole read bank. No uniform finite LF4 settling time is assumed.

For E=D Delta, normalize both previous faces into D coordinates vL,vR (absent=-1).
Given current letters a,b and their history-selected sites qL,qR, put

    l = e if qL=vL, otherwise qL
    j = Delta(e) if Delta(qR)=vR, otherwise Delta(qR).

The exact equality predicate is l=j. An active guard on another bank site does
not change the selected output. After emission, exactly

    Delta' = U_a^-1 Delta U_b
    vL' = U_a^-1(l), vR' = U_a^-1(j).

Histories shift in a,b. This includes guard-created and guard-erased agreements.
The relative state, histories, previous coordinates, *whole quenched key*, and
source hidden state suffice. Source motif counts or cycle type alone do not.

Let X be that lifted state, Z the source state, c the current run length capped
at 13, and B a success flag. For source transition mass p(a,b,z'|z), an exact
finite transfer is

    F[t+1,x',z',c',B'] += F[t,x,z,c,B] p(a,b,z'|z),
    c' = min(13,c+1) if l=j else 0, B'=B or (c'=13).

Initialize c=B=0 immediately after the *first output divergence*, retaining
that divergence's updated physical state. Sum terminal masses with B=1. This
computes a return run anywhere in a shared stretch of length L, including
multiple later returns. A shared 13-word's survival functional is the product
of its 13 exact predicates averaged over the full joint key/source law. A
nine-body group uses the same quenched key and joint source state, with one
run register per pair and the OR of their flags; treating 36 pairs as iid is
not part of the exact formula. Prefix-only pairs have no return event.

## What the cycle type can and cannot supply

On a common word, Delta is conjugated, so its cycle type and fixed-site count
f remain constant. In face coordinates sigma=E D^-1 remains constant. If the
histories agree and previous faces satisfy lastR=sigma(lastL), including two
absent faces, the guard is covariant and EVERY later output is sigma(outputL).
This is a sufficient compatible-state invariant, not a universal entrance
claim. Outside it, use the lifted transfer above. Replacing it with a burn-in
of three or four clocks is invalid (step 356).

For a fixed realized covariant left output word, let M_s be the set of faces
in its window s..s+12. A 13-run is exactly the event

    some M_s is a subset of Fix(sigma).

If, as an *additional prior*, sigma is uniform on one conjugacy class and
independent of the left word/state, its fixed set is a uniform f-subset.
For one window with m distinct faces,

    q_s = (f)_m/(N)_m = C(N-m,f-m)/C(N,f).

For all windows use exact inclusion-exclusion over their face sets:

    q = sum(nonempty J) (-1)^(|J|+1) (f)_(|union M_s,s in J|)
                                             /(N)_(|union M_s,s in J|).

Repeated identical sets are collapsed. Bonferroni gives certified lower
max(0,sum q_s-sum q_st) and upper min(1,sum q_s), where q_st uses the union
of the two face sets. This states why repeated realized faces help, and why
repeated *plaintext* alone does not force them. The nontrivial cycle lengths
do not affect this fixed-set functional under the uniform-class prior, but
their placement and reader-path coupling matter for the actual TC8 prior.

Counterexample to a cycle-type-only law: at N83 take two transpositions, one
swapping two never-read faces of a fixed 13-path, the other swapping a read
face with an unread face. They have the same cycle type and probabilities
one and zero conditional on that path. Even f=N-2 cannot identify q without
the orientation/reader information. Neither N^-13 nor (f/N)^13 is universal.

## Required source supply

For opportunities with source supply probabilities rho_j and conditional
survival q_j, union bound gives P(group run13)<=sum rho_j*q_j. Thus a necessary
condition for .1 is sum rho_j*q_j>=.1; this does not provide sufficiency.
For at most M exchangeable opportunities of probability rho*q, the necessary
rho is .1/(M*q), and rho>1 certifies insufficiency under those assumptions.
ONLY if the opportunity events are independent does the sufficient/exact rule
become rho >= (1-.9^(1/M))/q. Overlapping windows and body pairs are not
independent in this study. Longer L adds opportunities, not independent trials.

One TC8 substitution moves at most 32 sites: U_a=S T_a, U_b=S T_b, so
Delta=T_a^-1 T_b. Common suffixes preserve that support. Six close-clade pairs
in the derived source have one fork and long common continuations (three
pairs in bodies 0/1/2 and three in 6/7/8). Removing optional source edits
minimizes disturbance; retaining whole quoted motifs supplies the offset
test. This motivates one source law without changing U or fitting a key.

N83 evaluation reports (i) exact rational uniform-class reference thresholds,
clearly conditional; (ii) exact lifted predictions on saved N83 paths; and
(iii) prospective numerical integration of the SINGLE frozen derived law under
fresh unchanged TC8 keys. The latter is a Monte Carlo integral with exact
conditional integrands and finite-sample uncertainty, not an exact closed-form
TC8 population probability. No source-side supply scalar can remove that
joint-law dependence.

## One law and pre-draw design

PROTECTED_QUOTE_COMPLETION starts from one common natural 400-character window,
uses the existing exact opening tree with distinct fork letters, and adds no
independent substitutions or three-letter child edits. Take the unchanged
natural 30-character quotation at donor offset 210. Copy it twice at 26,56 in
eight bodies, and at 29,64 in body 4. Preserve every copied token. The ordinary
distance 30 and carrier distance 35 are inherited canonical forced-copy
distances; a phase difference of three is LF4's history length. Two copies
per side are the minimum giving four cross offsets: 3,38,-27,8. Thirty tokens
retain the previous source's maximum quote length and leave at least 27 after
history synchronization; no claim that this guarantees guarded settling.

The single shifted carrier is the minimum number of bodies that can provide
four offsets while retaining identical quote placements in both close clades.
Body 4 is the longest body outside those clades. The choices are informed
synthetic model assumptions; they are not inferred Eye plaintext. This law
preserves its quotation plan exactly. It intentionally replaces the old
271 random placement plan, rather than claiming to preserve every 271 event.
It is an extension of prior repeated-quotation and sparse-edit sources, not
a new cipher principle. No menu or parameter sweep is authorized here.

Before pilot draws, seal the population forecast from 256 theory-integration
groups (128 EN/128 FI, distinct seeds) and its uncertainty. Pilot is fresh
4 EN/4 FI, both readers and own isomorph-block nulls. Fixed main: 16 EN/16 FI,
both readers, namespace 371000000+, if pilot passes. This integral never selects
or modifies source/key parameters. Exact Fisher comparison against historical
0/16, one-sided alpha=.05, needs >=7 hits in n32; 80% power requires
p>=.2698801269373144. This is nominal fixed-baseline conditional power, not
uncertainty-free knowledge of the baseline population. Use conservative
per-language forecast lower bounds for power. Pilot consistency uses exact
predictive binomial tails with Bonferroni across four language/reader cells.
Pilot must also show a run and an offset-floor hit for each reader, null run
rate <=1/8, and no doubles/physical/replay failures. Failure => PILOT_STOP;
no main. Source/formula/pilot and main namespaces remain disjoint.
