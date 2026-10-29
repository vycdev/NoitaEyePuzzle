# Late-return bounds for fixed-action deck walks — 29 October 2026

**CAPABILITY FAIL. No readable plaintext was recovered or sought.** The unqualified early-return theorem is false. Exact mechanics and
conditional predictions pass, but the exact maximum for the full independent
action-law/S0 problem is not certified. Neither OBSTRUCTION nor ESCAPE follows
from the sharp collision relaxation. The full S0 maximum remains an unresolved required result; the relaxed bounds do not supply it.

Owner/orchestrator step256, lane2, Tier1; namespace256000000. UTC start
**2026-10-29T20:00:51Z**, hard limit12,600 measured-awake seconds. UTC elapsed is
conservatively charged on the owner-described never-sleeping Mac; stage
checks and checkpoints are in [CLOCK](../results/late_return_bound_20261029/CLOCK.jsonl).
One serial research worker and numerical pools1. No subagents. All task,
temporary, cache and bulk writes are inside the task-owned repository paths.

## The exact functional needs history and quenched joint keys

Decks map sites to labels; emit D[r_a], then D'=D U_a with U_a=S T_a.
For two messages, Delta=D_left^-1 D_right. Equality is exactly
Delta(r_b)=r_a and the update is Delta'=U_a^-1 Delta U_b. Starting immediately
after the first unequal fork d, Delta1=U_(a_d)^-1 U_(b_d). Thus

    h(ell) = E[ 1{Delta_ell(r_(b_ell)) = r_(a_ell)} ],

with the expectation over the complete fixed key and complete coupled source
history. This is return **occupancy**, including later returns after an earlier
return; it is not a first-return survival hazard. The exact lifted transfer
state is (key,relative permutation,source hidden state). Shared letters
conjugate Delta; unequal letters need not preserve support or cycle type.

The action law must retain the joint distribution of all letter actions and
their shared S. Static reader banks must retain their dependence on the key
and relative state. The one-time joint letter-pair distributions alone do
not identify h: an exact N4 witness has identical pair marginals at every
tick but lag3 return probability0 versus 1/2 under different temporal coupling.
Another witness has identical per-letter action marginals but first-lag
probability1 versus 0 under different cross-letter key coupling.

S0 remains step121's default TB3 source, including the arm-A public-book source,
fork tree, copied phrases, child edits and whole-plan rejection. S-ind fits
the same transfer formula with independent continuation processes; only iid
independent continuations allow the source state to be omitted. Replacing S0
by its agreement curve is not an exact transfer calculation.

Output concentration requires **two-event** collisions. For post-opening
event e=(i,t), let X_e=U_(a_i0)...U_(a_i,t-1)(r_(a_it)), K_ef=P(X_e=X_f),
n_i=L_i-OPEN_i and M=sum n_i=876. Initial label naming cancels. Exactly,

    E b = (83/M) sum_(e,f) K_ef - M,
    E C6 = (2/M) sum_(i<j) [83 sum_(s,t) K_(is,jt) - n_i*n_j].

This includes temporal and common-key correlations. A stationary one-site
occupancy vector or the post-fork return curve alone does not determine b/C6.
The chosen optimization functional is the ratio of expected lag17–32 count
to expected lag1–32 count, with expectation floors b>=110.904, C6>=32.509,
S2>=40. It is not a median or the expectation of a per-packet ratio. The
pilot's stated empirical median and sign rules remain separate.

Complete equations, proofs, conventions and qualifications:
[THEORY](../results/late_return_bound_20261029/THEORY.md),
[supplement](../results/late_return_bound_20261029/SUPPLEMENT.md).

## Monotonicity: refuted generally, proved with explicit conditions

At N4, readers0,1 and fixed actions U0=[1,2,0,3], U1=[0,2,1,3] satisfy
universal no-double legality. After fork(0,1), shared0 forever gives
h=0,1,0,0,1,0,... while source agreement is constantly1. No memory or online
guard is involved.

