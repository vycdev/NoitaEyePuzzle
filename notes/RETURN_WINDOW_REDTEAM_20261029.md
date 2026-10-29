# Return-window audit — October 29, 2026

**WINDOW-STABLE** on the frozen primary rule. No readable Eye plaintext appeared. This is a synthetic-packet rescore and a comparison to previously published Eye counts, not an Eye fit or a new fingerprint card.

Start 2026-10-29 13:50:48 UTC; 9,000-second awake cap. Clock checkpoints are in [CLOCK.jsonl](../results/return_window_redteam_20261029/CLOCK.jsonl). One process at a time, numerical pools set to one. Protocol and scorer were sealed before scores; [protocol](../results/return_window_redteam_20261029/PROTOCOL.json), [hash](../results/return_window_redteam_20261029/PROTOCOL.sha256).

The nine published lengths are 98, 102, 117, 101, 136, 123, 118, 119, 113; the 36 published prefix lengths are in the protocol-pinned historical framing. For pair i,j, d is that prefix length and the available post-mismatch positions are min(length_i,length_j)−d−1. Summing min(W,available) gives 576, 1,152 and 2,304 for W=16, 32 and 64. Every one of the 36 pairs has at least 64 available positions: deficits are **0, 0, 0** and no pair is censored at any window. Thus truncation cannot explain the existing S32 count. Published counts 32, 66 and 83 reconcile with these opportunities; raw labels were not read.

The independent pair loop passed endpoint mismatch, identical bodies, unequal lengths, empty prefix, returns at k=1/W/W+1, insertion/deletion and shortened-copy opportunity-deficit tests. Thirty-two fixed saved step98 packets match every saved S32 per-pair identity and total; a separate NumPy array calculation matches both S16 and S64 on all 32. [Oracle details](../results/return_window_redteam_20261029/ORACLES.json). All eight required packet/score files passed size and SHA-256 checks against committed manifests; [provenance](../results/return_window_redteam_20261029/PROVENANCE.json). Historical b matched 1,792 saved card-score rows exactly; [check](../results/return_window_redteam_20261029/HISTORICAL_CHECK.json).

The literal first 64 step98 records are 22 English/42 Finnish, so the first pilot attempt stopped at the language assertion without evaluating scores. Before observing pilot results the protocol and scorer were corrected and re-frozen to select the first 32 of each language in file order, without score selection. Pilot m8 vs m20 at W64: U=4091.5, p=1.0543e−22, AUC=.998901; medians 274 and 97.5. PASS. These packets are calibration and are included in the primary cohorts, not a fresh replication.

All rows below have n=256. Each cell gives median [central 95%], then b-tail / corner / triple. Central endpoints are inclusive ranks 7 and 250. Corner means b ≥110.9041095890411 and S_W ≤ published count; triple also requires C6 ≥32.50913242009129. The b-tail bounds each corner. Every packet has the nominal opportunities. Inclusive add-one Eye lower and upper ranks and complete cohort summaries are in [TABLES.json](../results/return_window_redteam_20261029/TABLES.json); language and book strata are in the ignored full table authenticated by the generated manifest.

| Cohort | m | W16 | W32 | W64 |
| --- | --- | --- | --- | --- |
| step98 | m12 | 138.5 [68–208]; 20/0/0 | 168 [87–256]; 20/0/0 | 185.5 [98–264]; 20/0/0 |
| step98 | m16 | 92.5 [46–165]; 10/0/0 | 111.5 [60–195]; 10/0/0 | 125 [72–212]; 10/0/0 |
| step98 | m20 | 75 [28–131]; 11/1/0 | 87 [40–148]; 11/3/2 | 102 [50–161]; 11/4/2 |
| step98 | m8 | 195 [115–285]; 42/0/0 | 256.5 [160–368]; 42/0/0 | 278.5 [178–401]; 42/0/0 |
| step92 | m16 | 88 [43–168]; 9/0/0 | 102 [51–187]; 9/0/0 | 117 [66–196]; 9/0/0 |
| step92 | m24 | 51 [18–105]; 4/1/0 | 60 [26–117]; 4/2/0 | 74 [39–129]; 4/2/0 |
| step92 | m32 | 32.5 [7–76]; 4/1/1 | 40 [13–81]; 4/3/2 | 54.5 [27–96]; 4/3/2 |
| step92 | m8 | 181 [109–271]; 30/0/0 | 230 [136–340]; 30/0/0 | 250.5 [159–366]; 30/0/0 |
| step94 | m12 | 124.5 [69–194]; 15/0/0 | 152.5 [87–226]; 15/0/0 | 168 [100–240]; 15/0/0 |
| step94 | m16 | 87 [41–166]; 6/0/0 | 103 [50–180]; 6/0/0 | 117.5 [64–197]; 6/0/0 |
| step94 | m20 | 69.5 [27–123]; 3/0/0 | 81 [37–141]; 3/1/1 | 96 [50–156]; 3/1/1 |

Step98 S32 corners 0/0/0/3 reproduce its prior verdict. At the new windows all primary corners are ≤5/256, hence WINDOW-STABLE; maxima (corner/triple) are 1/0, 3/2 and 4/2 for W16, W32 and W64. Both historical cohorts separately agree with the ≤5 pattern, including their additional m24/m32 cells. This is stability of a joint rarity rule, not equality of return distributions across horizons.

Card-v2 results are unchanged historical receipts, not rescored or inferred: step92 m8/m16 have no failed scalar or structure items; m24/m32 fail b and T_b, with all structure items passing. Step94 m12 has no failed scalar or structure items; m16/m20 fail b, all structure items pass. Step98 card-v2 is **MISSING**, not a pass. [Authenticated receipt extracts](../results/return_window_redteam_20261029/CARD_RECEIPTS.json); historical reports give full card items and thresholds.

This finite menu supports neither a truncation explanation nor a horizon-sensitive joint corner under the declared rule. It does not establish source-robust exclusion or a new independent discovery; m values and source laws are finite, historical sources differ from step98, and the new-window counts use the same packets and published Eye data. No key inference, new encoder, Eye-statistic computation, or recovery-gate credit occurred.

Reproduction and generated-file manifest are in [REPRODUCE.md](../results/return_window_redteam_20261029/REPRODUCE.md) and [GENERATED_MANIFEST.json](../results/return_window_redteam_20261029/GENERATED_MANIFEST.json).
