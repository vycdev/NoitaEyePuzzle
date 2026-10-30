# K0 source-independent test — step379, lane3

**UNPOWERED. No readable Eye plaintext appeared or was sought.** No statistic
passed both frozen gates. Stage3 was not drawn; Stage4 was prohibited by the
owner's stop rule. **Eye values and all nine leave-one-message-out values are
NOT MEASURED; Eye opens/hashes/fits:0. Selected statistics:none. Scoreboard:no
change.** This is a failed search for a powered source-free pivot, not a proof
that no such test can exist at Eye size.

Start **2026-10-29T23:58:50Z** (October30 locally). Stage1 closed at
**00:06:51.242183Z /481.242 charged seconds**; the frozen pilot closed at
**00:13:07.701005Z /857.701 seconds**. The final audit checkpoint was
**00:15:31.873880Z /1001.874 seconds**. Both reached research stages are well
inside their75/60-minute limits and the overall14,400-second cap. Closeout and
Git remain inside the same cap. UTC elapsed is conservatively cross-checked
against an anchored monotonic clock on the owner-described nonsleeping Mac;
no power/event logs were read. [CLOCK](../results/k0_source_independent_test_20261030/CLOCK.jsonl)
records before-stage checks and checkpoints.

## Exact support: every requested toy word is possible

[EXACT_SUPPORT](../results/k0_source_independent_test_20261030/EXACT_SUPPORT.json)
is a positive-support census for dimension-scaled TC4/TC8, with the physical
K0 and temporary-guard LF4 readers. It is not a probability census under the
nonuniform transposition-recipe prior.

|N/A|K0 covered equality kernels at length10|LF4 covered|Named no-double words at length10, each model|
|---|---:|---:|---:|
|5/2|11,051/11,051|11,051/11,051|1,310,720|
|6/2|18,002/18,002|18,002/18,002|11,718,750|
|6/3|18,002/18,002|18,002/18,002|11,718,750|

Every length0..10 passes. The optional N6/A3 cell completed too: a binary
input subalphabet already supplies a legal full-key witness for every target,
so enumeration of unused third-letter words is unnecessary. All **94,110**
length10 witnesses undergo an independent card-location scatter replay,
**941,100 ticks**. The target enumeration is independent of the encoder;
falling-factorial label weights sum to N(N-1)^9 exactly. Shorter words follow
also by extending them without adjacent equality and truncating a witness.

The support reduction is exact. At N5/N6 every even permutation has
transposition distance<=4 and can be padded to exactly4 or8 swaps. Thus a
universally legal action tuple is attainable iff its actions share the parity
of one common S. Both parities occur in the two-reservoir shuffle support:
positive crossing probability permits any required cross matching, followed
by within-reservoir permutations. Normalize initial labels/readers and quotient
only conjugations fixing the readers and LF4's distinguished first spare.
The saved witnesses explicitly complete unused actions. See the
[proof/definitions](../results/k0_source_independent_test_20261030/theory.md).

A deliberately smaller single-cycle-S support is different: N5 K0 covers only
11,011/11,051 length10 kernels when S has its forced even parity. This is
**not** the pinned two-reservoir K0 support and is not substituted for it.
The relaxed arbitrary-action census also covers every target.

**There is no further exact single-word ciphertext invariant in these toy
cells through length10, beyond no adjacent equality.** This does not establish
surjectivity for N83,1,027 characters, or nine shared-reset messages. No finite
key A-input family with A<N-1 is surjective at every length: it supplies at
most |K|A^L outputs versus N(N-1)^(L-1) no-double words. A conservative exact
permutation-support upper count gives sufficient obstruction lengths1,331
(EN/TC4),1,932(EN/TC8),1,570(FI/TC4),2,308(FI/TC8). These bounds do **not**
reach1,027 and are not Eye support certificates. The requested stronger
"cannot fit any Eye-sized ciphertext for free" conclusion remains unproved.
[COUNTING_BOUND](../results/k0_source_independent_test_20261030/COUNTING_BOUND.json)
retains the integer-count derivation.

## Why the structural proposals do not supply an exact pivot

All tests condition on the declared shared-opening event E_open: common reset,
literal input equality for t<PREFIX_ij, and distinct fork inputs at the named
splits. The published nine c1 lengths and36 pairwise opening lengths are
conditioned framing, not fresh evidence. E_open does not assert equal
post-fork plaintext. A detected ciphertext isomorph cannot supply that missing
assumption by itself (362).

