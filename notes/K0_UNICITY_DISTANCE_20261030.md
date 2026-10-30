# K0 unicity distance — step388, lane3

**FAILED_CONTROL. No readable text appeared or was sought.** The mandatory
binary-alphabet Eye-shaped framing cannot be planted: the published opening
tree contains three-child forks. Both pinned readers preserve fork arity,
so at least three input letters are necessary. This is a contradiction in
the requested control domain, not a failed cipher hypothesis or a numerical
disagreement. The explicit Stage1 stop rule prohibits Stage2, Stage3 and
N83 extrapolation. The Eye's 867 unprotected /1,027 total characters receive
**no free-fit or unicity classification** from this run.

Start **2026-10-30T00:26:05Z**. Stage1 stopped at
**00:36:54.633155Z /649.633 charged awake seconds**, well inside its 75-minute
cap and the overall four-hour limit. [CLOCK](../results/k0_unicity_distance_20261030/CLOCK.jsonl)
records the stage and audit checkpoints. UTC elapsed is conservatively
cross-checked with an anchored monotonic clock on the owner-described
nonsleeping Mac. Closeout and Git remain under the same cap.

## Deterministic-decoding answer

**Yes, for K0 and LF4 as pinned.** K0's distinct reader sites make the
letter-to-face map injective in every permutation deck. LF4 first applies
one temporary previous-face guard common to all candidate letters, then
uses the bijection `(sum(previous three inputs)-a) mod A` to select distinct
readers. Thus a fixed key gives at most one plaintext for any ciphertext;
reject as soon as a face has no corresponding input. This relies on the
common guard, its restoration before the persistent update, and distinct
readers. Distinct readers alone would not establish it for an arbitrary
letter-dependent guard. [THEORY](../results/k0_unicity_distance_20261030/THEORY.md)
gives the proof, exact local condition and duplicate-reader counterexample.

At a common reset-prefix fork the entire state is shared, so distinct fork
inputs give distinct faces. The published tree has arity3 at offsets 5, 20, 24.
For example, bodies 1, 2, 3 agree for 24 inputs and must then use three different
inputs. No assignment of two letters to these three branches works: the
independent control checks all 8 assignments and finds0 legal ones.
[FRAMING_CONTROL](../results/k0_unicity_distance_20261030/FRAMING_CONTROL.json)
reconstructs every fork from the published 36 pairwise opening lengths.
Proportional scaling that retains these forks cannot repair the alphabet
deficit; collapsing fork levels can require more distinct inputs.

Consequently mandatory N5/A2, N6/A2 and N7/A2 framed ciphertext support is
exactly zero on this tree, and a legal planted framed control cannot be
generated. Staggering forks or deleting a branch would change the task's
framing. The run stops rather than silently substituting such a tree.

## Completed single-stream N5/A2 result

Before the framing failure was found, the serial exact union-of-keys
automaton completed the entire N5/A2 TC4/TC8 positive-support curve. This
does not estimate probabilities under the nonuniform recipe sampler.

| N/A | Nominal legal factorized physical tuples | After complete-action coordinate gauge | Distinct encryption maps `K_eff` | Bits of `K_eff` |
|---|---:|---:|---:|---:|
|5/2|373,248,000 (28.475559 bits)|51,840 (15.661778 bits)|51,600|15.655083|
|6/2|not enumerated|not enumerated|not measured|not measured|
|6/3|not enumerated|not enumerated|not measured|not measured|
|7/2|not enumerated|not enumerated|not measured|not measured|

The N5 nominal count retains `(D,R,S,T0,T1)`. Replacing factorized actions
by their complete permutations removes 60 duplicate factorizations per
physical tuple, giving 6,220,800 physical complete-action tuples
(22.568669 bits). Removing the 120-element site-coordinate orbit gives
51,840 representatives. Input-labelled transducer refinement then finds
51,600 distinct maps on **all finite words**. Output face relabelling is a
symmetry of support counts, not a gauge for named encryption maps.
The 22,440 future-ciphertext-language classes used to accelerate union
counting are explicitly not substituted for `K_eff`.

