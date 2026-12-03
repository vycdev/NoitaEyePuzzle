# W014 — Replay the documented three-rank letter template (Codex worker, GPT-6.2 Sol, 2026-12-03 08:24:23–08:31:17 UTC)

## Result

I tested the three documented Latin salutations and their paired petitions in the nine Eye bodies.
None of the six strings matched even one Eye field at its allowed positions.
All ten planted layouts recovered their injected assignments, and all five wrong petition orders yielded zero pairs on both the plants and the Eyes.
The result rules out this literal source at these placements under a one-to-one letter–glyph map. Other register forms and mappings remain open.

## Test as fixed before running

Fixed at 2026-12-03T08:26:41Z before loading the Eye CSV or generating controls. The input is [F2266-54](../gather/GATHER_2266.md#L771) in `notes/gather/GATHER_2266.md`, as checked in `notes/check/CHECK_2266.md`, and the canonical `data/derived/trigrams.csv`. No source substitutions or text additions. NFC-normalize, uppercase, and keep only A–Z, without truncation. Rank 1 is the cardinals, rank 2 is the priest, and rank 3 is the citizen. Use these pairs in order.

| Rank | Salutation | Petition |
| --- | --- | --- |
| 1 | Reverendissime in Christo pater et domine | paternitatem vestram humili supplicatione rogamus |
| 2 | Venerabilis pater, amice karissime | affectuosissime deprecamur |
| 3 | Vir optime, civis dilecte | prudentiam vestram cordialiter deprecamur |

Use the natural E1, W1, E2, W2, E3, W3, E4, W4, E5 order. Drop only raw glyph index 0 from each panel as specified by the queue. Body cell 0 is glyph 66. Test zero-based salutation starts 2, 5, 9, 20 and 24, crossed with petition ends at body end or 8 cells before it. Ends are exclusive. Both spans must fit in full. An overlap, if present, must satisfy both literal constraints at every common cell.

For each fixed placement and each body, check all three ranks. Use exactly the same rank for both fields of a body. Concatenate the complete salutation and petition equations. A repeated letter must always name the same glyph, and distinct letters must name distinct glyphs. Require the same bijection on the observed symbols for both fields of each of at least two distinct ranks in different bodies. Testing pairs is exhaustive for the “at least two” rule since any larger witness contains a pair. This yields 10 placement rules, 270 body/rank assignments and 2,160 candidate distinct-body, distinct-rank pairs per petition order. Retain the single-field checks as diagnostics.

First run ten literal-substitution plants, one nine-body packet of length 128 per placement. The ranks repeat 1, 2, 3 three times in body order. Each plant uses one seeded injective A–Z map into 0–82 and filler drawn from unused labels. Require all nine injected assignments and all 27 injected distinct-rank pair witnesses at each plant's true placement, with exact forward replay. Run two negative unit controls at start 2 and tail gap 0 with the same rank schedule. One gives salutations and petitions disjoint maps and must retain the individual fields at the planted slots but no pair anywhere. The other gives every rank a different disjoint map and must retain all nine true local assignments but no distinct-rank pair anywhere. Independently recount equation consistency on the planted and Eye trials using distinct letter/glyph pair counts.

Run all five other global petition-to-rank orders on the plants and the Eyes using the same full placement and rank menu. Require zero compatible pairs on the ten positive packets' wrong orders. On the Eye packet, also run 199 source-side field-histogram shuffles. Shuffle positions independently within each of the six normalized source strings once per replicate. Preserve all six lengths and histograms, preserve the full unshuffled Eye packet and its dependencies, and reuse each shuffled string at every applicable menu entry. The seed is 20261203014 for a single Python random stream. Draw in start-major, tail-gap-minor order for the ten plants, then the split-field and split-rank controls, then the null replicates. Within a plant draw its map or maps first, then filler in body and cell order. Within a null draw shuffle salutation then petition for each rank in order.

The statistic is the maximum compatible-pair count across the 10 shared placement rules. Report the upper, tie-inclusive plus-one fraction over the 199 shuffles. Grade zero compatible pairs as NOTHING for this source and framing after control checks pass. For a structural SIGNAL require at least one pair, exact re-encryption of its covered positions and independent replay, an upper-tail fraction of at most .05, and a strictly larger statistic than every wrong petition order. An exact pair that falls short of that bar, or a failed control, is UNCLEAR. The Latin strings are supplied cribs. They never count as a readable Eye decode. If credible readable text appears, stop widening and verify it independently with exact re-encryption.

Targeted searches of `notes/IDEAS.md` and `data/research-map.json` found no earlier test of this documented pairing. I2261-5 and [FORKLANG1881](../FORKLANG_20261127.md) concern opening shapes. [FORMULAIC_FORMS](../FORMULAIC_FORMS_20261102.md) compares repeat maps and [FIELDSHIFT1883](../FIELDSHIFT_20261127.md) tests the ordering of repeated windows. Here the two fields and their rank association come from one named source, and one literal map must survive both fields and different bodies. The scan will reuse the first-occurrence equality signature in `scripts/tier1_numeric_isomorphs.py`.

Owned paths are this note, `scripts/work/W014/`, `results/work/W014/` and, if needed, `generated/work_W014/`. The sole experimental input file is `data/derived/trigrams.csv`. The queue, repository rules, research brief, data conventions, source and checker excerpts, and named prior references provide protocol context. The screen does not fit an unknown Eye key.

## What was run

`python3 -B scripts/work/W014/replay_rank_template.py` completed in 8.700 seconds on one process with Python 3.9.6. Controls took 4.610 seconds within that run. It tested 10 planted layouts, 50 wrong-order plant replays, 2 split-map controls, 6 Eye petition orders and 199 field shuffles. There were no caps. The Eye bodies had 98, 102, 117, 101, 136, 123, 118, 119 and 113 cells in natural order, totaling 1,027. The salutation and petition lengths were 36 and 45 for rank 1, 30 and 25 for rank 2, and 21 and 38 for rank 3.

The [390,799-byte receipt](../../results/work/W014/replay.json) records every Eye assignment by body, salutation rank, petition rank and field coordinates, with three compatibility flags per assignment. It also records the controls, seed, input hash and all 199 null maxima by placement.

## Results

**Documented petition order 1, 2, 3.** Each field column lists exact matches for ranks 1, 2 and 3, with nine bodies evaluated per rank. Each row covers 27 individual assignments and 216 candidate pairs.

| Salutation start | Petition tail gap | Salutation hits by rank | Petition hits by rank | Paired fields by rank | Compatible cross-body pairs |
| ---: | ---: | --- | --- | --- | ---: |
| 2 | 0 | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 | 0 |
| 2 | 8 | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 | 0 |
| 5 | 0 | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 | 0 |
| 5 | 8 | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 | 0 |
| 9 | 0 | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 | 0 |
| 9 | 8 | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 | 0 |
| 20 | 0 | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 | 0 |
| 20 | 8 | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 | 0 |
| 24 | 0 | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 | 0 |
| 24 | 8 | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 | 0 |

For example, the rank 1 word `REVERENDISSIME` needs the same glyph for its two E's at E1 body offsets 3 and 5 when the field starts at offset 2. Those cells are glyphs 62 and 75. Across the documented order there were 135 distinct salutation trials and 54 distinct petition trials once repeated uses of each field across placements are counted once. All failed. Ten body/rank assignments had overlapping fields in this order, and each field also failed when checked separately. There was no candidate Eye reading to inspect.

All five wrong orders (132, 213, 231, 312, 321) had zero individual-field matches and zero cross-body pairs on the Eyes. All 199 field shuffles also had a maximum pair count of zero. The documented Eye order tied them all for a plus-one upper-tail fraction of 200/200.

The ten positives recovered 90/90 injected assignments and 270/270 injected rank pairs. All 50 wrong-order plant replays had zero pairs. The split-field plant retained all 18 individual fields at their injected slots but zero joint assignments there. The split-rank plant retained all nine joint assignments there but zero cross-body pairs across the full menu. Forward replay of the supplied fields checked 7,020 planted positions. The independent relation-count check agreed on 16,740 synthetic and 1,620 Eye body/rank assignments and on 133,920 synthetic and 12,960 Eye cross-body candidate pairs.

## Limits

The negative applies to the complete normalized strings at the declared starts and ends, with one glyph per letter and an injective map. Different strings, placements, abbreviated or inflected forms, and homophonic or context-dependent encoders remain open. The shuffle comparison is conditional on the six field histograms and the observed Eye packet. The rest of each body remains outside the test. This screen earned no recovery-gate credit.

## Next

Spend about 60 minutes assembling a small set of independently documented parallel letters to test whether rank predicts reproducible equality patterns in held-out salutations and petitions before proposing any further Eye crib.

WORK_SUMMARY id=W014 verdict=NOTHING readable=no gate=none eye_data=yes minutes=7
