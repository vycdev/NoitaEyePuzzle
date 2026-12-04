# W253 — Test four charter invocations after a shared chrismon (Codex worker, GPT-6.2 Sol, 2026-12-04 05:06:11–05:27:04 UTC)

## Result

All 144 fixed placements rejected the four charter invocations under a shared one-to-one chart. Every failure begins at the second N in IN NOMINE.
The physical-row replay confirmed every conflict. The 16 planted pairs passed, and the 16 single-cell chart conflicts were rejected.
Allowing homophones, an extra frame cell, suppressed adjacent doubles or a damaged cell produced no exact pair of distinct invocations in the corresponding tests.
With a shared homophonic chart, even unrestricted erasures at the fixed positions leave at most three distinct late predictions across all 1,296 pairs. The four-letter prediction floor is unreachable in this menu.
The results concern these four supplied phrases and the tested alignments. The Eye plaintext remains unknown.

## Test as fixed before running

Fixed at 2026-12-04T05:07:37Z, before opening either derived Eye input or generating any controls. Use the four literal verbal forms in F2266-11. The source attests verbal and symbolic invocations and the experiment tests their proposed placement after a shared sign. [Gathering note](../gather/GATHER_2266.md#L728) · [Source check](../check/CHECK_2266.md#L40)

| ID | Exact input |
| --- | --- |
| A | IN NOMINE DEI |
| B | IN NOMINE DOMINI NOSTRI IHESU CHRISTI |
| C | IN NOMINE SANCTAE ET INDIVIDUAE TRINITATIS |
| D | IN NOMINE PATRIS ET FILII ET SPIRITUS SANCTI |

Allowlisted inputs are the two derived Eye files and the named rules, source and prior-work documents. Write only the W253 note and the three assigned W253 directories. Reuse the read-only `corpus.load()` loader and use the canonical body convention recorded by W014. Drop raw trigram index 0. Body cell 0 is raw index 1 and must be 66 in all nine Eye panels. Starts 1 (raw 2) and 0 (raw 1) test the separate chrismon and verbal-only readings, respectively. At start 1, reserve glyph 66 outside the entire verbal chart. At start 0, glyph 66 is an ordinary chart label. Take indices in increasing order without reversal or shifts. Cross these starts with retained ASCII spaces as a distinct chart symbol or deleted spaces. All other characters are uppercase A–Z. [Canonical convention](WORK_W014.md#test-as-fixed-before-running) · [Corpus conventions](../../data/README.md)

Use E1, W1, E2, W2, E3, W3 for training and E4, W4, E5 for cross-panel testing. The split in each training form is at floor(2 × normalized length / 3). Read only that prefix into a forward and inverse binding and then seal it. Predict all known symbols in the training form's final segment and test its full completion, including the constraints from unseen symbols. For each distinct second form in each test panel, compare the longest literal common prefix of the two normalized forms. Score the second form's correct predictions from letters (A–Z) already bound in the sealed training chart at positions at or after the common-prefix length. Count every predicted cell for diagnosis. Count each distinct correctly predicted letter once for the floor of four independent bindings. Use no statement about a letter learned from either withheld span as a prediction. Require an exact common extension over both complete forms, including the reservation, and confirm inverse decoding and forward replay of both spans for each exact pair. A local match checks a single full span without the cross-panel requirement. There are four framing/spacing arms, 144 full local probes, 96 prefix trainings and 864 ordered cross-panel pairs. Record the longest compatible prefix and an earliest conflict, separately from any full match. Record every adjacent equal pair required by the normalized sources.

Use 16 selected positive chart plants, one in each arm for each ordered pair A→B, B→C, C→D, D→B. In the order starts 0, 1, spaced then compact within each start, take zero-based arm index a and the above pair index k. Inject the first form in panel (a+k) mod 6 and the second in panel 6+((a+k) mod 3). The two-thirds split, panel choices and at least four distinct predicted letters beyond the pair's common prefix must be established from the plaintext before encryption. Use Python Random seed 253226611 for injective charts from the labels 0–82; force I→66 at start 0 and exclude 66 from the chart at start 1. Fill other cells of the nine 64-cell bodies with labels outside the chart, avoiding adjacent filler equality. Keep 66 in body cell 0 of every plant panel. For each plant, mutate exactly the earliest predicted alphabetic cell after the common prefix in the second form to the least label unused in the two injected slices and different from 66. Require 16/16 exact planted pairs with the prediction floor and round-trip replay, and 16/16 mutated target pairs to retain the training chart and to fail the joint check with the mutated held prediction wrong. Report any other qualifying pairs in both control arms.

Use 199 whole-menu decoys with Random seed 253226612. For each replicate, independently shuffle letter positions after the literal `IN NOMINE` stem in each of the four spaced inputs, leaving spaces and the stem fixed. Start each draw from the original form; derive the compact views from those same four shuffled strings. Apply all four arms and the same panel assignments and scoring rules to the original Eye glyphs. Compare the observed maximum distinct correctly predicted letters among exact joint pairs with the decoy maxima; use zero if no exact pair exists. The inclusive upper tail is (1 + number of decoy maxima ≥ observed maximum) / 200. A lead needs an exact pair of distinct full forms, at least four independent cross-panel predictions and inclusive tail ≤.05. Zero exact local matches closes these literal placements. Short compatibility alone cannot establish a lead and is UNCLEAR if a full local match survives without a qualified lead. Failed controls or disagreement between implementations block interpretation.

The independent route reads the indexed CSV, reconstructs all physical trigrams from the JSON row arrays, and checks each raw/body coordinate and window against the direct reader. It uses first-occurrence indices and equality of combined signatures for chart consistency. Require agreement on every local, training and paired probe, including reservations, withheld cells and exact-pair scores. For exact pairs independently replay their glyphs through the equality-class representatives.

Targeted searches of the idea ledger and research map used `chrismon`, the four distinctive `IN NOMINE` strings, charter invocation and the relevant gathered IDs. The 921 forms task had a different universal 24-cell invocation hypothesis. W014 checked distinct Latin salutation and petition pairs, W036 checked a cuneiform messenger formula and W001 checked two fixed English excerpts. No prior result turned up for these four Latin forms under the two declared starts. Their combination here tests an exact second form with predictions after the common stem. [Idea ledger](../IDEAS.md#L35230) · [W014](WORK_W014.md) · [W036](WORK_W036.md) · [W001](WORK_W001.md)

## What was run

Python 3.9.6 with bytecode writes disabled. The checks ran serially. The independent physical reader reconstructed all 1,036 raw trigrams from eye orientations and matched the indexed CSV and JSON values. Dropping raw cell 0 leaves 1,027 body cells. All nine body openings are 66 and all nine bodies have zero adjacent doubles.

| Screen | Start UTC on 2026-12-04 | Elapsed | Menu and controls |
| --- | --- | ---: | --- |
| [Fixed chart](../../scripts/work/W253/run.py) | 05:10:57 | 13.834 s | 144 local probes, 96 prefix trainings and 864 ordered pairs per menu. 16 plants, 16 mutations and 199 whole-menu shuffles. |
| [Shared homophony](../../scripts/work/W253/homophonic.py) | 05:14:41 | 17.784 s | Same menu, 16 plants and 16 locally exact cross-panel conflicts. 199 source shuffles and 199 column-label controls. |
| [Bounded one-to-one repair](../../scripts/work/W253/repair.py) | 05:17:06 | 2.151 s | 432 local probes and 108 stem checks. 12 plants and 12 paired negatives. Local rejection pruned all 2,592 possible pairs. |
| [Bounded homophonic repair](../../scripts/work/W253/alias_repair.py) | 05:20:18 | 143.191 s | 216 local probes and 1,296 pairs per menu, 96 exhaustive units, 12 plants and 12 paired negatives. Two sets of 199 null menus. |
| [Four-letter support bound](../../scripts/work/W253/support_bound.py) | 05:24:29 | 2.966 s | 1,296 Eye pairs, two exact calculations on each, and 96 independent exhaustive controls. |

Run each entry point from the repository root as `python3 -B scripts/work/W253/<script>.py --started-utc "$(date -u '+%Y-%m-%dT%H:%M:%SZ')"`. The main script uses the [direct chart](../../scripts/work/W253/screen.py) and the [physical-coordinate and signature replay](../../scripts/work/W253/replay.py). The receipts record exact seeds, settings, counts and the protocol and source hashes from each run. After write-up, I updated the first three follow-up scripts to recognize the final outcome heading as a protocol boundary and verified every frozen protocol hash.

## Results

The main chart rejects every placement through the same forced repeat. The two N positions always carry distinct glyphs. In E1 at start 0 with spaces, the two positions are raw indices 2 and 4, with glyphs 5 and 62. The receipt contains each panel's conflicting values and three-eye coordinates. [Main receipt](../../results/work/W253/main.json)

| Body start | Spaces | N text indices | N body indices | Exact spans / local probes | Legal prefixes / trainings |
| ---: | --- | --- | --- | ---: | ---: |
| 0 | Retained | 1, 3 | 1, 3 | 0/36 | 0/24 |
| 0 | Deleted | 1, 2 | 1, 2 | 0/36 | 0/24 |
| 1 | Retained | 1, 3 | 2, 4 | 0/36 | 0/24 |
| 1 | Deleted | 1, 2 | 2, 3 | 0/36 | 0/24 |

The longest compatible prefix is three cells with spaces and two without. All 864 joint pairs fail. The source shuffles preserve those N positions, so all 199 repeat the obstruction with zero legal prefixes, local matches or joint pairs. The observed and all decoy maxima are zero, giving the inclusive tail 200/200. Each positive plant gave exactly its injected qualifying pair. Each mutated packet gave zero qualifying pairs and one wrong prediction at the engineered position. [Control receipt](../../results/work/W253/controls.json)

| Form | Adjacent equal source positions with spaces | Adjacent equal source positions without spaces |
| --- | --- | --- |
| A | None | NN at 1–2 |
| B | None | NN at 1–2, II at 19–20 |
| C | None | NN at 1–2, EE at 14–15 |
| D | II at 23–24 | NN at 1–2, II at 19–20, SS at 30–31 |

I inspected all locally compatible phrase outputs in the follow-ups. They were supplied copies of A, `IN NOMINE DEI` or `INNOMINEDEI`. No Eye continuation or other plaintext output was produced.

### Follow-up 1 — Shared homophonic chart

Fixed at 2026-12-04T05:12:47Z before running this comparison. The literal screen fails because one N demands two glyphs even with spaces. A shared homophonic chart allows more than one glyph for a given character and still requires each glyph to decode to exactly one character throughout both spans. Retain all four forms, the same placements, split, spacing, reservation and panel indices. Leave encoding choices among legal homophones unrestricted. For the 144 local and 864 ordered pair trials, test whether the specified literal evidence admits this model. Record the number of aliases beyond one per used character and the largest per-character inventory for exact survivors. Use the same frozen training prefix, now predicting a character when its glyph was seen in training. In the held panel, count only alphabetic predictions beyond the two source forms' common prefix, with repeated predictions of the same letter counted once. Require an exact common chart, four distinct correctly predicted letters and an inclusive tail ≤.05 against both null menus. Zero local matches closes the tested homophonic placements. Local exact fits without a qualified lead remain conditional span fits.

Use the same 16 plaintext pair, panel and arm plans, with seeded charts (253226621), two aliases per distinct character and three for N. Use the first alias except for the second N in each stem and to prevent adjacent equal glyphs. In the first injected span the second N uses its second alias and in the held span it uses its third. Histogram-matched filler is unnecessary for these qualification units. Use two out-of-chart filler labels in strict alternation and keep cell 0 at 66, with the original start-0 I and start-1 reservation. Each plant must satisfy exact homophonic replay with the four-letter floor, and its injected pair must fail the one-to-one chart. In a paired negative unit, replace the earliest scorable held letter other than N by the glyph of the first span's second N. Require one changed cell, two locally legal spans, an unchanged training chart, and an incorrect held prediction and joint rejection. Verify all charts with a second implementation using each glyph's first source position. Exact spans must round-trip with the observed alias choices retained. Record joint rejection if a glyph is required to name two different characters. Use no alias choices or letter fits outside the fixed cribs.

Run 199 full-menu source shuffles as before with seed 253226622. Also run 199 structure-matched glyph nulls with seed 253226623. Keep body cell 0 and the suffix from cell `1 + max(spaced form lengths)` fixed. At each intervening cell draw a random permutation of labels 0–82 shared by all nine panels, fixing 66. Reject the column if it creates a double with its mapped predecessor or, for the last column, with the untouched successor. Cap draws at 256 attempts per column. This preserves the nine-panel equality partition at each clock, every position of 66 and the absence of doubles. It relaxes cross-clock glyph reuse. For either null compute the maximum distinct correctly predicted letters among exact joint pairs, with zero for no pair. Compare to the observed maximum with inclusive ties over the full menu. Agreement and all controls are mandatory for interpretation.

#### Outcome

The exact homophonic screen yielded 13 local spans in the first six panels, all form A. The held three panels yielded zero local spans. The local fits need four to six additional aliases across the phrase and put up to three glyphs on one character. No shared two-form pair survived. [Homophonic receipt](../../results/work/W253/homophonic.json)

| Body start | Spaces | Exact local spans | Legal training prefixes | Exact joint pairs |
| ---: | --- | ---: | ---: | ---: |
| 0 | Retained | 2 | 6 | 0 |
| 0 | Deleted | 6 | 6 | 0 |
| 1 | Retained | 2 | 6 | 0 |
| 1 | Deleted | 3 | 7 | 0 |

All 16 homophonic plants had exactly one qualified pair and failed its original one-to-one check. All 16 mutations kept both local spans compatible and eliminated every qualified pair. The source null produced 12–15 local fits per draw and zero joint fits. The column null produced 1–28 local fits per draw and 11 exact pairs across four draws. None of those pairs predicted a late letter. Both inclusive tails are 200/200.

### Follow-up 2 — Extra frame cell, repeat collapse and one uncertain cell

Fixed at 2026-12-04T05:15:33Z before running these variants. F2266-11 records occasional signs alongside the chrismon. Test one extra unmodelled body cell after 66, with the original starts as comparisons. Use starts 0, 1 and 2, reserve 66 at positive starts, and use both original spacing policies. Add one deterministic source convention that contracts every adjacent run of equal symbols to one after normalization. The other convention keeps runs. This gives 12 setting rows and 432 local probes, including the main literal rows for comparison. Retain all four forms and the same panel split. Permit either no erasure or one uncertain cell per complete span. An erasure removes only that cell's binding equation and leaves all other positions fixed. This is a bound for one-cell substitutions or unmodelled glyphs under a bijection. It does not allow an insertion or deletion inside the verbal span.

Generate every equality-conflict edge and every unary reservation conflict in the span. Two incompatible glyph–letter equations form an edge. A valid erasure must hit every conflict; check every allowable erasure independently with first-occurrence signatures on the retained sequences and reconstruct the raw coordinates from the CSV and physical rows. Record the largest found set of disjoint conflicts as a lower-bound certificate, using greedy disjoint selection in increasing right endpoint then left endpoint. Also count zero-, one- and two-or-more-erasure requirements for the shared stem alone, with the collapsed stem used in the corresponding compact arm. A zero local survivor count closes the expanded menu without scoring pairs because every joint match projects to two valid local spans.

If there are local survivors, enumerate the 2,592 ordered form/panel pairs with all surviving erasure choices for their two spans. Require a common bijection on retained equations. Compute the cut and literal common prefix on the whole normalized strings. Seal the training prefix after its allowed erasure. Count only distinct alphabetic predictions after the literal common prefix and skip the held erasure. Any lead needs two distinct full-form placements with retained exact replay, at least four predicted letters and an inclusive upper tail ≤.05 across a conditional menu of 199 source shuffles (seed 253226632), scored by maximum supported distinct letters among exact repaired pairs. Shuffle the original stem-preserving source forms first and apply all 12 settings in each draw. Run this null if at least one exact repaired pair exists. A repaired match is an alignment with a stated exception.

Use 12 controls with B→C at E1→E4, one chart per setting (seed 253226631). In each first span, replace the latest repeated letter in the tail by a cell-specific out-of-chart glyph. In each second span, replace the latest repeated alphabetic letter scorable from B after the common prefix by a different out-of-chart glyph. Require both planted erasures to be admitted, joint replay with their retained bindings, and four distinct predictions in the held span. For each paired negative, add a second corruption to the latest cell of a different repeated letter in C. Require no legal erasure in the held span and two disjoint physical conflict witnesses. Absent survivors, this is a deterministic check with no distribution claim. All control and replay checks must agree.

#### Outcome

Zero of 432 full spans become compatible after erasing at most one cell. Every shared stem already contains two or more disjoint conflicts. Independent replay found two disjoint witnesses in 99 of 108 stem checks and three in the other nine. Every full span has at least three disjoint conflicts. The receipt gives physical coordinates for all frame, spacing and repeat-handling settings. All 12 paired positives replayed with at least four distinct predicted letters. Each paired negative required at least two erasures within its held span. The zero local survivors imply zero pairs, so the conditional null was untriggered. [Bounded repair receipt](../../results/work/W253/repair.json)

### Follow-up 3 — One damaged cell per invocation under homophony

Fixed at 2026-12-04T05:18:13Z before this combined run. The two weaker models isolate distinct problems. Test whether letting each letter use multiple glyphs and leaving one unmodelled cell per span helps the same four source strings. Keep the two spacing rules and starts 0, 1 and 2, with 66 reserved at positive starts, for 216 local probes and 1,296 ordered pairs. Use the same first-six/last-three panel split and the original normalized source strings. Enumerate at most one erasure in each span and test the retained glyph-to-character equations against one chart. Score only the sealed training-prefix predictions after the literal common prefix in the second span, skipping both erasures during their respective training or evaluation. Count distinct correct alphabetic character predictions. Report the exact unconstrained minimum total erasures for each pair by grouping its aligned cells by glyph. A nonreserved glyph can keep the largest group agreeing on a character. A reserved occurrence costs one erasure. Check both this bound and the per-span cap. Use an independent retained-first-occurrence check of the erasure cases and a letter-group census of the per-glyph minima. Expose scores and conflict witnesses for the fixed source only.

Use 96 tiny two-span controls with lengths 2–4, source A/B/C, glyphs 0, 1, 2 and 66, half reserved (seed 253226641). Verify the minimum and the complete lists of legal local and joint erasure choices by exhaustive retained subsets. Use 12 full-size qualification units covering all six settings crossed with B→C and C→D at E1→E4 (seed 253226642). Use Follow-up 1's alias law and insert an unused glyph at body cell 1 for start 2. In each span replace its final glyph with the first earlier glyph naming a different letter, excluding 66. Both local exact tests must fail, both original omissions must be accepted in the repaired pair, and at least four distinct independent letters must be predicted. For each negative, add a second corruption in C or D using the first earlier/later pair in lexicographic order, before the final cell and disjoint from the final-cell conflict, whose earlier glyph names a different letter from the later cell and is different from 66. This must force two disjoint collisions and defeat the one-erasure held-span cap.

Compare the maximum supported distinct letters among exactly replayed repaired pairs to 199 full-menu source shuffles (seed 253226643) and 199 column-label nulls (seed 253226644) using Follow-up 1's column rule and its same endpoint. The farthest possible cell at start 2 stays fixed in those glyph nulls. Both inclusive tails must be ≤.05 and the pair must support at least four independent predictions for a lead. Record local fits and any pairs below the prediction floor as diagnostic. Report the maximum as zero when no pair survives or no pair predicts a trained letter. These are fixed crib constraints and the erasures leave the aligned positions unchanged.

#### Outcome

The 38 local survivors are all form A. No B, C or D span survives one erasure, so the 1,296 two-form pairs all fail. The exact unconstrained minimum total across any aligned pair is at least four erasures without spaces and seven with spaces. The per-framing minima are below. All 96 exhaustive cases and 12 paired units passed. [Alias repair receipt](../../results/work/W253/alias_repair.json)

| Body start | A local survivors with / without spaces | Minimum pair erasures with / without spaces |
| ---: | ---: | ---: |
| 0 | 5 / 9 | 7 / 4 |
| 1 | 5 / 9 | 8 / 4 |
| 2 | 5 / 5 | 7 / 4 |

The source null produced 12 repaired pairs across eight draws. The column null produced 167 across 41 draws. The maximum supported number of letters was two in each null. Both inclusive tails for the observed maximum of zero are 200/200. These controls demonstrate that the exact repaired-pair rule can fire while late support remains weak.

### Follow-up 4 — Exact damage bound for four predictions

Fixed at 2026-12-04T05:23:19Z after Follow-up 3. Its bounded homophonic relaxation has zero distinct-form pairs. Quantify how much stronger an exception rule would have to be before a registered pair could reach the four-binding floor. Use Follow-up 3's 1,296 original-form placements, with no cap on the hypothetical erasures and the original cuts, starts, spacing and common prefixes. Keep the reservation. An edge between glyph g and alphabetic letter x exists only when that same equation appears in both the first training prefix and the late part of the second span. A four-edge matching is necessary, since each scored letter needs a separate glyph binding. For a selected edge, charge the loss in retained equations compared with keeping the largest character group for that glyph. Distinct glyphs make those extra costs additive. The minimum four-edge cost plus the unconditional minimum from Follow-up 3 is the exact minimum total erasures needed to obtain a four-letter witness. If no four-edge matching exists, erasing cells cannot create new supporting evidence. Record counts and minima and omit fitted chart assignments. Treat this as a deterministic damage bound for the fixed source, with no p-value or promotion to a lead.

Use two independent calculations for each menu row. Build the first graph by intersecting sets of observed equations from the two windows. Solve it by a dynamic program over glyphs and subsets of supported letters with size at most four. Independently build it by pairwise comparison of positions using CSV raw coordinates, and enumerate four-letter selections with distinct glyph assignments. Check 96 small cases by enumerating every retained subset. The seed 253226651 supplies 48 randomly generated two-spans of length 2–5 and 48 controls with four deliberately shared named bindings plus an opposing majority label on one of those glyphs. In the majority controls the first four training cells are scorable and the competing character lies after training. Require exact agreement on both feasible cost and impossibility and include nonzero incremental cost cases. All constraints apply inside the registered fixed phrases.

#### Outcome

Four late predictions are impossible for all 1,296 placements, even with arbitrary erasures at the fixed indices. The evidence graph supports zero distinct letters in 815 pairs, one in 410, two in 66 and three in five. The five three-letter pairs all retain spaces. Deleting equations cannot add an edge to this graph. The exact minimum calculation and the independent enumeration agreed on every row. The 48 random controls had no four-edge witness. Each of the 48 majority-conflict controls required exactly two additional erasures above the unconstrained minimum. [Support bound receipt](../../results/work/W253/support_bound.json)

## Limits

The initial test closes the four attested strings at body starts 0 and 1 under a one-to-one chart, with either space policy. The repair screens cover the declared erasures, repeat collapse where specified and one extra frame cell. The support bound assumes fixed aligned positions and a shared, time-independent glyph-to-character meaning. Other wording, displaced or variable frames, within-span shifts, contextual encoders and nonliteral uses of the sign remain open. The matched nulls price the declared menu. Every local fit is a compatibility statement for a supplied Latin phrase.

## Next

The screen ended after 21 minutes because even unrestricted erasures leave the registered pairings below the prediction floor. A distinct attested wording or an independently fixed new alignment would make a fresh literal screen possible, at about 15 minutes once that input is available.

WORK_SUMMARY id=W253 verdict=NOTHING readable=no gate=none eye_data=yes minutes=21
