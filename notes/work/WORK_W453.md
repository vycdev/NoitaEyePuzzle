# W453 — Test the Waite sentence on the seven unused walls (Codex worker, GPT-6, 2026-12-11 21:04:52–21:21:55 UTC)

## Result

The seven unused walls supplied zero matches to the Waite sentence in either printed format at the body end or one cell in.
E1 and E2 reproduce the reported internal repeat patterns under relabeling. Both fail the full literal check, and none of the seven reproduces their defining isomorph at the fixed endpoints.
Freeing the placement and allowing mixed spacing still produced zero literal matches and zero transfers of the published shapes. The loose shape matches had at most one independent forecast outside the defining fragment.
This closes the stated third-suffix prediction under the tested rules. The underlying plaintext and any state-dependent decoding rule remain unknown.

## Test as fixed before running

Frozen at 2026-12-11T21:06:20Z before opening either derived Eye input. The only Eye inputs are `data/derived/messages.json` and `data/derived/trigrams.csv`. The unexamined prediction is a third occurrence on W1, W2, E3, W3, E4, W4 or E5. Known all-nine facts include the natural panel order, ordinary trigram reading, one-cell frame and absence of adjacent equal labels. The original source reports concern E1 and E2, which serve only as context. [Queue](IDEA_QUEUE.md#w453--test-the-waite-sentence-on-the-seven-unused-walls) · [F2288-34 and S2288-37](../gather/GATHER_2288.md)

The targeted ledger and map searches used I2288-9, I2131-1, F2288-34, Waite, Hermetic Museum, A Demonstration of Nature and a phrase from the quote. The ledger records I2288-9 as unrun. W001 checked the 66-character compact E1 clause without the full stop and a different Mead opening on E4. W218 checked those same claims with vertical digraphs. The reported E1/E2 repeat and W001's incompatible E1 comparison can coexist because a fragment tests far fewer pairs than a full crib. W453 restores the stop, replays both reported placements and tests seven distinct walls. [Idea ledger](../IDEAS.md) · [Research map](../../data/research-map.json) · [W001](WORK_W001.md) · [W218](WORK_W218.md)

Use the W001 transcription with the final full stop restored. The exact string is

> Sublime that which is the lowest, and make that which is the highest, the lowest.

Freeze two case-sensitive formats, with all punctuation retained. Spaced preserves the original 14 ASCII spaces and has 81 cells. Compact removes those spaces and has 67 cells. Indices are zero-based and intervals are half-open. Exclude raw index 0 only. At inset 0 the final character aligns to the last body cell. At inset 1 exactly one body cell follows it. Test 7 × 2 = 14 primary placements and 14 inset diagnostics, with no wrap. Replay compact E1 raw [32, 99) and spaced E2 raw [37, 118) as separate context and verify that the published endpoints are the corresponding last body cells.

The defining fragment is the unique longest exact repeated substring of the formatted quote, found by comparing all pairs of starts before loading walls. In spaced it is `e that which is the ` at starts 6 and 41, length 20 and separation 35. In compact it is `ethatwhichisthe` at starts 6 and 34, length 15 and separation 28. Separately count equality on the words `that which is the` at starts 8 and 43 (17 spaced cells) and `thatwhichisthe` at starts 7 and 35 (14 compact cells). The compact left extension yields the other possible 14-cell cut of the same maximal source run. Report the maximal glyph-equality run anywhere at each registered separation with its start(s), keeping an unaligned run separate from the forecast at the fixed quote indices. The synopsis gives the separations and the compact 14-cell length, and leaves the exact source cut implicit.

For outside-fragment predictions, exclude both defining copies entirely. Each later occurrence of a character on the remaining cells predicts equality to that character's first remaining occurrence. That gives 21 spaced and 18 compact distinct target cells. Count hits at these fixed locations independently of the fragment score. W001's exhaustive unordered-pair comparison separately counts same character/different glyph splits and different character/same glyph merges. A compatible window has zero of both, a matching first-occurrence partition, and exact forward and inverse replay of the supplied quote under its local partial bijection. A one-way equality match alone is insufficient. Verify all cells, including both ends of each forecast, by recomputing base-5 values from the three physical eyes and cross-checking the CSV. Use a second score implementation and independent physical reconstruction for the conclusion.

Controls precede Eye scoring in the primary program. For each format, encode the quote under a distinct literal character-to-label assignment. Require all fragment and outside forecasts, zero splits and merges, and an exact round trip. Then break a noninitial occurrence of a repeated letter inside the right defining copy with a fresh glyph. Require loss of exactly its one defining pair, splits but zero merges, and failure of compatibility. A separate merge-only control coalesces the two singletons capital S and full stop. Require both fragment and outside scores intact, exactly one merge, zero splits, and failure of compatibility. Run the independent comparison on the supplied sequences as well.

Run 999 packets from Python random.Random(45320261211). On each packet uniformly permute the original spaced quote, then strip ASCII spaces for the paired compact draw. This preserves both exact histograms and their shared normalization. Use one paired draw across all 28 reserved placements within each packet. Count any fully compatible placement as a null exceedance, even if it would fail the outside support requirement or occurs only at inset 1. This bounds the chance of any qualifying placement and accounts for the complete 28-setting menu. The inclusive tail for an observed exact candidate is (1 + number of exceedances) / 1000. Also count diagnostic exceedances of the observed maximum fraction of registered defining-fragment pairs matched across all 28 settings. For each fixed pair, credit one hit only when both the glyphs and the shuffled characters are equal. Keep the original fragment lengths as denominators. This diagnostic can reward a preselected quote for having its known repeat and never qualifies a candidate.

Credit a lead only if exactly one distinct unused wall qualifies at inset 0, with complete compatibility, at least five individually forecast outside-fragment cells all correct, exact replay and inclusive whole-menu tail at most .05. Count distinct walls if both formats match. An isolated inset witness, multiple primary walls, or a full witness below the rule is UNCLEAR. Zero full witnesses gives NOTHING for the stated reuse claim when controls and replay pass. Fragment-only matches stay diagnostic. A decoded supplied quote is local crib compatibility. Readable=yes requires independently verified Eye text beyond the supplied quote. This fixed comparison makes no fitted Eye recovery attempt.

## What was run

Ran one Python 3.9.6 process at a time. The primary derivation and six synthetic controls also ran in source-only mode before either Eye input was opened. The exact commands below reproduce the five compact receipts. UTC start times come from `date -u`.

| Start UTC | Script | Receipt | Runtime |
|---|---|---|---:|
| 2026-12-11 21:09:42 | [screen.py](../../scripts/work/W453/screen.py) | [screen.json](../../results/work/W453/screen.json) | 0.197 s |
| 2026-12-11 21:09:42 | [replay.py](../../scripts/work/W453/replay.py) | [replay.json](../../results/work/W453/replay.json) | 0.101 s |
| 2026-12-11 21:13:13 | [shapes.py](../../scripts/work/W453/shapes.py) | [shapes.json](../../results/work/W453/shapes.json) | 2.872 s |
| 2026-12-11 21:16:21 | [expand.py](../../scripts/work/W453/expand.py) | [expand.json](../../results/work/W453/expand.json) | 3.693 s |
| 2026-12-11 21:18:14 | [support.py](../../scripts/work/W453/support.py) | [support.json](../../results/work/W453/support.json) | 0.511 s |

```sh
for job in screen replay shapes expand support; do
    python3 -B "scripts/work/W453/$job.py" "$(date -u '+%Y-%m-%dT%H:%M:%SZ')" \
        > "results/work/W453/$job.json" || break
done
```

The first implementation reused W001's exhaustive pair comparator and rebuilt trigrams from paired row stencils. The independent replay assigned each physical eye to a triangle digit and used joint count tables for split and merge totals. It reconstructed all 1,036 trigrams, checked 2,220 framed cells across the 30 original windows, and compared 525 defining, 465 named-phrase, 210 left-cut and 585 outside pair forecasts. It also reproduced the 999-packet null counts using sets of occurrence classes. Regeneration reproduced every scientific field of the five receipts, which total 155,579 bytes.

### Follow-up — Clarify what the published E1 and E2 fits require

Fixed at 2026-12-11T21:10:08Z after the primary read. The source replay is diagnostic context. Read the one public S2288-37 report if accessible and compare its definition of a fit, format and stated raw positions to the frozen literal-equality check. Use its named synopsis as the local record and keep the distinction explicit if the report cannot be read. Independently validate the lengths, endpoints and any relation the report explicitly defines if that takes a fixed comparison within W453. A source comparison that lacks an executable relation remains UNKNOWN. Keep the 28-setting rule and verdict fixed.

At 2026-12-11T21:10:27Z the report confirmed both offsets and formats and described a search on book-text repeats, with no arbitrary-glyph decoding rule. Its two direct evidentiary references can clarify the context. Consult only the S2288-37 method notes and the Waite/E2 section of the July research log at the cited commit. Record the displayed positions and predictor type if available. Compare the registered glyph pairs there with the already frozen physical replay. Any additional supplied model would require its own prespecified comparison. No result file or wider solution candidate is needed.

### Follow-up — Test the published isomorph relation on the seven walls

Frozen at 2026-12-11T21:11:52Z before scoring these shapes. The S2288-37 methods give compact E1 phrase starts raw 39 and 67. Their selectivity counts are on book text, and the methods explicitly state that ciphertext equality was not used. The pinned July East 2 report describes equal *internal gap patterns* in the two ciphertext blocks and gives the spaced starts raw 45 and 80. It does not claim position-by-position glyph equality between the blocks. Test that stated stronger source interpretation at the same 28 reserved placements plus the two context placements. [December methods](https://tangled.org/cee.wtf/noita-research-lab/raw/main/ledger/contributions/how-selective-are-the-hermetic-passages/research-notes.md) · [July East 2 report](https://github.com/mvelzel/eye-vibe/blob/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/research-log.md#waites-message-3-suffix)

For each format enumerate every pair of equal source substrings of length at least two maximal under simultaneous extension in either direction. A fixed-shape candidate requires identical within-block equality partitions for the two glyph copies of *every* such pair. This is necessary if identical plaintext substrings have identical equality partitions under the encoder. It allows unrelated glyph names between copies. Count both shape conflicts for the longest fragment and the number of conflicting maximal-repeat pairs. For nontrivial support also require that both glyph copies of the defining fragment have the same partition as the *first* defining copy in the corresponding E1 or E2 context. The context must itself reproduce that partition in its second copy, and the contextual partition must predict at least five repeated cells, counted as length minus distinct labels. Both templates are read directly from the physical windows. The comparison uses those partitions without optimizing a map or key. This is a separate diagnostic and does not change the main lead rule.

Use 999 structure-matched null packets from random.Random(45320261212). Independently permute each of the seven bodies in natural order, preserving its exact histogram, and reject shuffles with equal adjacent labels. Cap at 20,000 attempts for a given wall in a packet. Keep the two context templates fixed. Reuse each null body across both formats and both insets. Count how many packets have any of the 28 settings pass the exact shape and context-transfer rule, with an inclusive whole-menu tail (1 + count) / 1000 for an observed pass. Also report the raw rate of replicated longest-fragment shapes and the all-repeats condition. No such rates by themselves constitute a witness or a claim that the null models a stateful cipher.

Controls use a supplied relabeling of each entire context window by x ↦ (x + 1) mod 125 and a variant with one repeated glyph in the second defining copy changed to a fresh label. Require the transported longest partition and first-copy template to agree when the original context does, the mutation to break the longest equality, and both to preserve the intended glyph legality. In addition create two context-free positive plants with no glyph names shared between defining copies, plus a one-cell shape mutation per format. Choose each first-copy label from a literal injective map of the written characters, separate the copies by using an injective disjoint chart for the second copy, and for this control check only the defining copies. The clean pair must agree exactly and the mutation must fail. Independently enumerate the repeated-substring constraints and verify the outcomes using pairwise equality and physical-row coordinates. Report the two original context applications even if only one satisfies the all-repeats condition.

### Follow-up — Free the placement and allow mixed space retention

Frozen at 2026-12-11T21:14:44Z after the isomorph test. The next check asks whether a third occurrence needs a different offset or keeps only some ASCII spaces. Keep the same sentence, period, case, physical reading and seven reserved walls. Enumerate all 2^14 subsets of the original spaces and every contiguous body occurrence of the resulting length. A literal witness still requires equality of both partitions. Index the source partitions and check every physical window of each applicable length. Independently certify any impossibility by the count of distinct glyphs in each window versus the number of characters. Also give the largest universal lower bound from this count on single-glyph substitutions required in a fixed window. Because the bound only depends on the window's histogram, it also applies after any reordering within that same window. Require two supplied positives with different mixed space masks, one in the interior and one at an inset, and corresponding single-cell repeat splits that lose compatibility at the same setting. This is a finite extension, with any exact witness reported separately from the original end-anchored menu.

For the isomorph check, allow a mask only when the two original defining source spans for at least one of the compact or spaced contexts survive verbatim as contiguous substrings in the variant. Trace both spans to the W001 string before deleting spaces. For compact, use the spans from the original index of the first letter to that of the last letter inclusive, leaving space choices outside those spans free. For spaced, use the full original spans, including the defining trailing space. Apply the same all-repeated-substring condition and context-transfer rule, including the five repeated-cell minimum, at every contiguous placement of every admitted variant. Tally hits at the two original anchors separately. Count every format-variant/position as a trial, and separately count distinct registered physical block pairs. Require an embedded positive using the E2 context with three fresh glyphs on either side, and show that the qualifying interior placement is found. Replay every transferred template and all its repeated-substring constraints by a direct pairwise method. For candidates that fail transfer, independently count compatible defining-block shapes at the physical pairs. Reuse the full-body histogram and no-adjacent-repeat null with 999 fresh packets from random.Random(45320261213), one shuffle per wall reused across the entire expanded menu. Count a packet when any expanded setting meets the full shape rule, and keep the original decision fixed.

### Follow-up — Measure independent support in the looser shape matches

Frozen at 2026-12-11T21:17:35Z after the expanded search found 716 settings satisfying all repeated-substring shapes but zero transfers of the corresponding E1 or E2 shape. Ask whether those 716 have enough evidence even if their defining shape can differ from both published examples. For every admitted variant in the expanded isomorph menu, derive all prediction opportunities from its maximal repeated-substring constraints. A first-copy equality at relative offsets i and j, with j at least i + 2, forecasts equality at the corresponding second-copy locations. Count the later second-copy cells at most once and use only forecasts with all four source and target positions outside both registered defining spans. For each variant compute the source-only upper bound by counting its distinct possible targets. For every compatible Eye setting count the actual supported targets and the number of repeated cells inside the defining shape. Replay the 716-setting count by direct pairwise partitions. A diagnostic would require at least five inside and five outside repeated cells together. If any setting qualifies, run the same 999 histogram/no-adjacent shuffled-body packets under the same seed and menu, recalculating the relaxed hit rule across all settings. If none qualifies, report the exact support census without a significance claim. Use a seven-cell alternating pair as an independent supplied-shape positive with five nonadjacent targets, and a one-cell fresh-label split to break it.

## Results

### Fixed literal comparison

Each cell below gives defining-fragment hits and outside forecasts, in that order. The denominators are 20 and 21 in spaced format, and 15 and 18 in compact format. Both cuts of the reported compact 14-cell fragment and the named 17-cell spaced phrase also had at most one hit per placement.

| Wall | Spaced end | Spaced inset | Compact end | Compact inset |
|---|---:|---:|---:|---:|
| W1 | 0, 0 | 0, 0 | 1, 0 | 1, 0 |
| W2 | 0, 0 | 0, 0 | 1, 0 | 0, 0 |
| E3 | 1, 0 | 1, 0 | 0, 0 | 0, 0 |
| W3 | 0, 1 | 0, 1 | 0, 0 | 0, 0 |
| E4 | 0, 0 | 0, 0 | 1, 0 | 1, 0 |
| W4 | 0, 0 | 0, 1 | 1, 0 | 0, 0 |
| E5 | 0, 0 | 0, 0 | 0, 0 | 0, 1 |

All 14 endpoint windows had 167–262 same-character splits and 18–38 different-character merges. The inset windows had 168–262 splits and 17–40 merges. Thus even a deterministic homophonic decoder, in which several glyphs may decode to one character, conflicts at every placement. There were zero exact matches in the 999 paired quote nulls. The inclusive .001 would be the tail for a hypothetical exact match. The best actual fragment fraction was 1/15. Of the 999 packets, 326 tied or exceeded it across the whole menu, for an inclusive diagnostic tail of .327.

Both literal controls round-tripped. Each single-glyph split lost one defining pair and produced seven split pairs. Each singleton merge kept the fragment and outside hits intact and failed the full check with one merge. The only readable strings inspected were supplied text. The scans produced zero Eye plaintext outputs.

### Reported E1 and E2 placements

| Context | Raw window | Raw starts of named phrase | Literal defining hits | Outside hits | Whole-window splits / merges | Longest-block isomorph |
|---|---|---|---:|---:|---:|---|
| Compact E1 | [32, 99) | 39, 67 | 0 / 15 | 0 / 18 | 170 / 23 | Exact, 3 repeated cells per copy |
| Spaced E2 | [37, 118) | 45, 80 | 0 / 20 | 0 / 21 | 263 / 37 | Exact, 5 repeated cells per copy |

There was zero glyph equality anywhere in either context window at its registered separation. E1's first literal split is `t` at raw 39 and 42, glyphs 70 and 48. E2's is `t` at raw 45 and 48, glyphs 6 and 29. The December methods count repeated fragments in candidate book text at the stated positions. The July log tests equality relations *within* the two E2 ciphertext blocks. Both contexts satisfy every maximal-repeat isomorph constraint in the W453 formatted quote, 28 compact constraints and 22 spaced. Only E2's defining shape provides the frozen five repeated-cell opportunities. [December report](https://tangled.org/cee.wtf/noita-research-lab/raw/main/ledger/contributions/how-selective-are-the-hermetic-passages/REPORT.md) · [December methods](https://tangled.org/cee.wtf/noita-research-lab/raw/main/ledger/contributions/how-selective-are-the-hermetic-passages/research-notes.md) · [July East 2 report](https://github.com/mvelzel/eye-vibe/blob/0ba8ca9ed4660d74f68abafa3e4743935222e885/docs/research-log.md#waites-message-3-suffix)

### Reserved isomorph checks and expanded placements

Zero of the 28 fixed placements agrees on the two defining-block partitions. Both transport controls and their one-cell mutations behaved as specified, and the two disjoint-chart plants passed before mutation and failed after it. In 999 shuffled-body packets, 628 had at least one defining-block isomorph, 382 had a compatible all-repeats setting, and zero passed the complete E1/E2 transfer criterion. There were 1,534 defining-isomorph and 706 all-repeats settings among the 27,972 shuffled placements. The largest rejection-sampling count was 32 attempts, within the cap.

The literal expansion tested 16,384 masks across 4,515 distinct physical windows, or 4,931,584 mask/position settings. Zero matched. Every window has at least 21 more distinct glyphs than its candidate's character alphabet. A single substitution can remove at most one distinct glyph, so at least 21 substitutions would be needed in any fixed window, even if its glyphs were reordered. The independent sliding histogram reproduced that lower bound. Both mixed-space literal plants were found at their supplied placements and rejected after the repeat split.

| Wall | Literal physical windows | Minimum distinct-glyph excess | All-repeats shape settings |
|---|---:|---:|---:|
| W1 | 435 | 22 | 141 |
| W2 | 420 | 25 | 0 |
| E3 | 945 | 21 | 149 |
| W3 | 750 | 22 | 32 |
| E4 | 675 | 21 | 0 |
| W4 | 690 | 24 | 369 |
| E5 | 600 | 24 | 25 |

The expanded isomorph menu admitted 64 compact-fragment masks and 16 spaced-fragment masks. It tested 25,312 settings on 2,177 distinct physical block pairs. There were 1,039 defining-isomorph settings on 65 block pairs, 716 settings passing all repeated-substring constraints, and zero exact context-template transfers at any placement. The embedded E2 plant was found at raw start 4 with inset 3. The second 999-packet null produced zero qualifying packets, with at most 46 shuffle attempts per wall.

The independent support audit reproduced all 716 loose settings. In 575 the defining copies were each all distinct. The other 141 were on W1 and had one to four repeated cells inside the defining shape. Exactly three settings supplied one outside forecast, all on E5 with an all-distinct defining shape. The other 713 supplied zero. Every admitted source variant had six to eight possible outside targets under the source-only bound. The observed sets therefore failed despite available forecast positions. The positive alternating control supplied five nonadjacent target forecasts and the one-cell split broke its shape. Zero settings triggered the relaxed diagnostic null.

## Limits

The fixed verdict covers the two printed formats, canonical physical reading, final body cell and one-cell inset. The larger literal result covers all ASCII-space masks and contiguous windows with the other characters fixed. The expanded isomorph result covers masks preserving either defining source span verbatim in both copies. Changes to the glyph reading, the source characters, or the encoder's repeated-substring behavior remain open. The histogram nulls measure their declared menus and leave the claimant's wider text search and selection unknown. The published isomorphs establish necessary local compatibility in E1 and E2. They supply no recovered key or uncribbed letters.

## Next

The useful W453 checks are exhausted after completing both anchor tests, replaying the published relation and freeing placement and surrounding spaces. A different defining fragment would require its own forecast to distinguish it from the loose isomorph matches. A source that specifies an executable state-dependent relation and an exact new wall forecast would make a fresh prospective screen possible in 20–30 minutes.

WORK_SUMMARY id=W453 verdict=NOTHING readable=no gate=none eye_data=yes minutes=17
