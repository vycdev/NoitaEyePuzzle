# Complete response functions and reachable key tables — step836

**THEOREM_AND_COUNTS_COMPLETE.** The general feedback function law is
nonuniform in intermediate alphabets. No Eye data was read, hashed,
reconstructed or fitted, and no readable Eye text appeared. This is synthetic
Tier1 work on new1023 /834-U2 /1015, with no recovery, actual key-bit, family
point, passive-identifiability or cadence credit.

The [paper proof](../results/causal_response_support_entropy_20261101/PROOF.md)
fixes N>=3,1<=A<=N-1, horizon L>=0, reset0 and labelled outputs. Every table
is an independent uniform ordered A-injection excluding the previous label;
J=(N-1)!/(N-1-A)!. The observation is an explicit oracle querying **every**
source word through depth L, substantially stronger than passive observation.

P has M=sum(t=0..L-1) A^t internal source-prefix nodes. All are observed, so
its J^M keys yield J^M functions, each of mass J^-M. F has K=1+N(L-1)
padded tables for L>0, and none at L0. Let S_t be the labels reached by all
length-t source words, S_0={0}, and R=sum(t<L)|S_t|. Exactly those R context
injections are identified; every other table remains freely changeable.
An F function has **J^(K-R) padded keys and mass J^-R**. Every F function
has a P realization. A legal P function is in F exactly when all prefixes at
the same time and previous output expose the same next-input injection.

The general transition counts tuples of legal injections on S whose output
union is T:

```
W(S,T) = sum(U subset T) (-1)^(|T|-|U|)
             product(s in S) (|U|-1{s in U})_A
C_0({0},z)=1
C_(t+1)(T,z)=sum(S) C_t(S,z) W(S,T) z^|S|
```

The falling factorial preserves distinct input images and self-exclusion.
The coefficient c_r of the summed final polynomial counts functions reaching
R=r, not padded keys. Support is sum c_r, the multiplicity spectrum is
c_r functions of size J^(K-r), and response entropy is E[R] log2 J.
P table/response entropy is M log2 J; F table entropy is K log2 J.
Empty sets, impossible unions and L0 are included explicitly.

Uniform F function mass is false generally, already on paper before freeze.
For N4,A2,L3, root images1,2 can lead at time1 to union{0,3} or{0,1,2},
giving R5 or6 and masses6^-5 or6^-6. No padded-key or function enumeration
at N4 was needed. A1, A=N-1 and horizons0..2 have the scoped uniformity
properties proved in the paper; no complete general classification is claimed.

## Exact counts and finite coverage

The preflight independently derives sum(S nonempty) J^|S| both by binomial
summation and by (1+J)^N-1: **26+26+255+2400=2707** assignments per catalogue.
Direct ordered-tuple enumeration, separate inclusion-exclusion and final
consumer union-mask constraint convolution agree on every transition cell.

|N,A|J|Transition cells|Zero cells|Tuple assignments|
|---|---:|---:|---:|---:|
|3,1|2|56|34|26|
|3,2|2|56|49|26|
|4,1|3|240|125|255|
|4,2|6|240|167|2400|
|Total||592|375|2707|

|N,A|F supports at horizons0,1,2,3,4|
|---|---|
|3,1|1;2;4;8;16|
|3,2|1;2;8;64;512|
|4,1|1;3;9;27;81|
|4,2|1;6;216;94,176;98,914,176|

The nonuniform N4,A2 spectra retain all padded keys:

|L|R|Functions|Padded keys per function|Mass per function|
|---:|---:|---:|---:|---:|
|3|5|864|1296|1/7776|
|3|6|31,104|216|1/46,656|
|3|7|62,208|36|1/279,936|
|4|7|3456|46,656|1/279,936|
|4|8|124,416|7776|1/1,679,616|
|4|9|2,737,152|1296|1/10,077,696|
|4|10|27,371,520|216|1/60,466,176|
|4|11|68,677,632|36|1/362,797,056|

The exact response entropies are (55/9)log2(6) and (2365/243)log2(6),
respectively. At L3, P has279,936 functions; at L4 it has470,184,984,576.
These are recurrence counts, not enumerated functions. All20 horizon/domain
rows, reachable masks and entropy coefficients are in
[COUNTS](../results/causal_response_support_entropy_20261101/COUNTS.json).

The physically rebuilt834 scope is only N3,A2,L3, all128 P and128 padded F
keys, epsilon and all8 binary length3 queries. Prefix restriction gives the
complete shorter responses. Every body is inverted and re-encrypted. P has
128 functions of multiplicity1; F has64 of multiplicity2, contained in P;
response entropies7 and6 bits. F table entropy remains7 bits. No N4 full-key
or function enumeration, native subset DP, native cohort or Eye run occurred.

## Factories and limits of the observation

A deterministic b-fair-bit factory realizes a function law exactly only when
every 2^b p_f is an integer; partitioning seed space makes that condition
sufficient too. A support bound alone is weaker. For L>0 any odd prime factor
of J prevents exact finite fixed-fair-seed generation. If J is a power of2,
the minimal fixed length for F is max(R)log2 J, not its expected entropy;
for P it is M log2 J. L0 costs0.

