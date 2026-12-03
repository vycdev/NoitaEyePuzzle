# W001 — Replay the two published Hermetic cribs (Codex worker, GPT-6.2 Sol, 2026-12-03 08:09:28–08:16:26 UTC)

## Result

Neither of the two published excerpts fits its stated Eye window under a one-to-one substitution.
The first repeated `e` in the E4 opening maps to two glyphs, as does the first repeated `t` in the E1 suffix.
Both substitution controls behaved as expected, and all 999 histogram shuffles for each quote tied or beat the observed pair-disagreement count.
The result refutes these two fixed alignments under the stated rule. Other transcriptions, positions and cipher rules remain open.

## Test as fixed before running

Frozen at 2026-12-03T08:14:13Z before opening the Eye corpus. The public text names the E4 opening and E1 end and gives the excerpts below. It provides no numeric coordinates or complete author-verified Mead transcription in the accessible text. The post image was unavailable through the public text view and browser. The historical editions identify the source passages. The 1906 Mead edition uses uppercase `Good`, and the 1893 Waite edition ends the sentence with a period outside the publicly quoted clause. The queue's two fallback strings are the full tested menu, with the supplied case and punctuation. [Queue](IDEA_QUEUE.md#w001--replay-the-two-published-hermetic-cribs) · [Gathered fact F2131-1](../gather/GATHER_2131.md) · [Public claim](https://www.reddit.com/r/noita/comments/1y8q55p/partial_result_on_the_eye_message/) · [Mead, Corpus Hermeticum VI §4](https://original.sacred-texts.com/gno/th2/th213.htm) · [Waite, A Demonstration of Nature, p. 133](https://sacred-texts.com/book/the-hermetic-museum-volume-i/a-demonstration-of-nature)

| Message | Exact input | Fixed alignment |
| --- | --- | --- |
| E4 | `There is no good that can` | First body cell |
| E1 | `Sublime that which is the lowest, and make that which is the highest, the lowest` | Last character at the last body cell |

Read canonical forward values from `data/derived/messages.json` with `scripts/corpus.py`'s read-only loader. Drop raw trigram index 0 only. Body indices, raw indices, normalized quote indices and physical row/column coordinates are zero-based, with half-open windows. Remove ASCII spaces only. The ellipsis introducing the omitted Mead continuation is outside the fallback, as is the Waite source's final period. Keep letters case-sensitive and retain both quoted commas. Each alignment is tested once, with its own local bijection and no shift search.

For each window, compare every unordered pair's equality in the normalized quote and in the glyphs. Visit pairs in increasing right endpoint, then increasing left endpoint. Record both directions of disagreement and the first conflicting pair with indices and glyph coordinates. One conflict refutes that literal crib under the fixed rule. Independently compare first-occurrence signatures using the same fixed slice from `data/derived/trigrams.csv` and cross-check physical positions with `corpus.triangles`.

For each quote, generate a literal substitution plant by assigning sorted distinct characters to integer labels from 1. Its bijection must round-trip exactly. Change the second occurrence of the first character to recur exactly twice, in order of second occurrence, to fresh label 0 for the negative plant. The checker must find exactly one conflicting pair at those two indices. Both a direct pair check and the independent signature check must pass these controls before opening the corpus.

Use one Python `random.Random(20261203001)` stream, drawing one E4 shuffle then one E1 shuffle per replicate. Each of the 999 replicates starts each shuffle from its original normalized quote and compares it to its unchanged window. Check the histogram on every draw. Count exact matches per window and whether either of the two trials matches exactly in each replicate. The family randomization estimate for an exact match is (1 + number of replicates with any exact match) / 1000. Also count shuffles with pair disagreement at or below the observed count per window and report the plus-one fraction with a two-window Bonferroni adjustment as a diagnostic only.

Freeze training to the first floor(length / 2) characters. The held-out positions eligible for prediction are all positions in the second part whose exact character appeared in the first. Compare their glyphs using only the training map, if that map is consistent. A local match requires zero pair conflicts and exact inverse decoding and forward re-encryption. Credit SIGNAL only if a local match also predicts every eligible position with at least five eligible positions, and the menu-wide randomization estimate is at most .05. A compatible result that falls short is UNCLEAR. If both pairs conflict and the controls pass, the verdict is NOTHING for the two fixed windows. A failed control prevents a verdict on either crib. Readable supplied quotes are crib inputs and carry no recovery credit.

