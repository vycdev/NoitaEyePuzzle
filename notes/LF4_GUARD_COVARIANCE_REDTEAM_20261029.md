# LF4 guard covariance red team — new measurements sealed before historical comparison



Verdict: **GUARANTEE_COUNTEREXAMPLE**. No readable unknown text appeared or was sought. Synthetic supplied natural text is used only to probe physical covariance.

Complete-state global face equivariance is proved when the persistent deck AND previous face transform together and reader histories agree. Common right actions alone keep E D^-1 constant. With temporary previous-face exclusion, three shared inputs synchronize histories but do not guarantee previous-face compatibility; selecting a new transient-bank map does not generally survive restoration before the persistent update.

The smallest reference-toy witness uses N6/A2, prefixes00 and01, common000101, outputs020130 and323212. After burn3,130 versus212 requires1→2 and0→2. The conflicting common ticks are3 and5 (zero based). Full states and independent inverse replay are preserved in SMALLEST_WITNESS.json. This refutes an unconditional settling statement, not the stated complete-state theorem, empirical floors, or every deck family.

## Finite reachable census

Every ordered pair of length-two prefixes from identity reset and every common word through the prescribed length were enumerated. Counts below are longest-word paths; every shorter depth and exact first-failure distribution is in SCIENTIFIC_TABLES.json. There is no face-symmetry weighting in this census.

|N/A|mode|guard|burn|paths|visited conflicts|raw bank failures|fixed effective bank failures|all-letter conflicts|

|---|---|---:|---:|---:|---:|---:|---:|---:|

|6/2|K0|0|0|16384|0|0|0|0|

|6/2|K0|0|3|16384|0|0|0|0|

|6/2|K0|1|0|16384|0|0|0|0|

|6/2|K0|1|3|16384|0|0|0|0|

|6/2|LF4|0|0|16384|12280|12288|12288|12288|

|6/2|LF4|0|3|16384|0|0|0|0|

|6/2|LF4|1|0|16384|12276|12288|12288|12288|

|6/2|LF4|1|3|16384|4366|7424|7368|7368|

|7/3|K0|0|0|177147|0|0|0|0|

|7/3|K0|0|3|177147|0|0|0|0|

|7/3|K0|1|0|177147|0|0|0|0|

|7/3|K0|1|3|177147|0|0|0|0|

|7/3|LF4|0|0|177147|153180|157464|157464|157464|

|7/3|LF4|0|3|177147|0|0|0|0|

|7/3|LF4|1|0|177147|153952|157464|157464|157464|

|7/3|LF4|1|3|177147|20500|89262|87768|87768|

|8/4|K0|0|0|1048576|0|0|0|0|

|8/4|K0|0|3|1048576|0|0|0|0|

|8/4|K0|1|0|1048576|0|0|0|0|

|8/4|K0|1|3|1048576|0|0|0|0|

|8/4|LF4|0|0|1048576|901834|983040|983040|983040|

|8/4|LF4|0|3|1048576|0|0|0|0|

|8/4|LF4|1|0|1048576|893430|983040|983040|983040|

|8/4|LF4|1|3|1048576|33954|451584|440624|440624|

|9/4|K0|0|0|1048576|0|0|0|0|

|9/4|K0|0|3|1048576|0|0|0|0|

|9/4|K0|1|0|1048576|0|0|0|0|

|9/4|K0|1|3|1048576|0|0|0|0|

|9/4|LF4|0|0|1048576|901834|983040|983040|983040|

|9/4|LF4|0|3|1048576|0|0|0|0|

|9/4|LF4|1|0|1048576|893430|983040|983040|983040|

|9/4|LF4|1|3|1048576|33954|451584|440624|440624|



## Fixed32-tick template

Relative-face counts weight each uniquely simulated prefix-pair representative by N!, justified by complete-state face equivariance and physically tested with nonidentity relabellings. Those weighted counts are not independent simulated paths.

|N/A|LF4 guard|burn|unique paths|visited conflicts|relative weight|weighted conflicts / paths|

|---|---:|---:|---:|---:|---:|---:|

