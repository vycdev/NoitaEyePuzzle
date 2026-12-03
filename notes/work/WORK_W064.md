# W064 — Check greedy extensions at the last two-Clear survivor (Codex worker, GPT-6.2 Sol, 2026-12-03T09:43:26Z–2026-12-03T09:56:17Z UTC)

## Result

Forward E3 forces the last W031 survivor to insert the same dictionary extension twice before its first Clear.
Every available chart puts label 13 at index 47, so the two occurrences of label 60 at CSV indices 16 and 28 have following phrases that begin with the same seed.
The capacity argument was checked independently against the numeric transcript and rebuilt from all 411 physical eye orientations in E3.
This closes W031's 30-entry cap for the declared always-growing greedy LZW menu. Larger seeds, other framing, and the plaintext remain open.

## Test as fixed before running

Fixed at 2026-12-03T09:44:28Z UTC, before accessing E3 or generating controls.

Use the sole W031 survivor at the 30-entry cap. Read forward E3 (east3) from `data/derived/trigrams.csv`, drop CSV index 0, reset at every label 53 or 63, and prepend exactly one unobserved data code in the initial segment. That code can be any of the 30 seed indices and can alias a visible label. Empty segments contribute no boundaries. All visible data labels share one fixed injective chart within E3. Use zero-based compact data indices and segment phrase positions. A visible label due by phrase position j can take indices 0 through 30+j−1 inclusive. Reuse W031's first-use calculation. For each label-slot candidate, reserve the slot and match every other visible label to a distinct allowed slot. No chart will be selected or used to decode E3.

Within each reset segment, compact entry 30+k is created at the boundary from phrases k to k+1, and its first seed equals that of the phrase at k. This includes the case where phrase k+1 itself uses entry 30+k. Build equality classes for first seeds from all forced nonseed assignments and all occurrences of each visible label within a segment. A forced seed uses its seed identity. The omitted code's first seed remains unspecified and is included as a possible parent. Test every pair of nonterminal boundaries within a segment for equality of current code and forced equality of the following first seed. Current code equality is the same visible label, or forced equality of index. The omitted code supplies no unconditional equality with another current code at D=30. A duplicated pair would require insertion of the same extension twice, which the greedy always-growing encoder cannot do.

Independently replay every candidate using cumulative prefix capacities after reservation, reusing W031's prefix-union audit. Read E3 separately from `data/derived/messages.json` for this replay. Independently recurse from each following phrase through the first within-segment occurrence of its label and the creation parent of a forced nonseed code. Compare all tested boundaries and require a parent trace for any certificate. Use original zero-based CSV coordinates for visible cells, and local zero-based phrase positions including the hidden code.

Before E3, enumerate all decoder-available fixed-index streams through lengths 5, 6 and 4 for D=1, 2 and 3 respectively. Compare literal decode and greedy re-encode with exact extension novelty. Group streams by visible equality pattern with both zero and one initial omitted code, then require matching domains to equal literal observed index support across every chart and require every certified duplicate to hold for every underlying stream. Also test all ordered pairs of nonempty D=2 segments of length at most three, using a common chart with one Clear and one omitted first code, for across-reset pooling and alias coverage. Include the legal next-index stream [0,2,3], the non-greedy available stream [0,1,0,3] whose adjacent pairs are unique, a duplicate cut by a reset, and greedy two-Clear D=30 plants carrying a synthetic missing first code, with 32 seeds from `random.Random(20261203064)` in one deterministic draw sequence. These are soundness and sensitivity controls for an exact logical condition. No statistical claim or p-value is planned.

Menu size is one inherited setting. With matching controls and an independently replayed forced duplicate, report NOTHING for the W031 cap and state the certificate. If there is no forced duplicate, report UNCLEAR for greedy feasibility. A failed implementation control blocks grading. Always-growing per-segment dictionaries with single-symbol seeds, the stated trim and one omitted seed are part of the scope. There is no unknown-key recovery gate and no E3 decode.

W008 checked repeated ordered code pairs and W031 proved the upper bounds on available data indices. The research map's `canonical-lzw-extension-novelty-calibration` work tested fixed supplied indices on synthetic streams and did not screen an unknown chart. This test extends W031's availability result to all available charts for its one survivor. [W031](WORK_W031.md), [W008](WORK_W008.md), [Research map](../../data/research-map.json), [Idea ledger](../IDEAS.md)

