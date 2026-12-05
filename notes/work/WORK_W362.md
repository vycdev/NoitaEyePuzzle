# W362 — Replay the first-trigram diamond extraction (Codex worker, GPT-6.2 Sol, 2026-12-05T03:54:10Z–2026-12-05T04:05:14Z UTC)

## Result

The frozen first-trigram rule produced three fourth-eye digits across nine panels, yielding `12` in E3 and `4` in W4.
E3 supplied the sole within-panel pair, and its digits differed. Both adjusted upper tails were 1.
The geometry provides too few repeated anchors on either side for the bilateral prediction to pass. Even a matching East pair would have an exact adjusted tail of .391.
The published sequences have 21 digits. Six of their rows exceed the count of later canonical matches even when both triangle orientations are counted.
The result closes the declared extraction on these saved panels. The post's physical selection and the puzzle plaintext remain unresolved.

## Test as fixed before running

Protocol recorded at 2026-12-05T03:54:56Z before opening the two derived Eye files or extracting anchors. The single local rule comes from W362. The targeted ledger entry I2140-2 records a gathered idea, and the research map has no result for this specific selection. Capybar's all-cell mapping and the S2140-81 fixed diamond audit use a different input and readout. W011 independently confirmed that the repository's `up` has the tip below its base, and that both physical orientations use canonical values 0–82. [Gather 2140](../gather/GATHER_2140.md) · [Check 2140](../check/CHECK_2140.md) · [W011](WORK_W011.md) · [Gather 2133](../gather/GATHER_2133.md)

- Use the saved canonical trigrams and real physical points in `data/derived/messages.json`, with `data/derived/trigrams.csv` for the canonical values and alignment cross-check. The indicator is the canonical value at raw trigram index 0 of each panel, before frame stripping or any transformation. Only later down-tip trigrams are eligible. Down-tip means two base points on the even top row and the centered tip below them. Its canonical order is top-left, top-right, bottom-tip.
- With the saved honeycomb coordinate `x2 = 2*col + row%2`, take the real point with the greatest row index strictly less than the triangle's top row, at the tip's exact `x2`. Skip anchors without such a point in every arm. Row-pair 0 has no such predecessor. The main extractor uses saved trigram membership and points. Independent replay rebuilds every triangle by weaving the saved rows into physical triples, then scans rows upward for the point.
- Append digits in native row-pair order and increasing tip `x2`. Keep E1,W1,E2,W2,E3,W3,E4,W4,E5 and all empty strings. The display transposes each side's panel strings in ascending panel number, with a visible dot for end padding only. Dots do not enter the test. A source comparison will record explicit published sequences and named conventions separately. If a sequence appears in the public thread, transcribe it in posted order and compare its full available contents with the fixed row and column displays and replay the posted geometry when specified. No source discrepancy adds an Eye setting. An underspecified or unavailable sequence remains unverified. Unicode or other transforms are not part of this test.
- Use the sum of equal-digit unordered pairs within each panel, `sum_d C(n_d,2)`, pooled separately by side. Keep comparisons within a panel even when the display puts the panels side by side. Each of 999 draws samples, independently per panel and row pair, the observed number of anchors uniformly without replacement from all real eligible down-tip locations in that stratum. The eligible set can include observed anchors. Use Python `random.Random(362)` and canonical panel and row-pair iteration. Count ties in the upper tail `(1 + # null >= observed) / 1000`. The menu is one extraction and two side scores, with Bonferroni-adjusted upper tails `min(1,2p)`. No pooling across sides.
- Grade SIGNAL only if both sides have at least two panels with at least two valid indicator anchors, and both adjusted tails are at most .05. A geometry failure closes the bilateral prediction under the frozen interpretation and requires exact counts before and after the geometry filter, including the number of panels and the number of possible within-panel pairs. A tail failure with sufficient support closes only the stated concentration prediction. Failed controls or disagreement in the replay blocks grading.
- Control strip, with rows top to bottom `231000 / 100420 / 230230 / 100100`. The first trigram is 231 base 5. The two later matched down-tips in pair 1 sit at `x2=1,7` and take row 1 values `1,4`, giving `14`. A one-cell right shift of the lookup axis (one glyph-column spacing, `x2 + 2`) takes actual values `0,2` and fails the exact planted output. The first matching down-tip has no predecessor. Both implementations must pass these checks before Eye scoring.

### Follow-up 1 — Exact row-pair nulls and attainable score

Fixed at 2026-12-05T03:58:29Z, after the main extraction and before computing the exact histograms. Keep the same side statistic and observed per-stratum counts. Count all draws with equal weight by enumerating physical anchor subsets within each active stratum and convolving the panel digit-count vectors and side collision totals. Apply this to both the original pool and a second null that removes every selected indicator anchor, with the same exposure and sample sizes. If a disjoint stratum lacks enough anchors, report that control as infeasible. Independently enumerate the small full product of active row-pair subsets on these data and require identical integer supports and multiplicities. Report the exact inclusive upper tails at the observed score and at the highest attainable score, with the same two-side adjustment. The best attainable score and its tail diagnose the conditional test's resolution. They do not change the original rule or pool.

