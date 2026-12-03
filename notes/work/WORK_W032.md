# W032 — Test affine predictions against training-matched counterkeys (Codex worker, GPT-6.2 Sol, 2026-12-03 08:59:00–09:05:11 UTC)

## Result

Eight independently seeded affine plants and their counterkeys agreed on all 520 training transitions.
The affine procedure predicted 141 held-out glyphs correctly, including all 133 novel queries it could resolve.
The counterkeys matched 1 of those 133 novel destinations, and all eight cases cleared the prespecified coverage threshold.
This qualifies prediction against uniform training-matched counterkeys on these synthetic packets. Applicability to the Eye Messages remains UNKNOWN.

## Test as fixed before running

Fixed at 2026-12-03T09:01:12Z UTC before generating or grading any W032 plants. W017 used Rune I and rejected all eight independent permutation controls during training. W032 follows its proposed training-matched extension on Rune II. A targeted search for I2145-4, affine quotation prediction, W017/W032 and training-matched counterkeys found the gathered idea and W017, with no prior record of this exact test. [Idea ledger](../IDEAS.md) · [Research map](../../data/research-map.json) · [W017](WORK_W017.md)

- Use the local Crawford English Kalevala, `data/reference_texts/kalevala_english_pg5186.txt` (SHA-256 `e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017`). Find the standalone `RUNE II.` heading and skip the first nonblank line, `WAINAMOINEN’S SOWING.`. Uppercase the verse lines and retain ASCII A–Z. In file order take the first eight eligible starts on consecutive nonblank verse lines with 98 letters remaining before `RUNE III.`. Take 98 letters from each start.
- Reuse W017's closure and prediction over F83 from `scripts/work/W017/affine_quote_moves.py` (SHA-256 `1b5fae747dcc6a90534ef93903bb4b5ac5e012e03041522aad77c1ac53016be5`). For each window in order, draw three consecutive 64-bit seeds with `getrandbits(64)` from `random.Random(20261203032)`. The first seed shuffles glyph labels 0–82 and then draws an initial coordinate uniformly. The second samples distinct slopes without replacement from 1–82 for the sorted quotation alphabet, then draws one uniform offset in 0–82 per letter in the same order. Use `x → a*x+b mod 83` for one transition per letter. Require some slope outside ±1 as in W017, without redrawing.
- Hold out zero-based indices divisible by three, giving 65 training edge occurrences and 33 withheld queries per packet. Scan training edges in trajectory order, source then destination, and supply true coordinates for the first 32 distinct labels. An anchor shortfall supplies no qualifying coverage. Pass only the anchor map and sorted distinct training triples, with no indices, to the W017 closure. Query it with just each withheld letter and source label. A forced glyph prediction requires a determined letter move, source coordinate and destination label. A query is novel if its (letter, source label) never appears in training. Grade forced novel query occurrences and report the unique pair count separately.
- For each packet build one counterkey with the third seed in sorted letter order. In the true chart fix every training source and destination for that letter. Shuffle the ascending list of unused destinations once and assign it to ascending unused sources. Check all 65 training edges exactly and every completed table for bijectivity. Determine whether each completed table is affine in the true chart by checking all 83 cells against the coefficients given by its values at 0 and 1. Keep accidental affine tables in the score and report them. Evaluate every withheld row as a standalone query at its original source. Both arms are graded against the same recorded destinations. Verify the plant independently in the true chart using a glyph lookup built from inverse affine maps, and check its full trajectory and the forced predictions.
- Menu size one. Eight pairs at one field, mask, anchor count and completion per case. SIGNAL requires at least six packets with eight or more forced novel queries, every forced affine glyph prediction correct across the cohort, and at most one counterkey matching every forced novel destination. Count an empty forced set conservatively as all-matching for that last criterion. Insufficient coverage, an invalid control or an unfinished run is UNCLEAR. A complete valid run with sufficient coverage that misses the discrimination rule is NOTHING for this synthetic menu. For context report the exact conditional chance of all novel targets matching for one uniform completion, using the product of reciprocal falling factorials over distinct queried sources per letter. The diagnostic has no decision threshold. One Python process, 300 seconds maximum for the run. Eye data and the owner recovery gate are outside this experiment.

