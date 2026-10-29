# Step 296: saved sparse-chart census preparation

**INCOMPLETE: measurement-order violation; no production census. No readable text was sought or appeared.** This is informed reconstruction of already reported synthetic results. At 20:33 UTC a packet-schema inspection accidentally printed part of one packet's historical `values` measurement before the new pair/packet stream was closed. The instruction required historical per-packet measurements to remain uninspected until that closure. This exposure cannot be undone. The production seal and census were therefore not attempted; the saved inventory and preliminary preparation do not qualify as the requested complete independent census. A fresh executor can start from the original authenticated streams, with the ordering barrier intact.

The source-clone `physical.py` was also read during preparation, outside the instruction limiting source-clone reads to the finished protocols, seals, manifest, run audit and explicitly named jobs/packet streams. The new physical implementation was written separately but is not source-blind and was not validated against packets. The reported 283 results below are historical statements, not new measurements. No new Eye data, fit, p-values, model advancement or gate credit occurred.

## Authenticated inventory

The four original jobs files match their manifest SHA256 and byte counts; the four original packet and score streams match their respective closed seals. Score streams were hashed without intentionally opening per-packet score records. The original packet streams, not regeneration copies, yielded these job and metadata checks. Each group has one source hash and one base-key hash across its arms. Exact stage, trial, arm, language, source, book and key identity are in [INVENTORY.csv](../results/sparse_chart_saved_lag_census_20261029/INVENTORY.csv).

| Stage | Groups | Original packets | Arms per group | Matched TB3/K1W8/K2W8 triples |
|---|---:|---:|---|---:|
| Development | 8 | 96 | TB3, nine K/W cells, TB8, SP0 | 8 |
| Screen | 16 | 48 | TB3, K1W8, K2W8 | 16 |
| Calibration | 32 | 96 | TB3, K1W8, K2W8 | 32 |
| Pilot | 32 | 96 | TB3, K1W8, K2W8 | 32 |

There are 336 original packets and 88 paired triples. Only 264 of the 336 are in the three selected comparison arms (24 development, 48 screen, 96 calibration and 96 pilot). The development TB8/SP0 arms are zero-chart diagnostics; the other six development chart cells remain distinct. No regeneration duplicates are counted, and stages are not treated as a fresh pooled cohort. The historical step 283 audit reports maximum runs 5, 6, 7 and 6 in the four stages and zero 13-run packets, including diagnostics; this has not been independently reconciled here. The TB3 comparison changes the TC16 persistent core as well as the TC8 chart and is confounded.

## Preparation and remaining work

The preliminary direct enumerator and separate equality-bit scanner use positive common prefix, first mismatch `d`, and actual opportunities at `d+1` through `d+64`. Runs are clipped to that window and do not cross pairs. Returns are occupancy counts, not first-return hazards. The step 155 definitions require early and late counts divided by S2, opportunity-weighted OLS slope of `log((C+.5)/O)` at 2.5, 6.5, 12.5 and 24.5, and the unsmoothed early/flat ratio. Run RF is a different statistic: return positions in runs of at least two divided by all returns in the 64-lag window. Both are undefined in their respective zero-denominator cases. These draft definitions and code are **not frozen or qualified**.

Preparation exhaustively checked 8,190 short binary masks, explicit 13/17 runs and breaks, the lag-64 boundary and zero-event examples. A synthetic 336-row run exercised the present record validator and 42 language-specific table paths; eight synthetic record mutations were rejected and exact-binomial endpoint routes were exercised. A preparation error initially used the label RF for the early/flat ratio; it was corrected to the run fraction and the entire existing rehearsal rerun. This rehearsal is incomplete: interrupted-opportunity coverage, production-finalizer intervention checks, all comparator routes, independent physical controls, runtime forecast, comprehensive clean regeneration and the requested complete report remain outstanding. The draft synthetic tests must not be taken as qualification of the scientific pipeline.

Start was 2026-10-29 20:33:27 UTC; checkpoint and halt 20:36:27 UTC. UTC is charged conservatively as awake time under the owner-described never-sleep Mac. One worker and numerical pools of one were used, no historical replay writer was launched, no source-clone file was modified, and no game, private fixture, login, external post, power setting or other process was accessed. Relevant step 155 and run-census written precedents were consulted. Task-owned code and receipts are under [results](../results/sparse_chart_saved_lag_census_20261029/). No shared ledger or map was edited.

NEXT: Have a fresh agent authenticate the same originals and complete the 336-packet census with historical packet measurements withheld until its new records are closed.
