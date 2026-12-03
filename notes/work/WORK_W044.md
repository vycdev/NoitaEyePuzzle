# W044 — Calibrate the conditional-lag test for ciphertext autokey (Codex worker, GPT-6.2 Sol, 2026-12-03T09:12:30Z–2026-12-03T09:19:54Z UTC)

## Result

All 12 ciphertext-autokey plants picked their true lag out of nine candidates and cleared the shuffle threshold.
All seven scorable phase-only controls also cleared the threshold, exceeding the allowance of one. Five more control packets had at least one capped body.
The score detects the synthetic feedback law but also responds to position-dependent charts with no feedback. The qualification failed and both Eye inputs stayed unopened.
The experiment leaves ciphertext autokey on the Eyes unresolved and supplies no plaintext, key, or recovery-gate evidence.

## Test as fixed before running

Protocol recorded at 2026-12-03T09:14:28Z. This is I2257-9 from [gather step 2257](../gather/GATHER_2257.md) and its [check](../check/CHECK_2257.md). The targeted `notes/IDEAS.md` and `data/research-map.json` search found fixed additive/cyclic ciphertext-autokey trials and the [October 24 lag-four test](../LAG4_AND_ISOMORPH_PRECISION_20261024.md), which scored within-body repeats against exact-bigram Euler shuffles. Those tests did not use cross-body output collisions conditional on equal lagged glyphs. No previous run of the W044 statistic was found. The Euler sampler preserves a different set of statistics than W044 requires.

- **Source and packets.** Use only the local `data/reference_texts/kalevala_english_pg5186.txt`. From each headed rune use the verse after its title and before the next heading, stopping Rune L at `EPILOGUE`. Keep ASCII letters only and uppercase them. Use four independent packets at each planted lag, using respectively runes I–XVI for 2, XVII–XXXII for 4, and XXXIII–L for 8. In natural message order use lengths 98, 102, 117, 101, 136, 123, 118, 119, 113. For each body draw uniformly among starts that fit inside one eligible rune, rejecting windows that overlap an earlier window of the same packet. Use `random.Random` with separate streams seeded by `W044|20261203091230|<lag>|<packet 1–4>|<purpose>`.
- **Ciphertext-autokey plant.** In each packet independently shuffle 0–82 once for every possible conditioner. Encode `y[t] = P[y[t-L]][x[t]]` with A–Z represented by 0–25. The 83 charts are shared by all nine bodies. Each body starts with `L` iid uniform virtual labels. If two adjacent emitted glyphs match, redraw only the virtual history and retry the unchanged text and charts, up to 256 total draws per body. The cap applies independently per body. Virtual labels are never scored and do not enter the no-double check.
- **History-blind control.** Use the same nine source windows and new independent uniform 83-permutations, one per clock phase. Emit `y[t] = Q[t mod L][x[t]]` from phase zero in every body. Try the original window first and, on a double, draw unused nonzero cyclic shifts uniformly without replacement, up to the smaller of 256 and the number of distinct offsets. Keep the tables and phase fixed. A capped body is `UNCLEAR`; a packet with any capped body is unavailable to score. Keep all capped rows and use no replacement packets.
- **Score and shuffle menu.** Test exactly the nine integer lags 2–10. At lag `d`, collect `(y[t-d], y[t])` only for `t >= d`, pooling bodies 1–6 in training and 7–9 in test. Count ordered cross-split position pairs. Compute the fraction sharing their output among pairs sharing their conditioner, and subtract the fraction sharing their output among all cross-split pairs at that same lag. Compare exact fractions, keeping tied lags tied. Record all component counts. For each complete observed packet use 199 independent surrogate packets, shuffling each body's multiset uniformly with rejection on emitted adjacent doubles. Check each accepted histogram and absence of doubles. A 10,000-attempt cap on a shuffle body or zero conditional denominator anywhere in a nine-lag menu makes that packet comparison `UNCLEAR`. The upper tail is `(1 + # of surrogate menu maxima >= observed value)/200`; use the planted lag's value for plant qualification and the observed maximum for the history-blind and Eye screens. The null preserves body lengths, counts and no-doubles. It allows positions, openings and shared passages to move independently.
- **Qualification and target.** A plant counts only if its true lag is uniquely first and its inclusive menu tail is at most .05. Require at least 9 of 12 qualifying plants and at most 1 of 12 history-blind flags, where any history-blind menu maximum with tail at most .05 counts as a flag, including ties. Treat unavailable history-blind packets as possible flags when deciding whether the limit is guaranteed. If the diagnostic fails to qualify, the verdict is `UNCLEAR` for Eye applicability and both Eye files remain unopened. On qualification only, cross-check `data/derived/messages.json` and `data/derived/trigrams.csv` in canonical `scripts/corpus.py` order, remove the first glyph of each body as the opaque frame, and run exactly one nine-lag comparison with the same score and 199-shuffle procedure (seed `W044|20261203091230|eyes|shuffle`). A unique winner with tail at most .05 is `SIGNAL` relative to the stated shuffle null. A complete screen with no significant excess is `NOTHING`; a significant tie or incomplete comparison is `UNCLEAR`. A detected excess alone does not establish feedback or identify a key. This is a statistical qualification with no fitted recovery, so `gate=none`.
- **Checks.** Before interpreting results, replay the four integer score components by direct cross-split pair enumeration on every complete observed packet and compare known-key synthetic ciphertexts with inverse chart lookup and forward replay. Keep a compact receipt; there is no literal Eye decryption and no readability claim.

