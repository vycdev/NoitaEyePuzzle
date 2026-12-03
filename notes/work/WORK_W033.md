# W033 — Challenge Trifid with indirect coordinate ties (Codex worker, GPT-6.2 Sol, 2026-12-03T08:59:42Z–2026-12-03T09:04:10Z UTC)

## Result

The hidden-chart filter retained the true setting in all eight fresh Trifid packets at both stages.
All 128 rival settings failed the known-chart copy check in both windows and directly tied all three coordinates of at least one pair of distinct labels.
No rival qualified for grading, so rejection power from indirect ties and the added window remains unresolved.
This was a synthetic screen with the Eye inputs unopened.

## Test as fixed before running

Fixed at 2026-12-03T09:00:41Z before generating any packets. I2132-3 proposes copy equalities in a hidden Trifid chart. Steps 1148 and 1150 tested a canonical numeric embedding by inverse-cell support. W018 tested a hidden chart and retained all eight true settings, but every rejected combined negative had a distinct label pair tied directly on all three matching axes. W033 keeps the W018 plant format and requires all graded false settings to lack such a pair. [Idea ledger](../IDEAS.md) · [Research map](../../data/research-map.json) · [W018 protocol and results](WORK_W018.md)

- **Plants.** Run the unchanged W018 generator with eight fresh seeds, `202612030330` through `202612030337` inclusive, one `random.Random` instance per packet and no replacements. Each packet has three 26-cell source rows drawn with replacement from 27 uniformly sampled distinct cells of a `5 × 5 × 5` cube. Copy panel 1 `[0,12)` into panel 2 and panel 1 `[12,24)` into panel 3 at the same offsets. Weave at phase zero with periods `(3,5,7)`, including the unpadded final partial block, and hide the woven triples with a common injective 83-label chart built by W018.
- **Rival menu and eligibility.** In each packet first enumerate all five nonidentity permutations of `(3,5,7)` in lexicographic order at shift zero. Then, at true periods, enumerate shifts 1 through 11 in ascending order, applied to the right-hand offsets in both spans modulo 12. There are 128 rival eligibility checks across eight packets. A rival is eligible only if numeric inversion with the known chart at its declared setting gives at least one mismatching source triple in each span, and across the union of both spans no distinct label pair has explicit undirected edges joining each of its three matching coordinate positions. Self ties and paths of length two or more provide no direct edge. Grade the first two eligible rivals in order per packet, without using any closure result for selection. Log eligibility for all 16 candidates per packet. The eight true settings are paired positive controls, using the same ciphertext as the rivals.
- **Score.** Use W018's chart-free equality closure at training after adding `[0,12)`, then combined after adding `[12,24)` to the training constraints. A setting is rejected if the ordered component triples of any two distinct output labels coincide. Score up to 24 settings in total, each at two stages. Record stage counts and how often the second window changes a hard rival from retained to rejected. The qualification counts packets with at least one combined rejection among their first two eligible rivals. This is a fixed synthetic engineering threshold on matched cases.
- **Independent checks.** Replay all 624 planted source cells by numeric re-encoding and inversion on the known chart. Independently rebuild the source-to-wire maps, explicit edges and mismatches for the true setting and all rivals, verify eligibility and first-two selection, and use graph connected components to check both stages of every graded setting. Record a collision witness for the first selected training-retained, combined-rejected rival in packet order, or the first selected combined rejection if none changes status, using the lexicographically first colliding label pair and shortest paths per axis. The replay must confirm that every admitted rival lacks an all-direct collision. Use one Python process at a time, with 300 seconds per command. A cap leaves the qualification unresolved.
- **Decision rule.** With independent replay passing, eight true settings retained at both stages, and two eligible rivals in every packet, `SIGNAL` requires at least one combined hard-rival rejection in at least 6/8 packets. Under those same prerequisites, zero combined hard-rival rejections gives `NOTHING`. Incomplete eligible coverage, invalid controls or replay, a cap, or combined rejections in 1–5 packets give `UNCLEAR`. No Eye data, chart fitting, plaintext recovery or owner recovery gate is part of W033.
- **Scope.** Repository inputs are the named W033 queue section, rules and data conventions, the targeted ledger and map entries, the gathered idea, the W018 report and the two W018 scripts. The current research brief supplies context. Writes are limited to this note, `scripts/work/W033/` and `results/work/W033/`.

## What was run

`python3 -B scripts/work/W033/screen.py > results/work/W033/closure.json` ran the frozen seed and rival menus at 2026-12-03T09:03:34Z in 0.059 seconds on Python 3.9.6. It recorded each ciphertext, each rival's eligibility evidence and the two closure stages for all eight true settings. The receipt pins the protocol section and both W033 and W018 source files by SHA-256. [Screen](../../scripts/work/W033/screen.py) · [Receipt](../../results/work/W033/closure.json)

`python3 -B scripts/work/W033/replay.py > results/work/W033/replay.json` ran immediately afterward, ending at 2026-12-03T09:03:35Z after 0.600 seconds. The independent graph replay checked all 128 eligibility decisions and all 16 scored stages, including component counts and collision lists. Independent numeric encoding and inversion agreed on all 624 plant positions. The two receipts total 81,185 bytes. [Independent replay](../../scripts/work/W033/replay.py) · [Verification receipt](../../results/work/W033/replay.json)

## Results

The true settings had zero known-chart discrepancies in either span and zero forced collisions at either stage. The packets used 45–59 of the 83 chart labels.

| Rival menu | Packet/settings | Failed known-chart check in both spans | Had an all-direct pair | Eligible |
| --- | ---: | ---: | ---: | ---: |
| Five period permutations | 40 | 40 | 40 | 0 |
| Eleven cyclic shifts | 88 | 88 | 88 | 0 |
| Total | 128 | 128 | 128 | 0 |

The period permutations had 1–5 directly colliding label pairs per trial and the shifts had 2–5. At seed `202612030330`, the first rival, periods `(3,7,5)` with shift zero, disagreed at 11 of 12 source positions in the first window and all 12 in the second. It had five directly colliding label pairs, including labels 14 and 52. This candidate was ineligible under the fixed rule.

Zero of eight packets supplied two eligible rivals. There were no graded hard-rival outcomes or indirect collision witnesses, which triggers the fixed `UNCLEAR` verdict for incomplete coverage. No readable text was generated.

## Limits

The observed direct collisions apply to this finite cohort, its two copy spans and its 16 rival settings per packet. Rejection power on hard rivals, whether the second window adds such rejections, and whether other spans or fresh packets would yield eligible rivals remain unknown. The screen does not decide finite-cube feasibility or infer a chart. It carries no owner recovery-gate credit.

## Next

Before generating fresh plants, use the index maps to choose window boundaries and rival settings where explicit ties never join all three axes of the same pair of output positions. Repeated labels can still create direct collisions across positions, so keep the same packet-level eligibility check. Estimated cost 45 minutes.

WORK_SUMMARY id=W033 verdict=UNCLEAR readable=no gate=none eye_data=no minutes=4
