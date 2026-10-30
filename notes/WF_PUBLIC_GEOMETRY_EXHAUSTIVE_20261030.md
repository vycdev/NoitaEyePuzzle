# Public-geometry WF exhaustive affine-key solver — step 725, lane 3

**GATE_PASS.** Readable planted source messages were recovered and independently re-encrypted; no unknown or Eye plaintext was sought. The Eye arrays were not read. This is a solver result with zero scoreboard weight and zero bits removed from the eyes.

Start **2026-10-30 13:39:26 UTC**; three-hour measured-awake cap, conservatively charging wall time on the owner-described nonsleeping Mac. The last 20 minutes are reserved for delivery. Exact UTC stage checkpoints are in [CLOCK.jsonl](../results/wf_public_geometry_exhaustive_20261030/CLOCK.jsonl).

## Frozen catalogue, machine and theory

The 40 cells are BG, DG, SF, SL, WF, CG, RF, AP, NT and SP, each at dials 00/01/10/11. All 40 are nonempty. The actual constructor permits alphabet sizes **1–41**; the three-anchor family in step 545 has scope **3–41**. At 42, anchor 0 sends reader 82 to reader 0 and violates no-double; above 42 readers are also out of range. RF uses identity/generator selectors and identity/generator/identity anchors. Every other cell uses generator/inverse later selectors. No model outside these 40 is in the frozen main search.

The unchanged constructor emits D(r_a), then updates Dprime=D o S o T_a, with S(x)=x+1 mod 83 and r_a=2a. Every body resets to the original key state. The solver enumerates all 6,806 affine decks and makes a depth-first first-use selector search. Exact fixed-selector propagation checks all available reset frontiers before another guess; original body DFS order breaks branching ties. Alphabet size is inferred as 1 +the largest decoded index. Absent selectors below that maximum are independent free bits; unobserved larger-alphabet extensions are represented by the stated extension rule, not enumerated.

The published reset-prefix tree has **918 unique edges**. A union bound over 149,665,522,773,141,360 nominal tuples gives a uniform no-double tree-null expectation below **2^(-860.963)**; independent-body uniform nulls have the still smaller bound 2^(-970.103). This bound is not transferred to structured K0 or protected-block nulls. The deliberately conservative accepted-null margin is zero. The independence-based forecast was 22,595,588 visits; the pilot actually took 2,169,910,746, about 96.0 times as many. Wrong-key reader events are strongly dependent in these public geometries; the forecast is not a runtime theorem.

Completeness and soundness are proved in [THEORY.md](../results/wf_public_geometry_exhaustive_20261030/THEORY.md). For any consistent legal key, its affine root is enumerated and every true first-use selector child remains on the DFS; deterministic decoding and exact state updates therefore return it. Conversely each returned cube physically decodes all bodies. Free selectors were never used and cannot affect those states. Across cells, duplicate keys/maps are retained with their geometry labels. Within a cell, reset outputs identify the affine deck and 83 anchor 0 follow-ups expose every action, extending step 545’s distinguishability argument to this catalogue.

## Controls before the pilot and gate

**72 full accepted-key-set comparisons /5,145,336 enumerated tuples** pass: alphabets 3–8 on WF11, BG00, RF11 and NT01, for planted, one-character-altered and uniform no-double packets. The independent brute consumer copies physical decks, scans readers and enumerates every selector tuple, without a trie or lazy selector inference. Independent Python geometry matches all 3,280 serialized actions and checks all choices’ legality. Every returned control cube physically re-encrypts. Plants at A3/27/30/41 are found, with 0/23/26/37 unvisited selectors free in the supplied short fixtures.

Actual wrong-composition, reader+1, selector-fixed-early and no-reset consumers lose the planted key; the dropped-body consumer is rejected by the independent physical adapter. The real serialized finalizer and Markdown renderer pass all 64 fault combinations covering the six ordered verdicts, and reject corrupted affine parameter, plaintext, selector, body count and output seal. The seal fixture initially expected a byte-identical renamed file to fail a content-addressed seal; that expectation was wrong. One logged logic fix mutates bytes before expecting rejection. No solver wrong-value or soundness fault occurred, and the repair allowance was not exhausted.

