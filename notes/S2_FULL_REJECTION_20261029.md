# Full-only post-divergence return test — October 29, 2026

**The full-only gate passes, the Eye reconciles at 56/900 and has S2=66, and all five full-mixing ranks are 1/401. The primary rejection survives removing E1/W1. The non-binding tracker secondary does not survive that removal in the maximum-agreement arm. No readable Eye plaintext appeared.**

Owner/orchestrator Tier 1, step 90/lane 1. Conservative UTC start **2026-10-29T10:30:33Z**, three-hour measured awake cap including delivery. The never-sleeping Mac charges the greater of UTC elapsed and monotonic elapsed plus setup. [CLOCK.jsonl](../results/s2_full_rejection_20261029/CLOCK.jsonl) records stage and arm boundaries. At most one Python controller and one single-thread Node worker run; all children are awaited.

The [protocol](../results/s2_full_rejection_20261029/PROTOCOL.json) was sealed before new plants, SHA-256 **`d42288333b477db0bfd258569838dc79a06667a2496686376de07653cef8dcf5`**. It imports step 86 protocol `de76d5806f1126df91f00bb9f890e71b784a4bd03237771b7387a4e79269feaa` and step 88 protocol `fe5f07b0f67370e041948ec03d4763901c2df4662be4f185757253d84dc16e45`. Their code, source books and historical receipts are pinned unchanged. Full mixing is the sole binding family; the tracker is an empirical secondary.

S2 pools matching ciphertext symbols at distances 1 through 32 strictly after each pair's first mismatch, for pairs with a nonempty exact prefix, truncating at the shorter body. The mismatch does not count. The framing excludes each metadata marker and preserves the nine body lengths and all 36 opening relationships. The historical 25-window instead covers `[d,d+25)` over all 36 pairs; its required reconciliation is 56/900. This is an authorized deterministic measurement, with all nine Eyes historically exposed, not a new held-out discovery or an unknown-key recovery run.

The source arms are imported unchanged: A uses the fixed natural-text background with 12% substitutions and forced/optional motif copies; B removes copies; C redraws independent natural suffixes at every opening-tree split; D uses 30% substitutions plus the same copy events; E keeps the same natural continuation except at mandatory distinct fork letters. E is maximum agreement under that construction, not a proof of a maximum over every possible source. All arms use the same nine pinned English/Finnish books and exact earlier source/key priors.

## Oracles and binding gate

[ORACLES.json](../results/s2_full_rejection_20261029/ORACLES.json) records the unchanged step 88 hand controls, all 192 step 83 saved-score replays, 16 step 86 ciphertext/source/key replays, and the first eight distinct step 88 arm-E trial seeds across full, tracker and m16: **24/24 values and all associated ciphertext/source/key records exact**. Historical replays supply validation only. No new power pilot was run.

The first 64 fresh full-XGAK packets in each arm have 32 English and 32 Finnish sources. Upper95 is inverse-ECDF rank 61 of 64.

| Arm | Median S2 | Upper95 | Maximum | Gate |
| --- | ---: | ---: | ---: | --- |
| A | 11 | 24 | 49 | PASS |
| B | 12 | 25 | 43 | PASS |
| C | 12 | 26 | 33 | PASS |
| D | 13 | 27 | 29 | PASS |
| E | 13 | 21 | 31 | PASS |

Every upper95 is at most 40, so the full-only gate passes. These 320 packets are retained among the 2,000 full references. No result from tracker or finite-swap cohorts can block or rescue this gate. [GATE.json](../results/s2_full_rejection_20261029/GATE.json) is the compact receipt.

## References, sole Eye measurement and primary verdict

All planned cells completed, with no budget cuts: full **400 per A–E** (200 English/200 Finnish), tracker **400 per A,E**, and each of m8/m16/m32 **128 per A,D,E** (64 English/64 Finnish). Full gate packets count once. Every law shares sources with the matching full trials; every cell covers all nine books and uses distinct keys. Fresh namespace base is **90,000,000**. Descriptive namespaces listed in the protocol are reserved but unused: as the frozen allocation and implementation specify, descriptive packets use the matching full-reference trial IDs to pair their sources. No old plants are fresh references.