|6/2|0|0|16|12|720|8640/11520|

|6/2|0|3|16|0|720|0/11520|

|6/2|1|0|16|12|720|8640/11520|

|6/2|1|3|16|8|720|5760/11520|

|7/3|0|0|81|72|5040|362880/408240|

|7/3|0|3|81|0|5040|0/408240|

|7/3|1|0|81|72|5040|362880/408240|

|7/3|1|3|81|36|5040|181440/408240|

|8/4|0|0|256|240|40320|9676800/10321920|

|8/4|0|3|256|0|40320|0/10321920|

|8/4|1|0|256|240|40320|9676800/10321920|

|8/4|1|3|256|78|40320|3144960/10321920|

|9/4|0|0|256|240|362880|87091200/92897280|

|9/4|0|3|256|0|362880|0/92897280|

|9/4|1|0|256|240|362880|87091200/92897280|

|9/4|1|3|256|78|362880|28304640/92897280|



Local complete-state symmetry: 0 mismatches / 297344 explicitly checked all-letter cells; 2436 nonidentity complete-right relabelling paths. This is a different premise from unrelated reachable prefix starts.

## N83 transport

32 fresh keys16EN/16FI; four fixed prefix-length pairs, independent natural prefixes and common96-token suffix. Actual key arrays and text are shared across LF4/K0 and guard comparisons. There are128 ordinary copied-word paths per arm and128 complete-left globally relabelled controls per arm,1024 serialized paths overall. Horizon columns count survival to common ticks24/48/96; burn3 reinitializes only the counter and contains21/45/93 emissions at those horizons.

|mode|guard|control|burn|paths|visited conflicts|raw bank fail|effective fail|all-letter conflict|survive24/48/96|guards / selected changes|doubles|

|---|---:|---|---:|---:|---:|---:|---:|---:|---|---|---:|

|K0|0|global_complete_state|0|128|0|0|0|0|128/128/128|0/0|0|

|K0|0|global_complete_state|3|128|0|0|0|0|128/128/128|0/0|0|

|K0|0|ordinary|0|128|0|0|0|0|128/128/128|0/0|0|

|K0|0|ordinary|3|128|0|0|0|0|128/128/128|0/0|0|

|K0|1|global_complete_state|0|128|0|0|0|0|128/128/128|0/0|0|

|K0|1|global_complete_state|3|128|0|0|0|0|128/128/128|0/0|0|

|K0|1|ordinary|0|128|0|0|0|0|128/128/128|0/0|0|

|K0|1|ordinary|3|128|0|0|0|0|128/128/128|0/0|0|

|LF4|0|global_complete_state|0|128|0|0|0|0|128/128/128|0/0|584|

|LF4|0|global_complete_state|3|128|0|0|0|0|128/128/128|0/0|560|

|LF4|0|ordinary|0|128|96|96|96|96|39/32/32|0/0|582|

|LF4|0|ordinary|3|128|0|0|0|0|128/128/128|0/0|558|

|LF4|1|global_complete_state|0|128|0|0|0|0|128/128/128|15910/582|0|

|LF4|1|global_complete_state|3|128|0|0|0|0|128/128/128|15438/558|0|

|LF4|1|ordinary|0|128|96|96|96|96|40/32/32|15906/579|0|

|LF4|1|ordinary|3|128|2|72|72|72|126/126/126|15446/556|0|



Full distributions, key-level event counts, language splits, censoring and length-pair breakdowns are retained in the tables and transport SUMMARY.json. Guard-off adjacent equalities are allowed and counted. Bank failures on unvisited letters can coexist with a surviving realized map; a local symmetry identity can coexist with conflicts between unrelated reachable states.

These are descriptive dependent paths, not a powered reader/family test, natural-source fit, floor screen, mechanism selection, Eye likelihood, readable-text inference or recovery-gate result. Only two public books and one inherited key prior are represented. Definition-only factories are shared, limiting implementation independence. Physical engines, counters, finite census and finalizer are new.

The complete serialized barrier and pilot precede main; all finalizer verdict branches and isolated rehashed semantic faults were exercised. The full new scientific tables, witnesses and this report are sealed before opening328 covariance/checker details. Historical comparison cannot retroactively repair old claims.