Three excluded 120-second development timing caps were preserved: body-first 2,659,663,872 nodes, level-first 2,706,784,256 nodes, and exact frontier propagation 2,965,684,224 nodes. Each correctly reported incomplete, with no gate credit. The final full-pipeline positive fixture supplies WF11 geometry and completes in about 2 seconds; it is a consumer control, not the blind gate. The fully blind frozen pilot below then measures the whole catalogue. The written Stage 1 proof was finalized after initial Stage 2 synthetic controls had begun; all proof, controls, sources, solver, adapters and protocol were committed before the excluded pilot or any fresh gate draw.

## Frozen recovery gate

[PROTOCOL.json](../results/wf_public_geometry_exhaustive_20261030/PROTOCOL.json) was committed before the timing pilot and every gate/coverage/null draw. The pilot is excluded: 99.318403% minimum correctness over 3 candidate cubes/4 legal completions,95.501822 seconds,2,169,910,746visits.

The four fresh cases use unchanged WF11 key sampling and the completed 632/644/661 TB3 over A+BE3 source used by 703, with two English/two Finnish cases, nine pinned public books and the published 1,027-character framing. The solver receives only ciphertext and the 40-cell catalogue; geometry, language and alphabet are not supplied. Each case has 300 seconds on one worker. All four outputs were serialized and SHA256-sealed before the evaluator opened answers. Every candidate is listed and independently certified; the success share is the **minimum over all candidates**, not a choice made using the answer. Thus this gate rule is at least as strict as selecting one recovered plaintext.

The table gives compiled search seconds. Inclusive process times, used for the budget check, are 41.046698, 150.757153, 163.737121 and 77.750494 seconds, respectively.

|Case|Correct share|Key cubes / legal completions|Seconds|Nodes|Success|
|---|---:|---:|---:|---:|---|
|gate_en_1|100.000000%|1 / 1|41.034900|929825237|True|
|gate_en_2|100.000000%|1 / 1|150.747000|3712590400|True|
|gate_fi_1|98.636806%|3 / 129|163.726000|3941703966|True|
|gate_fi_2|100.000000%|1 / 1|77.739200|1826348408|True|

Verdict: **GATE_PASS**. 4/4 passes. Scoreboard weight and Eye bits removed: zero.

Each nonidentical candidate belongs to the ciphertext-equivalence class by an explicit legal-key physical re-encryption of every body. Unused selectors are reported as free, so legal-completion counts can exceed candidate-cube counts. Explicit candidate key cubes and hashed references to decoded indices are in [ACCEPTED_KEYS.json](../results/wf_public_geometry_exhaustive_20261030/ACCEPTED_KEYS.json); the complete index texts remain in ignored generated storage. These are anonymous reader indices; the later Eye output could still require a monoalphabetic reading.

## Nulls and blind coverage

|Null type|Groups complete|Accepted key cubes|Readable|Process seconds total /median|Visited nodes|
|---|---:|---:|---:|---:|---:|
|K0|16/16|0|0|1.160333 /0.068187|25,023,368|
|protected|16/16|0|0|153.357372 /7.906990|4,213,753,858|
|uniform|16/16|0|0|0.377848 /0.023334|8,632,793|

K0 and protected-WF11 nulls share the same 16 TB3 source trials, balanced 8 EN/8 FI. Protected nulls use the inherited opening/block/histogram/no-double sampler, without a mixing claim. Uniform nulls have independent no-double bodies at the same lengths. The frozen simple pair score is only a report consumer; any accepted null would trigger NULL_ACCEPTS under the zero margin even below that score. No uniform bound is asserted for the structured null distributions.

Coverage is separate from the gate: 39 fresh other geometry cells, each searched blind over the complete 40-cell menu with a precommitted 10-second diagnostic cap. **12/39 complete, 12/39 meet the same recovery rule.** A coverage cap is UNKNOWN, not an exclusion or a soundness failure. The short coverage budget is explicit and earns no additional gate credit.