### Follow-up 2 — Audit the source mismatch and the geometry ceiling

Fixed at 2026-12-05T03:58:29Z, before running the comparisons. Pair the source's four West rows and five East rows, including its initial East empty, with ascending panel numbers on each side. Transcribe the full published rows and independently check the row-to-column arithmetic against the explicitly reported code points. Compare lengths and every position of the posted rows against the row-based reconstruction, retaining both sides of any mismatch. Count the maximum output length for any choice of one fourth eye per later matching canonical trigram, first with all orientations, then with the frozen down-tip geometry, then with real predecessors. A published row above the all-orientation bound cannot come from that site's saved canonical equality predicate even if its fourth-eye rule changes. Inspect the posted geometry for reproducible coordinates if available. A source comparison is a provenance audit and adds no settings to the Eye test.

### Follow-up 3 — Calibrate the frozen decision on physical plants

Fixed at 2026-12-05T04:01:42Z before generating the synthetic grids. For each of nine panels make a 15-column, four-pair grid with raw marker 231 at index zero and one later down-tip match in each of pairs 1 and 3. Let `i` be the zero-based natural panel index. Use down-tip slots `i % 5` and `(i + 2) % 5`, respectively. At the five corresponding fourth-eye columns in rows 1 and 5 put one of each pupil digit. Keep row 1 in order `10234` to preserve marker 231, and rotate row 5's order until the two selected pupils match. In a paired negative swap the row 5 pupil at the selected slot with the next slot cyclically, preserving both active pools, the anchor identities, and all sample sizes. The frozen two-side test must call the positive and leave the negative below its decision rule. Independent replay must recover every expected pupil and confirm that exactly five of 25 possible draws per panel match. Also use a 9/3/12-column strip with marker 231 at pair 0 slot 0 and pair 2 slots 2 and 3. Its expected fourth at row 1, `x2=13`, is 4 beyond a missing immediate predecessor. The match at `x2=19` has no real predecessor and must stay absent. This tests that the implementation distinguishes a farther real point from padding.

## What was run

- Ran [extract.py](../../scripts/work/W362/extract.py) and [replay.py](../../scripts/work/W362/replay.py) with `python3 -B` (Python 3.9.6) at 2026-12-05T03:57:44Z. They took 0.33 and 0.15 seconds wall time. Both passed the four-row plant before opening the Eye input. The first implementation reuses the read-only row-weave helper in `scripts/corpus.py`. The replay reconstructs the physical points independently from the saved row arrays, verifies all 3,108 points and 1,036 CSV trigrams, and checks all 520 down-tip lookups and all three selected fourth eyes. The primary protocol text from immediately after its heading through the blank line before Follow-up 1 has SHA-256 `7e3db71f62f3fd66cd9918817ef61b6a26d23501112183531aa708f87bebea72`. [Full extraction, null draws and input hashes](../../results/work/W362/extraction.json) · [Independent replay](../../results/work/W362/replay.json)
- Ran [exact_nulls.py](../../scripts/work/W362/exact_nulls.py) and [source_audit.py](../../scripts/work/W362/source_audit.py) at 2026-12-05T04:00:59Z in 0.21 and 0.16 seconds, respectively. The exact null used both stratified convolution and a direct enumeration from independently reconstructed vertices. The source audit used the public Bluesky `app.bsky.feed.getPostThread` endpoint at depth 4 and parent height 0 for each of the two named posts, plus the 7,213-byte S2140-81 audit. The public text snapshots are local under `generated/work_W362/`. The source receipt pins the bytes and post identifiers. [Exact nulls](../../results/work/W362/exact_nulls.json) · [Source audit](../../results/work/W362/source_audit.json)
- Ran [plants.py](../../scripts/work/W362/plants.py) at 2026-12-05T04:02:48Z in 1.21 seconds. The paired test used 18 synthetic panels and 720 canonical triangles in total. The separate ragged strip used 16 triangles. Each synthetic packet used the same 999 draws per side and the same two-test adjustment. [Physical controls](../../results/work/W362/plants.json)
- All five receipts regenerated byte for byte. They total 337,416 bytes, with a largest file of 282,344 bytes.

## Results

Raw index-zero canonical values differ across panels. The values in the table are the raw base-5-derived integers. `ε` denotes a complete empty string. The candidate counts exclude raw index zero.

| Panel | Raw 0 | All later equal | Down-tip equal | Valid equal | All valid down-tips | Frozen string | Published string |
|---|---:|---:|---:|---:|---:|---|---|
| E1 | 50 | 0 | 0 | 0 | 37 | ε | ε |
| W1 | 80 | 0 | 0 | 0 | 39 | ε | `04` |
| E2 | 36 | 0 | 0 | 0 | 46 | ε | `32` |
| W2 | 76 | 1 | 0 | 0 | 38 | ε | `20` |
| E3 | 63 | 3 | 2 | 2 | 56 | `12` | `44132` |
| W3 | 34 | 2 | 1 | 0 | 49 | ε | `04` |
| E4 | 27 | 0 | 0 | 0 | 47 | ε | `301` |
| W4 | 77 | 1 | 1 | 1 | 47 | `4` | `324` |
| E5 | 33 | 2 | 0 | 0 | 44 | ε | `24` |