Runner pinned before generation at 2026-12-03T09:02:51Z with SHA-256 `e1fecdb7bc4b3b5a30c941b9f1af4ab84cdc6f48e31dc0d70a3ef1fdc1b2a09e`.

## What was run

Ran `python3 -B scripts/work/W032/affine_counterkeys.py` at 2026-12-03T09:03:05Z with Python 3.9.6. One process scored eight Rune II windows starting at lines 1520–1527. Computation took 0.094 seconds. The receipt contains all 24 derived seeds, charts, trajectories, 156 counterkey tables and 264 withheld rows. It is the only results file and is 311,630 bytes (SHA-256 `2277b9c4742c488c934c9155a7f895d58fec029c9a4313f0387ae5fa7240392a`). [Runner](../../scripts/work/W032/affine_counterkeys.py) · [Receipt](../../results/work/W032/affine_counterkeys.json)

The inverse-lookup replay reproduced all 784 planted transitions. A read-only second check regenerated the quote starts, seeds, chart and key draws, and the unused-destination shuffles. It checked the field equations, anchors, 520 counterkey training matches, all 264 held-out rows and every available predicted coordinate. It also checked the 156 completed tables against an independently enumerated set of all 6,806 affine tables in F83.

## Results

| Start line | Forced glyphs / 33 | Correct affine glyphs | Forced novel queries | Distinct novel pairs | Correct counterkey novel queries |
|---:|---:|---:|---:|---:|---:|
| 1520 | 15 | 15 | 14 | 14 | 0 |
| 1521 | 22 | 22 | 20 | 20 | 0 |
| 1522 | 23 | 23 | 22 | 22 | 0 |
| 1523 | 18 | 18 | 18 | 17 | 0 |
| 1524 | 15 | 15 | 14 | 14 | 0 |
| 1525 | 13 | 13 | 13 | 13 | 1 |
| 1526 | 18 | 18 | 18 | 18 | 0 |
| 1527 | 17 | 17 | 14 | 14 | 0 |
| **Total** | **141 / 264** | **141** | **133** | **132** | **1** |

Coverage was 8/8 at the eight-query threshold. Zero of eight counterkeys matched a packet’s full forced novel set. All 511 distinct training triples across the eight packets matched their respective counterkey, and 0/156 counterkey tables were affine in the true chart. Of the 133 forced novel queries, 130 used slopes outside ±1. The 123 queries without a forced glyph first lacked a move (84), a source coordinate (26), or the destination glyph at a predicted coordinate (13).

I checked the held-out N query at index 3 in the line-1520 window. The previously unseen input glyph 6 is at coordinate 79, and the inferred move `54*x+31 mod 83` maps it to coordinate 64, glyph 18, the recorded destination. The training-matched counterkey maps that same input to coordinate 1, glyph 35. The sole novel counterkey match was the W query at index 93 of the line-1525 window, with glyph 6 as both source and destination.

Conditional on the recorded training and selected queries, one uniform counterkey completion had a per-packet chance of matching every forced novel destination between 3.38 × 10⁻⁴² and 2.62 × 10⁻²⁵. The calculation counts each distinct pair once and uses sampling without replacement within a letter. This is a diagnostic of the declared control law. The decision used the frozen coverage and correctness rule. The English quotations were supplied inputs, so readability was outside the test.

## Limits

The verse windows overlap within one English translation. Each packet supplies the quotation, the queried sources and 32 correct chart coordinates. Counterkey predictions are evaluated one transition at a time at the planted sources. The synthetic trajectories permit self-transitions. Power against near-affine completions, full-trajectory rivals, and unseen charts remains UNKNOWN. This task carries zero owner recovery-gate credit and used zero Eye inputs.

## Next

- Enumerate single swaps of destinations at untrained sources and measure what fraction of these training-matched near-affine counterkeys the forced queries detect. About 20 minutes.

WORK_SUMMARY id=W032 verdict=SIGNAL readable=no gate=none eye_data=no minutes=6