|Planted geometry|Complete|Minimum correct share|Cubes|Seconds|Nodes|
|---|---|---:|---:|---:|---:|
|BG00|True|100.0000%|1|5.088403|131,502,574|
|BG01|False|97.6631%|3|10.010822|234,766,336|
|BG10|False|100.0000%|1|10.011635|239,747,072|
|BG11|True|99.1237%|4|9.561514|219,765,387|
|DG00|False|100.0000%|1|10.011809|244,514,816|
|DG01|False|98.2473%|11|10.012004|249,085,952|
|DG10|False|0.0000%|0|10.010931|241,401,856|
|DG11|False|100.0000%|1|10.011415|241,238,016|
|SF00|True|100.0000%|1|3.945978|91,439,328|
|SF01|False|0.0000%|0|10.011229|236,568,576|
|SF10|False|0.0000%|0|10.012371|235,585,536|
|SF11|True|100.0000%|1|2.655586|62,232,849|
|SL00|True|100.0000%|1|0.421814|9,617,146|
|SL01|False|0.0000%|0|10.010961|239,517,696|
|SL10|False|96.4946%|9|10.011704|245,972,992|
|SL11|True|100.0000%|1|0.058589|1,221,918|
|WF00|False|0.0000%|0|10.010200|237,453,312|
|WF01|False|0.0000%|0|10.011693|252,329,984|
|WF10|True|100.0000%|1|9.231994|213,579,845|
|CG00|False|0.0000%|0|10.011124|253,116,416|
|CG01|False|0.0000%|0|10.011412|233,029,632|
|CG10|False|0.0000%|0|10.010947|244,842,496|
|CG11|False|0.0000%|0|10.011614|238,141,440|
|RF00|True|100.0000%|1|0.250194|5,832,436|
|RF01|False|0.0000%|0|10.010920|250,675,200|
|RF10|True|100.0000%|1|0.121687|2,624,117|
|RF11|True|100.0000%|1|0.208097|4,710,776|
|AP00|True|100.0000%|1|8.971263|207,725,796|
|AP01|False|0.0000%|0|10.010732|241,647,616|
|AP10|False|0.0000%|0|10.010813|254,296,064|
|AP11|False|0.0000%|0|10.011116|257,507,328|
|NT00|False|0.0000%|0|10.010487|253,345,792|
|NT01|False|0.0000%|0|10.010384|257,687,552|
|NT10|False|0.0000%|0|10.010567|250,855,424|
|NT11|False|0.0000%|0|10.011187|249,757,696|
|SP00|True|100.0000%|1|9.081192|223,855,357|
|SP01|False|0.0000%|0|10.011310|239,173,632|
|SP10|False|0.0000%|0|10.011611|238,403,584|
|SP11|False|0.0000%|0|10.010885|237,256,704|

## Validation and later Eye protocol

Every plant, including all K0/protected-null source parents, physically re-encrypts and decodes through the independent routine. All 4 gate and four coverage cases are truly regenerated from seeds and compare canonically with their original serialized packets. The gate JSON and Markdown are rebuilt in an empty directory. A separate-O1 build exactly recounts both total and per-cell visits, selector branches and accepted keys on two uniform null groups. [VALIDATION.json](../results/wf_public_geometry_exhaustive_20261030/VALIDATION.json) records these checks. The separation is by consumer process and input interface, not a claim of operating-system permissions preventing the owner account from opening answers.

The gate authorizes one later actual-input run under the frozen settings; **no such run occurred here**. [FROZEN_EYE_PROTOCOL.json](../results/wf_public_geometry_exhaustive_20261030/FROZEN_EYE_PROTOCOL.json) specifies the standard messages.values.slice(1) loader, body order, published base5 reading and catalogue-domain digit convention audit. All 720 position/global-digit conventions are audited; identity alone preserves the entire public domain 0..82. The marginal-count proof and public documentation reference are in [PUBLIC_READING_PROOF.md](../results/wf_public_geometry_exhaustive_20261030/PUBLIC_READING_PROOF.md). NO_KEY would exclude only these public geometries with affine decks and common resets; it would not exclude arbitrary decks, wider dials or other cipher families.

