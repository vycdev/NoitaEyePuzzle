# Tracker cyclic-embedding test — October 29, 2026

No readable Eye text appeared. The frozen cyclic-embedding proxy is **too weak at eye length**: neither tracker reaches the required 80% packet-level power in either direction against either deck arm. **Stage 4 was not run; Eye V and its corrected p-values are unavailable.** This leaves the published noncommuting Eye maps insufficient to reject these tracker variants through this detector/statistic. It does not establish compatibility or equivalence.

## Scope, freeze and clocks

Owner/orchestrator Tier 1, three-hour measured awake cap including delivery. Conservative start **2026-10-29 08:16:55 UTC**. Charge the greater of elapsed UTC and the same venv-Python monotonic elapsed plus its initial charge; the Mac is owner-declared never sleeping. Report-data checkpoint **676.810 seconds**; final checks/Git continue under the same cap. [Clock](../results/tracker_cyclic_embedding_20261029/CLOCK.jsonl), [clock base](../results/tracker_cyclic_embedding_20261029/CLOCK_BASE.json).

Isolated branch `codex/tracker-cyclic-embedding-20261029`, launch `96c48e38`. Stages1–3 used synthetic data only. All nine exact public book hashes, unchanged step 79 encoders/key priors, step 76 `totalEye(.6)`, iteration 58 detector, reset/opening tree and forced 30/35 lags are retained. No baseline eight-voice T01 cohort was rerun. Published all-nine card, PMG-powers and F3 facts were prior knowledge; no fresh target holdout is claimed. No source/key-law tuning, outcome-based replacement or changed passage threshold.

The pre-plant [protocol](../results/tracker_cyclic_embedding_20261029/PROTOCOL.json) SHA256 is `0c6baad9903c4ead5fe5848fcb6e3639bbec5c199846cf98635d914093533774`. The sole primary statistic source SHA256 is `2a70c267751200bed5de8678b00d9b37dc62a9f71a31631d2d89977b76de84e6`. There is no secondary statistic. The frozen target choice was a rerun of the unchanged detector, since tail trimming needs ordered occurrences; that adapter was never invoked and no raw/cached Eye packet or MAPS.json was read or hashed in this run.

## Stage 1: one deterministic obstruction proxy

For each canonical detected passage (orientation i<j), discard its first eight aligned positions and form the partial map f from the remaining symbol pairs, collapsing repeated arrows. For every unordered pair f,g, add:

1. The number of disagreements on their common domain, **only if** they share at least one nonidentity arrow.
2. The number of labels x at which both f(g(x)) and g(f(x)) are defined and differ.

V is the unnormalized sum. Each source label is counted once per map pair in each term; witnesses can overlap. Powers of one 83-cycle commute, and sharing any arrow fixes their exponent modulo 83, so such a power family has V=0. This is a necessary-condition proxy, **not** an exact minimum deletion count or a sufficient cyclic-embedding test. V=0 can miss other obstructions. The eight-position trim is pinned even for two and four voices; spaces, unsynchronized previous outputs and incidental detected passages can still violate the conditional tracker law.

All three hand-built [oracles](../results/tracker_cyclic_embedding_20261029/ORACLES.json) pass:

| Oracle | Hand calculation | V |
| --- | --- | ---: |
| Full restrictions of shifts 0, 1, 2, 82 | Powers commute; shared arrows agree | 0 |
| f:0→1,1→2 and g:0→1,1→3 | One shared-arrow disagreement plus one commutator failure | 2 |
| f(x)=x+1,g(x)=2x modulo 83 | Shared 1→2; 82 disagreements plus 83 commutator failures | 165 |

The explicit tail-trim wrapper gives 2 despite conflicting discarded prefixes. Another 256 random partial-map cases match an independent loop over 83 labels and are invariant under conjugate relabelling. All checks completed before the first new plant. Failure would have stopped the entire task.

## Stage 2: packet-level power pilot

Fresh 64 packets per T_v2,T_v4,m8,full XGAK, 32 EN/32 FI, shared source hashes per trial. Full XGAK is a separate historical key prior, not a proved infinite-m endpoint. Pilot distributions:

| Law | Zero V /64 | Median V | Central95% | Maximum V |
| --- | ---: | ---: | --- | ---: |
| T_v2 | 16 | 15.5 | 0–332 | 366 |
| T_v4 | 15 | 26 | 0–351 | 375 |
| m8 | 2 | 795 | 0–3376 | 3818 |
| full | 2 | 946.5 | 0–3182 | 3624 |

