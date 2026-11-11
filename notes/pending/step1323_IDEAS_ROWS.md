# Step1323 — READERSTEP, lane 3

The all-spacing same-glyph return screen is unpowered: correct-spacing L1249 detections are EN 3/10 and FI 5/10 against the required 8/10 each. The mandatory stop leaves the Eye spacing question unanswered; no raw Eye scan, key fit or readable text occurred.

|Date / Tier / ID|Hypothesis and expected observation|Test|Result and numerical receipt|
|---|---|---|---|
|2026-11-11 / Tier1 / READERSTEP1323-correctness|Evenly spaced 27-reader banks under nonzero constant advance forbid 30 residues without perturbation; the counter must preserve relabelling/reset-prefix dedup.|Eight pure-rotation controls at s3/s2, four independent counters, exact legacy sampler replay, all 41 banks/all 82 advances.|PASS: 0 planted-forbidden returns in 8/8;12,324 physical characters; published 138 replayed from committed receipt only. [Report](../READERSTEP_20261111.md).|
|2026-11-11 / Tier1 / READERSTEP1323-power|A max41 within-packet contrast must recover random planted spacing before an Eye scan.|10/arm/language;500 C0nd + 500 generic calibrations/language; unchanged 1279 repaired-S3/T source; one worker.|UNCLEAR / UNPOWERED: L1249 correct s+detected EN 3/10, FI 5/10; any-spacing L1249 EN 4/10, FI 5/10; W4 EN 6/10, FI 8/10; W8 EN 0/10, FI 3/10; C0nd EN 0/10, FI 0/10; GENERIC EN 0/10, FI 0/10. [Pilot](../../results/readerstep_1323_20261111/STAGE1.json).|
|2026-11-11 / Tier1 / READERSTEP1323-Eye|A powered depleted spacing could supply a conditional reader layout.|Only after frozen pilot pass; no key fitting or decoding.|NOT RUN: mandatory unpowered stop; top s/p/C0nd placement N/A; no width/reader-family exclusion or recovery credit.|

NEXT: Validate a predeclared short-gap reader-spacing scan on fresh matched plants, diagnosing spacing-dependent no-double conditioning before any Eye measurement.