### Follow-up 1 — A short certificate from the physical rows

Fixed at 2026-12-03T09:49:25Z UTC after the main screen and replay. Reconstruct E3's trigram values from the eye orientation rows in `messages.json`, with exactly one use of every physical eye, and require equality with the E3 CSV from index 0 onward. Use forward E3 and the original settings only. For the one duplicate reported by both implementations, try to prove the following code's index from a single saturated prefix and a single occurrence setting its upper bound. Verify every binding cell from that physical reconstruction. Count exactly the available charts before the greedy constraint by multiplying choices in increasing deadline order. Independently count the charts pinned to each candidate for the one code used in the certificate, in decreasing slot order using the number of unassigned labels eligible for each slot, with explicit skipped slots. Check that the pinned counts sum to the total; do not construct any chart.

Test minimality within this certificate by relaxing each of the 47 earlier labels' deadline bounds in turn, then separately relaxing the following code's single tight upper-bound fact. Leave the other facts intact. For each relaxation ask whether at least one other slot for that code has a positive exact count. Also remove each selected physical occurrence individually from the first-use calculation without moving any clock position. This measures redundant observation support, while keeping all resets and target settings fixed. A failed cross-check invalidates the compact certificate. Any robustness reported is limited to this proof and these relaxations.

### Follow-up 2 — Matched controls with the same capacity pressure

Fixed at 2026-12-03T09:51:25Z UTC after the compact certificate was reproduced. The initial D=30 positive controls exercised next-index and omission but had no forced creation-parent joins. Construct 32 synthetic matched pairs, 16 single-parent and 16 chained-parent pairs, with `random.Random(20261203464)`. Use a 30-entry seed, four segments of 70, 20, 18 and 26 codes including the omitted initial seed, 66 visible data labels and exactly the E3 tight prefixes j=13 through 18. In three segments, schedule all 30 distinct seed codes by j=13 with seed 28 first due at j=13, and use an all-one-seed run in another segment to put indices 30 through 47 at their earliest legal positions. In the first segment make repeated code 0 occur at j=16 and 28. Give code 47 either seed 2 as its first seed (through j=17) or the first seed of next-index code 46 at j=17 (through j=16). In the canonical control, place code 47 at j=31 and put code 46 (single parent) or 45 (chained) at j=29. Exchange these two positions for the non-greedy partner. Hold lengths, the label histogram, markers, all availability domains and the absence of repeated ordered code pairs fixed. Vary source prefix order and valid seed-code tails independently per pair. Require every control to pass literal re-encoding and have no forced duplicate, and every transposed partner to remain decoder-available, fail greedy re-encoding and have a matched and independently replayed duplicate at j=16 and 28. Compare both variants to the same fixed decision rule. No Eye fitting or statistical claim.

## What was run

Python 3.9.6 with `-B`, one process at a time. The Eye screen began after the pre-Eye controls passed at 2026-12-03T09:48:05Z UTC. All files below are confined to W064.

| Script under `scripts/work/W064/` | Completed workload | Runtime | Receipt |
|---|---|---:|---|
| `controls.py` | 6,503 available fixed streams, 1,024 ordered two-segment controls, hand cases and 32 greedy D=30 plants | 10.088 s | [Controls](../../results/work/W064/controls.json) |
| `screen.py` | One Eye setting, 3,056 reserved-slot matches and 2,953 within-segment boundary pairs | 0.079 s | [Screen](../../results/work/W064/screen.json) |
| `audit.py` | 3,056 prefix-capacity checks, all 50 same-code pairs and the duplicate's parent path | 0.071 s | [Replay](../../results/work/W064/replay.json) |
| `certificate.py` | 411 physical orientations, 48 pinned counts, and 48 relaxations each by bound and by occurrence | 0.351 s | [Certificate](../../results/work/W064/certificate.json) |
| `matched_controls.py` | 32 canonical and 32 transposed streams under target-like capacity constraints | 6.419 s | [Matched controls](../../results/work/W064/matched_controls.json) |

The matched-control generator initially missed the required saturation profile: its tail could introduce two seeds too early, and the hidden 0 could fail to reappear visibly by j=13. Reserving those early uses in the generator enforced the declared profile for all 32 pairs. The decision rule and Eye input stayed fixed.

