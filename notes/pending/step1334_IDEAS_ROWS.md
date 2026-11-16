The unchanged 1321 wider four-card solver did not meet the frozen long-job rule at 50% known: English reached 618/1,027 and Finnish 596/1,027 after 4,800 seconds each, with zero certificates and gains of only 6 and 0 over 1,200 seconds. Correctness and selected-path replay passed, but no readable complete recovery appeared and no job request was written; this synthetic 29-card result gives no owner-gate or Eye credit.

|Date / step|Tier1 hypothesis and expected observation|Test|Result and numerical line|
|---|---|---|---|
|2026-11-16 / 1334 HEAVYLONG correctness|The unchanged 1321 W4 machinery and saved receipts replay.|EN/FI known-key round trips; saved 75% certificate and 50% receipt; published source/input pins.|PASS: 2/2 round trips, 1,027-character certificate, 618-character projection; 35 unchanged function bodies, 12 matching historical files, identical native binary.|
|2026-11-16 / 1334 HEAVYLONG power pilot|More time at 50% known earns a certificate with ≥1,007 correct, or ≥100-character gain in both languages.|One EN and one FI spent development plant; 511 supplied characters, names unknown; one 4,800-second call each, 2 workers.|NOTHING for the frozen queue criterion: EN 610→612→618→618; FI 596→596→596→596 at 600/1200/2400/4800s. 0/2 certificates; gains 6/0; STOP, no request. UNKNOWN for family exclusion.|

Tracked-number table receipt for lanes 1–2:

|Date|Step|Solver and family|Known letters|Budget / outcome|
|---|---|---|---|---|
|2026-11-16|1334|Unchanged 1283 smoother + exact 221,474-move rounding + 1321 W4 annealer; 29 cards, A27, names unknown|511/1027 (50% per-message prefixes)|4,800s inclusive/case, 2 workers; 0/2 development certificates; EN 618, FI 596 projected correct. Lowest qualifying tested W4 rung remains 1321's 75% (766 letters); no new 50% pass.|

Report: [HEAVYLONG_20261116.md](../HEAVYLONG_20261116.md). Receipts: `results/heavylong_1334_20261116/`. No fresh plants or nulls were generated because the frozen STOP branch forbids Stage 2; no actual Eye input or current long-job state/process was accessed. Historical readability provenance differs (1321 manual review; 1326 physical/accuracy grader; A27v3 Finnish diagnostic only); no shared automatic bilingual criterion was invented.

NEXT: Test W4 half-known recovery with initial card names supplied on the same development plants to isolate the bottleneck.
