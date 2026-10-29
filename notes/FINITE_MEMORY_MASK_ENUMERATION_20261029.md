# Exact finite-memory enumeration of the quoted 49-position mask

Complete: **UPDATED k1–4 are feasible; UPDATED k5–6 and OLD k1–6 are impossible; 0 UNKNOWN.** No readable text was discovered or sought. This is the deterministic toy item113, executed as step281/lane4; it does not construct a real cipher or perform the reserved merging-state item4.

The only target fact used is the supplied equality mask **24=,4≠,4=,4≠,13=**. The two inputs have equal prehistory and exactly the first24 positions fixed to agreement; all25 subsequent binary agreement/edit variables are free. No Eye array, pair table, fitted key, source text, actual plaintext relation or other task's live output was used.

The mathematical scope, source laws, code, seeds, complete controls and forecast rule were [frozen](../results/finite_memory_mask_enumeration_20261029/FREEZE.json) before controls/pilot and before target enumeration. [Protocol](../results/finite_memory_mask_enumeration_20261029/PROTOCOL.md), [proof and quantifiers](../results/finite_memory_mask_enumeration_20261029/THEORY.md), [complete cells](../results/finite_memory_mask_enumeration_20261029/CELLS.json), [CSV](../results/finite_memory_mask_enumeration_20261029/TABLE.csv), and [independent validation](../results/finite_memory_mask_enumeration_20261029/VALIDATION.json) are retained.

## Explicit model and decoding

For A2 or A3 and k1..6, each machine is a literal k-cell FIFO of input symbols, with identical arbitrary initial tuples. Append the current input, discard the oldest, then emit the base-A label of the UPDATED tuple. Every tuple has a distinct fixed label, so the output alphabet has size A^k. k agreeing inputs merge the full registers. The toy has no83-symbol, no-double, header, frequency or language requirement.

Let x_t=1 denote a differing input; x_t=0 for t<=0. UPDATED output equality at t holds **iff every x in [max(1,t−k+1),t] is0**. OLD emission reads before updating and instead uses [max(1,t−k),t−1]. These are necessary and sufficient uniformly over any fixed left string, any equal prehistory and all actual differing right values. An edit at j affects the clipped output interval j..j+k−1 (UPDATED), or j+1..j+k (OLD).

An injective label is decoded to its tuple. UPDATED input t is its last coordinate. For OLD, input t<N is the last coordinate of output t+1; input N requires the final tuple or one final OLD emission of that tuple. A flush tick may append a declared symbol; its emission is read before that update. Initial/overlap consistency is checked, and N0 yields the empty input. The flush is additional boundary information, **outside** the quoted49 outputs.

|A2,k2; initial01|Before|Input|After|OLD label|UPDATED label|
|---|---|---|---|---|---|
|tick1|01|1|11|1|3|
|tick2|11|0|10|3|2|
|tick3|10|0|00|2|0|
|final/OLD flush|00|—|—|0|—|

Thus state transition information can be discarded while the complete emitted sequence remains decodable. OLD's final input is unidentifiable from its N unflushed outputs alone.

## Exact enumeration

P(z)=sum c_e z^e counts edit masks, not strings. All positions below are one-based; positions absent from the forced/optional edit columns are forced agreements in feasible cells. Forced-position claims for an empty language are left undefined, avoiding vacuous conclusions.

|k|Timing|Status|Masks|Edits min..max|P(z)|Forced edits|Optional edits|Right strings A2 / A3|
|---|---|---|---|---|---|---|---|---|
|1|UPDATED|FEASIBLE|1|8..8|z^8|25,26,27,28,33,34,35,36|none|1 /256|
|2|UPDATED|FEASIBLE|4|4..6|z^4+2z^5+z^6|25,27,33,35|26,34|4 /144|
|3|UPDATED|FEASIBLE|1|4..4|z^4|25,26,33,34|none|1 /16|
|4|UPDATED|FEASIBLE|1|2..2|z^2|25,33|none|1 /4|
|5|UPDATED|IMPOSSIBLE|0|—|0|undefined|undefined|0 /0|
|6|UPDATED|IMPOSSIBLE|0|—|0|undefined|undefined|0 /0|
|1|OLD|IMPOSSIBLE|0|—|0|undefined|undefined|0 /0|
|2|OLD|IMPOSSIBLE|0|—|0|undefined|undefined|0 /0|
|3|OLD|IMPOSSIBLE|0|—|0|undefined|undefined|0 /0|
|4|OLD|IMPOSSIBLE|0|—|0|undefined|undefined|0 /0|
|5|OLD|IMPOSSIBLE|0|—|0|undefined|undefined|0 /0|
|6|OLD|IMPOSSIBLE|0|—|0|undefined|undefined|0 /0|

