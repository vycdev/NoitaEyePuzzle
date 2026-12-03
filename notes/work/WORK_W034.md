# W034 — Try three reset decks in Talon’s four-pile deal (Codex worker, GPT-6.2 Sol, 2026-12-03T09:00:37Z–2026-12-03T09:06:39Z UTC)

## Result

SAMPO, PAHA SILMÄ and KOLMISILMÄ all failed at the first glyph of every Eye body.
The shared opening glyph, 66, implied plaintext rank 62 under each reset. Only ranks 0–29 are legal.
All three supplied-key plants recovered exactly and the illegal-position witness stopped at its planted error.
The 99 shuffled packets yielded legal prefixes up to six characters long and zero complete bodies.
The opening contradiction closes these three literal settings under the specified framing.

## Test as fixed before running

Recorded at 2026-12-03T09:02:16Z, before opening the Eye CSV or running a plant. The input is [trigrams.csv](../../data/derived/trigrams.csv), in E1, W1, E2, W2, E3, W3, E4, W4, E5 order. Take the canonical forward order and discard only raw CSV index 0. Treat body cell 0 at raw index 1 as the first emission. Use one ascending chart of the 83 distinct canonical body glyphs, with zero-based ranks. Interpret plaintext ranks 0–29 as the A–Z, Å, Ä, Ö and space prefix of the [W004 alphabet](WORK_W004.md#test-as-fixed-before-running).

Try precisely SAMPO, PAHA SILMÄ and KOLMISILMÄ, keeping the space in the second key. Start every body with the distinct chart ranks of the key characters in first-occurrence order, followed by every unused rank in ascending order. For plaintext rank `p`, deal one card to each of piles 1–3, then deal `p+1` consecutive cards to pile 4. Emit the top undealt card at zero-based index `p+4`. Reassemble the entire undealt tail followed by piles 4, 3, 2 and 1, each in its original internal order. Invert by finding the ciphertext card in the current deck and subtracting four from its index. If its implied rank is outside 0–29, record its body and cell, ciphertext glyph and chart rank, current deck index, and implied rank. End that body at the first illegal cell and continue the other bodies.

Independently encode three fixed supplied-key plants, one per reset in menu order. Use an English report for SAMPO, a Finnish report for PAHA SILMÄ, and an English passage plus the full 30-character alphabet for KOLMISILMÄ. Require exact recovery of each entire plaintext and full reproduction of the planted ciphertext without adjacent doubles. For an illegal-position witness, independently encode `A Z` under SAMPO, then insert the card currently at deck index 34 as the next observation and append the card currently at index 35. The inverse must recover exactly `A Z`, report the first illegal cell at 3 with implied rank 30, and leave the final observation unprocessed. The independent encoder uses a physical card queue in glyph values, separate from the rank-slice inverse. Replay all Eye and null accepted prefixes with that encoder and verify each reported failure position on its resulting deck. Cross-check the CSV's numeric values against its base-5 digits.

Apply the three keys separately to each of 99 shuffled packets. Use the existing constrained shuffle on the complete canonical bodies, retaining each body's length, glyph histogram and no-adjacent-double condition. The shared opening can change, including body cell 0. Start Python's master RNG at 20261203034 and draw one 64-bit seed per packet in order 1–99. The seeded shuffle draws in natural body order and has a cap of 10,000 attempts per body. Record the seeds and attempts. Report completion counts and longest legal prefixes descriptively. The literal decryption grade uses no p-value.

A setting qualifies only if every body is legal and independently replays exactly, at least two complete bodies contain sustained readable Finnish or English, and at least one other body contains a coherent full sentence or multi-clause continuation. Read any outputs considered readable. Isolated words or truncated coincidences do not qualify. Stop widening if credible text appears and verify and report it with the fixed settings and exact replay. Three completed Eye settings with zero legal or zero verified readable settings give NOTHING for this menu. A cap, missing prerequisite or failed control makes the completed screen inconclusive. The three literal keys are supplied, so this is not a fitted recovery gate.

Targeted searches of [IDEAS.md](../IDEAS.md) and [research-map.json](../../data/research-map.json) found I2132-2 recorded as untested. The closest named prior was FOURPILE_RESIDUE in the [MARATHON112 ledger](../IDEAS.md#marathon112-individual-tier1trials), which uses a residue deal to construct a static naming on another encoder. The [I2132-2 audit](../check/CHECK_2132.md) identifies earlier Mirdek-style deals, faros and adjacent-safe read banks. W004 already applied related lore keywords to a printed additive clock. W034 uses those lore names to reset a deck whose fourth pile and output location depend on each plaintext rank. [I2132-2](../gather/GATHER_2132.md#ideas) · [F2253-19](../gather/GATHER_2253.md#information)

## What was run

Ran `python3 -B scripts/work/W034/trial.py` from the repository root with Python 3.9.6 in one process. The run started at 2026-12-03T09:04:23Z and finished at 2026-12-03T09:04:24Z, taking 0.698 seconds of measured script time. The [inverse and driver](../../scripts/work/W034/trial.py) use ranks and slices. The [independent forward replay](../../scripts/work/W034/replay.py) uses a queue of glyph values and physically deals each pile.

The sorted chart was exactly 0–82. After dropping the nine raw frame cells, the body lengths were 98, 102, 117, 101, 136, 123, 118, 119 and 113, totaling 1,027. Ran all three settings on all nine Eye bodies and on the same nine body lengths in each of 99 null packets. The 891 body shuffles preserved their histograms and had zero adjacent doubles. Rejection sampling took 3,406 attempts in total, with a maximum of 39 for one body. The [receipt](../../results/work/W034/receipt.json) contains the seed draw order, per-body attempt counts, first-illegal Eye positions and the digest and size of the ignored output file.

## Results

The three plants recovered all 125, 120 and 166 plaintext cells respectively and re-encrypted exactly. No plant had an adjacent double. The illegal-position witness `[21, 56, 99, 30, 32]` recovered `A Z` and stopped at cell 3, with glyph 30 at deck index 34 implying rank 30. The final observation was left unprocessed.

| Reset | Complete Eye bodies | Eye prefix maximum | Complete null bodies | Nonempty null prefixes | Null prefix maximum |
| --- | ---: | ---: | ---: | ---: | ---: |
| SAMPO | 0/9 | 0 | 0/891 | 333 | 6 |
| PAHA SILMÄ | 0/9 | 0 | 0/891 | 330 | 6 |
| KOLMISILMÄ | 0/9 | 0 | 0/891 | 328 | 6 |

The first-illegal witness for all 27 Eye body runs was body cell 0, raw CSV index 1, glyph and chart rank 66, deck index 66, implied plaintext rank 62. The key moves only cards with ranks below 30 to the front. That reorders the first 30 cards while leaving card 66 at index 66. The first deal can emit only indices 4–33. Each of the 27 Eye checks repeats this same opening contradiction.

Independent replay confirmed every accepted prefix and first-illegal index across the 27 Eye and 2,673 null body runs. There was no Eye text to inspect. I read all 56 null prefixes of four or more characters. Examples at the six-character maximum were `ZOVDRÄ` for SAMPO (replicate 26, E1), `ÖHWZXP` for PAHA SILMÄ (replicate 91, W2), and `ZOVDSÅ` for KOLMISILMÄ (replicate 26, E1). None formed sustained readable text.

## Limits

This tests the three named resets with one chart, one input alphabet, one deal and body cell 0 as the first emission. Once a body hit an illegal cell, the rest of that body was unprocessed by design. The shuffled openings were free to change, so the null prefixes provide a descriptive control for legal coverage. Alternative resets, framing and Talon-derived operations remain untested. This supplied-key trial earns no fitted recovery-gate credit.

## Next

If independent evidence places glyph 66 outside the encrypted payload, freeze that frame and check whether these three resets admit the next glyph of every body. Estimated cost 15 minutes.

WORK_SUMMARY id=W034 verdict=NOTHING readable=no gate=none eye_data=yes minutes=6
