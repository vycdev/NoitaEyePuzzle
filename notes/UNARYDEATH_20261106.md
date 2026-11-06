No readable Eye text appeared.

# Unary-death certificates — step 1100, lane 1

Start **2026-11-06T03:04:21Z**. The hard limit is 12,600 measured awake seconds; this nonsleeping Mac charges all elapsed time. One research worker and one numerical-library thread. Each stage was committed and pushed. Final delivery time and commits are recorded below and in the compact receipts under [unarydeath_1100_20261106](../results/unarydeath_1100_20261106/).

## The killing fact F

**F: the same glyph occurs in different bodies at neighbouring local clocks, with both clocks before 49.** This is a cross-body, clock-adjacent recurrence, even though neither body contains an adjacent double.

A single two-occurrence witness kills **399/399 consumed Eye members (100%)**: glyph **22** at **E3[30]** and **E2[31]**, using zero-based, opener-stripped body positions. Body indices are 4 and 2 in E1/W1/E2/W2/E3/W3/E4/W4/E5 order. It does not assert equal plaintext letters.

Every consumed design has the same occupied site set `B+t` in every body before 49. Every bank has cyclic gaps at least two. Thus `(B+30) ∩ (B+31)` is empty. A shared bijective glyph naming gives glyph 22 one fixed physical preimage, which cannot belong to both sets. The two unary facts alone contradict the design, independently of language, source-rank order, full plaintext, copied-passage interpretation or a naming search.

Each single fact has 27 possible sites. Removing either fact makes the core satisfiable, with an explicit site witness retained. **Two facts are globally minimum cardinality**, and already exceed the requested 90% coverage. The original per-member extraction also found two-fact deletion-minimal cores for every Eye member and all 40 sampled null calls. The later motif classification supplies a two-fact certificate for **all 1,995 Eye/null calls**; different packets may use different motif positions.

## Independent death anatomy

The new [checker](../scripts/ud1100_checker.py) imports no earlier census, selector or unary checker. It reconstructs clock and chart actions literally and intersects occupied-site sets. A separate scalar site enumeration certifies cores and every one-fact deletion.

|Check|Result|
|---|---:|
|Consumed Eye members|399 EMPTY|
|Reachable strict Eye-parent-null member calls|1,596 EMPTY|
|Complete initial-domain dictionaries agreeing with saved production output|1,995 / 1,995|
|Earlier gate plants under their true member|20 / 20 NONEMPTY|
|Required deletion-minimal core records|399 Eye + 40 sampled nulls; all size 2|
|Additional shared-motif certificates|1,995 / 1,995; all size 2|
|Gate plants with F before editing|0 / 20|
|One-cell F insertions into earlier gate plants|4 / 4 become EMPTY|

The initial 439 cores classify as 406 cross-body/common-prefix, 26 within-body/common-prefix, two cross-body tail/boundary and five within-body tail/boundary. These initial chosen cores need not be the canonical F witness; the subsequent F certificates show that a prefix-only, cross-body core is sufficient for every call. No length, glyph-count, shared-opening fork, 49-mask, isomorph or absent-within-body-double premise is needed by the minimal F proof.

The 40 null calls were drawn by frozen seed 1100010000 from the reachable null-call list, before their core extraction. The exact E3[30]/E2[31] equality survives in only **16/1,596** null member calls. The **existential motif F survives in all 1,596**; each packet contains 32–66 ordered prefix witnesses. Thus the null result does not depend on incorrectly assuming that the block-null law locks the particular displayed pair. These are repeated member calls on sealed packets, not 1,596 independent random samples or a p-value.

Four earlier RESIST gate plants receive the minimum **one changed cell each** to introduce the displayed equality. They then die at the certified pair. Every unedited occurrence remains identical and retains its original legal planted witness; the sole changed occurrence creates the contradiction. All nine lengths, 36 forks, E1/W1 49-mask, 83 labels, Pearson bound, maximum count bound and absence of adjacent doubles still pass. These are deliberately invalid negative controls, **not** new legal encodings, fresh recovery cases or a claim that all original copied source passages survive a ciphertext edit. Details: [CHECKER1100](../results/unarydeath_1100_20261106/CHECKER1100.json), [FACT1100](../results/unarydeath_1100_20261106/FACT1100.json), [MOTIF1100](../results/unarydeath_1100_20261106/MOTIF1100.json), [FACT_POSITIVES1100](../results/unarydeath_1100_20261106/FACT_POSITIVES1100.json).

## Exact screen and its limits

[UNARY_SCREEN1100](../results/unarydeath_1100_20261106/UNARY_SCREEN1100.json) takes only a member's output rule tables. It asks whether any different-body occupied sets at clocks `t,t+1 < 49` intersect. It reads no Eye packet and uses no naming search.