These are12 structural cells, each evaluated at both alphabets. A2/A3 do not change feasibility or mask counts. The k2 alternatives independently toggle edits26 and34: the four masks have4,5,5,6 edits. Minimum-edit witnesses are exported for every feasible cell; k2 also exports its6-edit witness. Every witness includes both alphabets, all49 emissions, before/after tuples, final tuple and flush label. The complete accepting DAG, rather than this small witness set, certifies every pattern.

The impossibilities have direct contradiction certificates, as well as complete empty frontiers. In every OLD cell, at output25 the state contains only positions<=24, all fixed agreeing, whereas the target demands inequality. For UPDATED k>=5, output25 requires an edit at25; equality at29 already includes input25 and forbids that edit. The independent certificate generator can use several later equality windows, but reaches the same empty positive clause. The first empty automaton frontier is25 for OLD and29 for UPDATED k5/6. These are checked contradictions, with no timeouts, caps or UNKNOWNs.

The timing effect is exact: OLD(t)=UPDATED(t−1), with equal prehistory at t1. Moving this toy signal by one tick requires changing the emitted window/framing. Keeping the quoted window and fixed24 input agreements makes every OLD cell impossible; a flush does not repair an earlier output predicate.

For any fixed left string, a mask with e edits permits exactly (A−1)^e right strings. Hence the exact right count is P(A−1), as tabulated. Under the **conditionally iid uniform-right source after the copied24-prefix**, probabilities are these counts divided by A^25; A2 denominator33,554,432 and A3 denominator847,288,609,443. Under **uniform binary edit masks**, divide mask counts by2^25. For **independent Bernoulli(q) edits with uniform alternative letters**, the probability is sum c_e q^e(1−q)^(25−e). These are separately named laws and do not describe or fit natural-language edits.

The frozen eight-substitution diagnostic edits25..28 and33..36. Its physical outputs match the target **only at UPDATED k1**. At UPDATED k2/3/4 the mismatch runs expand to5/6/7 positions respectively, with matching bridges3/2/1; at k5/6 the two mismatch regions join. Every OLD diagnostic has its first mismatch at26. [All12 diagnostic masks](../results/finite_memory_mask_enumeration_20261029/DIAGNOSTIC.json) were replayed on both alphabets; the source pattern was never assumed to produce the requested mask.

## Independent engines, controls and rehearsal

The primary automaton tracks processed position, last-k edit memory and edit count. It records every target-compatible reachable edge, then backward-prunes to a complete accepting DAG. Exact integer path counts give P, min/max and per-position edit incidence. An independent checker reconstructs every forward transition with explicit relation-bit tuples, checks all live/dead nodes and edges, recursively traverses the entire graph and recounts both the polynomial and incidence vector.

The second exact route forms equality-forbidden variables and positive inequality-window clauses. It branches on clause variables, factors unconstrained variables by (1+z)^r, and separately counts incidence by fixing each edit. Every remaining clause nonempty implies a satisfying all-allowed-edits assignment; an empty clause is a checkable impossibility proof. This route does not call the primary transitions. A separate physical register/label implementation verifies witness letters, every symbol, all traces and the declared inverse/flush.

[Controls](../results/finite_memory_mask_enumeration_20261029/CONTROLS.json) passed before main:

- **38,140,116** exhaustive physical paired-string cases: every binary pair at lengths0..8 and every ternary pair at lengths0..4, every k/timing and every equal initial state. **231,287,616** paired emitted positions and **462,575,232** decoded input characters agree.
- **6,504** complete physical histogram cells agree with both engines, including impossible output masks. Weighted coefficients use exact normalization over every left string and prehistory.
- **12,156** short edit masks, with every prefix length0..N, generate independently recounted targets; **49,164** complete target cells agree in polynomials, edit incidence and recursive DAG checks.
- **64 feasible and64 independently impossible planted targets**, namespace281000000; **600** explicit physical boundary cases cover empty horizons, no edits, adjacent clusters, boundary forks, exact k-letter healing, clipping and one-tick shifts. **30** corrupted/missing decoder-boundary cases are rejected. A false supplied final symbol can define another legal OLD plaintext; the rejection test correctly uses a conflicting final tuple and flush, rather than pretending unflushed OLD determines its last input.