The sole raw read of `data/derived/messages.json` first computes and seals the 25-window reconciliation. It reproduces **56/900** exactly, then invokes the unchanged S2 implementation. The Eye has **S2 = 66/1,152** opportunities. All 36 pair rows, first mismatches, exact equal-output distances and the historical-window rows are in [EYE_S2.json](../results/s2_full_rejection_20261029/EYE_S2.json). The E1/W1 pair contributes 18 of the 66 returns. No language text, candidate key or decoder is sought.

| Full arm | n | Median | Upper95 | Central95 | Maximum | References ≥66 | Add-one p |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| A | 400 | 12 | 27 | 5–30 | 53 | 0 | 1/401 = 0.00249377 |
| B | 400 | 12 | 26 | 4–30 | 46 | 0 | 1/401 = 0.00249377 |
| C | 400 | 12 | 26 | 4–30 | 39 | 0 | 1/401 = 0.00249377 |
| D | 400 | 13 | 25 | 5–29 | 50 | 0 | 1/401 = 0.00249377 |
| E | 400 | 12 | 26 | 4–31 | 41 | 0 | 1/401 = 0.00249377 |

The primary intersection-union rule passes: every one-sided inclusive add-one rank is below .05, with max p **0.00249377** and floor **1/401**. No multiplicity correction is applied to this intersection-union claim. [RANKS.json](../results/s2_full_rejection_20261029/RANKS.json) and [REFERENCES.json](../results/s2_full_rejection_20261029/REFERENCES.json) contain the exact values.

**Full mixing cannot produce the Eye's post-divergence returns under any tested source law, including the maximum-agreement arm**, in the sense of the predeclared empirical rejection rule. This rejects the frozen full-XGAK random-key/source priors across all five tested arms; it is not a mathematical impossibility theorem for every legal key, every source law or all deck ciphers. The statistic and historical 56/900 were motivated by already published Eye structure; this is a frozen new reference comparison, not an independent discovery of that structure. No readable Eye plaintext appeared, no cipher SIGNAL or Tier 2 promotion is claimed, and the 98%-plus-proven-equivalence recovery gate is untouched.

## Non-binding tracker secondary and robustness

| Tracker arm | n | Median | Upper95 | Central95 | Maximum | References ≥66 | Add-one p |
| --- | ---: | ---: | ---: | --- | ---: | ---: | ---: |
| A | 400 | 11 | 27 | 4–37 | 76 | 1 | 2/401 = 0.00498753 |
| E | 400 | 9 | 54 | 0–68 | 214 | 12 | 13/401 = 0.03241895 |

The non-binding empirical intersection-union secondary passes initially, max p **0.03241895**. The maximum-agreement arm has a low median but a much heavier upper tail, reaching 214; its central95 includes 66 even though the inclusive upper one-sided p is below .05. This is consistent with the pre-existing synchronization concern, without asserting that observed output equality proves internal synchronization. T_v2 has no justified chance-only bound. Any statement that this secondary rejects T_v2 applies only to these sampled source/key priors, is source-sensitive, and is not robust to the predeclared pair removal.

Removing the whole E1/W1 comparison from the Eye and every reference gives **48/1,120** Eye returns. The same ranks are:

| Law | Arm | References ≥48 | Add-one p | Below .05? |
| --- | --- | ---: | ---: | --- |
| full | A | 2 | 3/401 = 0.00748130 | Yes |
| full | B | 0 | 1/401 = 0.00249377 | Yes |
| full | C | 0 | 1/401 = 0.00249377 | Yes |
| full | D | 1 | 2/401 = 0.00498753 | Yes |
| full | E | 0 | 1/401 = 0.00249377 | Yes |
| T_v2 | A | 5 | 6/401 = 0.01496259 | Yes |
| T_v2 | E | 28 | 29/401 = 0.07231920 | No |

**The full-mixing verdict survives. The tracker secondary verdict changes and does not survive.** [ROBUSTNESS.json](../results/s2_full_rejection_20261029/ROBUSTNESS.json) records these decisions. There is no further pair exclusion or threshold adjustment.

## Source-conditional finite-swap descriptions

Central95 uses inverse-ECDF ranks 4 and 125 of 128. These intervals describe each fixed source/key law and are **not an m bracket**, a parameter estimate, a family exclusion or evidence that the Eyes use one of these encoders.

