# TCSUPPORT — step 1265

**1261 W(6) top-(s+8) support recall is 69.87% EN/73.72% FI; supplied supersets certify 3/18 calls. Rank widening fails its 95% rule, so exact-s support EM was selected. Largest fresh width passing the complete rule: none at s≥6.** W(6) plants certify 2/2, but the complete rule fails on a control error. Whole text and card names were supplied; no new readable text appeared.

|Frozen table/case|top s %|s+2 %|s+4 %|s+8 %|
|---|---:|---:|---:|---:|
|1261 W(6) EN|54.49|58.97|61.54|69.87|
|1261 W(6) FI|71.15|71.79|72.44|73.72|
|1259 W(6) EN|26.92|30.77|31.41|35.26|
|1259 W(6) FI|41.03|44.87|46.79|51.28|
|1259 W(8) EN|19.23|22.60|24.52|30.77|
|1259 W(8) FI|26.44|30.29|34.13|37.02|

Supplied true-support supersets, +2/+4/+8 wrong rows: 1261 W(6) EN: cap 293.0, cap 293.0, cap 292.9; 1261 W(6) FI: SAT 8.6, SAT 8.7, SAT 8.7; 1259 W(6) EN: cap 293.2, cap 293.1, cap 293.0; 1259 W(6) FI: cap 293.1, cap 293.1, cap 293.3; 1259 W(8) EN: cap 293.3, cap 292.9, cap 293.1; 1259 W(8) FI: cap 293.1, cap 293.0, cap 293.0 (seconds). Caps reserve output time inside 300 s. Every case falls short of the declared 95% recall threshold; the decision was written before implementation while the remaining ablations completed. No supplied support enters fresh recovery.

**Frozen fix.** A 120 s width-projected warm fit initializes exact-s supports. Values refit inside each support; one-row exchanges use backward derivative and warm evidence, accepted only when the full projected forward emission loss improves; three restarts share 400 s total fitting. The inherited Sinkhorn likelihood is a surrogate. The 1261 converter (top 8, beam 64) and exact support-s certifier remain, requiring exact legal physical/pull/decoder replay. Budgets are 600 s inclusive, two single-thread numerical workers. The freeze precedes all fresh qualification plants. Known-key round trips 10/10 (full-size); faults rejected 2/2; fitted finite exact solution sets 3/3; small fitted W(6/8/12) certificates 3/3; pushed 1261 W(5) certificate 1/1. Small-case seconds: 43.6, 42.9, 41.8. W(5) regression: 125.3 s.

|s|Plant moved-row top 1|Shuffle top 1|Certified|Key bits vs 6,550 text bits|
|---|---:|---:|---:|---:|
|6|231/232 (99.57%)|partial 0/102; ERROR retained|2/2|950.1|

W(6) seconds, plant/control EN then FI: 126.0, 126.9, 126.5, 407.8.

Untested W(8/12/16) key counts are 1,275.4/1,920.2/2,556.5 bits against 6,550 text bits.

Plant anatomy: EN: support 133/156, true-support-restricted values 129/130, converter moves matching planted query rows 24/26, exact 0.0 s; FI: support 105/156, true-support-restricted values 102/102, converter moves matching planted query rows 26/26, exact 0.0 s.

**Reader-feasibility failure.** The English shuffle raises an infeasible-assignment error during hard support initialization; its moved-row accuracy is unavailable and is never imputed as zero. One plant completed before the runner exception; its peer was restarted only within its unused cumulative 600 s allowance. All four original cases and the error are retained. The scientific fitter/settings remain frozen. A synthetic same-mechanism witness is letter 1, support {0,2,3,6,9,12}: every other support row is a reader and cannot map to 2, while 2 cannot fix itself; column 2 has no incoming edge. The actual offending pool was not logged. Both plants round-certified after warm initialization with zero support exchanges; they do not demonstrate an EM rescue of a hard case. A separate feasible-support selector and unapplied patch are prepared; five exhaustive small domains (1,994 supports) and 15 score/repair cases pass. This is legality-only construction work, with no repaired fitted recovery claim. The first failed width stops s 8/12/16 and the cohort.

Cohort not run: no qualifying s≥6 result. A width needs ≥90% queried moved-row top 1 on plants, ≤10% on whole-text shuffles, and both all-message certificates. Key bits are 26 log₂(C(83,s)!s), before reader exclusions.

Start 2026-11-10T17:03:02Z; deadline 20:33:02Z; report checkpoint 4374.0 awake seconds. Eight exact-ID public works were reserved and pushed before fresh plants; normalized titles and linked-provider aliases checked. Sources are A27-folded, copy-projected prose. A possible duplicate-edition reservation was replaced before plants; historical commits remain. Initial free disk 15.2 GiB; launches require ≥6 GiB. New bulk/cache/temp writes stay under ignored generated/sp1265. Historical scientific sources and shared ledgers remain intact. Synthetic puzzles only; no Eye read/hash/fit, owner-gate credit or new cipher SIGNAL. Capped search remains UNKNOWN for family exclusion.

Tracked row: **2026-11-10|1265|exact-s support EM→1261 converter/exact replay|version W(s), k=26|known letters: whole text 1,027 and names|budget 600 s**. [Compact receipts](../results/tcsupport_1265_20261110/).

NEXT: Integrate the tested reader-feasible selector and requalify W(6) support EM on fresh plants and matched controls.