Any terminating variable-length fair-bit generator pays expected length at
least function entropy. Lazy rejection sampling of reached injections gives
the explicit upper bound (k*2^k/J)E[R], k=ceil(log2 J), and attains entropy
when J is a power of2. Padding tables can cost more than generating only the
response function. The N83,A27/30 statements are descriptive universal formulas
and proved symbolic bounds only: for L>=2,
1+A(L-1)<=R<=min(M,K,1+A+N(L-2)). No formula is an actual recovered bit count,
a natural source law, or an oracle-to-passive bridge.

## Frozen routes, controls and unchanged production

Original freeze **07dcbbdbdcbb0132a6dfb7c57a75e1249cbc143b**, UTC15:45:00Z,
contains proof, exact domain, all recipes, producer/report/parser/consumer code
and fault routes before outcomes. The raw original object and source Git
blobs/SHA256 are retained in
[FREEZE_ORIGINAL](../results/causal_response_support_entropy_20261101/FREEZE_ORIGINAL.txt)
and [FROZEN_PINS](../results/causal_response_support_entropy_20261101/FROZEN_PINS.json).
No pre-pilot or post-pilot scientific repairs occurred.

A enumerates local injection tuples and executes individual physical bodies.
B uses inclusion-exclusion and a recursive source-tree physical evaluator.
C first parses the actual persisted **full Markdown report**, then independently
counts transition constraints by unordered images with factorial order weights,
uses backward remaining-horizon recursion, and solves desired-output key-bit
constraints. No transition counter is shared. All faults except deliberate
truncation finish transition, recurrence and physical checking; no semantic
exceptions were used as detectors. Decisions and actual report headlines/counts
are checked after parsing, before any A/B oracle comparison.

This is one author's algorithmic validation, with shared schema, serialization,
consumer, physical-fiber grouping and recurrence-field finishing helper. The
transition counters, forward/backward state-count algorithms and physical
desired-output constraint check are independent implementations. The final
formula-to-field formatting and fiber grouping are not a second independent
implementation. Disclosed834 summaries were context, so no human independence
or outcome-blindness is asserted.

All **11/11 required faults** were rejected and **2/2 legal companions** passed.
[CONTROLS](../results/causal_response_support_entropy_20261101/CONTROLS.json)
retains full-report pins, actual parsed decisions, all errors and route evidence.

|Fault or legal route|Actual intervention and credit|
|---|---|
|feedback_reach|Wrong R increment changes reachability/multiplicity/entropy law; recurrence rejection.|
|history_alias|All F bodies regenerated with source-history time2 addresses; desired-output context constraints reject.|
|dropped_padding|Actual padded-key row removed; key completeness and fiber-law rejection.|
|uniform|Actual general atom masses set to1/support; nonuniform-law rejection.|
|self_exclusion|Actual local tuples regenerated allowing self0/excluding1 at state0; transition and recurrence rejection.|
|missing_zero / missing_L0|Actual zero transition / horizon0 rows deleted; completeness/semantic credit.|
|report_count / report_verdict|Actual already rendered report count / headline altered; final parser/semantic sensitivity.|
|cap_exact|CPU_CAP falsely labelled complete; integrity/completion credit.|
|report_truncation|Actual complete report truncated; interface-only credit.|
|conjugacy / unused_flip|Legal output/reset permutation / unused F bit1 changes pass; no naming-null credit.|

The cold **entire-domain A/B pilot** agreed on all six files and rejected three
false routes: N4,A2,L3 support+1, uniform function masses, and another freshly
regenerated physical history-address mutant. Every pilot mutant was fully
parsed and checked by the final consumer. Nonuniformity was found at L3 and4;
the prospectively stated reachable-context fallback was unnecessary. These are
finite sensitivity checks, not population power. PilotCPU0.507658s; the frozen
factor-two inclusive forecast was **460.066130CPU seconds <600**.

Five catalogue passes total: controlsA, pilotA/B, mainA, rebuildB. Rebuild
storage was absent initially and B read no primary storage. Both full seals
include transitions/zero cells, physical functions and multiplicities, recurrence,
decision, full report and consumer. Only then did compare open main outputs.
All **380,875 bytes across six files match exactly**; report44,250bytes.
[REBUILD](../results/causal_response_support_entropy_20261101/REBUILD.json)
retains every hash and count. No missing/capped production rows, smaller
substituted domain, failed required control or scientific worker exit occurred.

The finite checks exercise all local transitions on the four cells, horizons
0..4 and one full physical834 function space. They do not prove the universal
quantifiers, which rest on the paper argument, and they do not establish
general-parent non-alias, a natural source distribution or passive identifiability.

## Preservation, runtime and delivery

Only after both seals and comparison did committed834 note/REBUILD/CONTROLS/
PILOT summaries get compared. Support128/64, multiplicities1/2, entropy7/6,
inclusion and the64 prefix-only functions agree. No historical generated data
or numerical implementation was read. Its handled physical shared_split
exception retains **no later pair-law credit**; its successful separate law-only
pilot remains separate.829's original CONTROL_ROUTE_ORDER failure and pre-pilot
repair stay historical. No834 pair-law rerun or retrospective repair is claimed.
[Historical receipt](../results/causal_response_support_entropy_20261101/HISTORICAL_COMPARISON.json).