| Arm | Law | Median | Central95 | Contains Eye S2=66? |
| --- | --- | ---: | --- | --- |
| A | m8 | 237 | 154–339 | No |
| A | m16 | 111 | 55–174 | Yes |
| A | m32 | 38 | 16–85 | Yes |
| D | m8 | 152 | 84–231 | No |
| D | m16 | 67 | 32–123 | Yes |
| D | m32 | 28 | 8–62 | No |
| E | m8 | 491 | 403–591 | No |
| E | m16 | 245 | 180–343 | No |
| E | m32 | 93 | 60–144 | Yes |

The containing cells are **A/m16, A/m32, D/m16 and E/m32**, conditional on their source laws. As a descriptive check on earlier power findings, the m8 and m16 medians remain well above full in A,D,E; no new power gate was run or retroactively substituted.

## Validation, preservation and delivery

All **3,952 fresh packets / 4,058,704 characters** decode exactly under their supplied keys and have **zero adjacent doubles**. Geometry and all 36 opening lengths pass on every packet; all **1,184 arm-E packets** pass the nonfork-agreement audit. Every cell has equal English/Finnish counts, all nine books, distinct keys and distinct trials. Sources are exactly paired across the laws at common trials. All 15 synthetic packet-file I/O audits exclude raw Eye and scratch reads.

The independent Python expression matches **every S2, historical25, drop-pair, opportunity and per-pair field on 16 seeded random fresh packets and the saved Eye bodies**. This uses no second raw Eye read. The JavaScript helper internally accumulates distance-band components while producing per-pair distances, but no extra Eye ratio/statistic is retained or ranked. [VALIDATION.json](../results/s2_full_rejection_20261029/VALIDATION.json) records the checks.

Three complete reference array files reproduce byte-for-byte from their original job seeds, totalling **6,630,262 bytes**:

| Reference file | Bytes | SHA-256 |
| --- | ---: | --- |
| full A first64 | 530,207 | `87905789fb0c1334b192c0a9333f42358bdf1a901dead1103dd314af6cd07c96` |
| full A remaining336 | 2,783,933 | `705cb866e32f9c3fc26307ab8249bd38cfaf6ad74287259099fd56d2a226d9f7` |
| tracker E all400 | 3,316,122 | `8672c815aea9935b8442951e0e3fd942a230aac4c08e2d0322db7fde552326cf` |

[SEED_REPLAY.json](../results/s2_full_rejection_20261029/SEED_REPLAY.json) records both sides of each comparison. Replays are validation only and never increase reference denominators. Research, independent checks and byte replay completed at **2026-10-29T10:36:04.687985Z**, after **331.688 charged seconds**; documentation, map checks and Git delivery remain charged to the same three-hour cap.

The ignored bulk manifest records **76 files / 40,246,616 bytes**, with exact sizes and SHA-256 values in [GENERATED_MANIFEST.json](../results/s2_full_rejection_20261029/GENERATED_MANIFEST.json). [REPRODUCE.md](../results/s2_full_rejection_20261029/REPRODUCE.md) gives exact launch/replay commands, dependencies, seed allocation and overwrite guards. No package installation or download was needed. All task, temporary, log and cache writes stayed inside this repository; no other clone was needed or written. No helper was detached or left running.

All historical source/code/protocol pins verify after the run, and AGENTS.md is unchanged. There was no Eye fit, private fixture or historical plaintext-answer access, game/save data, login, contact, external research post, other-process intervention, system/power setting change or power/event-log access. No recovery gate was drafted or run, and no statistical result is promoted to cipher SIGNAL or Tier 2.

Lane 1 checked freshly fetched origin/main for all pending ledger fragments, specifically step 84 and step 89. **Neither requested fragment nor any other pending IDEAS fragment was present**, so **zero pending rows were folded or deleted**. The local and remote base was `e9bf26b1758d32801a0c55b9b7acab4d4e48af48`. Seven Tier 1 rows and a five-sentence plain-English daily summary were added; the existing mixing-strength node was updated. The map rebuilt with 229 nodes, 7 routes and 67 scoped exclusions; **all 11 map tests passed**. The staged artifact-budget result and final precommit checkpoint are in DELIVERY.json and CLOCK.jsonl.

NEXT: Derive a dependency-aware tail bound for S2 under the frozen full-XGAK key prior, using synthetic checks only.