The [full49-position pilot](../results/finite_memory_mask_enumeration_20261029/PILOT.json) exercised the actual exporter, certificates, witnesses, tables, report and finalizer on five prespecified artificial targets:60 cells,24 feasible/36 impossible. Clean-directory regeneration produced identical artifact hashes. All14 corruption tests were rejected, including changed clock limits/elapsed time, memory profile, counts, polynomials, witnesses, transitions, forced positions, certificates, timing, reports, missing files and missing/duplicate cells. Semantic mutations were given recomputed valid SHA256 manifests before checking, so hashes alone cannot explain rejection.

Pilot duration0.7284seconds; frozen forecast multiplier20 plus30seconds gave44.5683seconds. At main authorization475–485seconds had been charged since start, comfortably preserving the1,200-second closeout reserve. Main ran in0.041seconds. Every main total, polynomial, forced-position set, complete DAG, empty certificate and witness passed independent checking; a second full build in an owned clean directory reproduced every scientific artifact hash. These deterministic controls establish instrument response, without a family-discrimination power claim.

## What follows, and what does not

Within the stated injective FIFO model, the mask permits several memory lengths and input-edit patterns. The mask does not identify letter values, alphabet2 versus3, a common initial tuple, or k among the four feasible choices. For k2 it does not identify the two optional edits. The strongest equality-to-input-window implication comes from emitting the **entire injectively labelled input register**. Noninjective emissions can hide unequal suffixes; arbitrary merging machines need not obey this window theorem.

[Step213](THIRTEEN_RUN_THEORY_20261029.md) instead treats full persistent deck discrepancies: common right actions give Delta_next=U_a^-1 Delta U_a, so conjugation cannot merge a nonidentity difference. R3 returns along a finite transported reader path remain possible. Its Q4 FIFO contains the last four **emitted faces**, which forbids R2 immediately after the specified four unequal outputs at the two re-entry boundaries. Our toy FIFO contains **inputs**, with output exposing the full tuple. Q4's specific boundary argument therefore coexists with this construction and is not a universal persistent-deck output-mask impossibility.

No actual Eye plaintext equality, edits, likelihood, source law, leading-family weight, numerical key/plaintext bits, cipher SIGNAL, Tier2 promotion or98%-plus-proven-equivalence gate credit follows. No natural-language scoring or actual key recovery was performed. The toy demonstrates a precise existence/counting result under explicit assumptions.

## Runtime, preservation and delivery

Start **2026-10-29T19:54:32Z**, three-hour measured-awake cap. UTC elapsed and anchored monotonic elapsed are conservatively charged by their maximum on the owner-described never-sleeping Mac. [CLOCK](../results/finite_memory_mask_enumeration_20261029/CLOCK.jsonl) records each before-stage/checkpoint. Numerical pools1, one serial worker; nice+10 was denied by the sandbox, so inherited priority was used. No helpers remain running.

All writes are this task's result directory, this report and step281's pending handoff. Shared ledgers/maps and other pending files are untouched. No forbidden/private fixture, scratch search, source-clone write, historical answer, named forbidden run, live output, game, login, download, install, external research post, contact, other-process intervention, settings or power/event-log access occurred. The named213 report/theory/checks and relevant shared-ledger precedents were read; the initial ledger keyword query was broader than the final selected excerpts, but did not open referenced result files. Owner gate and historical receipts remain unchanged.

[Exact regeneration commands](../results/finite_memory_mask_enumeration_20261029/REPRODUCE.md) use only Python standard library and clang++. Full DAGs, source-oracle histograms, physical traces and clean replay copies are ignored bulk with [size/SHA256 manifest](../results/finite_memory_mask_enumeration_20261029/GENERATED_MANIFEST.json). [Delivery checks](../results/finite_memory_mask_enumeration_20261029/CHECKS.json) record final audit/artifact budget and Git delivery status. No missing input or external blocker remains.

NEXT: Prove which finite-memory mask certificates survive one fixed, explicitly specified noninjective output map, with exhaustive tiny controls and no Eye fitting.
