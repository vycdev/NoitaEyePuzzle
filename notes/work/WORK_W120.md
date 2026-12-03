# W120 — Test the Kalevala’s chest and bone-lock bookends (Codex worker, GPT‑6.2 Sol, 2026-12-03 15:03:03–15:23:08 UTC)

## Result

The six fixed Kalevala lines fit **0 of 9** Eye bodies at the two canonical endpoints under a single injective syllable chart.
The 16 intact practice sheets and all 16 displaced-ending controls gave the expected results. All 399 length-matched verse pairs also scored zero on the Eyes, giving an inclusive joint tail of 1.000.
An independent replay matched all 1,036 raw trigrams. Disjoint contradiction pairs show that each body would require at least 11–15 changed endpoint cells for an injective fit.
This closes the exact chest and bone-lock placement in the tested edition. The remaining cipher and source are unresolved.

## Test as fixed before running

Fixed 2026-12-03T15:06:10Z, before opening either derived glyph file. [F2253-10](../gather/GATHER_2253.md#information) and its [source check](../check/CHECK_2253.md) identify these passages in the 1849 Finnish edition. Use the complete chest line in runo I and its next two lines, and the complete bone-lock line in runo L and its next two lines, from `data/reference_texts/kalevala_finnish_pg7000.txt`. The passages are near the poem's two ends and have independent textual anchors. Both sit inside their runos.

| Source lines, one-based | Hand transcription, with hyphens within words |
| --- | --- |
| 184–186 | `au-kai-sen sa-nai-sen ar-kun` / `vir-si-lip-pa-han vi-ri-tän` / `ke-rit-te-len pään ke-räl-tä` |
| 23116–23118 | `luis-ten luk-ko-jen si-säl-le` / `jost ei pää-se päi-vi-nän-sä` / `sel-vi-ä si-nä i-kä-nä` |

Read UTF-8 with optional BOM. Use NFC, lowercase, and NFC again, keeping `ä` and `ö`. Spaces and punctuation between written words delimit them. Drop apostrophe marks while preserving the original spaces between words, so `jost' ei` gives `jost` and `ei` and an apostrophe inside a written word introduces no split. Other punctuation emits no tokens. Syllabify each word independently. The independent rule route finds short vowels, identical doubled vowels and the 18 standard diphthongs, with `ie`, `uo` and `yö` limited to a word's initial syllable. Take recognized two-vowel nuclei greedily from left to right and split other adjoining vowels. Between nuclei, the last consonant starts the next syllable and earlier consonants close the previous one. Require agreement with the hand transcription for every word on all six complete lines. Use the same rule for all verse controls. [Kielitoimiston ohjepankki, Tavutus](https://kielitoimistonohjepankki.fi/ohje/tavutus-yleisperiaatteet/)

Use the first and last 24 cells of each canonical body in E1,W1,E2,W2,E3,W3,E4,W4,E5 order, dropping raw index 0 from each message. Each of the six eight-syllable lines retains its declared boundary. Emit one glyph per syllable and no line-end token. Use the canonical orientation digits and forward order, with no offsets, reversal, or trimming. Require at least three closing occurrences of opening-defined syllables. Compare equality partitions. Each pair of syllables has to be equal exactly when the corresponding glyphs are equal. This decides the existence of an injection without estimating an Eye key. Tabulate within-opening, within-closing, and cross-span violations in both directions. The score is the largest group of distinct full bodies passing both spans under the very same chart. For fixed source tokens these bodies must have identical 48-glyph bookend tuples. Also report each body's fit individually.

Before opening Eyes, generate 16 paired synthetic sheets at the published nine body lengths using `random.Random(120031)`. Each sheet uses a fresh random shared 83-label injection for the quoted syllables, one literal copy of each bookend per body, and random interior glyphs with adjacent repeats disallowed. Its matched negative moves the ending inward by 1, 2, 4 or 8 cells, four sheets per displacement, by moving that many cells immediately before the ending to the end of the body. The correct shifted span must replay under the supplied chart and both versions must respect the no-double guard. Require all 16 supplied-chart sheets to pass in all nine bodies and all 16 displaced sheets to have joint score below two. Confirm the direct chart, the equality-signature checker and the pairwise checker agree where applicable.

Build the verse comparison set before reading Eyes. Enumerate triples of consecutive printed verse lines without crossing a blank line or runo heading, with the exact frozen counts `(8,8,8)` for each side. Deduplicate identical ordered triples of syllable lines by first occurrence and exclude source triples overlapping either named passage. Using `random.Random(1200399)`, draw two different triple indices uniformly, sort into source order, and accept a pair only if its spans do not overlap and at least three closing positions reuse opening syllables. Keep 399 different accepted pairs, with a ceiling of 1,000,000 proposals. Evaluate all pairs using exactly the target score on the same nine bodies. The joint inclusive tail is `(1 + number of controls at or above the target score) / 400`. The menu is one named pair plus 399 matched comparison pairs across nine fixed endpoints, or 3,600 paired-span tests. This is a conditional text reference for a selected literary motif. The Eyes and corpus lines remain dependent within that reference.

SIGNAL requires a joint score of at least two nonidentical bodies and an inclusive tail of at most .05. Zero individual fits gives NOTHING for this exact placement and unit model. A surviving individual fit that misses the joint rule is UNCLEAR. Disagreement in the syllabifications, a short comparison bank, failed required practice controls, or a failed independent position or scoring replay gives UNCLEAR. The independent replay rebuilds every raw index from the canonical CSV digits and the physical orientation rows in the JSON, then tests all 48 positions against every other position and independently aggregates the joint statistic.

Targeted searches of `notes/IDEAS.md` and `data/research-map.json` found stationary character trials, a capped variable-unit whole-body search, literal and autokey trials with the H6 table, generic end-anchored matching, and earlier literal line-start screens. W120 adds a joint endpoint test of these six fixed lines under a syllable chart. [Stationary character screen](../HOMOPHONIC_KALEVALA_SCREEN.md) · [H6 syllable table](../H6_SYLLABLE_PREFLIGHT.md) · [Generic end-anchored test](../ENDFIELD2_20261126.md) · [Earlier line-start overlap](../check/CHECK_2253.md)

The named inputs are the queue, rules, research brief, data conventions, ledger and map, the source/check and method notes above, the local edition, and these exact corpus paths: `data/derived/messages.json` and `data/derived/trigrams.csv`. Only this note, `scripts/work/W120/`, and `results/work/W120/` are written. `scripts/corpus.py` documents the canonical extraction and supplies a read-only loader. Its command-line normalization writes derived inputs.

Framing clarification at 2026-12-03T15:10:33Z. The shared framing convention removes raw index 0 from every message. The nine values at that position are `50,80,36,76,63,34,27,77,33`. The common 66 is at raw index 1, the first body position. The first attempt stopped on a misplaced assertion that expected 66 at raw index 0, before slicing or scoring any endpoint. Both scripts now assert the published common value at raw index 1. The source bank and all fit rules were fixed before this correction. The first preparation receipt had SHA-256 `d5f7f10afbadfc6f5f869ad2a07058113c3103db0b08e13f09295f7858eee4c5`. [Existing framing implementation](../../scripts/fs1833_frame.py)

### Follow-up 1 — Charts that reset or allow homophones

Fixed 2026-12-03T15:13:40Z, after the main result and before running these diagnostics. Keep the same six lines and raw endpoint cells. Grade the two remaining one-way equality rules separately. A deterministic syllable-to-glyph chart requires repeated syllables to retain their glyph, with mergers allowed. A deterministic glyph-to-syllable chart requires repeated glyphs to retain their syllable, with homophones allowed. Count fits for each line, each span, and both spans. The line-wise model permits every line of every panel to use its own chart. For each direction independently, compute the minimum number of erased cells to make each eight-cell line consistent. Within each equal-input group, subtract the count of its modal output from the group size, then sum. Independently enumerate position subsets on the eight cells to certify these counts without choosing a chart. The paired-span bound with independent lines is the sum of the six line minima.

Use `random.Random(120041)` for 16 fresh nine-body synthetic sheets in each of four arms: reassign one opening-defined syllable throughout the closing to a spare glyph, merge one closing-only syllable onto the glyph of one opening-only syllable, give one occurrence of an internally repeated syllable its own spare glyph, or give each panel an independent valid chart. The first two arms must both pass line and separate-span injection, then fail opposite directions of the cross-span test. The third must fail the forward direction in the affected line, pass the inverse direction, and require exactly one line erasure. The fourth must fit each body individually and have a joint score of one. Require all 64 sheets to give these results before running the diagnostic on the already replayed Eye cells. One conflicting pair in any line rules out a chart for that direction in that body. Report the exact survivor bodies and erasure counts without changing W120's score or tail.

### Follow-up 2 — Audit what the comparison can distinguish

Fixed 2026-12-03T15:15:57Z, after the primary result and before measuring this census. Independently parse the same edition with regex vowel nuclei, split at consonant onsets, replay eligibility and all 399 accepted control draws, and require exact equality to the frozen bank. Then keep every physical placement of a consecutive `(8,8,8)` verse triple in the edition, including the named source lines. On text only, find triples with exactly the target opening or closing repeat pattern, compare every forward nonoverlapping pair of these triples with at least three reused closing occurrences, and count exact aliases of the full target equality pattern. Verify the joint condition by building forward and reverse correspondences between the two supplied Finnish token sequences. Count both distinct spellings and physical placements. The named pair must pass. Exhaust the eligible comparisons. One pair of distinct token sequences sharing the full pattern establishes a source ambiguity under these assumptions. The source-only census is an identifiability diagnostic and adds no Eye trials.

On the existing endpoint receipt, check the exact ceiling on the joint score for any fixed wording under one shared chart, which is the multiplicity of the largest group of identical 48-glyph endpoint tuples. Compare it to the largest such group at the closing alone. Independently compare every one of the 36 body pairs and retain a specific final-span mismatch when two closings differ. If the ceiling is below two, no source text can reach W120's joint threshold in these cells under a chart shared across supporting bodies. This gives context to the calibration and leaves the individual per-body fit tests intact. The census uses no additional glyph positions or fitted charts.

### Follow-up 3 — Lower bound under endpoint substitutions

Fixed 2026-12-03T15:18:48Z, after the primary result and before running this check. On each fixed 48-cell pair, join any two positions whose equality differs between syllables and glyphs. Each such pair requires a substitution at one of its two positions before an injection becomes possible, whether the correction is a glyph or a syllable. Find and independently verify a largest set of vertex-disjoint contradiction pairs. Its size is a certified lower bound on corrections in that body. Compute the matching over the finite position graph, with a 24-vertex cap per connected component. A cap leaves its optimum UNKNOWN and allows a verified nonmaximum lower bound. This diagnostic keeps the number and order of token slots fixed and never selects a substitution table or proposes corrected text.

Before grading the fixed endpoint receipt, exhaust all 1,099 undirected graphs on one to five labeled vertices and compare to enumeration of all edge subsets. Use `random.Random(120043)` for eight synthetic charts per edit count from zero to eight, replacing one label in each of that many disjoint pairs of singleton syllables to plant exactly that many disjoint collisions. Require the exact count on all 72 cases. Also grade 16 uniformly positioned independent sets of same-count substitutions per positive edit count, with uniformly sampled new labels among the other 82. The bound must never exceed the number of substituted cells, including cases where chart relabeling absorbs some changes. Report the full per-body bounds and example verified pairs without using the result as a new signal rule.

## What was run

Used the installed Python 3.9.6 standard library, one process at a time. Run the following commands from the repository root. Preparation recreates identical source and control contents. Its new receipt timestamp changes its hash. The specific receipt used for the Eye score has SHA-256 `ad946ccc4e97adc286a5a29e5b1f273eec755612c87b7daabf2c50d81e0cda3d`.

```sh
python3 -B scripts/work/W120/screen.py prepare
w120_menu_sha=$(shasum -a 256 results/work/W120/frozen_menu.json | cut -d ' ' -f1)
python3 -B scripts/work/W120/screen.py evaluate --menu-sha256 "$w120_menu_sha"
python3 -B scripts/work/W120/replay.py
python3 -B scripts/work/W120/relaxed_charts.py
python3 -B scripts/work/W120/source_audit.py
python3 -B scripts/work/W120/error_bound.py
```

| Stage | UTC receipt time on December 3 | Script elapsed seconds | Count |
| --- | --- | ---: | --- |
| Source and practice, before opening Eyes | 15:10:03 | 1.167 | Six target lines, 399 verse pairs, 16 intact plus 16 displaced sheets |
| Framing assertion corrected and preflight recreated | 15:11:01 | 1.166 | Identical source, controls and practice contents, as checked by a separate content hash |
| Eye evaluation | 15:11:05 | 0.097 | 9 target evaluations and 3,591 comparison evaluations |
| Independent Eye replay | 15:11:05 | 0.139 | 3,108 orientation digits, 1,036 trigrams, 432 target cells and every comparison grade |
| Relaxed charts | 15:15:29 | 1.076 | 64 nine-body synthetic sheets and 108 exhaustive directional eight-cell checks on Eye lines |
| Source-bank and support-ceiling audit | 15:17:39 | 1.475 | 22,795 printed verse lines, 399 control draws and 36 body pairs |
| Substitution lower bounds | 15:20:02 | 0.266 | 1,099 exhaustive tiny graphs, 200 synthetic corruptions and 9 Eye witness sets |

## Results

Both syllabifications agree word by word. The 48 positions have 41 distinct spelled syllables. At the closing, `si` and `vi` each repeat twice from the opening, giving four reuse positions. The 399 control pairs came from 700 proposals over 17,959 distinct matched verse triples. All 144 intact plant bodies replayed through their supplied charts. All 144 displaced endings replayed at their planted shifted positions, and none fit at the canonical endpoint. The 399 same-edition comparison pairs and the named pair all scored zero and yielded zero individual Eye fits. The inclusive numerator is 400 of 400, with ties included. [Frozen source and practice](../../results/work/W120/frozen_menu.json) · [Eye scores](../../results/work/W120/eye_screen.json)

The three numbers in each contradiction column count pairs within the opening, within the closing, and across the spans, in that order. The last column counts independently checkable, position-disjoint contradictions for the original injective model.

| Eye body | Same syllable, different glyph | Different syllable, same glyph | Required substitutions, at least |
| --- | --- | --- | ---: |
| E1 | 2 / 3 / 4 | 4 / 1 / 5 | 11 |
| W1 | 2 / 3 / 4 | 4 / 6 / 8 | 14 |
| E2 | 2 / 2 / 4 | 4 / 3 / 4 | 15 |
| W2 | 2 / 3 / 4 | 3 / 1 / 8 | 14 |
| E3 | 2 / 3 / 4 | 6 / 2 / 3 | 13 |
| W3 | 2 / 3 / 4 | 3 / 2 / 10 | 12 |
| E4 | 2 / 3 / 4 | 2 / 0 / 7 | 12 |
| W4 | 2 / 3 / 4 | 3 / 3 / 10 | 13 |
| E5 | 2 / 3 / 4 | 3 / 3 / 7 | 14 |

For example, the `sen` in `aukaisen` and `sanaisen` is at E1 raw indices 3 and 6, zero-based. The physical triples are `143` and `300` in base five, giving labels 48 and 75 for the same syllable. The archived replay gives a coordinate witness for every nonzero contradiction cell. All 48 target cells per body were inspected by the check, and there was no selected plaintext to read. [Independent position and equality replay](../../results/work/W120/eye_replay.json)

**Follow-up 1.** All four calibration arms passed 16/16 sheets. Every Eye body has one forward contradiction each on lines 1, 3 and 6 (`sen`, `ke`, `nä`), so different charts for all six lines still require exactly three erasures in the forward direction. The inverse direction passes for E4's closing by itself and for zero complete openings. If each line gets its own homophonic decoder, E1, W1, E2 and E4 have no inverse contradiction across the six separate lines. That relaxation establishes line-wise consistency for four bodies. [One-way checks and per-line witnesses](../../results/work/W120/relaxed_charts.json)

**Follow-up 2.** The independent source parser reproduced all 2,394 control line placements. Of 18,200 physical `(8,8,8)` triples, the target opening and closing patterns each occur once under the frozen parser. The named pair is the only pair with its full equality pattern in this edition under the frozen conditions. On the Eyes, the final glyphs are all different, with at least 22 mismatches out of 24 closing positions in every body pair. The joint score is therefore capped at one for every fixed wording encoded under a chart shared across supporting bodies. The joint tail is descriptive in this geometry. The individual contradictions provide the rejection even if each body is allowed its own chart. [Corpus and endpoint ceiling audit](../../results/work/W120/source_audit.json)

**Follow-up 3.** All 1,099 tiny graphs agreed with exhaustive edge-subset enumeration. The witness bound equaled the number of planted substitutions in all 72 targeted cases and in 24 of 128 random cases. It never exceeded the true edit count. The largest Eye conflict component had eight positions, so every matching completed within the cap. Each disjoint pair requires a correction at one of its positions. The matching size is a lower bound because resolving those pairs can leave other contradictions. [Substitution certificates](../../results/work/W120/error_bound.json)

## Limits

The screen concerns the two named three-line spans in the local 1849 Finnish edition, at these exact canonical endpoints with one syllable per glyph. The source reference conditions on the declared modern spelling-based syllabification. The recitation of dialectal or archaic spellings remains uncertain. The robustness bound covers substitutions in fixed slots. Insertions, deletions, other passages or placements, and context-dependent encoding remain open. No fitted unknown-key recovery was attempted and no recovery-gate credit applies.

## Next

This item ended before the hour because the primary endpoint menu and all three follow-ups finished exhaustively, with complete position witnesses. More samples at the same endpoints cannot raise the joint-score ceiling, and the per-line contradictions and correction bounds cover the fixed-chart relaxations. Revisiting the motif would require independent evidence for a different placement or encoding premise.

WORK_SUMMARY id=W120 verdict=NOTHING readable=no gate=none eye_data=yes minutes=20