A full N83/A30 counterexample additionally has a connected, aperiodic
average action walk and a full-support shared iid source. Its first two
occupancies are **0.0029 and 0.99700841**. Therefore periodicity is not required
for an upward transient. A same-parity version uses exact m8/m16/m24 ordered
transposition transcripts, with at most five moved sites per action; all 90
transcripts are replayed. Its probabilities are also0.0029 and 0.99700841.
These constructions use a
deliberately chosen source, **not S0**, so they refute the universal theorem
without certifying a fixed-S0 escape.

One valid conditional theorem is: if the relative state, conditional on the
current letters, is uniform on a fixed conjugacy class independently of the
injective reader bank, and that class has fixed-site fraction f>=1/83, then

    h_ell = u + (f-u)*q_ell, u=(1-f)/82.

Non-increasing source agreement q then gives non-increasing h. If the true
conditional law differs by average total variation at most epsilon_ell,
the adjacent upward error is at most epsilon_ell+epsilon_(ell+1). Cycle-type
changes, nonuniform fixed-site/reader coupling, memory, and slow or periodic
mixing can invalidate the premises. Mixing alone does not imply monotonicity.

For iid shared continuations the fixed-key formula is
h_ell=w^T M^(ell-1)v, with v the fixed-site indicator and M the source-weighted
average permutation matrix. Full-orbit aperiodic mixing gives the ordinary
plateau; otherwise only the orbit-wise Cesaro statement is guaranteed. The
matrix need not produce a monotone transient.

With 36 equal opportunities per lag, the non-increasing-h sequence relaxation
has a sharp F_late bound **1/2**. The Eye's17/33 exceeds it by **1/66** (1.51515
percentage points). The stated half-count log-rate slope is nonpositive.
For a non-increasing reference g and |h_l-g_l|<=epsilon_l,

    F_late <= 1/2 + 36*sum(epsilon_l)/(2*S2).

At the S2 floor40, strict obstruction needs total weighted error<40/33,
or mean per-opportunity error<**0.00105219**. No such guarantee is established
for S0 and the containing action class. This is not an OBSTRUCTION verdict.

The 64 saved S0 paths have agreement rates **.248047/.578342/.719347/.504937/
.322550** in the five lag bins. Their finite agreement profile is itself
not non-increasing. This is a descriptive source check, not a proof of its
population expectations. [Source receipt](../results/late_return_bound_20261029/SOURCE_AGREEMENT.json).

## Exhaustive and saved-path checks

The [finite enumerator](../results/late_return_bound_20261029/finite.cpp) has
zero disagreements at N4,5,6. It checks all physical deck/reader pairs,
all normalized relative-state/action triples, all shared cycle-type
conjugations, all legal binary keys, and complete short shared-word transfer
expectations. At N6 alone: **18,662,400** physical equality checks,
**373,248,000** relative-update triples, **518,400** conjugations,
**230,400** legal keys and **30,240** exact word/reader expectations.
Of those legal N6 keys,108,408 have an upward return step on the declared
shared continuation. These are exhaustive finite counts, not an N83 prior rate.
[FINITE](../results/late_return_bound_20261029/FINITE.json) and
[rational uniform-conjugacy checks](../results/late_return_bound_20261029/RATIONAL_CHECKS.json)
record every scope and count. Independent materialized-word histogram checks
cover **328,509 /1,953,125 /9,129,329** three-message cases at N4/5/6, with
zero b/C6 disagreements. [Algebra](../results/late_return_bound_20261029/ALGEBRA.json).
The return-word constraint below passes every legal binary key and every
six-letter binary source: **26,643,456** recurrences at N6, zero contradictions.
[Card-word census](../results/late_return_bound_20261029/CARD_WORD_FINITE.json).