Five of nine later equal occurrences were up-tip. The remaining four were down-tip, and W3 index 18 lacked a preceding point because it lies in row pair 0. All 117 down-tips with missing fourth eyes were in pair 0, including the nine indicators. All 403 valid down-tips use the immediately preceding row.

| Panel | Anchor index | Row pair | Fourth row | Fourth x2 | Pupil |
|---|---:|---:|---:|---:|---:|
| E3 | 70 | 2 | 3 | 55 | 1 |
| E3 | 110 | 4 | 7 | 19 | 2 |
| W4 | 86 | 3 | 5 | 25 | 4 |

Rows, pairs and indices are zero-based. The complete frozen column display is East `..1..`, `..2..` and West `...4`. Each dot fills the tail of an empty or shorter panel string.

| Side | Panels with at least two valid matches | Possible pairs | Observed equal pairs | Null score 0 | Null score 1 | Adjusted upper tail |
|---|---:|---:|---:|---:|---:|---:|
| East | 1 of 5 | 1 | 0 | 799 | 200 | 1 |
| West | 0 of 4 | 0 | 0 | 999 | 0 | 1 |

The exact primary pool has 13 candidates in each of the three active row pairs. East has 33 equal-digit draws out of 169, so a score of 1 would give adjusted tail `66/169 = .39053`. Removing the actual anchors leaves 29 equal pairs in 144 draws and adjusted tail `29/72 = .40278` at that same best score. Every draw scores zero on West, including all 13 primary and 12 disjoint draws. Both exact routes give observed adjusted tails of 1. Even with both orientations and a fourth eye granted to every later canonical match, West could supply only one panel with a pair, W3.

The simple strip gave `14` at the two intended axes and `02` after the one-cell shift. The paired concentration plant produced five East and four West equalities with adjusted tails .004 and .006. Its same-exposure negative scored zero on both sides with adjusted tails of 1. Both independent extractions recovered the 18 planted and 18 negative pupils. In the ragged strip, the row 1 point at `x2=13` was recovered across the gap and the anchor at `x2=19` was excluded.

### Published sequence replay

The directional and numeric rows in the public replies agree with each other. The full West display from the posted rows is `0203`, `4042`, `...4`. With the post's zero padding this gives U+0203, U+4042 and U+0004. U+0004 is END OF TRANSMISSION. The reply described it as end of text. The full East display, retaining E1's empty string, is `.3432`, `.2404`, `..11.`, `..3..`, `..2..`. The same zero-fill arithmetic gives U+3432, U+2404, U+0110, U+0300 and U+0200. U+2404 is SYMBOL FOR END OF TRANSMISSION and is absent from the reply's gloss. No alternate padding or language interpretation was scored on the Eyes. [West reply](https://bsky.app/profile/quiznos.bsky.social/post/3mqpcczwexs2k) · [East rows](https://bsky.app/profile/quiznos.bsky.social/post/3mqpcczwgwc2k) · [East column interpretation](https://bsky.app/profile/quiznos.bsky.social/post/3mqpcczwju22k)

Only the empty E1 row matches the local replay. Six posted rows exceed their all-orientation canonical anchor ceilings, W1, E2, W2, E3, E4 and W4. The posted W3 and E5 lengths fit the looser ceiling, but neither supplies a valid down-tip fourth eye under the frozen rule. The post's two diagrams had empty alt fields and the browser returned no image view, so their annotations could not be tied to saved coordinates. This audits the posted rows and arithmetic and leaves the post's physical extraction unresolved. The local digits and the full published symbol sequences were inspected. They supplied no sustained English or Finnish. [Original public thread](https://bsky.app/profile/quiznos.bsky.social/post/3mqpccyztv22k) · [Language follow-up](https://bsky.app/profile/quiznos.bsky.social/post/3mqpozgxk722k)

## Limits

The negative applies to exact equality of the initial canonical trigram on later saved down-tip triangles, the specified fourth eye and within-panel concentration. Same-count nulls condition on anchor locations at the row-pair level and therefore address the emitted digits. Support failure comes from the independently replayed anchor counts. A consistent bijective renaming of the down-tip values preserves these equalities and cannot enlarge the anchor set.

The tested packets used a literal structural selector with menu size two. There was no Eye key fit or language recovery gate. The source diagrams remain an unresolved dependency for attributing the discrepancy to a particular physical convention. Once the all-orientation count bound and exact score resolution were established, more draws, a new scorer, or a wider fourth-eye search within the same canonical selector could not repair the missing West support. A different selector would need its own specified test.

## Next

- With a legible public diagram or an explicit anchor list, trace the posted locations to the saved rows and identify where the public selection diverges. About 20 minutes.

WORK_SUMMARY id=W362 verdict=NOTHING readable=no gate=none eye_data=yes minutes=11
