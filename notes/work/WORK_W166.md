# W166 — Check the Music Machine lines as repeated-bigram cribs (Codex worker, GPT-6.2 Sol, 2026-12-03T19:58:39Z–2026-12-03T20:19:26Z UTC)

## Result

Neither stationary overlapping-pair law could place the Music Machine crib in the Eye openings. All 16 original planted layouts met the prediction floors.
The three training lines require 36 or 37 glyphs. The longest identical run across distinct Eye bodies is 24, and the training span also failed in a single body at every tested offset.
Separating all five lines still left the music sentence without an exact window. Its two required glyph equalities never occurred together.
The repeated head also fails at every tested spacing from 8 through 24 glyphs, regardless of the intervening letters.
All 16 fresh plants passed the full rule, and all 16 held-out chart switches failed it.
The result is limited to the specified strings, framings and pair laws. No readable text emerged.

## Test as fixed before running

Frozen 2026-12-03T20:00:38Z, before opening either derived Eye file or simulating controls. Use the four quoted lines “One in the pond / One in the tree / One on the ledge / One under the sun” and the separate sentence “The secret lies in music!” from F2213-38. The check confirms the books and the music clue and clarifies that the machines charge the Crystal Key, which is used at the chest. NFC-normalize, uppercase and keep only ASCII A–Z. Use only these fixed source strings. [Gathered wording](../gather/GATHER_2213.md#information) · [Source check](../check/CHECK_2213.md)

The targeted searches in `notes/IDEAS.md` and `data/research-map.json` found the gathering record, a literal-key rectangle substitution trial and I2147-2 on shared pair dictionaries. W073 used the four nouns as repeating arithmetic keys. W124 used supplied nonoverlapping verse pairs and synthetic holdouts. W166 tests literal overlapping-pair equality and prediction for the shipped lines at fixed Eye placements. [W073](WORK_W073.md) · [W124](WORK_W124.md) · [Ideas ledger](../IDEAS.md) · [Research map](../../data/research-map.json)

Use the canonical forward glyphs in E1,W1,E2,W2,E3,W3,E4,W4,E5 order. Discard raw index zero as the frame and retain the following 66 as body offset zero. Read `data/derived/trigrams.csv` in the primary implementation and independently rebuild the forward triangles from `data/derived/messages.json` physical rows, checking all 1,027 body values against the archive. `scripts/corpus.py` documents the convention and its read-only triangle function is reusable. Its main entry point rewrites derived files and is outside this item's write scope.

Test two laws. Continuous emits one glyph per overlapping ordered source pair, with the first glyph representing the first two letters and each line-join pair counted in the following line. The separate music copy starts with its first two letters. Reset emits one glyph for each letter, using a distinct initial sentinel `^` before the first letter of each line and no carried pairs between lines. A stationary functional chart must give each observed pair one glyph across all roles. The nested injective scope also prevents two observed pair types from sharing a glyph. There is no chart selection for unread cells and no unknown plaintext search.

For each law exhaust all 504 ordered distinct-body triples (A, B, C). At offset zero in A and B align the four place lines consecutively in printed order. A continues with the music line. Align the separate music line at offset zero in C. Learn binding constraints only from the first three lines in A and B. Freeze them while testing held-out observations. The fourth-line count is the number of already-bound pair types whose every fourth-line occurrence in both bodies agrees. The music count uses already-bound types occurring in both music copies and requires every occurrence in both to agree. A join-only type occurring in A alone can still cause a conflict. Record the two music copies' eligible types separately as a coverage diagnostic. After scoring, require all training and held-out observations to be exactly compatible with one chart, including types new to training. This checks exact forward replay on the proposed spans only.

The main menu has 1,008 physical layout/law combinations, scored in two nested scopes for 2,016 scope-level evaluations. The statistic is the maximum sum of the two agreement counts across the full menu, using all training-legal rows even if they later conflict. An empty maximum is zero. A lead needs a fully compatible row, at least four distinct agreeing fourth-line types and two distinct agreeing music types, and an inclusive tail of at most .05 for that row's sum against the null maxima. Record the tail at the observed maximum as well. Exhausted zero fully compatible layouts closes these placements and laws if controls pass. A compatible result failing a floor or tail is UNCLEAR. Insufficient coverage or failure to recover a legal planted layout makes the screen UNCLEAR.

Plant 16 complete nine-body layouts at the canonical lengths using Python `random.Random(166001)`: eight per law, four injective charts and four functional charts with one deliberate nonadjacent collision of different pair types. Sample distinct body roles uniformly without replacement within a layout. Choose random 0–82 labels, distinct except for the one stated collision, and fill the unplanted cells with random nonrepeating background. Check all intended observations exactly, both agreement floors and rejection of the planted placement in the injective scope for the functional-only charts. Independently compare pair-to-glyph incidence sets and per-scope summaries across the planted, Eye and word-shuffle menus. All comparisons must agree.

Use Python `random.Random(166002)` for 199 joint wordwise letter shuffles of the five lines, keeping the Eye packet fixed. Retain the words ONE, IN and THE wherever they occur, including the two identical ONE IN THE heads. Each other distinct word gets one uniformly shuffled permutation of its letters in first-appearance order, reused wherever it recurs, with identities allowed and draws with replacement. This preserves spelling lengths, internal multiplicities and the recurring literal head. Use the same complete layout/law/scope menu and statistic on each draw. The tail is (1 + number of null maxima at least the score) / 200.

Owned output paths are this note, `scripts/work/W166/`, `results/work/W166/` and `generated/work_W166/`. Inputs are the named source, queue, prior and convention files plus the two derived Eye files. Neither raw data nor answer artifacts enter the test.

### Follow-up 1 — Shift the intact lines and isolate the two-copy requirement

Fixed 2026-12-03T20:03:11Z after the main zero, before any shifted scan. Keep the four-line block intact and ordered. Allow its two copies to start at independently chosen offsets in distinct bodies. Allow the separate music sentence to start at every fitting third-body offset. Keep the continuous and reset conventions, and add continuous with a sentinel at the start of each copy and the separate sentence only. The latter covers the alternative interpretation of the supplied start symbol. A, B and C denote the same roles as before. Require all spans to fit. Retain the same exact compatibility checks and coverage floors. Also count functional and injective windows of the first three lines alone, all four place lines alone and all five attached lines in a single body. Exhaustion with no exact windows closes the corresponding arrangement even when the second copy is dropped. A survivor would show only literal compatibility for this exploratory follow-up.

At offset zero, compute the common prefix length for each unordered body pair. With arbitrary offsets, independently bound repeated training copies by finding the longest equal contiguous substring in each unordered body pair. Compute each length by a recurrence on matching glyphs and by testing intersections of exact fixed-length substrings. A common deterministic chart and initial state cannot emit more glyphs for the same training text than the longest shared run. For each law also count all training windows agreeing with their repeated-pair constraints. Replay by checking equal glyphs at all occurrences of each repeated pair and the reverse constraint for injection. Report counts for the eligible layout menu and actual rows reaching each gate.

Generate 12 shifted positive packets at the canonical lengths with seed 166011, four per law and two of each chart scope per law. Draw distinct bodies and uniform fitting nonzero offsets. Scan the same menu and require the true placements and both coverage floors. On every plant run two paired rejection controls at the true placement. Change one forced music glyph in C only to a different label different from both neighbors. Then, separately, make a single common training glyph change in both A and B at a repeated-pair position so the two training slices remain identical but the source pair is inconsistent. Require exactly the expected stage rejection under both implementations. There is no statistical claim in this follow-up.

### Follow-up 2 — Place the five lines independently

Fixed 2026-12-03T20:05:36Z after the intact-block scans found zero single-body windows. Drop duplication, adjacency and all prescribed body roles. Place each of the five lines once as any fitting forward window in the nine bodies. Require different lines to occupy disjoint cells when placed in the same body, with no specified order. In the first framing constrain only line-internal overlapping pairs and leave any incoming bridge unconstrained. In the second framing begin every line with the supplied start sentinel. This also covers a reset-at-start variant whose incoming pairs are all omitted. The same stationary functional chart must satisfy all five placements and the nested injective test on observed types. Count exact placements for each of the 31 nonempty subsets for localization. For a joint survivor the first three lines supply the known pairs and the fourth and music line need at least four and two distinct predictions respectively, verified before new bindings.

The exact join uses one vertex for each locally compatible window and edges for disjoint window pairs that share a compatible chart. Since a pair-to-glyph or reverse conflict is witnessed by at most two windows, a clique is necessary and sufficient. Count the subsets by bitmask intersections, then replay on the real packet and all plants by direct ordered-pair incidence tests and explicit compatible-group enumeration. For each law, plant four injective and four deliberate functional-only packets with seed 166021. Use distinct bodies for the five true positions, sample each offset uniformly within its body, use no-double background, and choose the functional collision between types absent as an adjacent pair anywhere in the planted lines. Validate exact full coverage at the true placements and the two prediction floors under both implementations.

For a second null, hold fixed every glyph appearing in the first 25 cells of each body. Independently permute its remaining glyph labels, leaving each body's entire equality pattern, lack of doubles, lengths, and the nine actual opening prefixes fixed. Use 199 draws from seed 166022. Apply the same two framings and both nested scopes to each draw. The statistic is the largest number of different lines jointly placeable, maximized over all allowed offsets, 31 subsets, framings and scopes. Count inclusive ties. A relaxed-placement lead would still need all five lines, both coverage floors, verified chart consistency and tail at most .05. If all five are incompatible, report the exact finite negative and subset diagnostics. No inference about untested source lines or spelling variants follows from the count.

### Follow-up 3 — Check the repeated pairs under one glyph error

Fixed 2026-12-03T20:08:35Z after learning that the exact music sentence fails even alone. For the contiguous three-line training span retain the three laws from Follow-up 1. For the separate music sentence there are two distinct streams, with and without the first sentinel. For each of these five streams test every fitting forward window in the nine raw canonical glyph streams, including one new start at the normally excluded frame. Compare zero edits, masking any one aligned glyph, ignoring any one extra interior glyph in an observed window one cell longer, and allowing any one missing interior glyph in an observed window one cell shorter. Interior excludes the two ends of the respective longer template or observation. The modes are separate and do not combine errors. A masked or missing observation imposes no binding. Use the weaker functional scope so a failure also covers observed-pair injectivity.

Count distinct underlying windows and successful edit loci. Report the exact distribution of the minimum number of glyph substitutions needed for forward consistency in still-aligned windows, without emitting a chart. The minimum per source pair is its number of occurrences minus the largest number carrying any one glyph. Independently replay the one-edit menus by directly comparing the glyphs required equal at every pair of occurrences, with the appropriate index shift or omission. Also count where each individual equality holds in the unedited windows, with exact source pair names and zero-based positions. For each stream make a supplied-chart witness at a fixed raw window and force one mismatched repeated glyph, one extra interior glyph and one missing interior glyph separately. Require the exact and edited witnesses to pass in their own modes, and the true substitution witness to fail before masking. Report any one-edit compatibility as sensitivity to the literal framing, with no statistical or readability credit.

### Follow-up 4 — Calibrate the complete tail rule on fresh plants

Fixed 2026-12-03T20:10:34Z after both Eye null menus tied at their respective maxima. The main positive layouts establish compatibility and coverage but do not measure whether the wordwise tail accepts a true layout. Generate 16 new positive layouts exactly as in the primary test with seed 166031. Freeze one fresh bank of 199 joint wordwise shuffles from seed 166032. Apply the full primary layout/law/scope menu and independent replay to each plant and to each shuffled-source comparison. Measure how often the planted true row meets the original floors, compatibility and inclusive tail. The full rule is sensitive on this control if at least 12/16 true rows pass. Include pooled and per-scope counts.

For each fresh plant create one paired different-chart control. Use seed 166033 to draw a fixed-point-free relabeling of 0–82 and apply it jointly to all held-out glyphs only, preserving every equality relation within and between the held-out spans. Preserve the training and all unused glyphs. If a boundary double arises or the draw has a fixed point, discard it and try again, up to 256 draws per packet. Require the complete original menu to have zero exact rows with both floors on all 16 controls for a claim that the exact stage rejects this chart switch. Check every held-out cell, unchanged training cell and the no-double property independently. A null result on the Eyes with no compatible rows remains a deterministic placement result even if the tail has low sensitivity. This is a fixed-crib calibration without any recovery-gate claim.

### Follow-up 5 — Bound coverage if pairs are disjoint

Fixed 2026-12-03T20:11:57Z. W124's motivating alternative groups consecutive letters into disjoint pairs. Before any Eye comparison for that law, grant an oracle every distinct pair seen in the first three lines. Try six continuous policies, crossing a plain start, a supplied leading sentinel or a skipped initial letter with omitting or padding an unpaired terminal letter. Use separate leading and terminal sentinels. Assign a crossing pair to the later line. Also try all 6^5 choices of those policies independently by line, applying the same choice to both copies of a given line. This admits either disjoint-pair phase and allows boundary pairs when testing potential coverage. For the continuous policies compute the fourth-line and music counts using the pair types present in both copies of each. The independent-line policies use the same pairs in both copies. Replay all counts by absolute source-letter indexing. If no setting can reach the original 4/2 floors with the oracle, stop before Eye scoring for this variant. This ceiling decides coverage under these policies.

### Follow-up 6 — Bound the number of homophones needed

Fixed 2026-12-03T20:13:11Z. Keep the primary placements and the two primary overlapping-pair laws. Relax one-glyph-per-pair to a fixed unordered bank of admissible labels for each pair, with no emission rule inside the bank. Compute the minimum required uniform bank width and total extra observed labels above one per pair. Repeat the calculation for each single-body training or attached-five-line window at every offset, to check the bound without duplicate placement. A separate stricter scope requires that a glyph can belong to at most one pair's bank. Test that scope by counting observed glyph values used with multiple pair types. Tabulate all observed minima and cumulative compatibility counts for bank caps one through eight. This is a feasibility bound on known crib observations, without decoding or learning an emission selector. A feasible width gives no evidence that the bank predicts a glyph.

Replay the support sizes by sorting distinct pair/label observations and independently grouping them by pair and by glyph. With seed 166041, validate eight true placements, one for each law, width two or three, and presence or absence of reuse of a glyph across distinct pairs. For each plant begin with the primary known chart of the corresponding injectivity scope. Change enough occurrences of one repeated pair to distinct unused labels to give it the specified width, without adding adjacent doubles. Require exact recovery of the observed width and intended reverse-uniqueness result. Any remaining hypothesis with a different emission model needs a different prediction than the repeated-label rule.

### Follow-up 7 — Isolate a short certificate independent of the place nouns

Fixed 2026-12-03T20:17:14Z. The two identical eight-letter heads ONEINTHE force seven identical consecutive glyphs at a fixed lag under continuous overlapping pairs, or eight with a sentinel at each head. In each raw canonical sequence scan lags 8 through 24, corresponding to zero through sixteen intervening normalized letters. Include the frame as a possible start. Compute the longest run of glyph equality at each lag, and count the individual starts matching seven or eight consecutive glyphs. Verify by direct comparisons of the two substrings at every start. At a lag with no matching run, every two-head source with that spacing fails regardless of the intervening letters. Seed 166051 supplies one positive trace per width and lag. This is a deterministic constraint without a rarity claim.

On the three exact training strings from Follow-up 1, also find the shortest glyph-prefix length for which every fitting raw window fails the functional chart constraints. Recompute the census independently from the first observed mismatch at each start, retaining the per-width geometric denominators. This separates failure of the full three lines from failure of an earlier literal prefix. Report both constraints, without selecting a new crib.

## What was run

Run with Python 3.9.6 from the repository root using `python3 -B scripts/work/W166/<script>`. The corpus check matched all 1,027 body values between the two archives. The one-edit test also checked the nine frame glyphs.

| Script | Completed checks | Wall seconds |
|---|---|---:|
| [screen.py](../../scripts/work/W166/screen.py) | 16 positive layouts, one Eye packet, 199 source shuffles and 217,728 incidence replays | 4.373 |
| [shifted.py](../../scripts/work/W166/shifted.py) | Three framing laws, 36 body-pair bounds, 12 shifted plants and 24 staged rejection controls | 5.306 |
| [separate.py](../../scripts/work/W166/separate.py) | 31 subsets per law and scope, 16 plants and 199 conditional relabelings | 28.624 |
| [one_edit.py](../../scripts/work/W166/one_edit.py) | Five source streams, 329,837 exact and edited alignments replayed and 20 supplied-chart checks | 3.674 |
| [calibrate.py](../../scripts/work/W166/calibrate.py) | 16 fresh plants, 3,184 word-shuffle comparisons, 16 chart switches and 3,241,728 incidence replays | 71.855 |
| [disjoint_pairs.py](../../scripts/work/W166/disjoint_pairs.py) | 7,782 source-only phase settings replayed | 0.082 |
| [bank_bounds.py](../../scripts/work/W166/bank_bounds.py) | 1,008 original layouts, 2,218 single-body windows and eight supplied-bank controls | 1.237 |
| [head_certificate.py](../../scripts/work/W166/head_certificate.py) | 17 lags, 110 training-prefix widths and 34 supplied repeated-head traces | 0.713 |

The regeneration compared every measured receipt field apart from elapsed wall time. [Reproduction receipt](../../results/work/W166/reproduction.json)

## Results

### Fixed openings

| Law | Training glyphs per body | Fourth-line glyphs per body | Music glyphs in A / C | Eye training-legal / fully compatible | Plants passing floors |
|---|---:|---:|---:|---:|---:|
| Continuous | 36 | 14 | 20 / 19 | 0 / 0 | 8/8 |
| Line reset | 37 | 14 | 20 / 20 | 0 / 0 | 8/8 |

Both counts in the Eye column are zero in the functional and injective scopes. The independent physical and incidence replay agreed throughout. All original plants forced six fourth-line types and five types in both music copies. The five music types were `ET HE IN RE TH`. The continuous bridge into the music in A also tested bound pair `NT`, which is absent from the separate copy. All eight intentional functional-only plants rejected injection at the true placement. Exact replay covered 2,248 planted crib glyphs.

The observed maximum and all 199 joint word-shuffle maxima were zero, giving an inclusive tail of 1.000. The Eye search ended at training consistency, so the tail gives no comparison of readable outputs or of the two held-out lines. No candidate reached re-encryption or readability review on the Eyes. [Primary receipt](../../results/work/W166/primary.json)

### Shifted intact placements

The longest identical opening and the longest identical run anywhere were both 24 glyphs. Three pairs among E1, W1 and E2 attained that length starting at offset zero. Under a shared deterministic chart the two known training copies would emit identical streams of length 36 or 37, so the equality requirement alone rules out any two distinct-body starts. The single-body search separately found zero compatible windows at every stage.

| Law | Ordered A/B/C layouts | Single training windows | Single four-line windows | Single five-line windows |
|---|---:|---:|---:|---:|
| Continuous | 140,574,620 | 0/712 | 0/586 | 0/406 |
| Line reset | 133,883,460 | 0/703 | 0/577 | 0/397 |
| Initial sentinel and continuous joins | 133,883,460 | 0/703 | 0/577 | 0/397 |

The exact training filter disposed of the layout menu before any held-out join. All 12 shifted plants passed at their true positions with six and five predictions. Changing one forced glyph in the separate music copy broke only the held-out stage. Making the same repeated-pair error in both training copies preserved their identical glyph streams and still broke training. [Shifted receipt](../../results/work/W166/shifted.json)

### Independent line placements

Before any equality filter, there were 495,355,567,411,728 disjoint five-window placements for line-internal pairs and 460,759,559,348,880 for line resets. These counts sum over the distributions of five distinct line roles among nine bodies, with within-body arrangements counted by permutations and gaps. Direct assignment enumeration and a subset count over bodies gave the same totals. The local equality filters reduced the search to the following results.

| Framing | Functional windows for lines 1, 2, 3, 4 and music | Injective windows | Nonzero two-line joins | Three or more lines |
|---|---|---|---|---:|
| Line-internal pairs | 18, 937, 7, 18, 0 | 10, 512, 1, 6, 0 | 1+2 at 9, 2+3 at 2 | 0 |
| Line resets | 18, 928, 7, 14, 0 | 10, 433, 1, 6, 0 | 1+2 at 9, 2+3 at 2 | 0 |

The surviving two-line joins all failed injection. All 199 prefix-preserving ciphertext relabelings also had a maximum of two lines, for an inclusive tail of 1.000. This comparison conditions on the entire within-body repetition pattern, so the local impossibility of the music sentence carries over to every draw. All 16 positive controls attained a legal full join at the planted positions. [Separate-lines receipt](../../results/work/W166/separate.json)

### Single glyph errors and alternate pair units

Without a sentinel the music line requires equality at positions 2 and 11 for `ES`, and 12 and 17 for `SI`. In 874 windows including the normally excluded frame start, the respective equalities held individually 17 and 10 times, with zero joint matches. The sentinel shifts these positions by one. In either music framing, a one-glyph mask allowed 27 windows, one extra observed glyph allowed two and one missing glyph allowed 27. The training span allowed zero under any of those one-error models. The minimum substitution counts for the three training laws were 12, 13 and 12, respectively. [One-edit receipt](../../results/work/W166/one_edit.json)

Each of the 16 fresh true placements met the full rule with a tail of 1/200. The 16 chart switches preserved all held-out equality patterns and changed 1,080 glyphs. None left a full row with both prediction floors anywhere in the menu. [Calibration receipt](../../results/work/W166/calibrate.json)

For disjoint pairs, all six continuous policies had coverage ceilings of two fourth-line types and zero music types. The 7,776 independent-line policies reached at most three of each. None reached four distinct fourth-line predictions, even with the oracle, so no Eye scoring was run for this variant. [Disjoint-pair ceiling](../../results/work/W166/disjoint_pairs.json)

### Minimum width with homophones

| Framing | Minimum width at the original joint placements | Minimum width for one training window | Minimum width for one attached five-line window |
|---|---:|---:|---:|
| Continuous | 7 | 3 | 5 |
| Line reset | 6 | 3 | 5 |

These are minima when banks can share glyphs. With exclusive glyph ownership, every tested layout and local window has a conflict even with unlimited width. At the original opening placements, the same initial glyph 66 would have to belong to `ON` and `TH` under continuous pairing, or to `^O` and `^T` under line resets. All eight supplied-bank controls recovered the intended width and ownership outcome. The minima certify the number of labels the fixed crib would require and supply no emission rule for choosing a glyph. [Bank bounds](../../results/work/W166/bank_bounds.json)

### Repeated-head certificate

The longest equal run at each of lags 8 through 24 was one glyph, including at the exact lag of 12. The two heads would require a repeated seven-glyph run under continuous pairing or an eight-glyph run with per-line resets. This rules out the same two heads with zero to sixteen intervening normalized letters under those laws. Both implementations recovered all 34 planted lag and width combinations. The first impossible exact training prefixes had lengths 13, 13 and 14 glyphs for continuous, line reset and initial sentinel respectively. Each framing still had 18 compatible windows one glyph earlier. [Repeated-head receipt](../../results/work/W166/head_certificate.json)

## Limits

The negative applies to the five attested English lines and the exact canonical forward windows, shared charts and framing choices defined above. Other source strings and emission laws remain open. The relaxed bank test checks set membership of known pairs only. The nulls give conditional comparators and support no claim about the prevalence of stationary pair codes in general. No recovery gate ran, and all declared menus finished without a cap.

The work ended before the hour because the exact placements, arbitrary offsets, independent lines, one-error alternatives, disjoint-pair coverage ceiling and repeated-head spacings were exhausted. A wider search would need a different source or a new emission law with a distinct prediction.

## Next

With a separately attested alternative wording, first verify that it supplies both prediction floors before placing it on the Eyes. Estimated cost 30 minutes once the text is available.

WORK_SUMMARY id=W166 verdict=NOTHING readable=no gate=none eye_data=yes minutes=21