| L | Exact realizable named no-double words | Total | f(L) |
|---|---:|---:|---:|
|0..10|all|1 at0; `5*4^(L-1)` thereafter|1|
|11|5,211,320|5,242,880|.993980408|
|12|19,547,600|20,971,520|.932102203|
|13|63,709,520|83,886,080|.759476662|
|14|176,896,400|335,544,320|.527192354|
|15|435,265,520|1,342,177,280|.324298084|
|16|989,719,400|5,368,709,120|.184349604|
|20|19,054,443,080|1,374,389,534,720|.013863932|
|23|157,287,271,400|87,960,930,222,080|.001788149|
|24|316,113,333,080|351,843,720,888,320|.000898448|

Thus the preregistered first-integer threshold is **L_fit=15**; first
f(L)<.001 is **24**. Every integer length 0..24 and its exact rational
count appears in [CURVES_N5](../results/k0_unicity_distance_20261030/CURVES_N5.json).
No interpolated half-crossing is substituted for the frozen definition.

The independent forward physical oracle and normalized inverse decider
agree word by word on **234,046 equality kernels through length 12**,
with 21,228,480 forward scatter ticks. All kernels through 10 agree with
379's complete positive census; the length 11/12 fractions are newly
checked. All **64** length 32 plants are realizable. All **2,048** altered
copies receive matching independent physical verdicts: **92 supported,
1,956 unsupported**. Corruption need not destroy free realizability.
[CONTROLS_N5](../results/k0_unicity_distance_20261030/CONTROLS_N5.json),
[CORRUPTION_AUDIT](../results/k0_unicity_distance_20261030/CORRUPTION_AUDIT.json)
and [LEGACY_AGREEMENT](../results/k0_unicity_distance_20261030/LEGACY_AGREEMENT.json)
retain the counts. A fresh owned-directory replay reproduces all 25 rational
curve entries, the complete original control receipt byte for byte, and the
framing failure. This replay uses the same trials, not a new validation cohort.

## Required stop and limits

The N6/A2, N6/A3 and N7/A2 single-stream curves, remaining named-map counts,
language-prior/typical-set curves, expected spurious counts and every
**L_uni are NOT MEASURED**. Their blocker is the explicit all-controls
Stage1 gate applied to the impossible mandatory framed fixture, not missing
implementation, missing Windows data, elapsed budget or search failure.
The sole N5 threshold does not authorize skipping that gate.

The scaling acceptance rule was saved before the N5 curve in
[PROTOCOL](../results/k0_unicity_distance_20261030/PROTOCOL.json): every
measured threshold must be within 20% of
`log2(K_eff)/(log2(N-1)-h)`, without a fitted coefficient or intercept.
It is **NOT TESTED**, neither accepted nor rejected here. No N83 EN/FI,
TC4/TC8 key-bit ranges, threshold predictions or Eye classifications were
computed. The prompt's parenthetical `h=0 (free)` conflicts with its formula:
free A-letter plaintext requires `h=log2(A)`; `h=0` describes a deterministic
source rate. The preregistration fixes that terminology before any fitting.
The requested realistic h=2.0/1.5/1.2 extrapolations remain unrun.

**LF4 comparison:** deterministic fixed-key decoding holds, and its A2
Eye-shaped framing has the same arity obstruction; no LF4 support curve,
`K_eff`, language threshold or extrapolation was run.

This supplies no direct model-weight change, SIGNAL, Tier2 promotion or
recovery-gate credit. The amended 98%-plus-proven-equivalence owner gate is
unchanged. It leaves N83 free fit and plaintext identifiability open.

All workers were serial; every launched helper finished. The own-process
nice request was denied, so computations ran at default priority. Python
was invoked by its owner-venv absolute path because `python` was absent
from the shell PATH. No installs or downloads were needed. Scientific
temporary/cache/bulk writes are in this task's ignored generated storage.
Only exact named definition/receipt paths and the published framing were
read; no Eye symbols/hash/fit, private fixture, historical answer, live
332/349/373/385 path, other clone, game/save/login, contact/external research
post, unrelated process or system/power/event log was accessed. Shared
AGENTS/README/IDEAS/map files are untouched. Reproduction, manifests and the
lane handoff are linked below.

[Reproduce](../results/k0_unicity_distance_20261030/REPRODUCE.md) ·
[Verdict](../results/k0_unicity_distance_20261030/VERDICT.json) ·
[Generated manifest](../results/k0_unicity_distance_20261030/GENERATED_MANIFEST.json) ·
[Lane handoff](pending/step388_IDEAS_ROWS.md)

NEXT: Specify a fork-compatible toy framing with at least three input letters, then rerun the exact free-fit and language-prior threshold grid.
