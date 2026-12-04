# W302 — Try the Genoese margin formula at consecutive line starts (Codex worker, GPT-6.2 Sol, 2026-12-04T21:23:26Z–2026-12-04T21:45:53Z UTC)

## Result

The Genoese marginal note fit none of the 11 continued or 15 contiguous placements under either registered chart. The registered third span needs 27 cells and every physical row pair has at most 26.
Whole-word reflow produced legal three-start layouts, but every layout still contradicted the training or forecast rule.
The eyes supplied no repeated six-glyph word within a panel under the shared chart or with matching physical directions, even with one skipped glyph per occurrence.
A fixed homophonic reading with one missing letter or extra glyph still needed at least two other cell changes anywhere tested and at least three in the registered three-line arm.
This closes the stated literal and chart menus. No Eye plaintext was recovered, and other source wording or evolving charts remain open.

## Test as fixed before running

Fixed at 2026-12-04T21:24:42Z, before opening either derived Eye input or generating any controls. Use the fixed report wording FACTUM IN CHARTA / ITEM FACTUM DE MANDATO / CONSULIS CIVIUM ET FORITANORUM, retaining uppercase A–Z only. The slashes are test cuts. F2266-67 quotes the annotation. The checker puts it in the left margin of document XXII, p. 54, and assigns the printed dots to a separate document, XIX. The queue tests the marginal-note wording. Its proposed cuts and correspondence to physical starts are experimental. Targeted searches of the idea ledger and map found no exact prior test. W288 tests different terminal abbreviations at line ends. W101 tests different act openings with held-out people. This item tests a repeated internal word and private continuations at consecutive physical starts within one panel. [Gathered wording](../gather/GATHER_2266.md#L785) · [Checker](../check/CHECK_2266.md#L96) · [W288](WORK_W288.md) · [W101](WORK_W101.md)

Compute from exactly `data/derived/trigrams.csv` and independently `data/derived/messages.json`, in E1,W1,E2,W2,E3,W3,E4,W4,E5 order. Drop raw trigram 0 (frame). Body indices are zero-based, so body index 24 is raw index 25. A physical row-pair start is the first actual trigram of its paired rows, so dropping the frame does not create another physical start. Use the registered 14/19/27-letter spans A/B/C. For every physical start at body index ≥24 that can contain all of A in its own pair, enumerate three arms:

| Arm | Start of B | Start of C | Row constraint |
| --- | --- | --- | --- |
| Continued | Immediately following pair start | Immediately after B | B and C form a continuous run that may cross physical pairs. Record the subset with B entirely in its starting pair. |
| Three-line | Immediately following pair start | Third consecutive pair start | Each of the three spans must fit wholly in its own pair. |
| Contiguous comparison | Immediately after A | Immediately after B | The full continuous run may cross physical pairs. |

Require actual cells for every letter within the one panel. Count all candidate starts and layouts by panel and arm, recording geometric rejections without consulting values. For each layout try one shared injective letter-to-glyph chart and two separate injective charts split by the fixed physical up/down triangle directions. The split charts may reuse glyphs across directions. Fit only A, freeze those bindings, and predict each B/C cell whose letter is trained in its chart. Require every forecast correct, at least six forecast cells from at least four distinct trained bindings, and at least three forecast cells outside the second FACTUM (B offsets 4–9). Check whether the unnamed remaining literal cells admit an injective extension for the complete alignment. No search for another literal or recovery outside these cells. Record training compatibility, potential and correct forecast counts, exact candidates, and qualifying layouts. Compare every fit with independently reconstructed physical triangles and a positional equality check, and read and re-encrypt every complete Eye candidate and intended positive.

Generate 16 one-panel supplied-chart controls, case numbers 0–15, with `random.Random(302226670 + case)`. Cycle continued/three-line/contiguous and shared/split in the nested order (continued/shared, continued/split, three-line/shared, three-line/split, contiguous/shared, contiguous/split). Use row-pair lengths 26, 14+p, 20+p, 28+p, 27 with p = case modulo 2. Start A at raw 26. Sample a 26-glyph A–Z chart uniformly without replacement from 0–82 for each bank in order. Resample if the placed cells induce adjacent repeated glyphs or if a split plant also fits a single chart on the intended layout. Draw filler uniformly from the complement of the supplied chart glyphs, excluding its immediate predecessor. In each paired wrong-private-tail control use the first direction and alphabetical pair of distinct letters trained in that bank which occur equally often and at least once in C in that same bank. Exchange their C glyphs throughout that bank. Require the intended positive to qualify and replay the supplied chart, and its negative to retain the training, the two FACTUM occurrences, and C's glyph histogram and local compatibility while failing the trained forecast. Compare the complete menu in both controls and report any off-target qualifiers. Render every control back to physical rows and read it by both routes.

Use 199 draws from `random.Random(2026120430222667)` on the same Eye cells. Hold both FACTUM occurrences fixed at their registered offsets and independently shuffle all remaining positions of each of A, B and C, in that order. This preserves the histogram of each span and keeps the selected repeated word fixed. Keep all draws, including ties and duplicate draws. Replay the whole geometry and both charts in each draw. Deduplicate chart successes on the same physical triple within each arm. Score each shuffle by the maximum of the three arm counts. Compare the observed maximum of the continued and three-line counts against that full-menu null with inclusive tail (1 + number of null scores ≥ Eye score) / 200. Report the contiguous count and its comparison against the same full-menu null separately. A row-start lead requires a qualifying anchored layout, an inclusive tail ≤.05, and agreement of all controls and replays. A surviving complete fit without that separation is UNCLEAR. Zero complete fits with passing controls is NOTHING in the registered geometry. Certify empty geometry separately. A fixed Latin crib supplies neither a Finnish/English readability flag nor any recovery-gate credit.

Owned writes are this note, `scripts/work/W302/`, `results/work/W302/` and `generated/work_W302/`. Source attestation is read-only. The main routine of `scripts/corpus.py` regenerates derived files, so only its reusable triangle function is eligible here.

### Follow-up A — Rewrap the annotation at word boundaries

Fixed at 2026-12-04T21:28:40Z, after the primary zero and before opening any output from this variant. The registered third span is one cell longer than the widest panel row. Costamagna's note also wraps after ITEM in the printed transcription. Keep all 60 letters in source order but try each of the ten interword cuts for a two-start layout, and each of the 45 ordered pairs of cuts for a three-start layout. The first segment starts at a physical row-pair start at body index ≥24. In both arms each subsequent segment starts at the very next row-pair start. In the two-start arm the first segment fits within its pair and the second may continue across pairs. In the three-start arm all three stay within their respective pairs. Check the printed ITEM cut as a named subset. A cut can change the physical placement of a training letter, but the first 14 literal positions always train and the second FACTUM stays held out. Apply the original forecast, exactness and direction-chart rules.

Also try every complete contiguous placement from body index ≥24 and every placement with those same fixed A/B/C texts where A starts at any body index ≥24, A may cross a row, and B begins at the first physical start at or beyond the end of A and runs into C. Count separately every possible 14-cell A window at body index ≥24 whether or not a complete continuation fits. Zero exact A windows is a necessary-condition certificate for models retaining an uninterrupted A and either chart, even with arbitrary gaps after A. Zero full layouts closes only these tested reflows. Record geometries that share the same 60 coordinates. Independently enumerate positions by advancing one cell at a time and hopping at the declared cuts. For the all-start continued arm independently find the next row by scanning for the first physical direction reset of the row-pair index at or beyond A's end. On each independently gathered sequence audit training and forecasts by pairwise letter/glyph relations. 

Use eight positives from `random.Random(302226800 + case)`, in arm order two-start, three-start, all-start contiguous, all-start continued, and shared then split within each. Give all plants five 26-cell row pairs. Start anchored cases at raw index 26, with cut 6 in the two-start case and cuts 18/41 in the three-start case. Start both all-start arms at raw index 45, so A straddles a seam. Use the same chart sampling and filler rule as the primary controls. For each of eight paired negatives swap the earliest two equal-frequency trained glyphs within one direction in C as in the main test, selecting the first choice that leaves the full panel free of adjacent doubles. Require the exact intended coordinates and the original forecast floor for each plant. Require every wrong tail to fail despite legal training and a locally legal C with the original histogram.

Use a stricter 199-draw source null with `random.Random(2026120430222688)`. Keep A unchanged, keep the second FACTUM fixed, and permute the letters of every other whole word of B and C independently. Reject a draw with any adjacent repeated letter in the joined 60-cell text, with at most 10,000 attempts per draw. Keep the same draw across all arms and both charts. Compare the observed maximum count of qualifying coordinate vectors across arms with the same maximum for each null draw. An inclusive tail ≤.05 with at least one independently replayed qualifying layout is a follow-up lead. A full null tie with no observed candidate is descriptive. These tests leave the registered protocol and its result unchanged.

### Follow-up B — Keep only the repeated word

Fixed at 2026-12-04T21:31:38Z, after the reflow result and before running this reduction. Drop every other letter. Test whether two instances of the six-distinct-letter word FACTUM can share a chart anywhere within the same panel after the body cutoff, even if the private wording and spacing are entirely different. For each occurrence allow a contiguous six-cell word or exactly one uninterpreted glyph at any of its five internal boundaries. Enumerate ordered, non-overlapping occurrence windows. Require local injectivity in the relevant chart and all six transferred glyphs to match. For the split chart restrict this certificate to corresponding directions equal at all six aligned letters. Record the excluded direction-mismatched cases separately so the certificate cannot be read as applying to them. Record the registered offset-18 and offset-30 contiguous marker distances as a subset, with their actual positions also checked from the primary layouts. Count zero to six agreements among eligible word pairs. Zero six-agreement pairs is a deterministic obstruction for that chart and spacer rule. Any positive only certifies a repeated six-distinct-letter shape. All six letters in FACTUM are different, so this reduction cannot attest the word's identity.

Compute the signed direction and label tuples by independent physical replay. Use an occurrence index for exact matches and verify its hits and denominators by streaming all non-overlapping pairs directly, testing corresponding positions without lookup. In four shared/split by contiguous/one-spacer controls, use one synthetic panel of five 26-cell rows, marker starts raw 26 and 52, and the same mask on both markers. The one-spacer cases skip after the third letter. Use `random.Random(302226900 + case)`, sampling from 0–82 without replacement for the planted six glyphs and drawing fillers from their complement without adjacent doubles. For the split one-spacer control, let a label recur across two different directions while keeping both per-direction charts injective. For each paired negative substitute one unmarked glyph at the final position of the second marker. Check true-position acceptance and rejection and agreement on the entire synthetic menu. Also construct one opposite-phase split witness of two full legal FACTUMs with different six-tuples to verify the direction restriction is essential. This is a feasibility certificate without a significance claim.

### Follow-up C — Exact substitution bounds with and without homophony

Fixed at 2026-12-04T21:33:34Z after the repeated-word result and before running this check. On every complete position vector from the registered menu and Follow-up A, and on every uninterrupted 14-cell training window, compute the fewest aligned cells that must be excepted for the remaining prescribed pairs to obey each of three static rules. Use either one chart shared by all cells or the two fixed physical directions.

1. Injective encoding. Each letter selects one glyph and no two letters select the same glyph. Solve the weighted letter-to-glyph assignment, weighting a pairing by how many aligned cells it retains.
2. Deterministic encoding with collisions. Each letter selects one glyph, with no restriction against two letters selecting the same glyph. Keep the highest-multiplicity glyph for each letter.
3. Fixed glyph reading with no homophone cap. Each glyph selects one letter, and a letter may have any number of glyphs. Keep each glyph's highest-multiplicity letter.

Record exact minima and histograms separately for the registered anchors, registered contiguous comparison, the reflows and all-offset arms, and the 14-cell windows. The bound covers cell disagreements at fixed alignments, with no insertions or deletions of positions. For injective charts, verify primal and dual assignments using the W168 routine and independently reproduce the optimum using the W288 connected-component solver. Before the latter, keep only the highest weight for glyphs exclusive to each letter, which can never compete for any other letter. Reconstruct the physical cells for the component method and replay exact agreement on retained positions. For the one-way cases independently reduce the conflict constraints to complete multipartite graphs in each source class, and verify the saved set on the physical cells. Do not retain any Eye chart or extend it beyond the fixed literals.

Qualify all three rules on all 4,096 four-cell alignments with two letters, two glyphs and two chart banks per cell, against exhaustive removal of positions. Run eight fresh supplied-chart full-layout cases, seeds `302227000 + case`, using the four Follow-up A arm geometries with the two chart modes in the same order. Check three fixed edits on each plant. In the first perturbation replace the earliest aligned cell that repeats its bank/letter with a new glyph in its bank. In the second replace the first cell of a singleton bank/letter by any other already-used glyph in that bank. In the third perturbation change one cell in each of the first three repeated bank/letter classes in sorted order to three fresh distinct glyphs. The expected costs (injective, deterministic with collisions, fixed glyph reading) are respectively (1,1,0), (1,0,1) and (3,3,0). The unedited case must give (0,0,0). Zero required substitutions under a relaxation means literal compatibility only. A positive minimum excludes only models whose allowed number of substitutions is strictly below that minimum. No language or p-value score enters this finite certificate.

### Follow-up D — Allow one missing letter or one extra glyph

Fixed at 2026-12-04T21:36:05Z before running this check. Return to the registered cuts. Permit exactly one missing clear letter at any of the 60 positions or one uninterpreted extra glyph at any of the 59 internal letter boundaries. Within each placed run the omission consumes no glyph and the extra consumes one glyph, shifting every later aligned position through the next row restart. At a row restart the next run still starts on the stipulated pair. An extra glyph exactly where two physical runs break is assigned to the preceding run. Count the resulting geometry only if there are enough actual cells, with A and B/C boundaries treated as in the main three arms. In particular a missing letter in C can make the registered 27-letter third run fit in a 26-glyph pair. For the contiguous comparison include every first start at body index ≥24, marking physical row starts as a subset. Keep both chart modes. Fit only surviving A letters and count predictions by original literal index, so the floor still excludes the second FACTUM when counting the private forecasts.

Enumerate placements using run lengths and signed shifts. Independently construct each by reading one cell at a time from the physical JSON rows, hopping at the registered cuts and consuming the omitted or surplus cell according to the same rule. Verify full feasibility and forecasts against the direct relation test on all surviving cells. Read every accepted replay if any. Report logical menu sizes, deduplicated qualified alignments and qualifying exact replays separately by edit and layout. Zero exact replays closes this single-indel sensitivity only. If any alignment qualifies, use the 199 conditional no-double source shuffles from Follow-up A with the same seed across this whole menu and require a tie-inclusive full-menu tail ≤.05 for any follow-up lead. With zero exact replays, there is no significance claim.

Use eight controls at seeds `302227100 + case`, with synthetic five 26-cell rows and these fixed configurations in order. The first six start at raw 26 except cases 4 and 5, which start at raw 45. Cases 6 and 7 also start at raw 26. The edit index is zero-based in the normalized source, and an extra at index i goes before source letter i unless that index is a registered physical cut.

| Case | Layout | Chart | Edit | Index |
| --- | --- | --- | --- | --- |
| 0 | Three-line | Shared | Missing | 39 |
| 1 | Three-line | Split | Missing | 59 |
| 2 | Continued | Shared | Extra | 5 |
| 3 | Continued | Split | Missing | 3 |
| 4 | Contiguous | Shared | Extra | 25 |
| 5 | Contiguous | Split | Extra | 58 |
| 6 | Three-line | Split | Missing | 33 |
| 7 | Continued | Split | Extra | 14 |

Sample chart glyphs and fill all other cells by the primary rule, using the original 60 aligned letters with the declared omissions or unread glyphs. In the paired negative, change the earliest surviving, predictable C cell to a fresh glyph distinct from adjacent cells and all chart labels. Require the exact intended fit for each positive and failure of the intended fit for each negative. Replay all declared edited plant layouts and check how many other alignments qualify.

### Follow-up E — Combine one shift with a fixed homophonic reading

Fixed at 2026-12-04T21:39:47Z before running this combined check. Reuse exactly Follow-up D's eye placements and a single missing letter or extra glyph. Allow the same glyph to represent one fixed letter in its chart, with arbitrarily many glyphs per letter. Try one shared reading and separate readings by physical direction. Fit only surviving A cells, and count a held-out forecast when its glyph and direction have a trained reading. Require exact compatibility and all those forecasts correct, with the original 6-cell, 4-binding and 3-private floors. This tests letter forecasts given glyphs, because a homophonic chart alone does not choose which glyph a letter emits. Record every exact replay even if it falls short of a forecast floor. Also compute exact minimum further substitutions for the fixed-reading constraint, by the glyph class multiplicities from C. Independently replay the same geometry physically and verify both the minimum by a direct conflict count and the forecasts by scanning the training cells.

Use eight fresh controls with the D layout, mode and edit settings and `random.Random(302227200 + case)`. Construct a legal chart plant and replace the earliest predictable private-tail glyph with a fresh glyph in the same bank. This preserves a fixed inverse reading and forces at least one letter to have two glyphs in its bank. The negative additionally changes a different predictable C cell to a previously trained glyph that means another letter in that direction, selecting the first choice that avoids an adjacent double. Require a fully compatible positive above the floor, no injective positive at its true placement, and an incompatible negative there. Test both null and Eye scores using the same fixed input and menu. If at least one Eye result qualifies, use 199 conditional source shuffles from Follow-up A at its original seed and compare exact qualifying layouts with an inclusive whole-menu tail. A positive compatibility below the floor is descriptive. With zero exact replays the exclusion is deterministic and specific to the static reading and one-shift alignments.

### Follow-up F — Count the entire registered source null exactly

Fixed at 2026-12-04T21:41:43Z before running this check. The registered null returned only ties. Determine whether this comes from the finite 199-draw sample or from incompatibility for every allowed rearrangement. On the original 26 layouts and both charts, put each glyph into its chart bank and record its counts in A, B and C. Pin the groups occupied by the two fixed FACTUM instances and subtract their contributions from each source letter's three span counts. Every remaining glyph group must take one source letter, and each bank may use any letter at most once. Enumerate group assignments that give the exact three residual histograms. An injective chart makes the set of held-out glyph groups seen in A invariant to assigned letter names. Therefore the original forecast floor can be checked once for each layout.

Count exactly with a dynamic program that processes source letters and chooses at most one group per bank. Pool groups with equal three-span profiles and weight each selection by the number of available distinct glyph groups represented. Independently count with a group-first recursion that assigns distinct eligible letters to each group profile and accounts for permutations of distinct glyphs inside a profile. Check the source normalization and physical direction track separately. Observe the necessary capacity bound given by the distinct bank-glyph group count versus the sum, over letters, of their total multiplicity capped at the number of banks. This bound applies before any letter-order constraints. Keep both the count of compatible shuffles and the count that clears the forecast floor per layout. Divide by the product of multinomial counts for the three free spans. A zero total is a certificate for every shuffle in the registered null. A positive synthetic count may admit alternative private letter names under a chart and gives an exact per-placement calculation only.

Use 12 supplied-chart controls at `random.Random(302227300 + case)`, cycling the three registered geometry arms and both chart modes twice. Use the same synthetic widths and first raw start as the primary controls, newly drawn charts and fillers, and verify that the planted literal is among the admissible assignments at its intended coordinates. Independently exhaust all allowed text permutations for 24 tiny seeded three-span, four-letter-per-span aligned controls, with both match and perturbed packets. Use seeds `302227400 + case`, three letter types, the same letter fixed in the first position of A and B, and alternating chart modes. Perturb one unpinned glyph to a fresh one. Require both exact counters to agree with the brute counts in all tiny controls. This check replaces no primary selection or threshold.

## What was run

Run the following scripts from the repository with `python3 -B` on PATH (Python 3.9.6). No package installation was needed. Reference code came from `scripts/corpus.py` for physical trigram reading, W168 for the assignment solver with dual certificates, and W288 for the independent component solver.

| Check | Script | Checked work | Seconds | Receipt |
| --- | --- | --- | ---: | --- |
| Registered | [margin.py](../../scripts/work/W302/margin.py) | 52 chart comparisons on the eyes and on each of 199 source shuffles, plus 16 paired controls | 1.59 | [primary.json](../../results/work/W302/primary.json) |
| A | [reflow.py](../../scripts/work/W302/reflow.py) | 614 layouts per draw, two charts, 199 matched draws and eight paired controls | 27.86 | [reflow.json](../../results/work/W302/reflow.json) |
| B | [marker.py](../../scripts/work/W302/marker.py) | 4,551 occurrence windows, 1,005,537 disjoint Eye pairs, four paired controls and one opposite-phase witness | 10.51 | [marker.json](../../results/work/W302/marker.json) |
| C | [substitutions.py](../../scripts/work/W302/substitutions.py) | 640 complete layout records and 694 first-span windows, two modes and three reading rules, plus 4,096 tiny cases and 32 full control variants | 16.54 | [substitutions.json](../../results/work/W302/substitutions.json) |
| D | [indel.py](../../scripts/work/W302/indel.py) | 34,782 geometries, 69,564 chart comparisons and eight paired controls | 43.53 | [indel.json](../../results/work/W302/indel.json) |
| E | [homophonic_indel.py](../../scripts/work/W302/homophonic_indel.py) | The same 34,782 geometries, 69,564 fixed-reading bounds and eight paired controls | 65.58 | [homophonic_indel.json](../../results/work/W302/homophonic_indel.json) |
| F | [exact_source_null.py](../../scripts/work/W302/exact_source_null.py) | All 52 registered settings, 12 full charts and 48 tiny brute-force comparisons | 0.33 | [exact_source_null.json](../../results/work/W302/exact_source_null.json) |

The CSV route and separately rendered JSON route agreed on all 1,036 trigrams, including indices, directions, base-5 digits and row-pair boundaries. After dropping the nine frames this left 1,027 cells. Each reported result had an independent geometry or relation replay as specified above. The primary and reflow receipts reproduced on rerun in every field except elapsed runtime. The first run of the substitution audit was interrupted in the component solver. The completed run removed competing edges whose weight was no greater than an exclusive alternative for the same letter. Choosing such a private alternative cannot displace any other letter. The completed component replay agreed with every assignment and dual bound. Seven receipts total 531,260 bytes, with a largest file of 339,560 bytes.

The collected wording corresponds exactly to the annotation Costamagna quotes for document XXII. Printed page 54 labels it as a note at the left of the *notula* and wraps the quotation after ITEM. The separate dotted material pertains to document XIX. The archival source supports the phrase and marginal location. The line breaks used in the Eye menu are experimental. [F2266-67](../gather/GATHER_2266.md#L785) · [Checker](../check/CHECK_2266.md#L96) · [Costamagna, document XXII, printed p. 54](https://www.rmoa.unina.it/5641/1/08ce388a6e6e3adb5decef20151784b5.pdf#page=46)

## Results

### Registered layouts

There were 34 physical starts at the cutoff, of which 32 had room for all 14 training letters in their starting pair. The row-width maximum was 26 in each panel. In all 11 eligible continued layouts, B fit in its starting pair and C crossed a physical seam. The three-line arm had an empty menu. The contiguous result is separate.

| Arm | Physical layouts | Chart comparisons | Training conflicts | Complete or qualifying Eye fits |
| --- | ---: | ---: | ---: | ---: |
| Continued | 11 | 22 | 22 | 0 |
| Three-line | 0 | 0 | 0 | 0 |
| Contiguous comparison | 15 | 30 | 30 | 0 |

All 16 intended supplied-chart layouts qualified and re-encrypted. They predicted 21–33 held-out cells from 9–10 trained bindings, with 15–27 predictions outside the second FACTUM. Including overlapping arms or alternate charts, there were 34 qualifying decisions on the positive packets. The 16 wrong tails failed at their intended placements and produced zero off-target replays. Two of those registered negatives, cases 7 and 9, introduced an adjacent double. The eight reflow wrong-tail controls preserved the no-double property and also produced zero off-target replays. All 199 source shuffles had score zero, giving inclusive tails of 200/200 for the anchored and contiguous comparisons. No Eye output was selected or read as plaintext.

### Whole-word reflow and repeated marker

| Follow-up A geometry | Layouts | Complete Eye fits |
| --- | ---: | ---: |
| Two starts, rolling continuation | 67 | 0 |
| Three starts, three complete rows | 89 | 0 |
| All-start contiguous | 280 | 0 |
| All-start continued | 178 | 0 |

The 614 records represented 577 distinct sequences of physical cells. Twelve two-start layouts used the published ITEM wrap. None of the 694 uninterrupted training windows fit either chart, even when no room for B or C was required. All eight reflow plants replayed at their intended coordinates. The 199 no-double source shuffles that kept A fixed also scored zero. They took 1,039 proposals, with a maximum of 27 per accepted draw.

In B, there were 766 contiguous marker windows and 3,785 one-spacer windows. The 26 registered marker pairs had zero glyph agreements across their six corresponding positions. Across all eligible pairs the greatest agreement count was three for one chart and two for direction-matched split charts. Both counters found zero six-agreement pairs. A further 770,415 pairs were locally injective in each direction but differed in direction track. The opposite-phase planted witness shows why the marker certificate does not cover them. The four exact marker positives and four single-glyph negatives behaved as expected.

### Edit and homophone bounds

Values are the fewest cells that must disagree with the fixed text at the stated alignment. Within a row the minima can occur at different positions.

| Scope | Injective shared / split | Deterministic with collisions shared / split | Fixed glyph reading shared / split |
| --- | ---: | ---: | ---: |
| Registered continued | 41 / 31 | 40 / 31 | 11 / 5 |
| Registered contiguous | 42 / 33 | 42 / 33 | 12 / 6 |
| Reflow two starts | 41 / 31 | 40 / 31 | 9 / 4 |
| Reflow three starts | 41 / 31 | 41 / 31 | 10 / 5 |
| All-start contiguous | 39 / 31 | 39 / 31 | 8 / 3 |
| All-start continued | 39 / 29 | 39 / 29 | 10 / 3 |
| Any uninterrupted A | 3 / 1 | 3 / 1 | 0 / 0 |

Under the fixed-glyph constraint alone, 228 shared and 358 split training windows fit. No complete 60-cell alignment fit. All 4,096 exhaustive short checks and all 32 supplied-chart variants produced the prescribed exact edit counts.

| Single-shift geometry | Missing-letter layouts | Extra-glyph layouts | Lowest further substitutions with homophony, shared / split |
| --- | ---: | ---: | ---: |
| Continued | 660 | 604 | 10 / 5 |
| Three-line | 189 | 0 | 11 / 3 |
| All-start contiguous | 17,340 | 15,989 | 7 / 2 |

The D contiguous subset starting at a physical row had 960 missing-letter and 885 extra-glyph layouts. Under injective charts only 16 of the 69,564 decisions passed training. All 16 were split contiguous and each failed a held-out prediction. The 189 three-line layouts came from omitting a letter in C. The eight injected omissions or surplus glyphs gave eight intended qualified fits, and the eight wrong tails gave zero complete fits. The E fixed-reading comparison also returned zero exact fits. All eight fresh true homophonic controls qualified at the intended placement and all eight collision controls required exactly one additional substitution. The conditional p-value branch was unnecessary for both finite zero results.

### Exact source-null capacity

The normalized phrase has 16 distinct letters. Across two chart banks its letter multiplicities can occupy at most 29 distinct bank-letter groups. The registered windows use 40–49 distinct glyph groups in the shared chart and 48–54 in the split chart. Every tested window therefore exceeds the available groups before character order or prediction is considered. The exact counters found zero complete fits over the entire `772520370920699110103826432000000000`-element registered shuffle space. The 12 positive controls admitted 2–1,728 compatible shuffles per intended layout, all above the forecast floor. Different letter assignments to untrained groups can leave an entire ciphertext and its forecasts unchanged. The 199-way tie on the eyes is explained by the capacity bound.

## Limits

These results concern one normalized 60-letter quotation and the stated chart rules, placements, spacer limits and error models. The registered three-line result is geometric. The reflow and single-omission results test different three-line geometries with actual legal placements. The repeated-marker certificate requires shared bindings for all six letters. Direction-mismatched split placements can lack those shared bindings. The substitution costs concern fixed alignments, or the specific one-shift alignments in E. More extensive transcription changes, multiple symbols per letter occurrence, multi-letter glyphs and time-varying chart rules remain open. No recovery gate ran. The only directly read Eye inputs were the two declared derived files.

## Next

Close this item after the independent replays, reflow, one-shift and homophony checks, and exact null certificate. Extending the same static test would require additional unmotivated edits or a different source. An independently supplied encoding rule or another attested annotation would be a separate hypothesis.

WORK_SUMMARY id=W302 verdict=NOTHING readable=no gate=none eye_data=yes minutes=22