## Audit provenance and qualification

Owner/orchestrator step343, lane4. Start2026-10-29T22:31:24Z; cap12600 measured-awake seconds,1200 seconds reserved for delivery. One serial worker; numerical pools one; no subagents or unrelated-process intervention. The own-process nice request was denied by the sandbox, so the serial run continued at the existing priority. UTC outer-stage clocks and internal monotonic before/after timings are preserved in CLOCK.jsonl, PILOT.json and FULL_REGENERATION.json. No system/power settings or power/event logs were accessed.

Before implementation, SCOPE.json recorded owned paths, initial exact allowlist, closed historical paths and definitions. Definition closure and explicit metadata extensions are pinned in DEPENDENCIES.json and INPUTS.json. Only Gutenberg1400 and11940 public-book contents were opened. No Eye arrays, Eye fitting, private fixture, historical answer, live named-step outputs, game data, logins, installs, downloads, external contact/post or shared ledger/map writes occurred. Required historical notes and their headlines were exposed; outcome blindness is not claimed.

Only definition-level inherited key factories were reused: the16-swap level3 base supplies deck/read arrays and the unchanged RA12 eight-swap factory supplies TC8 actions. Historical physical engines, continuation predictors and covariance checkers were not imported. This shared key law limits implementation independence.

The first extraction had a duplicate ids declaration, corrected before the disk barrier. A pilot template comparator then incorrectly compared literal conflicting arrow labels after a right-arm face relabelling. The fix applies the relabelling to right endpoints while checking invariant conflict times and site events; the physical law and parameters were unchanged. The entire serialized barrier was repeated before fresh final pilot IDs343010106,343010100,343010107,343010101 (actual IDs are authoritative in PILOT.json if ordering differs). A final repeated barrier preceded the code/design freeze and main343100000 cohort. No post-main scientific code repair or parameter optimization occurred.

The barrier exports and reloads complete states/readers/guard traces, physically replays both representations and inverse decodes, runs two visited counters, aggregates and renders the report, and reconstructs into an empty directory. It rejects rehashed previous-face, persistent timing, guard restoration, map-direction and activation faults plus missing/duplicate paths through the actual finalizer. Reset sentinel, right censoring, unequal histories, compatible/incompatible previous faces, unchanged selected emissions under active guards, noncommuting actions, unvisited bank failure, physical before/after-burn conflicts, and mixed2/13/censored histogram keys are covered. Explicitly nonphysical32-key carriers demonstrate preserving and broken report-size detection.

The conservative pilot forecast included both complete main execution and regeneration with another2x margin; it was1251.882 seconds, plus the separate1200-second delivery reserve. Independent Python enumeration checks all44 pilot finite CSV cells and their exact fields. Full regeneration repeats every fresh key/source/path and finite table in a new destination;18 scientific files, including complete traces, tables, witness and report, are byte-identical. The110-carrier full fixture barrier and its semantic faults also regenerate in that empty destination. Every frozen implementation pin remains unchanged.

For the smallest physical witness, at common tick3 the synchronized states are left D=[2,1,0,3,4,5],h=000,p=0 and right E=[0,3,2,1,4,5],h=000,q=3. The raw map is[2,3,0,1,4,5], so q is not sigma(p)=2. The left guard is inactive; the right guard is active. The new transient map is[3,2,0,1,4,5]. It covaries both initial banks, but already fails on the full persistent decks after that update at sites2/3; at common tick5 its bank covariance fails on the visited letter. Thus even successful all-letter covariance at one tick does not establish transition closure. At tick5 both guards activate without changing the selected emission, illustrating why bank activations and selected-emission changes must be counted separately.

All32 N83 keys have some post-burn3 bank failure, but realized visited conflicts occur in2/32 keys:2/16EN and0/16FI, one path each. Across the128 ordinary LF4 guard-on paths after burn3 there are72 bank conflicts and2 visited conflicts;126 paths are right censored. Guard-off LF4 and K0 each have0/128 post-burn3 visited or bank conflicts. All512 complete-left global-relabel controls survive. The K0 guard remains inactive under this fixed prior. Guard-off LF4 has582 adjacent equalities over both arms from tick0;558 occur after burn3. These counts do not estimate an Eye likelihood.

