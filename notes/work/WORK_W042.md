# W042 — Try the locked-research note as a body crib (Codex worker, GPT-6.2 Sol, 2026-12-03T09:08:29Z–2026-12-03T09:15:31Z UTC)

## Result

The 107-letter Abandoned Hut quote failed as a fixed local substitution at all 12 eligible Eye alignments.
In every window, the two E’s in `HERE` mapped to different glyphs. The adjacent T’s in `LEFTTHE` also disagreed in every window.
The matched plant re-encrypted exactly and predicted all 59 prefix-covered suffix positions. The one-letter fault broke one of those predictions.
This closes the exact wording at the three declared starts under fixed substitution. Other wordings and cipher rules remain open.

## Test as fixed before running

Protocol recorded at 2026-12-03T09:10:10Z, before opening the Eye input files or generating controls.

- Uppercase and retain ASCII A–Z from the exact passage specified in the queue. The 37-character prefix is `HEREIMSAFEIAMSAFEILEFTTHEOTHERSBEHIND`. The 70-character withheld clause is `ANDIHAVELOCKEDMYRESEARCHSOTHATONLYTHOSEWITHREALUNDERSTANDINGCANREACHIT`. The whole contiguous crib has 107 letters, of which 59 suffix positions use letters already present in the prefix. [GATHER_2216, F2216-30](../gather/GATHER_2216.md#information), [CHECK_2216, F2216-30](../check/CHECK_2216.md)
- Read `data/derived/trigrams.csv` in natural order E1,W1,E2,W2,E3,W3,E4,W4,E5 and remove exactly the raw index 0 frame glyph from each message. Test zero-based body starts 0, 9 and 24, requiring the full quote to fit. The documented body lengths 98,102,117,101,136,123,118,119,113 give 12 eligible cells out of 27 proposed cells. Use the existing physical triangle reader with `data/derived/messages.json` for independent replay. Only these two derived Eye files are inputs.
- Test one fixed injective letter-to-glyph map within the aligned window. Compare all equality and inequality constraints in the prefix first. For a passing prefix, predict suffix glyphs only from that prefix map, with the suffix glyphs withheld until prediction. Require at least six predicted positions and exact agreement at every predicted position. Check the full quote for both equal-letter/different-glyph and different-letter/equal-glyph contradictions, including letters unseen in the prefix. Replay every original alignment independently. Any qualifying alignment must encode all 107 letters back to the same glyph sequence in both implementations. Leave uncovered text untouched.
- Build one nine-body matched plant at E3 body start 9, using the documented lengths, a random injective A–Z map into glyphs 0–82 and random no-double filler, including the joins, seed 42001. Preserve every equality required by the quote. Make a negative copy by changing the glyph at the last suffix position predicted by the prefix to the smallest glyph unused by the quote and different from its two current neighbors. The true cell must qualify on the plant and must pass its prefix but fail the suffix prediction and full pattern on the altered copy. The quote contains a forced adjacent `TT` at quote indices 21 and 22 in `LEFTTHE`. The established no-double Eye inventory already predicts that such a window cannot match. This structural difference is retained in the plant for a positive control and checked directly in each input window.
- Generate 199 null quotes with seed 42002 by independently shuffling positions of the prefix and suffix within each draw. Keep the two piece lengths and per-piece letter counts, hold the Eye glyphs fixed and score all 12 alignments for each draw. The score is the maximum of the binary cell qualification indicators. Compute the inclusive tail as `(1 + number of null maxima at least the observed maximum) / 200`. Record prefix and full-pattern counts as diagnostics. A replayed qualifying match and tail at most .05 gives `SIGNAL` as a conditional crib lead. Zero exact matches with passing controls gives `NOTHING` for the stipulated reading. A match without confirmation or controls that disagree leaves `UNCLEAR`. The crib is supplied, so any local match by itself carries no readable-decryption or recovery-gate credit.
- Targeted searches of `notes/IDEAS.md` and `data/research-map.json` found the Abandoned Hut quote as gathering evidence, with no exact alignment test found. The audit of I2216-2 concerns documentary parallels with the Philalethes treatise. `scripts/lore_crib_probe.py` tests full-length source excerpts and shared prefixes under a common-reset premise. W042 tests the specific Abandoned Hut passage at fixed starts with a withheld clause and a local substitution only.

At 2026-12-03T09:13:24Z, input validation stopped before scoring any Eye window because the protocol transcription misidentified 66 as the frame glyph. The corrected loader removes raw index 0 as prescribed by the protocol and checks for 66 at raw index 1, the first body glyph. [W019 corpus reader](../../scripts/work/W019/screen.py#L266)

## What was run

Ran the commands below sequentially with Python 3.9.6. The screen scored 12 Eye windows, 24 control windows and 2,388 permuted-quote windows. Replay rebuilt the 1,027 body glyphs from physical rows, checked every original window and control through the first contradiction or re-encryption, and independently checked every null score. The recorded runtimes were 0.063 seconds for the screen and 0.069 seconds for replay. The receipts total 45,824 bytes. [Screen receipt](../../results/work/W042/screen.json), [replay receipt](../../results/work/W042/replay.json)

```sh
python3 -B scripts/work/W042/screen.py
python3 -B scripts/work/W042/replay.py
```

## Results

| Input | Windows | Exact prefixes | Exact whole quotes | Qualifying windows |
| --- | ---: | ---: | ---: | ---: |
| Eyes | 12 | 0 | 0 | 0 |
| Matched plant | 12 | 1 | 1 | 1 |
| One-letter fault | 12 | 1 | 0 | 0 |
| 199 shuffled quotes | 2,388 | 0 | 0 | 0 |

The eligible starts were E2 (0, 9), E3 (0, 9, 24), W3 (0, 9), E4 (0, 9), W4 (0, 9) and E5 (0). The first contradiction in each window was between quote indices 1 and 3. At E3 start 9 the two E’s correspond to glyphs 47 and 75, and the two T’s at quote indices 21 and 22 correspond to glyphs 22 and 35. The physical replay found zero adjacent equal glyphs in the nine bodies. Every null maximum tied the observed maximum of 0, so the inclusive tail was 1.00 (199/199 draws at least as high).

At E3 start 9 the plant reproduced all 107 glyphs, with 59/59 correct suffix predictions from the prefix map. In the fault copy the last glyph, at body index 115, was changed from 18 to 0. The complete prefix still matched, and suffix predictions dropped to 58/59. The only text read in a qualifying window was the supplied quote on the plant. No Eye window reached suffix prediction or yielded candidate text.

## Limits

The verdict covers the 107-character English wording, A–Z normalization, one fixed injective map within the window and the 12 eligible alignments. Untested starts, variants that alter the quote’s equality pattern, and context-dependent emission remain open. The plant preserves the quote’s required adjacent repeat, so it checks the implementation rather than establishing power for a model that suppresses doubles. The null conditions on these ciphertext windows and on the two letter inventories. No recovery gate was run.

## Next

If independent evidence specifies an encoding that collapses adjacent doubled letters across word boundaries, freeze that normalization and retest the same starts with the withheld clause. Estimated cost 15 minutes.

WORK_SUMMARY id=W042 verdict=NOTHING readable=no gate=none eye_data=yes minutes=7