## What was run

Ran `python3 -B scripts/work/W044/conditional_lag.py synthetic` under Python 3.9.6. The synthetic stage ran from 2026-12-03T09:16:48Z to 2026-12-03T09:18:33Z, taking 104.16 seconds. Used 12 given-key plants, 12 phase-only controls, nine lag candidates, and 199 shuffle packets per complete observed packet. There were 19 complete comparisons, 3,781 shuffle packets, and 34,029 shuffle lag scores. The matched sampler accepted 34,029 body shuffles in 555,387 attempts with zero shuffle caps. The worst accepted body needed 1,383 attempts. No Eye stage ran. [Script](../../scripts/work/W044/conditional_lag.py) · [Receipt](../../results/work/W044/SYNTHETIC.json)

Direct cross-split pair enumeration reproduced all four count components for each of the 171 observed lag scores. Known-key chart inversion and forward replay checked all 203 emitted synthetic bodies, totaling 23,139 glyphs. Both arms enforced the no-double check on every accepted body. A separate receipt check reproduced the ranks, inclusive tails, qualification arithmetic, source and protocol hashes, and within-packet window disjointness. The receipt is 220,741 bytes.

## Results

| Planted lag / control period | True-lag wins meeting the tail rule | Phase-only flags | Unscorable phase-only packets |
| ---: | ---: | ---: | ---: |
| 2 | 4/4 | 2/4 | 2/4 |
| 4 | 4/4 | 3/4 | 1/4 |
| 8 | 4/4 | 2/4 | 2/4 |
| **Total** | **12/12** | **7/12** | **5/12** |

Every complete comparison had a unique winner and inclusive menu tail `1/200 = .005`. At the true lag, the plants had 2,470–2,886 same-conditioner cross-split pairs per packet. Their conditional collision excess was 4.72–6.29 percentage points above their unconditional rates. Every completed phase-only control ranked lag 2 first, and its excess ranged from 2.80 to 4.73 percentage points. At least seven flags are established even with five unknowns, so the control limit fails without imputing anything for the capped packets.

No autokey body capped. Thirteen phase-only bodies, spread across five packets, exhausted all 98–136 cyclic offsets available to their respective fixed windows and charts and are `UNCLEAR` for the diagnostic. Their other bodies were generated and verified, but no partial packet was scored. No Eye statistic or decryption was produced. There were no selected plaintext outputs to assess for readability.

## Limits

The four packets per planted lag cover one rune band apiece, so differences between lags and source bands cannot be separated. Windows were disjoint within each packet. Independently chosen windows in two different packets overlapped once. The result is a count for these particular packets and chart draws. The null keeps histograms and adjacent inequalities but erases clock-phase structure, which can make equal conditioners favor positions using the same output chart. It also erases shared openings and copies. The phase-only false hits show that this shuffle excess is insufficient to identify ciphertext feedback. Plaintext autokey, other source and chart laws, and all Eye lags remain unresolved.

## Next

On fresh synthetic packets, compare the same score with no-double shuffles that preserve per-body glyph histograms within clock phases for a fixed period menu of 2, 4 and 8. Check surrogate diversity and require power against each phase-preserving null before opening an Eye comparison. Estimated cost 45 minutes.

WORK_SUMMARY id=W044 verdict=UNCLEAR readable=no gate=none eye_data=no minutes=7