This new report, all complete new tables and witnesses are sealed BEFORE opening328 COVARIANCE.json or its encoders/toy/theory_check implementations. The later informed comparison is appended separately and cannot alter the sealed new measurements. No uniform settling bound is promised; no new mechanism selection, source fit, classifier, provenance census, family odds, Eye-bit reduction or owner recovery credit is supplied.


## Precise state/output proof

# Definitions and proof fixed before scientific main draws

Write permutations as functions, composition right to left. D: sites -> faces,
p: previous face (or absent), h: last at most three input letters. Full state is
x=(D,h,p). Let J_h permute reader sites by J_h(R_a)=R_((sum h-a) mod A)
and fix nonreaders; K0 uses identity J. Let s be the first nonreader. T(D,p)
is identity when p is absent or D^-1(p) is not a reader; otherwise it swaps
D^-1(p) and s. The temporary full chart is C_x=D T(D,p) J_h. Emit
B_x(a)=C_x(R_a). Then discard T, advance D'=D U_a, append a to h, and set
p'=B_x(a). This is the actual ephemeral exclusion law. Guard bank activation
means T!=identity; selected emission change additionally requires that the
requested reader was D^-1(p). All operations act on positions, not numeric
face arithmetic. Applying exclusion after the Latin permutation gives the
same bank: its previous-face location is the J_h^-1 image of D^-1(p), and
J_h fixes s.

(a) Global complete-state equivariance. For any face permutation sigma,
H_sigma(D,h,p)=(sigma D,h,sigma(p)), preserving the absent sentinel. The
physical location of the previous face is identical, so T is identical.
C_(H_sigma x)=sigma C_x, emissions transform by sigma and the next complete
state is H_sigma of the original next state. Induction proves fixed-sigma
output covariance for every word from related complete starts. No condition
that letter actions commute is needed. Relabelling a deck without its previous
face is not this group action. Equal histories are a sufficient condition for
J alignment; equal sums modulo A suffice at one tick but do not alone imply
future alignment.

(b) Raw persistent-deck label map. For any two persistent starts D,E on a
common input word, sigma0=E D^-1 remains constant because
(E U_a)(D U_a)^-1=E D^-1. This uses the common right actions and does not
assert output covariance. In particular, after three common inputs histories
synchronize but previous faces q,p need not satisfy q=sigma0(p).

(c) All-letter effective-bank covariance under a specified map lambda means
B_y(a)=lambda(B_x(a)) for every a. It is stronger than one selected next
arrow. After history synchronization, covariance under raw sigma0 is equivalent
to T(E,q) and T(D,p) agreeing on readers. For the single-spare swaps here,
that means both inactive, or active at the same reader site. The compatible
previous-face condition q=sigma0(p) is sufficient but not necessary (both
previous faces can lie outside the readers). Once equal histories and compatible
previous faces hold, (a) applies and proves unlimited common-word preservation.
If both guards are inactive at a synchronized tick, the emitted arrow makes
previous faces compatible, so subsequent preservation also follows.

The new full map after an ephemeral guard would be lambda=C_y C_x^-1.
When histories agree this is E T_y T_x D^-1. Common persistent updates retain
sigma0, not lambda: E U_a=lambda D U_a on the whole deck iff E=lambda D,
i.e. lambda=sigma0. Thus a map selected from the transient decks cannot in
general be carried through restoration and persistent update. Future restricted
reader banks might accidentally remain lambda-related, but one successful bank
or selected arrow proves no such induction premise. In contrast, if the swap
were retained in the persistent deck, the post-guard decks themselves would
advance by a common right action; this algebra explains the distinction but is
not an encoder substituted into any experiment here.