The first 64 file-order lane8 step234 TB3 packets were selected (32 English,
32 Finnish). The predictor used only each supplied key and plaintext path;
no saved ciphertext/count/scalar field was accessed by prediction code.
Predictions were [sealed](../results/late_return_bound_20261029/PREDICTION_SEAL.json)
before outcome reveal. Whole JSON records necessarily passed through the
parser, so this is an enforced field-use restriction, not technical file
separation or a claim of source-blind population prediction.

|Lag bin|Predicted|Saved|Mean per packet, descriptive95% cluster interval|
|---|---:|---:|---|
|1–4|677|677|10.578125 [8.277602,12.878648]|
|5–8|482|482|7.531250 [6.113334,8.949166]|
|9–16|571|571|8.921875 [7.378642,10.465108]|
|17–32|666|666|10.406250 [9.165068,11.647432]|
|33–64|1061|1061|16.578125 [15.327336,17.828914]|

All five bins agree exactly and hence lie within their95% intervals.
All 4,096 saved lag integers and 128 rational b/C6 checks match. Independent
label-location scatter replays **65,728** physical characters, with zero
doubles and no discrepancy stop. The producer's saved score records also
match. Packet and score SHA256/size pins agree with the exact full-path
producer manifest. [Validation](../results/late_return_bound_20261029/VALIDATION.json).

This validates the conditional mechanics. It does **not** validate a
key-free expected-h predictor, integrate the S0 population, or certify an
optimal action law. Historical aggregate reports were already exposed.

## Exact bounds achieved and the remaining gap

The parametrized containing class is all source-independent distributions
over fixed N83 letter actions and injective banks with universal no-double
legality. It contains TB3, TCm8/m16/m24, cyclic/affine banks and periodic
actions. Finite-transposition and two-region restrictions select subclasses.

Dropping only realization by a single fixed-action key gives an output-word
collision relaxation that retains framing,83 labels, zero doubles, true
transitive/PSD collision indicators, and all scalar floors. Its maximum is
certified **1**, with a deterministic primal word witness and dual S2-L>=0.
The witness has bins0/0/0/96, b=1071551/438=2446.4634703,
C6=315941/146=2163.9794521, zero doubles, and slope0.2219004177. The gap
above17/33 is 16/33=0.48484848.
[Certificate](../results/late_return_bound_20261029/RELAXATION.json).

A complete Bell9 partition optimization strengthens this to a certified
**secondary optimum 295 late returns, slope0.2832223809**, still at F_late = 1.
All 21,147 partitions are enumerated at every clock, and an independent Python
enumeration checks every distinct clock-constraint mask. A parity palette
realizes the optimal same-clock partitions with no doubles; both concentration
floors hold. This certificate covers the output-word relaxation, including
true transitive/PSD equality relations, rather than only an unconstrained LP.
[Partition certificate](../results/late_return_bound_20261029/PARTITION_BOUND.json).

There is a useful necessary source-aware action constraint. If the same
physical label repeats within a body over plaintext action word w, its
inverse word map sends the first letter's reader to the endpoint reader.
The same w cannot support two such returns ending at different letters,
even when their physical labels and bodies differ. Thus their return
indicators obey **R1+R2<=1**. The proof uses fixed actions and injective
readers, not a source or mixing approximation. It rejects both explicit
relaxed word witnesses and has no violation on the saved physical control.
[Proof and counter-witnesses](../results/late_return_bound_20261029/CARD_WORD_CUTS.json).

An exact CP-SAT coloring lift adds **all 485 endpoint-consistency groups /
3,134 return occurrences** on the first S0 source path. It still attains
F_late = 1 and 295 late returns, with all scalar floors and no doubles; an
independent recount finds zero violations. A complete N83 finite-bit-vector
letter-action model rejects this coloring in 0.269s. Therefore even these
source-aware cuts are insufficient for action realizability. This is not
an escape construction. [Color lift](../results/late_return_bound_20261029/COLOR_LIFT.json),
[action check](../results/late_return_bound_20261029/BV_REALIZE_color.json).

