# Tracker versus finite-deck return-onset power — October 29, 2026

**TOO WEAK at the binding pilot. No readable Eye text appeared.** With a threshold chosen by the predeclared deck rule, the tracker flags were 16/32 under arm A and 14/32 under BE(3), both below 26/32. Independent validation is **NOT_RUN**. This synthetic result is conditional on the specified source and key priors; it neither identifies a tracker nor excludes any family.

## Freeze and method

Owner/orchestrator step 120, lane 14; start 2026-10-29 13:58:29 UTC, 9,000-second measured-awake cap including delivery, reserving 1,200 seconds. Protocol frozen at 13:59:41 UTC before any new packet; [protocol](../results/tracker_onset_power_20261029/PROTOCOL.json) SHA-256 `5ae8903bec377d6fa468c9628cf263a5be12ae77e5066d93edd34edfe3411b03`. The [clock](../results/tracker_onset_power_20261029/CLOCK.jsonl) charges the greater of UTC and monotonic elapsed. Namespace 120,000,000; the preallocated validation trials begin at 120,100,000. The exact input pins and book list are in [provenance](../results/tracker_onset_power_20261029/PROVENANCE.json). All nine public books occur in each cell. The step106 BE wrapper hash also matches its historical implementation commitment.

For each of the 36 body pairs with a nonempty common opening and a first mismatch, count equal outputs at same-clock offsets 1–32 after that mismatch, truncating at the shorter body; E8 is offsets 1–8 divided by that count S2. A zero S2 abstains. The historical A source and exact BE(3) wrapper were paired across the unchanged T_v2, m8 and m16 encoders, with 16 English and 16 Finnish trials per cell. BE(3) retains the original wrapper's m8-based exact opening-tree and no-double plan conditioning. All 192 packet roundtrips, lengths, opening trees and no-double checks pass; plaintext sources match across the three encoders within each trial. BE(3) needed 69 plans for 32 accepted sources: 37 rejected for the opening tree and zero for doubles. The unchanged source, encoder, key and RNG implementations are shared, not independent replications.

Independent direct counting agreed exactly with step106 onset.py on 32 authenticated saved synthetic packets, including every lag count and opportunity; four hand cases cover mismatch exclusion, censoring and zero returns. [Controls](../results/tracker_onset_power_20261029/SCORER_CONTROLS.json). The verifier was written before the pilot; its hash was recorded after the pilot in [source audit](../results/tracker_onset_power_20261029/SOURCE_AUDIT.json), rather than in the frozen protocol. Independent forward implementations re-encrypted the first 16 packets in each cell exactly, and direct counts matched onset.py on those 96 packets. No failed packet was regenerated. [Independent checks](../results/tracker_onset_power_20261029/INDEPENDENT_CHECKS.json).

## Binding pilot

The four deck cells all had 32 valid E8 values. The minimum of their second-smallest values is **t = 1/7 = 0.14285714285714285**; flags use strict E8 < t. Exact Clopper–Pearson intervals below describe pilot flag proportions, not population guarantees. EN/FI flags are each out of 16; abstentions are out of 32.

| Source / encoder | Flags / 32 | 95% interval | EN / FI flags | Abstentions | Median E8 | Median S2 |
| --- | ---: | --- | --- | ---: | ---: | ---: |
| A / T_v2 | 16 | 0.319–0.681 | 9 / 7 | 0 | 0.110 | 10.5 |
| A / m8 | 0 | 0–0.109 | 0 / 0 | 0 | 0.513 | 245 |
| A / m16 | 0 | 0–0.109 | 0 / 0 | 0 | 0.596 | 113 |
| BE(3) / T_v2 | 14 | 0.264–0.623 | 7 / 7 | 0 | 0.155 | 11 |
| BE(3) / m8 | 0 | 0–0.109 | 0 / 0 | 0 | 0.468 | 83.5 |
| BE(3) / m16 | 1 | 0.0008–0.162 | 0 / 1 | 0 | 0.465 | 28 |

All four deck cells meet the at-most-one false-flag rule. Tracker-low Mann–Whitney AUCs are A/m8 **0.9512**, A/m16 **0.9756**, BE(3)/m8 **0.8174**, BE(3)/m16 **0.8003**; all one-sided p-values are below 0.01. They use packets as units, all 32 valid values per group, and the asymptotic tie/continuity correction. Both tracker flag counts fail, so the pilot fails despite passing AUC and deck conditions. The BE(3) m16 median and S2 decline substantially relative to A, and its low tail sets the threshold; these paired observations demonstrate source sensitivity within this pilot, not a general source effect estimate. Full sorted E8 and S2 distributions, exact p-values, intervals and language counts are in [PILOT.json](../results/tracker_onset_power_20261029/PILOT.json).

The pilot took 12.0 seconds; a simple fourfold validation-generation forecast was 48.1 seconds, excluding verification and delivery. The frozen failure rule stopped validation regardless of available time. There is no Eye read, hash, statistic, fitting, readable plaintext, recovery-gate credit, cipher SIGNAL or Tier 2 promotion. Other late-onset non-deck models remain possible. The overlap check found the prior late-onset and block-edit work in IDEAS and the research map; this is a fresh, source-paired packet-level power test, not a retry of the cyclic obstruction or saved-data rescreen.

All temporary and bulk files are task-local and ignored; [manifest](../results/tracker_onset_power_20261029/GENERATED_MANIFEST.json) records sizes and SHA-256. No game, private fixture, historical plaintext answer, login, download, external research post, unrelated process, power setting or event log was accessed. Single-thread pools and one awaited worker were used.

NEXT: Develop a source-robust single-packet discriminator on fresh synthetic tracker and finite-deck plants with a predeclared power gate, without Eye access.
