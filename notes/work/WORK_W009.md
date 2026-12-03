# W009 — Celestial Ruby literal Beaufort keys (Codex worker, GPT-6.2 Sol, 08:18:50–08:25:09 UTC)

## Result

The three Celestial Ruby literals and their reversals produced zero coherent bodies across 54 complete decodes.
All three supplied-key plants recovered and replayed exactly. All six Eye settings also replayed every retained glyph, as expected from the reciprocal arithmetic.
The reversed long sentence scored highest on the Eyes. Seventy-eight of 99 matched shuffle packets met or exceeded that score.
This closes the six literal readings with the declared glyph chart, plaintext alphabet and body reset. Other cipher or key constructions remain open.

## Test as fixed before running

Protocol recorded at 2026-12-03T08:20:21Z, before opening the Eye rows or generating the plants.

- **Source and menu.** [F2216-27 and F2216-29](../gather/GATHER_2216.md#information) record the LORE sheet paraphrase, its counterpart in *A Brief Guide to the Celestial Ruby* and the in-game title. Test only `ITISNEITHERWISENOR`, `ITISNEITHERRELIGIOUSNORWISETOJUDGETHATOFWHICHYOUKNOWNOTHING`, `CELESTIALRUBY`, and the character reversal of each. The long literal stops at `NOTHING` as specified in W009. The reversals are decoys. Grade all six settings.
- **Glyphs and clock.** Use `data/derived/trigrams.csv` in canonical forward order, with bodies E1,W1,E2,W2,E3,W3,E4,W4,E5. Drop raw index 0 from each panel as specified in the queue preamble. The first retained glyph (66) consumes key phase 0. Rank the pooled body glyph values in increasing order from 0 to 82. In each body independently decode every cell by `p[t] = (k[t % len(key)] - c[t]) % 83`. Rank plaintext and key characters in the W004 order `A–Z, Å, Ä, Ö, space`, then the first unused printable ASCII characters from code points 32 through 126, ascending, until the total is 83. No other key phase, direction, chart, frame or text editing.
- **Replay and plants.** Reuse the periodic decoder and separate rolling-queue implementation from `scripts/tier1_crib_beaufort.py`. For every Eye output read the emitted characters back to ranks with a separate lookup and use the rolling queue to re-encrypt to original glyph values. Cross-check against `data/derived/messages.json` physical rows using `scripts/corpus.py`'s read-only triangle extraction. First run three supplied-key plants, one per forward literal and two independently reset bodies per plant, with fixed authored prose in the script. Generate the planted ciphertext with the separate queue implementation. Require exact full recovery and replay of both bodies and the true key to score first among all six in the plant's declared language. A failed or capped control leaves the test UNCLEAR.
- **Score.** Use the existing Kalevala control scorer in `scripts/tier1_game_autokey_language_inspection.py`, with the pinned Finnish PG7000 and English PG5186 files in `data/reference_texts/`. Train separate models on all text between Gutenberg markers. Its smoothed bigram and trigram log probabilities have equal weight. Every decoded slot is scored, including punctuation, digits and other symbols, which receive the model's floor penalty and reset context. Compute the mean score per body, then the equal-weight mean over all bodies for each language and key. Take the better of the two languages for display and the maximum over six keys and two languages for comparison with the shuffles. Retain the individual scores as well. This score is a diagnostic for inspection.
- **Null.** Seed Python `random.Random` with `20261203009`. Draw 99 packets in sequence. For each packet, traverse the nine bodies in natural order. Independently shuffle a fresh copy of the body's glyph ranks and reject any proposal with adjacent equal ranks, with a cap of 1,000 draws per body. This keeps length, exact glyph counts and absence of adjacent doubles in each body. Score all six settings in both languages on each packet. Report the upper-tail rank `(1 + number of shuffle maxima >= Eye maximum) / 100`, with ties included. The null permits first glyphs and cross-panel opening alignments to vary.
- **Read and grade.** Read all 54 full decoded bodies. To earn SIGNAL, one named setting must produce at least two complete, coherent Finnish or English bodies with coherent continuation elsewhere and exactly re-encrypt all 1,027 retained glyphs, verified by the independent replay. Read every candidate supporting that decision. Isolated words, score rank and the automatic round-trip of reciprocal arithmetic are insufficient. With valid controls and zero settings meeting the readability rule, grade NOTHING for this menu. No unknown-key fitting or recovery gate is part of W009.
- **Prior overlap.** The October 11 reciprocal-periodic crib screen in [IDEAS.md](../IDEAS.md) tested periods 1–10 by deriving keys from specific cribs under a carried header clock. Earlier A58 was deferred without an Eye transform because a shared-position-key bound required an alphabet covering a long consecutive interval ([REPORT.md](../../REPORT.md)). I2216-2 itself was a proposed documentary paraphrase comparison. The targeted checks in `notes/IDEAS.md` and `data/research-map.json` found no run of these sourced literal keys under the W009 83-character chart and body reset. This run directly reads their complete outputs with key lengths of 12 or more.

At 2026-12-03T08:22:34Z the script, including the three authored plants, was pinned at SHA-256 `83896d22733f8c8ef7007c0f56515a05789504162cf0666fae8b864303e71001`. The cipher inputs are the two named derived files and the two public reference editions named above. The only other inputs are the cited repository instructions, ledgers and source notes and the three read-only helper scripts. W009 owns this note, `scripts/work/W009/celestial_beaufort.py` and `results/work/W009/screen.json`.

Preflight correction at 2026-12-03T08:23:09Z, before opening the Eye rows. The reset fixture guard stopped on the 118-character first Finnish plant body, exactly two 59-character key periods. Changing its last word from `KUISTILLE` to `TERASSILLE` made it 119 characters, so carrying the clock into the next body would start at phase 1. The corrected script pin is `4ce0e41f461098870bfdb13fe0b9d5b5e0cd1101def47b199047d874660f66c1`. The Eye menu, scorer, shuffle protocol and decision rule stayed as recorded above.

## What was run

Run from the repository root with `python3 -B scripts/work/W009/celestial_beaufort.py` (Python 3.9.6). The successful run took 5.834 compute seconds from approximately 08:23:19 to 08:23:25 UTC. It used one process. The [compact receipt](../../results/work/W009/screen.json) retains the source hashes, full charts, all Eye and plant outputs, and every null score and draw count.

Body lengths in natural order were 98, 102, 117, 101, 136, 123, 118, 119 and 113. Each of six settings decoded the same 1,027 retained cells and was scored in both languages. The same six settings were scored on each plant and on all 99 matched shuffle packets, giving 594 null settings and 5,346 null body decodes. Sampling accepted 891 body shuffles in 3,555 proposals, with at most 27 proposals for any body.

## Results

Scores are mean log probabilities per body, averaged over the nine bodies. Higher is better. The floor-penalized slots are decoded characters outside the scorer's letter-and-space alphabet.

| Literal | Key length | Finnish | English | Floor-penalized slots / 1,027 | Coherent bodies / 9 |
| --- | ---: | ---: | ---: | ---: | ---: |
| LORE sheet paraphrase | 18 | −8.567414 | −8.666680 | 456 | 0 |
| Treatise wording | 59 | −8.608398 | −8.727060 | 461 | 0 |
| Celestial Ruby | 13 | −8.624957 | −8.806673 | 476 | 0 |
| Reversed LORE sheet paraphrase | 18 | −8.763638 | −8.835581 | 482 | 0 |
| Reversed treatise wording | 59 | **−8.534936** | −8.687959 | 462 | 0 |
| Reversed Celestial Ruby | 13 | −8.622267 | −8.818002 | 478 | 0 |

I read all 54 full Eye decodes, including all nine bodies under the highest-scoring setting. Its E1 starts `XI.ÖGW` and continues with scattered punctuation and letters. The best null, packet 92 under the forward title key, was also incoherent across all nine bodies. Null menu maxima ranged from −8.613202 to −8.325947, with median −8.492797. The inclusive six-setting, two-language upper-tail rank was `(1 + 78) / 100 = 0.79`.

All six plant bodies recovered and re-encrypted exactly, for 723/723 cells. All plants ranked their supplied key first in their intended language. The winning scores were −2.412914, −2.860858 and −2.598580 for the paraphrase, treatise wording and title, respectively. Their closest competing scores were −5.748117, −5.874649 and −6.514278. The rolling-queue replay matched 6,162/6,162 physical Eye trigrams across the six settings. A separate phase-sum audit of the saved text against the CSV matched the same 6,162 positions.

## Limits

The scope is three literal keys and their reversals under one alphabet, direction, reset and fixed reciprocal rule. The shuffled null preserves each body's glyph counts and absence of adjacent doubles while randomizing the panel openings and cross-panel alignments. The Kalevala scorer is a diagnostic for this comparison and penalizes punctuation in readable prose too. The plants validate supplied-key decoding. Unknown-key recovery, other phases, alphabets and schedules were outside this test.

## Next

No follow-up proposed for this literal menu.

WORK_SUMMARY id=W009 verdict=NOTHING readable=no gate=none eye_data=yes minutes=6