**One is the relaxation maximum and a full-class upper bound, not a
certified attainable full-class maximum at S0.** The explicit relaxed word
fails exact N83 key realization on the first supplied S0 packet. A direct
source-aware feasibility search additionally checks a closed 31-site subclass
with a sufficient b/C6 certificate. Its first integer-function formulation
caps UNKNOWN after **600.261s /160,638,518 decisions**. A finite-bit-vector
formulation addresses the same feasibility problem without prescribing output
words. It also caps UNKNOWN after **900.263s /41,926,799 decisions**. Both queries concern one supplied source path, a closed 31-site subclass and a sufficient maximum 10 per-message label-count condition; neither supplies the full independent-key/S0 separating oracle.
Neither one word's UNSAT result nor a source-specific SAT/UNKNOWN result
settles the independent-key/S0-law optimum.

The realization encoding passes72 exhaustive tiny source/collision cases and
a 1,027-character supplied full-key control. Separate impossible repeated-letter
patterns are UNSAT at N4/5/6, with positive controls SAT; the bit-vector version
passes the same tests. The first relaxed word has an 8-observation UNSAT core,
reduced to 6 observations. The audit completed normally after 316.946s; an
attempt to stop only that owned helper could not query the sandbox process
service and had no effect, and the session was already finished when checked.
[Realization audit](../results/late_return_bound_20261029/REALIZATION_AUDIT.json),
[negative controls](../results/late_return_bound_20261029/FINITE_NEGATIVE_AUDIT.json),
[BV controls](../results/late_return_bound_20261029/BV_CONTROLS.json).

No certified ESCAPE has been established. The power check and fresh paired 32
pilot are consequently **not run** under the owner's explicit stage ordering.
No pilot floors, sign p value, fresh S2 interval or pilot seed replay is
invented. No Eye fit, model exclusion, new cipher SIGNAL or recovery-gate
credit follows.

## Preservation and delivery

No Eye data file was opened or hashed. Only the supplied target constants
were used for comparisons. No scratch/private fixture search, historical
Eye-answer access, game/save/login, download/install, external research
post/contact, unrelated-process intervention, system/power setting or event
log access occurred. A filename/keyword discovery read the shared ledger/map
and notes names; a supplemental finished step260 report contains summaries of
step252. No prohibited running-step directory was opened. This is disclosed
rather than claiming complete information isolation from all 252 summaries.

The sandbox denied nice+10; the serial worker ran at inherited priority,
without a bypass. Shell `python` is absent, so every Python command uses the
explicit authorized venv interpreter. Shared IDEAS, README, AGENTS and map
files are untouched; the research map build is not run. The 98%-plus-certified-
equivalence owner gate and every historical receipt remain unchanged.

Science/audit checkpoint: **2026-10-29T20:54:07.578027Z**, **3,196.578 charged awake seconds**. The full 3.5-hour owner cap was not exhausted; these are declared computational capability failures, not a claim that the owner deadline elapsed or public data was missing. The requested exact S0 maximum and an unconditional S0 forecast were not obtained.

The final ciphertext-only decoder and independent pull-deck re-encryption pass all **64 packets /65,728 characters**. All prospective theory/prediction pins and both saved input hashes remain unchanged. [Roundtrip](../results/late_return_bound_20261029/ROUNDTRIP.json), [verdict](../results/late_return_bound_20261029/VERDICT.json), [final audit](../results/late_return_bound_20261029/FINAL_AUDIT.json), [reproduction](../results/late_return_bound_20261029/REPRODUCE.md), [bulk manifest](../results/late_return_bound_20261029/GENERATED_MANIFEST.json). Git delivery is recorded separately after the scientific commit. Lane1 handoff:
[step256 pending rows](pending/step256_IDEAS_ROWS.md).

NEXT: Extract compact composed-word constraints from the rejected 295-return coloring and add them to a source-history-aware certified bound. Requires new direction; not started here.