As in step 79 Stage5, use the 64 observed values as the empirical plug-in distribution for one independent packet and 400 iid reference packets. Integrate reference-count variability exactly. Inclusive two-sided add-one rank p is multiplied by 3; rejection at corrected p<.05 means the smaller inclusive reference count is at most 2. Power estimates are conditional on the empirical pilot, not population guarantees. Shared source pairing is preserved in generation; power integrates an independent target/reference comparison, not a paired two-sample test.

Forward means a tracker packet outside a deck reference; reverse means a deck packet outside a tracker reference. Both reference arms are reported. The frozen gate uses the smaller deck-arm power in each direction and allows either direction of either variant to open Stage 4. In fact **every individual comparison also stays below 0.80**, so pooling/minimum choices do not change this stop.

| Tracker | Deck arm | Forward power | Reverse power |
| --- | --- | ---: | ---: |
| T_v2 | m8 | 7.3984e-05 | 0.704706 |
| T_v2 | full | 7.40602e-05 | 0.78284 |
| T_v4 | m8 | 6.93599e-05 | 0.703134 |
| T_v4 | full | 6.94056e-05 | 0.767211 |

**Pilot FAIL: too weak at eye length.** Large median separation does not substitute for single-packet power. Sparse/zero-V deck packets and overlapping tails prevent the requested reliability. Stage 3 still runs; no redefinition or alternative Eye statistic is substituted. [Pilot values](../results/tracker_cyclic_embedding_20261029/PILOT_VALUES.json), [exact power](../results/tracker_cyclic_embedding_20261029/PILOT_POWER.json).

## Stage 3: fresh400-packet full-card confirmation

Fresh 400 packets per law,200 EN/200 FI, disjoint trial IDs from the pilot and identical source hashes within each three-law trial. The full marathon7 card is scored unchanged. Scalar acceptance requires the published Eye display inside the inclusive inverse-empirical-CDF central 95%, order statistics 10 and 390 at n=400. At least 40/400 packets must reach each structure threshold; triangle also requires zero timed failures. These are fixed card acceptance rules, not p-values or universal cipher-family exclusions.

| Law | Entire card | Failed items | All six structure jointly | V central 95% | V median |
| --- | --- | --- | ---: | --- | ---: |
| T_v2 | PASS | none | 150/400 | 0–285 | 22.5 |
| T_v4 | FAIL | flatness, b | 101/400 | 0–233 | 8 |
| m8 | PASS | none | 292/400 | 0–2907 | 709.5 |

The two-voice pass applies to this fresh cohort; the earlier 128-packet failure remains unchanged. Its body-flatness pass is close to the upper tail, with 11/400 values at or above the published Eye value.

| Law | Scalar | Published Eye | Central95% | <= / >= Eye | Card |
| --- | --- | ---: | --- | --- | --- |
| T_v2 | flatness | 155.447 | 84.1655–158.356 | 386 / 14 | PASS |
| T_v4 | flatness | 155.447 | 82.0643–152.537 | 392 / 8 | FAIL |
| m8 | flatness | 155.447 | 110.674–207.494 | 209 / 191 | PASS |
| T_v2 | b | 110.904 | 56.3288–111.662 | 389 / 11 | PASS |
| T_v4 | b | 110.904 | 56.8973–105.03 | 392 / 8 | FAIL |
| m8 | b | 110.904 | 65.6142–123.979 | 359 / 41 | PASS |
| T_v2 | bc | 92.269 | 56.9257–105.747 | 332 / 68 | PASS |
| T_v4 | bc | 92.269 | 58.7041–107.035 | 338 / 62 | PASS |
| m8 | bc | 92.269 | 67.9042–130.463 | 202 / 198 | PASS |
| T_v2 | T_b | 7116.509 | 6661.21–7713.11 | 254 / 146 | PASS |
| T_v4 | T_b | 7116.509 | 6645.51–7524.71 | 281 / 119 | PASS |
| m8 | T_b | 7116.509 | 6739.71–7509.01 | 255 / 145 | PASS |
| T_v2 | T_bc | 6863.093 | 6662.84–7348.71 | 123 / 277 | PASS |
| T_v4 | T_bc | 6863.093 | 6645.51–7332.43 | 181 / 219 | PASS |
| m8 | T_bc | 6863.093 | 6742.95–7721.65 | 53 / 347 | PASS |
| T_v2 | EW_b | 0.088 | -0.22502–0.234318 | 307 / 93 | PASS |
| T_v4 | EW_b | 0.088 | -0.201042–0.222329 | 309 / 91 | PASS |
| m8 | EW_b | 0.088 | -0.147764–0.277409 | 229 / 171 | PASS |