## Results

The source contains 137 trigrams including the dropped frame at CSV index 0. In forward E3, only label 63 of the declared pair occurs, at CSV indices 70, 91 and 110. The four segment lengths including the omitted seed are 70, 20, 18 and 26, with 130 nonterminal boundaries. Matching retained 1,967 of 3,056 label-slot candidates across 66 distinct visible data labels. Six first-use deadlines j=13 through j=18 were saturated. The five singleton assignments, in increasing slot order, were 67→43, 65→44, 37→45, 0→46 and 13→47.

| Fact | E3 observation |
|---|---|
| Indices 0 through 46 are full | By local phrase j=17, 47 distinct visible labels other than 13 have already occurred. The certificate gives one binding CSV coordinate per label. |
| Label 13 must be index 47 | Label 13 occurs at CSV index 89, local phrase 18 after the first Clear, so its upper bound is 30+18−1=47. |
| First boundary adds the extension | CSV indices 16→17 in the first segment contain labels 60→2. |
| Second boundary would add it again | CSV indices 28→29 in that segment contain labels 60→13. Entry 47 was created at the first segment's boundary 17→18, so its first seed equals the first seed of label 2 at CSV index 17. |

Both boundaries start from the same phrase for label 60. They therefore append the same seed to that phrase. The first insertion makes the longer phrase available at the second occurrence, where the greedy encoder must extend the match. The replay found one forced duplicate among the 50 boundary pairs with matching current codes. Its two ancestry paths converge at CSV index 6, an earlier use of label 2. The short certificate needs only the one forced index and the shared creation parent at CSV index 17. [Replay](../../results/work/W064/replay.json), [Certificate](../../results/work/W064/certificate.json)

The available-chart count is approximately 1.046 × 10⁶⁴, or 212.67 bits, before the greedy constraint. Including the 30 options for the omitted seed gives approximately 3.138 × 10⁶⁵ chart-and-seed combinations. Both exact counting orders agree. Every combination requires the duplicate. Weakening any one of the 47 abstract early bounds admitted slot 46 for label 13, and weakening label 13's upper bound admitted slot 48. When a single physical observation was dropped from the deadline calculation, 19 of the 47 early labels still had another qualifying occurrence. The other 28 early observations and the binding occurrence of label 13 each admitted an alternate slot under that one-observation relaxation. [Certificate](../../results/work/W064/certificate.json)

The tiny oracle agreed with the literal greedy re-encoder on all 6,503 available code streams, of which 1,846 were canonical. All 14,027 tiny chart-and-omission cases across 589 visible patterns agreed with the reported slot domains, and every forced duplicate held under every compatible chart. The hand controls exercised the legal next-index case, the unique-adjacent-pair non-greedy example, a reset between otherwise repeated pairs, and a duplicate proved with an unknown chart. The 32 initial D=30 plants retained every supplied code assignment and exercised 380 next-index events and 32 hidden-seed aliases. The 32 matched pairs supplied 592 next-index events on each side and seven to eight forced parent joins per stream. All canonical partners re-encoded exactly. Each transposed partner remained decoder-available with the same histogram and availability domains, failed greedy re-encoding, and had exactly the intended forced duplicate. [Controls](../../results/work/W064/controls.json), [Matched controls](../../results/work/W064/matched_controls.json)

The Eye outputs inspected were slot domains, capacity witnesses and coordinate/ancestry traces. No chart was selected and no Eye text was generated.

## Limits

The closure combines this certificate for the sole D=30 survivor with W031's exclusions for the other tested settings and W008's repeated-pair exclusions. It applies to their exact trim and directions, two fixed visible Clear labels as the sole internal resets, at most one omitted initial data code, fixed injective indices per body or shared across bodies, and greedy dictionaries that grow at each nonterminal phrase boundary. Larger seed inventories, extra hidden codes or resets, moving label charts, and freeze or eviction remain UNKNOWN. The result gives no plaintext, recovery-gate credit or population inference.

## Next

W064's finite decision is complete. Further Eye testing inside the fixed setting cannot change the certificate. If the family is reopened, check the first larger cap, D=31, with a separately frozen certificate menu. About 45–60 minutes.

WORK_SUMMARY id=W064 verdict=NOTHING readable=no gate=none eye_data=yes minutes=13