Targeted terms checked in `notes/IDEAS.md` and `data/research-map.json` included `I2131-1`, Hermetic titles and distinctive quote fragments. The local ledger records the claim and a community E4 example. That checker uses shared openings, repeated substrings and shuffle groups with a longer Mead passage. The November corpus sweep uses letter-folded, punctuation-stripped text in a different model. A separate public Waite test is on East 2 with spaces and uppercase retained. The test here is the fixed E4/E1 pairwise bijection, with exact witnesses, a fixed split and histogram shuffles. [Local ledger](../IDEAS.md) · [Community check](https://eyeyeye.ufffd.com/check.html) · [Community Mead input](https://raw.githubusercontent.com/kylegrover/eyeyeye/main/check.js) · [Corpus sweep](../CORPUSTREE_20261130.md) · [East 2 test](https://github.com/mvelzel/eye-vibe#readme)

## What was run

The [replay script](../../scripts/work/W001/replay_hermetic_cribs.py) ran with Python 3.9.6 in one process. It started at 2026-12-03T08:15:22Z and completed in 1.032 seconds. It checked two positive plants, two one-conflict plants, two fixed Eye windows and 999 shuffles per window. It independently reconstructed all 86 tested trigram values from the three physical eyes and checked them against the CSV. The [JSON receipt](../../results/work/W001/hermetic_crib_replay.json) includes the protocol SHA-256, full window values, first witnesses with physical coordinates and null score distributions.

```sh
python3 -B scripts/work/W001/replay_hermetic_cribs.py "$(date -u '+%Y-%m-%dT%H:%M:%SZ')"
```

## Results

| Window | Body slice | Distinct characters / glyphs | Pair conflicts | Repeated character split / distinct characters merged | First conflict |
| --- | --- | ---: | ---: | ---: | --- |
| E4 opening | `[0, 20)` | 13 / 18 | 10 / 190 | 8 / 2 | Quote and body cells 2, 4 (raw 3, 5) both say `e`. Glyphs are 49 and 54. |
| E1 suffix | `[32, 98)` | 19 / 44 | 197 / 2,145 | 172 / 25 | Quote cells 7, 10 (body 39, 42, raw 40, 43) both say `t`. Glyphs are 47 and 42. |

Both positive plants matched exactly and round-tripped. Each negative plant produced exactly its injected pair conflict. The independent first-occurrence signatures disagreed in both Eye windows. The E4 and E1 training halves already conflict, so neither yielded a map for held-out prediction. The frozen split had 4 eligible positions for E4 and 31 for E1.

| Window | Exact null matches | Nulls with at most the observed conflicts | Null conflict range | Adjusted diagnostic p |
| --- | ---: | ---: | ---: | ---: |
| E4 | 0 / 999 | 999 / 999 | 6–10 | 1.000 |
| E1 | 0 / 999 | 999 / 999 | 183–197 | 1.000 |

There were zero exact matches across the two-window menu in all 999 null replicates. The exact-match promotion rule did not apply because neither observed comparison was exact. The two supplied excerpts and both conflict witnesses were inspected. Neither window produced an Eye plaintext output.

## Limits

The check uses the queue's 20-character Mead fallback and the 66-character Waite clause at the canonical opening and suffix. The author's full E4 transcription and precise alignment remain unverified. Any longer E4 crib that keeps the tested prefix at the same alignment retains its first conflict. The shuffled null holds each quote's character counts fixed and measures the declared two-trial menu. The claimant's wider text search and selection process remain unknown, as do alternate alignments and cipher rules.

## Next

If the exact author transcription and coordinates become publicly available, replay those fixed slices under the stated normalization. Estimated cost is 15 minutes.

WORK_SUMMARY id=W001 verdict=NOTHING readable=no gate=none eye_data=yes minutes=7