For a genuinely common continuation, persistent decks satisfy E=sigma D,
and common right actions keep sigma constant. That does not make the visited
faces uniform or independent of the common word. We tested three proposed
structural pivots over **all2,592** universally legal N5/A2 same-parity action
pairs, holding reset/readers and the fork0/1 fixed. Five different deterministic
length8 continuations change the observable distributions:

|Proposed statistic|Largest exact total-variation difference across continuations|Obstruction|
|---|---:|---|
|S1: first equal-output return lag, censored at9|0.0833333333|The word selects the trajectory through Fix(sigma).|
|S2: nontrivial cycles closed by observed relabelling arrows|0.3356481481|Only visited parts of the latent permutation are observed.|
|S3: distinct fixed faces revealed by returns|0.0601851852|A visitation-dependent lower bound is not the full fixed-point count.|

There are103,680 exact constant-sigma checks and an explicit legal fixed-key
witness whose S1/S2 values change with the continuation. The full sigma cycle
type is invariant, but ciphertext does not reveal it for free. Triangle
composition of arrows already observed at the same coordinates is tautological;
separate passages need not have the same map. LF4/LF3 also require compatible
previous-face registers;343/356 disprove a history-only three-input settling
argument. TB3 keeps the same visitation obstruction under a different key prior.

These exact examples disprove a universal source-free algebraic justification;
the uniform toy action measure is **not** the production biased recipe measure.
They do not prove that an approximate production-prior statistic cannot satisfy
the empirical .10 criterion. S1/S2/S3 were ineligible for the frozen pivot pilot;
production pivotality spreads and powers for them were not measured.
[STRUCTURAL_COUNTEREXAMPLES](../results/k0_source_independent_test_20261030/STRUCTURAL_COUNTEREXAMPLES.json)
retains full histograms and witness arrays.

## Genuine pivots, serialized rehearsal, and frozen pilot

The three candidates carried forward are global-face-label pivots. Let x,y,z
be the first three distinct faces in body0. **T1=x** is uniform on0..82;
**T2=1[x<y]** is Bernoulli1/2; **T3** is the relative-order rank of(x,y,z),
uniform on0..5 conditional on a third distinct face being available. T3
abstains if it is absent; its availability probability is not claimed source
independent. There were0 abstentions in all448 scientific packets.

Conditional on any anonymous ciphertext kernel, uniform initial face labelling
makes the distinct labels a uniform ordered injection. E_open is invariant to
face relabelling. This proves source independence of the stated conditional
laws in the ideal key prior. The same symmetry holds for LF4/LF3/TB3, including
previous-face exclusion. Consequently these pivots have the **same rejection
probability in every family**, rather than .80 discrimination power. Historical
PRNG samplers approximate the ideal prior; deterministic seed arithmetic is
not asserted to prove independent random bits.

Before fresh calibration/evaluation, the serialized physical exporter,
independent decoder/scorer, aggregation/finalizer and report exercised all6
verdict branches; whole-cell carriers exercised UNPOWERED, NOT_PIVOTAL and
SELECTED. All551,286 ordered triples of distinct labels give91,881 of each
T3 rank. A semantic ciphertext corruption is rejected by the physical
validator. Failed preliminary allowlist/path and fixture-variable rehearsals
remain in ignored storage; all fixes precede the successful fifth rehearsal
and the code seal. [REHEARSAL5](../results/k0_source_independent_test_20261030/REHEARSAL5_REHEARSAL.json)
and [PILOT_SEAL](../results/k0_source_independent_test_20261030/PILOT_SEAL.json)
record the barrier. No post-draw scientific repair or retuning occurred.

The [protocol](../results/k0_source_independent_test_20261030/PROTOCOL.json)
freezes320 pooled K0 calibration groups,32 per source/prior cell. The five
sources are3 EN books,6 FI books, uniform iid, a fresh random order2 Markov
law, and exact271 A+BE3 heavy repeats. K0 uses TC4/TC8. Every packet has the
nine Eye lengths/shared-opening tree and no output doubles. The natural-window
laws overlay the opening tree; Markov transitions use actual token histories,
with distinct-child rejection only at mandatory forks. Heavy draws preserve
the inherited271 source law and are balanced EN/FI in each cell. Inherited
internal factory namespace constants are unchanged; actual trials are
379000000+ and all448 scientific trial IDs are distinct.