(d) Realized visited map. A single partial injection along a finite realized
continuation exists iff c_i=c_j exactly when d_i=d_j for all i,j. Necessity is
injectivity; sufficiency defines c_i -> d_i and extends unused faces arbitrarily.
The two counters independently extend forward/reverse dictionaries or compare
all pairwise equalities. First conflict ends survival; no conflict is right
censored and is not an infinite guarantee. We separately record first raw-map
bank failure, first failure under the frozen initial full effective map, and
first inconsistency when extending a partial injection over ALL letters of
EVERY encountered bank. The latter does not depend on arbitrary completion
of an initial partial bank map. None implies a visited conflict on an unvisited
letter. A fixed map over the entire continuation tree additionally requires
output-compatible transition closure, not a successful next tick.

# Reachable falsification witness, found in fixture namespace 343000000

N6/A2 reference toy; reset identity, reader sites0/1, spare2, empty history,
absent previous face. S=(0 2)(1 3), U0=(0 2), U1=(1 3). Reach left by00,
right by01. Common word000101 emits left020130 and right323212.
After consuming000 the histories both equal000. The remaining outputs130
and212 force arrows1->2,3->1,0->2. The final arrow conflicts by injectivity
with1->2. Both machines inverse-decode every prefix and emission. Thus the
unconditional three-input settling claim is false even with reachable starts.
The common suffix0001 also witnesses a conflict at tick3 from the original
start; 100 witnesses one at tick2. This finite witness refutes the stated
universal guarantee, not empirical structure floors or every deck family.
No uniform finite settling bound is claimed or inferred from the census.

# Face symmetry and weighting

Independent global face relabelling of either complete arm, including its
previous face, leaves that arm's equality kernel, guard sites and activations,
selected-change indicators, and raw/effective bank-failure indicators unchanged
(the compared maps transform with the labels). Therefore visited-conflict and
these bank-event counts for all N! relative face permutations equal N! times
the fixed-identity representative. Nonidentity cyclic relabellings of complete
right starts are physically replayed to check this invariance. Weighted template
counts are labelled as orbit expansions; the finite exhaustive common-word
census is unweighted and reports actual unique simulated prefix-pair/word paths.
The relabelled states are reachable from the correspondingly relabelled reset,
not asserted to be reachable from the fixed identity reset.

# Frozen design and decision

Reference census: N/A6/2,7/3,8/4,9/4, every pair of length-two prefixes,
all common words through total length10/7/6/6 including every shorter prefix.
Initial histories empty (equivalently zero-filled for the sum reader), previous
face absent; same every-active action arrays in LF4/K0 and guard on/off.
From0 and after3 consumed inputs, count visited and bank failures separately.
The32-template uses a_t=(t*t+floor(t/3)+t) mod A, t=0..31.

N83: DESIGN.json fixes two books, normalization, balanced ascending selector,
32keys16EN16FI from343100000, four prefix-length pairs, independent natural
prefixes and common96-token suffix; no conditioning. Shared actual arrays/text
across LF4/K0, guards on/off; complete-left global relabelling controls. All
counts are descriptive; shared paths are dependent, and no reader/family test,
Eye likelihood, readability inference or recovery credit is asserted.

Verdicts are IMPLEMENTATION_DISCREPANCY on any physical/counter/replay fault;
INCOMPLETE on an external/time blocker; GUARANTEE_COUNTEREXAMPLE when a fully
reachable physical counterexample defeats the unconditional history-only
settling statement; otherwise CONDITIONAL_GUARANTEE_CONFIRMED for the explicitly
proved complete-state premise. The conditional theorem and a counterexample
to an omitted premise can both hold. A failed runtime forecast stops before
main. Every repair reruns the complete disk barrier before new pilot IDs.


## Informed historical comparison after the new-result seal

NEW_RESULT_SEAL.json was written at2026-10-29T22:50:20Z before opening328 COVARIANCE.json and its encoders/toy/theory_check implementations. No historical implementation was executed. All four saved LF4 action arrays, template numerators/denominators and reported witness ciphertexts match the newly implemented physical law exactly.

|N/A|unique reachable prefix pairs|relative-face weight|new = historical conflicts / weighted paths|
|---|---:|---:|---:|
|6/2|16|720|5760/11520|
|7/3|81|5040|181440/408240|
|8/4|256|40320|3144960/10321920|
|9/4|256|362880|28304640/92897280|

