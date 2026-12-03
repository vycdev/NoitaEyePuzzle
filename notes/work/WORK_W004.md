# W004 — Try lore keywords on the printed one-seventh clock (Codex worker, GPT-6.2 Sol, 2026-12-03T08:11:09Z–2026-12-03T08:19:09Z UTC)

## Result

The three lore keywords yielded no sustained Finnish or English under the interrupted 142857 clock or either decoy.
All nine settings ran on all nine Eye bodies and on three matched shuffled packets.
Every Eye and null output re-encrypted exactly, including the leading 66. All synthetic positives recovered their planted text.
The result closes the literal menu. The purpose of glyph 66 and other uses of the printed schedule remain unknown.

## Test as fixed before running

Initially recorded 2026-12-03T08:13:41Z. At 2026-12-03T08:16:58Z, before any Eye or null decode, corrected the index origin and shuffle seed to match the queue preamble. The first run stopped at the framing assertion after the initial protocol equated raw CSV index 0 with body cell 0. The proposed seeds 40041–40043 were unused. All keys, clocks, controls and readability rules below were fixed before any output was decoded from Eye data. [Queue framing and seed conventions](IDEA_QUEUE.md)

The input is [trigrams.csv](../../data/derived/trigrams.csv), in E1, W1, E2, W2, E3, W3, E4, W4, E5 order. Use the ascending chart of all 83 distinct numeric trigram values in the canonical bodies with zero-based ranks. Use A–Z, Å, Ä, Ö and space in that order, then unused printable ASCII (U+0020 through U+007E) in code-point order through 83 entries. Keep every decoded character verbatim. Remove the raw frame glyph at CSV index 0. Check that body cell 0 at CSV index 1 is glyph 66 in every row, remove it before arithmetic and emit 66 on re-encryption of the canonical body. The encrypted payload begins at CSV index 2. Friedman’s printed example names the 1/7 digit sequence with an initial H. The assignment of 66 to that role and the skip-one operation are hypotheses fixed for this trial. The lore names supply literal key candidates. [F2257-55](../gather/GATHER_2257.md#information-session-4-additions) · [Checker 2257](../check/CHECK_2257.md) · [F2253-19](../gather/GATHER_2253.md#information)

Try exactly SAMPO, PAHASILMÄ and KOLMISILMÄ under each of three schedules, for nine settings. Subtract the key character’s zero-based plaintext rank from the ciphertext chart rank modulo 83. Restart both clocks independently for every body. The primary schedule starts with key index 0 and takes groups of 1, 4, 2, 8, 5 and 7 characters from the cyclic keyword, skipping the next keyword character between groups, then repeats the digits. The unbroken decoy uses the cyclic keyword without skips. The one-cell-late decoy keeps the same frame and full coverage, applying the primary clock at `max(0,t−1)` for body position `t`. Thus the first body cell uses the initial character once and the interrupted clock starts anew at the second.

Before each Eye trial, round-trip a three-body bilingual synthetic packet under each setting using a synthetic 83-label chart that includes 66. Use authored text long enough to cross the 270-cell schedule cycle and exercise alphabet boundaries. Verify the plants and every Eye and null output with a separate encoder that computes key indices from cumulative group boundaries and reads the CSV's trigram digits independently. It must re-create every glyph in the canonical body, including the fixed indicator. Reuse `constrained_shuffle` from [latin_homophonic_search.py](../../scripts/latin_homophonic_search.py) for three matched null packets, using master seed 20261203004. Shuffle within the encrypted payloads, preserving the per-body multisets, lengths and within-body no-doubles. Keep 66 fixed at body cell 0 and redraw a packet if a shuffle puts 66 at body cell 1. Each packet attempt uses the next 64-bit draw from the master seed, with at most 100 packet attempts per null and the existing 10,000 attempts per payload. Process nulls in order 1, 2, 3 and record each packet seed. Run all nine settings on every null. The shared body-opening tree is free to change. These controls receive no p-value.

Read the complete outputs in Finnish or English with their literal spacing and punctuation. A setting qualifies only if it yields two complete coherent bodies and a coherent continuation of at least one full, intelligible sentence or multi-clause passage in a third body, with independent exact replay of all nine glyph streams including the indicator. Isolated words or accidental fragments do not qualify. If a credible readable lead appears, halt any widening, verify and report it, and identify whether it came from the main schedule or a decoy. Zero qualifying Eye settings after completed checks is NOTHING for this menu. A failed implementation control blocks interpretation. There is no unknown-key fit or recovery gate.

Prior check used targeted searches of [IDEAS.md](../IDEAS.md) and [research-map.json](../../data/research-map.json). I2257-17 is listed as unrun. A58, the broad repeating lore-keyword proposal, was deferred without an Eye transform because an earlier arbitrary shared-additive analysis required a consecutive plaintext interval of at least 66 ranks in its no-feedback scope. Earlier Vigenère crib and literal deck-key campaigns use other framing, alphabet orders or operations. W004 is the exact fixed skip-one/142857 recipe and its two decoys using the full 83-character alphabet, including printable ASCII. It supplies a direct trial and does not repeat the interval-bound calculation. [Prior shared-additive bound](../../REPORT.md#eliminated-hypotheses-and-useful-negative-results)

## What was run

The first launch at 2026-12-03T08:15:54Z passed the plants and stopped on the raw-frame assertion. The corrected run started and completed within 2026-12-03T08:17:19Z, taking 0.222 seconds of measured script time. Regenerate with `python3 -B scripts/work/W004/trial.py` from the repository root. Python 3.9.6 ran a single process. The trial uses a streaming key clock, and the independent encoder uses closed-form cumulative group boundaries. [Trial](../../scripts/work/W004/trial.py) · [Independent replay](../../scripts/work/W004/replay.py) · [Receipt and output digest](../../results/work/W004/receipt.json)

The raw frame glyphs in natural order were 50, 80, 36, 76, 63, 34, 27, 77 and 33. All nine canonical bodies began with 66. The sorted body chart was exactly 0–82. After removal of the indicator, payload lengths were 97, 101, 116, 100, 135, 122, 117, 118 and 112, totaling 1,018. The 83-character alphabet ended at lowercase `o`.

The three synthetic bodies had lengths 300, 300 and 380. All 27 setting–body plants recovered exactly and both encoders reproduced the full canonical streams. All 54 wrong-schedule checks changed the planted text. The three shuffled packets changed 997, 999 and 1,002 payload cells respectively, with one boundary redraw in the third packet. All retained nulls preserved every per-body glyph count and had zero adjacent doubles including at the indicator. The receipt gives the packet seeds in draw order.

## Results

I read all 81 Eye and 243 null outputs in full, with their literal spacing and punctuation. There were zero coherent complete bodies or sustained passages on either input. Independent exact replay passed for 81/81 Eye bodies and 243/243 null bodies, covering 9,243 and 27,729 canonical glyphs respectively.

The ASCII filler counts below include punctuation, digits and lowercase characters in the 53 appended slots. They describe the decoded strings and played no part in grading.

| Keyword | Interrupted filler cells | Unbroken filler cells | One-cell-late filler cells |
|---|---:|---:|---:|
| SAMPO | 666/1,018 | 661/1,018 | 657/1,018 |
| PAHASILMÄ | 663/1,018 | 673/1,018 | 651/1,018 |
| KOLMISILMÄ | 660/1,018 | 648/1,018 | 673/1,018 |

Across 27 null settings, filler counts ranged from 646 to 679 out of 1,018. The first 24 E1 characters under the interrupted clock were `c'2o<RJ.-=63OObjmkfOk4e^`, ``f,[k`Rm@&c39VC9IIk`VBWbm`` and `k(5F<SM6Ö>99OGc]F]gRk,fa` in keyword order.

## Limits

The screen covers the three literal spellings, one chart, one alphabet, one indicator convention and the three specified clocks. Other keys, assignments, alphabets and interruption rules remain untested. The one-cell-late decoy duplicates the first key character so it can retain and replay the entire payload. The shuffles match the histogram and adjacency constraint, with shared body openings free to change. Readability was assessed by inspection. There was no fitted recovery, gate run or statistical claim.

## Next

If a worked historical packet supplies a different concrete keyword interruption rule for 1/7, replay that packet as a source check before proposing a new Eye test. Estimated cost 30 minutes.

WORK_SUMMARY id=W004 verdict=NOTHING readable=no gate=none eye_data=yes minutes=8