Inclusive two-sided95% sample-quantile regions are sealed before80 K0
assessment draws (8/cell) and48 contrasts (8 EN+8 FI per family). Pivotality
requires the largest minus smallest cell acceptance fraction<=.10. Power is
maximum **pooled EN/FI family** rejection>=.80 at one nine-message packet.
At most2 passing statistics would advance with Holm.05. No statistic advances.

|Statistic|Frozen95% region|Pivotality spread|Maximum contrast rejection|Per-family pooled rejection|Selected|
|---|---|---:|---:|---|---|
|T1|[1.975, 81]|0.125|0.125|LF4 2/16; LF3 0/16; TB3 1/16|none|
|T2|[0, 1]|0.000|0.000|LF4 0/16; LF3 0/16; TB3 0/16|none|
|T3|[0, 5]|0.000|0.000|LF4 0/16; LF3 0/16; TB3 0/16|none|

For T1, EN/TC4, EN/TC8, FI/TC8, iid/both, Markov/TC8 and heavy/both accept
8/8; FI/TC4 and Markov/TC4 accept7/8. T2/T3 accept8/8 in all10 cells.
Pointwise exact95% binomial intervals are **[.63058,1] for8/8** and
**[.47349,.99684] for7/8**. All source/prior and contrast/source cells are
reported in [PILOT](../results/k0_source_independent_test_20261030/PILOT.json).
The .125 spread fails the owner's small-pilot point criterion even though
T1's ideal label symmetry is exact; it is not evidence that the theoretical
pivot depends on source frequencies. With n8 the criterion permits only
identical acceptance counts across cells, and intervals are wide.

LF4 T1 rejection2/16 has exact95% interval[.01551,.38348]; LF3 0/16 has
[0,.20591]; TB3 1/16 has[.00158,.30232]. All T2/T3 contrast rates are0/16,
interval[0,.20591]. For the frozen regions the exact ideal conditional
rejection probability is3/83=.0361446 for T1, and0 for T2/T3, in every family.
Thus no claimed family power is hidden by the small pilot.

## Stop, verification and scope

**Binding Stage2 stop: UNPOWERED.** T2/T3 pass pivotality and fail power;
T1 fails both empirical criteria. Stage3's64+96 groups, the LF4-segment
replacement plant, Stage4's exclusive-create Eye access, Eye statistics and
all9 omissions are **not run because the owner forbids continuation with no
selected statistic**. They are not missing-implementation or data blockers.
No fitted key, plaintext or source was inferred. Nothing readable appeared.
No recovery-gate credit or model-weight change is claimed.

Independent scatter encoding/decoding checks **920,192 scientific ticks**
(448×1,027×2), plus the artificial rehearsal and94,110 toy certificates.
All448 packets are independently rescored; all9 frozen files and39 inherited
runtime inputs remain unchanged. A full regeneration in a new owned directory
reproduces every scientific packet and score byte for byte, the exact support
and counterexamples, and the final verdict. Replays are the same original
trials, not fresh validation. [FINAL_AUDIT](../results/k0_source_independent_test_20261030/FINAL_AUDIT.json)
and [REGENERATION](../results/k0_source_independent_test_20261030/REGENERATION_VERIFIED.json)
retain the checks. [REPRODUCE](../results/k0_source_independent_test_20261030/REPRODUCE.md)
gives the command; bulk/certificates are ignored and manifest-pinned.

One serial worker, numerical/Node pools1, no subagents or detached helpers.
The own-process nice request during audit was denied; scientific work ran at
default priority. No unrelated process or system/power setting was changed.
All9 public books were present locally; no download/install, game/save/login,
external research contact/post, private fixture or historical answer was used.
The producer allowlist needed explicit definition-path additions during
rehearsal; a hardcoded foreign-clone import was replaced with the identical
local definition before any draw. Runtime IO confirms no other-clone reads.

Qualification: initial filename-only discovery included a broader results
listing than the exact-path rule; it opened no private/scratch/truth/answer or
live332/371 content. Subsequent reads were exact named paths. Initial Python
bytecode was relocated into owned ignored generated storage. All scientific
bulk/temp/cache writes and the reconstruction stay in this clone. Shared
AGENTS/README/IDEAS/map files remain untouched; only this task's pending
handoff is written. The owner98%-plus-equivalence gate is unchanged.

The open problem is a nontrivial N83 support or equality-conditioned test with
worst-case source validity. Toy surjectivity and powerless label ancillaries
do not settle it.

NEXT: Develop a constructive realization or certified obstruction test for
N83/TC8 ciphertext support on fresh synthetic Eye-shaped packets.