## Report-only Stage 5

**Report-only.** The wider WF grid contains 1,722 canonical hole/offset cells: 1,599 admit alphabets 1–41 and 123 degenerate cells admit only 1–3. There are 1,601 distinct legal action signatures. The selected uniform-null sweep returns zero keys in 1.229438 process seconds over 24,719,857 visits. A scaling proxy from the four original WF cells gives a protected-null median of 309.938 seconds for the wider full-alphabet grid, with a 13.204–1730.122 second range across the 16 protected nulls. Different hole widths can change the cost; this is not an Eye timing guarantee.

The arbitrary-deck model has 413.899 deck bits plus at most 38 selector bits at A41. Its rough count is 1.017487 constraint bits/tick, or 1044.960 over 1,027 ticks; dependence prevents treating this as a solver guarantee. Physical supplied-key and nonreader-face controls pass. Both unknown searches cap without a complete key:

|Case|Process seconds|Consistent trie edges|Body depth|Nodes|Reader options|Selector options|
|---|---:|---:|---:|---:|---:|---:|
|plant|600.010856|61/918|61|9,874,620,416|5,659,400,224|7,444,346,882|
|null|600.012526|29/1027|29|9,962,553,344|5,704,190,639|8,516,609,722|

The plant reaches at most 40 assigned cards and 20 selectors; the null reaches 26 cards and 9 selectors. This body-first lazy search remains UNKNOWN. No incomplete plaintext is projected or scored, and these diagnostics provide no gate, unicity, family-exclusion or Eye credit. [STAGE5_METHOD.md](../results/wf_public_geometry_exhaustive_20261030/STAGE5_METHOD.md) gives the exact method and dial-domain proof.

## Scope and delivery receipts

No Eye array, Eye-label receipt, target hash file, private fixture, historical answer, game/save/login, external post/contact, global install, power/event log, system setting or other-process intervention was used. A targeted dependency-code search incidentally displayed a hardcoded historical Eye digest; it was not used and no target was opened or hashed. This source-code exposure is recorded explicitly, rather than claiming that no digest was ever displayed. No running 710/714/715/716/718/719/720 note or result was read.

The sandbox rejected nice/setpriority, so the process could not lower its priority. One 0.27-second compile briefly overlapped an owned development search; later computational builds/runs were serial. Development Python bytecode caches were task-owned and are moved beneath generated at closeout. The first artifact check caught a 1,321,940-byte control log, but that freeze commit was made before its failure was inspected; a follow-up commit compacted it to 9,058 bytes and retained the original ignored bulk. History was preserved. These execution deviations do not change the sealed gate outputs or the conservative wall-time budgets.

All new artifacts are task-owned. Bulk, copied public books, binaries, timing first attempts and caches are under ignored generated storage; compact hashes and exact commands are retained. Shared ledgers, map builders, AGENTS and other pending files were not edited. [REPRODUCE.md](../results/wf_public_geometry_exhaustive_20261030/REPRODUCE.md) supplies the regeneration route.


The original byte-identical seal-fixture first attempt was restored exactly against its retained SHA256; [FIRST_ATTEMPT_RESTORATION.json](../results/wf_public_geometry_exhaustive_20261030/FIRST_ATTEMPT_RESTORATION.json) records the archival recovery. Mandated concurrent-lane rebases preserved the pre-draw protocol bytes; [FREEZE_GIT_PRESERVATION.json](../results/wf_public_geometry_exhaustive_20261030/FREEZE_GIT_PRESERVATION.json) records the original commit and timestamps.

NEXT: Run the single frozen Eye catalogue search specified by FROZEN_EYE_PROTOCOL.json in a new lane 3 task.