Necessity follows because equal outputs under a common bijection have the same preimage. For sufficiency, choose a site in an intersection, its legal source rank at each position, any glyph bijection and arbitrary source ranks elsewhere. These choices give a legal encoded text with F. Therefore the test decides exact existence of F, rather than a source likelihood or the ability to emit all Eye properties simultaneously.

Reduced verification exhausts **240 random small members, 69,120 complete glyph namings and 11,209,920 literal source-pair encodings**, with **zero disagreements** between the screen, literal encoder and independent scalar checker. There are 231 admitting and nine forbidding reduced members. Eight full-size synthetic controls include **four admitting and four forbidding members**. All eight planted packets satisfy every unary occurrence under the supplied legal naming. The admitting controls change one body's public clock phase; they are proof controls, not proposals asserted to pass every Eye fact or owner recovery gate.

|1098 proposal or schedule|Full members|Can emit F?|
|---|---:|---|
|REED16|16|No|
|ROTOR4|16|No|
|OFFSET4|16|No|
|SWITCH8|8|No|
|ROUTE16|16|No|
|ORDER24|24|No|
|GAP5|27|No|
|GAP26|702|No|
|PULSE4|16|No|
|PHASE7|7|No|
|RATE8|256|No|
|OCTAVE24|16,777,216|No, all keys by prefix independence|
|CHART256|256|No|

Every finite catalogue of at most 1,024 keys was enumerated at the rule-table level. OCTAVE24's 24 bits change only body charts after clock 49; all **2²⁴ keys** have the same incompatible prefix tables, so no 16-million-key enumeration is needed or claimed. CHART256 means the ROTOR4-style extra one-or-two complement turns with one independent bit for each of bodies 1–8, rather than repeating four bits. Its 256 schedules are all screened, with no new Eye call.

All thirteen families **cannot emit a property the eyes have** under these exact common-prefix, shared-naming and reset assumptions. This is an exact conditional certificate, like the 1081 two-edge status, not a poor-language-score or capped-search exclusion. The source alphabet's A27 ordering is irrelevant to occupied sets. It is not a general exclusion of public clocks, body-specific early charts, restricted source transitions, source/history-dependent clocks or other framings.

This is an application of the existing [common-clock range-overlap barrier](TEMPLATE_FAMILIES_AND_BARRIERS_20261024.md), already in the research map, rather than a newly discovered independent cipher signal. That earlier result recorded 59 adjacent-column overlaps. This step supplies minimal certificates for the actual 1094/1098 calls and an executable screen for the deferred rules. The 1054 screen checked within-body no doubles and whether synthetic encodings preserve chosen forks and masks; it did not require these designs to admit the Eye's cross-body neighbouring-clock collision. Legal synthetic gate plants generated by a design necessarily lack F, so successful recovery of those plants cannot repair this incompatibility.

The framing is the pinned 933 packet, SHA256 `92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f`: remove each original leading marker, reset the clock to zero independently in each body, retain the fifteen conventional header events. Relevant map branches changing the coordinate premise are `arbitrary-transposition`, `global-crossbody-coordinate-blocks`, `body-local-fractionation`, `leading-short-block-framing`, `bacon-independent-framings` and marker-dependent resets under `initial-markers`. Per-body reversals, phases, digit regroupings or clocks carried between bodies require rechecking the premise. A common retained opener merely shifts the displayed 30/31 witness to 31/32; uniform glyph relabelling or source-rank reordering does not remove it. No alternate framing was tested here.

## Frozen Stage 3 queue

Frozen order: **CHART256 → ROUTE16 → SWITCH8 → GAP26 → ORDER24 → GAP5**. Every family is skipped by the exact F exclusion, as instructed. **Zero fresh recovery gates, zero new gate plants or strict nulls, zero new Eye-parent-null sweeps and zero new Eye sweeps.** The queue is completely resolved by the screen; there is no external blocker or incomplete gate. Existing transport passes and price pilots do not change the contradiction. No Eye census, naming search, English selector or A27 v3 report was run. There is no nonempty class or top-five text to print. [GATED_SWEEPS1100](../results/unarydeath_1100_20261106/GATED_SWEEPS1100.json).

## Next designs, not extra experiments

Three scoped repair ideas have constructive synthetic site witnesses admitting F. They remain untested for joint Eye facts, natural-source recovery and the owner gate. General body charts and source-feedback clocks are historical ideas; these are concrete repairs of the specific shared-prefix premise.