Start **15:35:43Z**; proof/code freeze at15:45:00Z is557seconds, below60minutes.
Preflight15:45:05–06Z; controls15:45:10–11Z; pilot15:45:21Z;
main15:45:27–28Z; rebuild15:45:28Z; comparison15:45:28–29Z. UTC checks,
stage checkpoints and runtime receipts are retained. Science finished before
the18:05:43Z cutoff; hard deadline18:35:43Z reserves the final30minutes.

Inclusive physical charge is **76,032 <100,000**:27,648 encode/re-encode rows
plus48,384 full-route consumer audit charges across21 routes. Actual consumer
audits46,071 are lower because truncation and the dropped key are still charged
at full scope. Local transition assignment-equivalent charge16,242 is separate:
10,828 actual A tuples, with B's two full domains charged independently.
Arithmetic also records5616 B inclusion-exclusion terms,11,920 C union operations,
5464 forward terms and17,520 backward terms. Full report/parser payload
occurrences and function-summary serialization are separately recorded in
[ACCOUNTING](../results/causal_response_support_entropy_20261101/ACCOUNTING.json).

Measured supervisor/science/probe CPU is **2.178003seconds**. The conservative
final bound is **230 inclusive CPU seconds <600**, including the200-second
preparation/tools/Git/admin/ledger/test/delivery reserve, measured work, owned
handle tails and delivery exit allowance. This is a conservative charge, not
a claim that230CPU seconds were consumed. All **6/6 owned science/probe
children were collected**, including the intentional forwarded-interrupt
exit130. Zero stalls, relaunches or unintended worker failures; administrative
children are synchronously awaited. One serial worker, one-thread libraries,
unchanged absolute754 bootstrap, absolute Python-I-S-B, non-login pipes,
entry markers/faulthandler, disabled inherited alarms and task-local temp/cache.
No helper remains, package was installed or unrelated process was touched.

Bulk is ignored with a
[manifest](../results/causal_response_support_entropy_20261101/GENERATED_MANIFEST.json)
and [regeneration recipe](../results/causal_response_support_entropy_20261101/REPRODUCE.md).
Lane1 updates IDEAS, README and map history, runs map build/tests and staged
artifact checks, and folds only ready new pending rows. Initially none were
present;834/835 already folded at7d6511bb are not recreated.835 remains
ALIAS_SCOPED/QUALIFIED_PARTIAL with full-corpus pilot faults NOT_RUN.
Cadence remains completed834/next839; this extension earns none independently.
810miss,822PILOT_TOO_SLOW,827frozen1188vs1494,823/824native aggregateNOT_RUN
and all one-author/shared-format limits remain.837/838 running outputs are untouched.
Reversal/KL, first-return, PF, interval and source-census tracks remain resting.
No AGENTS growth, Tier2 promotion, family-weight movement or actual recovered
bits. The owner's98%+proven-equivalence gate is unchanged and unused.

Delivery push initially met a concurrent update. A clean rebase onto f893afd0
maps original freeze07dcbbdb to4bdf0e78 and delivery117a703f to6b1aa6f4;
every frozen source blob is unchanged, with original UTC/ID/raw object retained
in [REBASE_LINEAGE](../results/causal_response_support_entropy_20261101/REBASE_LINEAGE.json).
Only the newly committed **ready838 pending handoff** was read and folded,
then deleted as required; no838 result directory, running output or scientific
process was accessed, and no replay or scientific dependency was introduced.
Its FAILED_REQUIRED_PILOT/USEFUL_PARTIAL, local-tag no-doubles failure, no main,
pre-pilot row-budget reseal and no-cadence verdict remain exactly scoped.
[READY_FOLD](../results/causal_response_support_entropy_20261101/READY_FOLD.json)
pins the original handoff and its normalized relative report link. Map/tests
and staged artifact checks are repeated after this administrative ledger edit.

Ranked unbuilt follow-ups, all extensions, none started:

1. Classify exactly when F response-function masses are uniform, using rigidity
   of attainable R rather than tiny-case extrapolation; proof-first,40min.
2. Derive a symmetry quotient of W by set sizes/intersections, proving whether
   cardinality states preserve complete multiplicity spectra;40min, no native DP.
3. Prove optimal adaptive reset-query bounds for identifying reachable injections,
   separately pricing complete-function versus padded-key recovery;45min.
4. Extend the support law to an explicitly supplied finite source language with
   partial injection observations, without proposing a natural source prior;45min.
5. Bound the optimal variable-length fair-bit cost beyond the lazy rejection
   construction, retaining non-dyadic atoms and worst-case/expected distinction;40min.
6. Characterize partial-query equivalence certificates without exposing all
   children of every reached context;40min, synthetic only.

NEXT: Classify exactly when feedback response-function masses are uniform using reachable-context rigidity.