For N6, the historical checker literally enumerates all720 relative face permutations and16 ordered length-two prefix pairs, hence11520 continuation cells. For N7–N9 it simulates one representative and multiplies by N!, as justified by complete-state face equivariance. The new pre-exposure measurements use the proved orbit weighting at every size and physically check nonidentity complete-right relabellings. A separate post-seal literal N6 enumeration using only the new machines recovers5760/11520, with2880 unique right template simulations and four cached left simulations. These are exact dependent finite universes, not11520 independent samples.

The historical zero-local-mismatch denominator is different:720 relative permutations times2 first inputs =1440 cells. Each cell compares the ENTIRE two-letter next bank after one common step from globally related reset states, giving2880 letter comparisons. The independent literal new check reproduces0/1440 cells. It starts from a correctly transformed previous-face register after the common step. It never asserts that two unrelated prefix endpoints have compatible previous faces. The new stronger complete-right checks cover0 mismatches/297344 all-letter cells along2436 nonidentity relabelled template paths.

Thus328's reference failure is real, and its zero local mismatch count is also correct. They test different premises. For the reachable witness, equal history and a constant raw deck map both hold; previous-face/raw-map compatibility fails. A new map after the ephemeral guard covaries the immediate banks but fails persistent transition covariance after restoration. Its later visited-arrow conflict follows exactly. The two N83 visited witnesses also have synchronized histories and incompatible previous faces at burn3; compact states and conflicting ticks are in N83_WITNESSES.json, with complete traces in the manifested stream.

198's group-action and common-right-action sufficient statements remain correct. Its finite-reader map-after-guard argument cannot be transferred unconditionally to this temporary-exclusion rule: require compatible previous faces under the raw persistent map, or jointly inactive guards at a synchronized tick. The198 note explicitly confines its relevant suffix guarantee to a retained physical-swap law; this audit does not refute that retained-swap theorem or regrade its saved TS4 results. The temporary LF4 extension has verdict **GUARANTEE_COUNTEREXAMPLE**; the explicitly proved complete-state theorem remains conditional and valid. No uniform settling bound is asserted.

Clarification: the sealed report's sentence “All32 N83 keys have some post-burn3 bank failure” concerns ordinary LF4 guard-on probes only. All other quoted bank/visited counts retain their mode, guard and burn denominators. Historical comparison after exposure supplies no retroactive correction or validation credit to old claims.

## Delivery and reproducibility

The complete main and empty-directory regeneration each use one serial worker and verified pinned public inputs. SCIENTIFIC_REPORT.md, all scientific tables, every source/key draw, serialized job and trace, and the smallest witness reproduce byte for byte. FULL_REGENERATION.json records18 matching scientific files; all frozen implementation pins remain unchanged. The full110-carrier fixture barrier and isolated semantic rejections also reconstruct in the new destination. No external blocker remains.

Compact receipts and exact commands are in [REPRODUCE.md](../results/lf4_guard_covariance_redteam_20261029/REPRODUCE.md); ignored bulk sizes/SHA256 values are in GENERATED_MANIFEST.json. The staged artifact-budget and whitespace results and Git delivery are recorded separately. No shared ledger/map/README/AGENTS file was edited; lane1 receives only notes/pending/step343_IDEAS_ROWS.md.



A provenance detail in global-complete-state controls: the serialized source_offsets field retains the underlying ordinary probe's original draw offsets. The actual control uses the explicitly serialized left prefix for both prefix traces and then relabels the complete left start; its right_relabel_left and start-state fields are authoritative. No physical or scientific calculation uses the unused ordinary right offset. Initial compiler commands inherited the environment temp location; the final census rebuild and documented reproduction set repository-local TMPDIR/cache explicitly and reproduce every finite table exactly. CHECKS.json records this qualification without claiming an audit of transient compiler files.

NEXT: Prove or disprove a uniform settling bound for temporary-exclusion LF4 by checking for a reachable recurrent previous-face incompatibility cycle in the fixed reference toy.