|Idea|How it admits F|Required gated decode test|
|---|---|---|
|PHASE_AFTER_FORK|Give body 4 one extra public tick after clock 24; its clock-30 bank then equals body 2's clock-31 bank. Minimum bank gap 3 allows both one- and two-site increments without within-body doubles.|Freeze a small phase catalogue; require 1054 facts, F admission and 1085 transport, exact reduced/full-key/fault controls, exposed price pilot, then four fresh member-hidden plants and four strict nulls under SELECTOR1076.|
|EARLY_FIXED_BOUNDARY_SWAP|Start body 4's fixed chart at 24; swap two sites outside B+24 so one occupied site at 30 maps to an occupied site of body 2 at 31. Fixing B+24 preserves the switch-boundary proof.|Freeze a small catalogue of early charts after required opening forks; same fact/transport screens, exact census controls, price pilot and new 3/4 owner recovery gate before any Eye freeze.|
|LETTER_TICK|Emit then advance `1+[source rank=0]`. One prior rank-0 in body 4 gives its clock 30 the same position as body 2's clock 31. Gaps ≥3 still forbid within-body doubles.|First build a reduced exact decoder carrying source-dependent clock state and a full-size supplied-key inverse; then joint facts/transport, unknown-key price and a separately frozen four-plant/four-null owner gate.|

Exact site witnesses and tests are in [NEW_IDEAS1100](../results/unarydeath_1100_20261106/NEW_IDEAS1100.json). No family pilot, recovery gate or Eye fit for these ideas was started.

## Freshness, preservation and delivery

The original safe committed-metadata audit covers 1004 and 1006–1100, explicitly parsing `used_ids` and `books`, with named protected aliases excluded before reads. It records **3,152 observations**, reserves **320 public-book IDs**, and uses **zero books**: no fresh recovery family survived the exact screen. Missing descriptors were 1015/1045/1050/1097/1100; the own reservation was not yet committed. Only exact reservation descriptors were eligible for concurrent 1089/1095/1096/1097/1099, with no scientific reads from their data or code.

A final stricter 1066 alias-filter audit additionally excludes every `tolerant` namespace before reading. It records **3,064 observations**, with missing descriptors 1006/1011/1015/1016/1045/1050/1097. The initial audit inherited 1098's named-alias list and read public top-level `tolerant_bound_1006` metadata; the original receipt is preserved. It never opened a prohibited long-job alias. No source draw or freshness credit depends on either audit. [FRESHNESS_SUPPLEMENT1100](../results/unarydeath_1100_20261106/FRESHNESS_SUPPLEMENT1100.json).

There were no delivered pending ledger payloads at Stage 0. Closeout folds any later delivered payload verbatim and deletes only verified handoffs, with hashes in LEDGER_FOLD1100. IDEAS receives one row per screen/proposal plus the three concrete next ideas and a five-sentence daily summary. AGENTS.md is unchanged. README and the existing common-clock/recovery map nodes are updated; no new Tier 2 or recovery-gate credit is claimed.

All new writes are owned `generated/ud1100`, `results/unarydeath_1100_20261106`, `scripts/ud1100_*`, the report or lane-1 ledger files. Bulk is ignored locally and retained by SHA256/size manifest. Historical sources, decoder code, frozen outputs, receipts, owner rules and original pins remain unchanged. No private fixture or scratch search, historical Eye answer, prohibited scientific namespace, other-clone write, game/Steam/save/login access, public-text download, package install, contact/external research post, unrelated-process intervention, global software, system/power setting or event-log access occurred. Network use was Git delivery and safe committed-metadata fetch only.

## Final validation

Independent recount passes **2,833 certificate records, 5,666 occurrence facts and 5,666 one-fact deletion witnesses**, plus all **1,995** full domain dictionaries. It uses the original independent physical rule reconstruction as a second implementation, not either naming census. It also rechecks **1,360 finite proposal members plus one OCTAVE24 representative**; the remaining OCTAVE24 keys are covered by the prefix-independence proof.

Independent seed replay regenerates **240 reduced members, eight full-size synthetic controls (8,216 characters), and four minimal edits**, with **784 deterministic checks**, without calling the production screen generators. All scientific generated artifacts pass their SHA256/size manifest. The original historical pins and owner rule pass preservation checks. The map build and all **11 tests** pass; staged artifact-budget checks pass at every checkpoint.

Checkpoint commits: Stage 0 `bcbec0a36`; final Stage 1 `139278ccf`; Stage 2 `28fe324f8`; Stage 3 `f3aff01fc`; first Stage 4 delivery `9f421f9a4`. Its first push was rejected by a concurrent lane delivery; clean rebase changed the original Stage 4 commit `afc15c777` to `9f421f9a4` without changing scientific results. A late step1097 handoff arrived through that rebase, is folded verbatim here, and its scientific data remain unopened. The initial audit's missing1097descriptor statement is historical to its timestamp.

Final validation begins at **1473.320 measured awake seconds (24.56 minutes)**, comfortably within the 210-minute hard limit. The final compact receipt records the completion clock and delivery ancestry; final Git delivery adds only closeout time. All research helpers have exited. No readable text, new recovery gate or new Eye sweep occurred.

NEXT: Gate a small fork-respecting early boundary-fixing body-chart family on fresh synthetic plants and strict nulls, requiring exact F admission before transport and recovery tests.