Each structure cell gives threshold hits /400 followed by the empirical central 95% of the numeric statistic. Closure intervals remain bounded/unknown where the exact counter capped.

| Structure item | Threshold | T_v2 hits; central 95% | T_v4 hits; central 95% | m8 hits; central 95% |
| --- | ---: | --- | --- | --- |
| passages | 18 | 266; 0–62 | 215; 0–58 | 320; 1–73 |
| extras | 13 | 287; 0–62 | 230; 0–58 | 330; 1–73 |
| max_offsets | 4 | 250; 0–4 | 191; 0–4 | 321; 1–4 |
| closures | 69 | 265; 0–264472 | 217; 0–177035 | 310; [0–0]; [529625–578838] (endpoint bounds) |
| noncommuting | 119 | 170; 0–646 | 129; 0–500 | 324; 0–2940 |
| triangle_agreements | 25 | 277; 0–31 | 186; 0–30 | 322; 0–33 |

All three cohorts have **zero adjacent doubles in every packet**. The unchanged exact length 8 lexical closure counter keeps its 3 s/packet cap. Original capped exact counts remain null with their status preserved. The unchanged step 79 certificate may prove only ≥69 through 69 distinct legal elementary cycles; every witness is independently replayed for length, orientation, unique lexical representative, zero net offset and nonempty timed overlap. Remaining unknown predicates propagate as hit/joint ranges, never failures or invented exact counts. There are **2 exact-counter caps** and **0 unresolved closure-threshold predicates**. [Certificates](../results/tracker_cyclic_embedding_20261029/CLOSURE_CERTIFICATES.json), [full card receipt](../results/tracker_cyclic_embedding_20261029/CONFIRMATION.json), [compact packet rows](../results/tracker_cyclic_embedding_20261029/CONFIRMATION_VALUES.tsv).

## Stage 4: withheld by the frozen power gate

**NOT_COMPUTED.** Eye V, two-sided ranks and corrected p-values for T_v2,T_v4,m8 are unavailable; no cyclic-test REJECTED/COMPATIBLE verdict is assigned. The planned Bonferroni-3 attainable floor was **6/401=0.014962594**. The full-card verdicts above use only historical published constants and fresh synthetic distributions. They must not be substituted for an unrun cyclic-embedding test. [Target stop receipt](../results/tracker_cyclic_embedding_20261029/EYE_RESULT.json).

## Verification, limits and delivery

All **1,456 supplied-key packet roundtrips /1,495,312 characters** pass (256 pilot plus 1,200 confirmation); no unknown key or candidate Eye plaintext is fitted. Native/JS detector counts match on all 1,200 confirmation packets. Independent code recomputes V on all 256 pilot packets and all three card summaries; 400 source-pairing checks, 400 distinct key hashes per confirmation law, balanced language counts and disjoint pilot/main IDs pass. The rank-tail integration agrees with direct finite multinomial enumeration within 2.22e-16. [Validation](../results/tracker_cyclic_embedding_20261029/VALIDATION.json), [preservation audit](../results/tracker_cyclic_embedding_20261029/SOURCE_AUDIT.json).

This is conditional on nine finite books and the manufactured copy/opening/source law. The proxy loses information and measures potentially dependent violations. Neither a failed power pilot nor scalar card incompatibility proves a whole tracker family impossible. No readable Eye text, recovery-gate credit, cipher SIGNAL or Tier2 promotion occurs. The 98% plus proven-equivalence owner gate is unchanged.

All task/temp/cache/bulk writes stay repository-local. No private fixture/historical plaintext answer, scratch traversal, game/saves/login, download/install, contact/external research post, other-process intervention, system/power setting or power/event log is accessed. One sequential controller plus one single-threaded Node/native child; numerical/UV/V8 pools 1, no subagents or busy waits, helpers awaited. Historical sources/receipts and AGENTS.md are unchanged. Pending idea rows are folded/deleted, the ledger has five plain-English daily sentences, and the existing fingerprint map node is updated. Checks and Git delivery remain charged to the same cap.

NEXT: Calibrate an aligned-tail passage selector on fresh two-voice/four-voice tracker and deck plants, measuring map purity and packet-level power before any Eye use.

Delivery checks passed at 2026-10-29T08:32:00.750481+00:00 (905.750 charged seconds): map rebuild, 11/11 map tests, all 12 report links and staged artifact budget. A delivery-note helper error was limited to final clock formatting and is corrected in CHECKS.json; scientific results are unchanged. Git integration/push follows under the same cap.
