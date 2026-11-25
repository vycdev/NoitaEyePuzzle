# SHORTRETURN1755 · move-row pruning on L1249 practice decks

**Both checks kept all 351 dominant rows in each of the eight nine-card packets.** The four planted rows survived and the four shuffles remain unresolved, with zero full keys found. The zero-supplied line rests at seven cards. The regression reproduced the earlier readable English practice text. The pilot produced zero new readable passages. [Pilot receipt](../results/shortreturn_1755_20261125/STAGE1.json)

## Nine-card power pilot

| Packet | Dominant rows before | After return check | After failed-row probe | Return CPU s | Probe CPU s |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1750 English plant | 351 | 351 | 351 | 0.376 | 192.640 |
| 1750 English shuffle | 351 | 351 | 351 | 0.398 | 173.818 |
| 1750 Finnish plant | 351 | 351 | 351 | 0.390 | 202.312 |
| 1750 Finnish shuffle | 351 | 351 | 351 | 0.403 | 192.146 |
| 1752 English plant | 351 | 351 | 351 | 0.430 | 240.867 |
| 1752 English shuffle | 351 | 351 | 351 | 0.420 | 254.361 |
| 1755 Finnish plant | 351 | 351 | 351 | 0.340 | 220.999 |
| 1755 Finnish shuffle | 351 | 351 | 351 | 0.417 | 250.436 |

The archives held three distinct plants, so the pilot added a fresh Finnish pair from public-book slices. The pass rule required 70 rows or fewer on at least two plants and at least as much narrowing on their matched shuffles. The packets contained 737–766 consecutive same-glyph returns at gaps 2–12. All 2,808 row probes finished unresolved. [Pilot settings](../results/shortreturn_1755_20261125/PILOT_PLAN.json)

## Exactness

Let `P[x]` move a card from its position before letter `x` to its position after the advance and row move. A glyph read at time `t` starts at the reader for `x[t]`. Applying `P[x[t]]` through `P[x[t+k-1]]` must put it at the reader for `x[t+k]` if the glyph returns, and elsewhere if a different glyph is read. The relation holds for every reset order.

The return check tracks each glyph pair in distinct slots and walks the ciphertext prefix tree backward. The active reader must hold the observed member of the pair or miss both cards when another glyph is read. At a shared prefix, one update must satisfy every continuation. The candidate row stays fixed while other rows may vary across edges. An empty pair projection or the absence of a reset satisfying all projections rules out the candidate.

The independent probe assumes one row in the frozen 1752 SAT encoding and starts with up to 24 emissions per message. Replay failures extend the prefixes, and an unsatisfiability verdict rules out the row. The nominal budget was 2,048 conflicts per row. The solver counted 2,756 extra conflicts in aggregate across the 2,808 nine-card probes as it returned their verdicts. Unresolved probes retain the row. The ledger showed related guarded and supplied-letter tests.

Filtering the complete censuses preserved all 366,150 legal keys across 26 tiny sets and four full seven-card sets. The return check cut rows in 15 tiny cases and the probe in 23. The frozen seven-card rerun recovered the same 12 English keys in 358.546 CPU seconds. Its selected text matched 1,018 of 1,027 tokens and re-encrypted all nine messages. [Soundness](../results/shortreturn_1755_20261125/SOUNDNESS.json) · [Regression](../results/shortreturn_1755_20261125/STAGE0.json)

## Decision and retained files

The gate stopped the nine-card reruns after 1752's six 598.5-second caps. The fallback stayed gated, with earlier minima of 25 supplied letters at nine cards and 50 at eleven. The 83-card comparison at zero and 630 supplied letters also stayed gated. Its 26 largest banks start at 5,606,956 rows each. [Search decision](../results/shortreturn_1755_20261125/STAGE2.json) · [83-card decision](../results/shortreturn_1755_20261125/STAGE3.json)

The run started at 02:48:52 UTC on November 25 and reached the closeout checkpoint after 2,531 awake seconds. The solver helper, opened packets and keys, regression output, and probe receipts are retained under `generated/shortreturn_1755/`. The retained files total about 0.5 MB. [Manifest and replay command](../results/shortreturn_1755_20261125/CLOSEOUT.json)
