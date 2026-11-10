# TCWIDEFIX — step 1261

**Support finding is the binding loss at six cards per letter. Supplying the true supports restores 2/2 certificates. The one width-aware fix passes fresh W(5) cases but fails W(6): the largest passing tested width is now five.** All text and card names are supplied; no new readable text appeared.

|Stage 1: graded 1259 s=6 inputs|EN moved-row top 1|FI moved-row top 1|Certified|
|---|---:|---:|---:|
|True supports; values learned|132/132|108/108|2/2|
|True one-hot tables to converter|132/132|108/108|2/2|
|Nothing supplied, each of four seeds|1/132|10/108|0/8 calls|

Support calls take 125.0/125.0 s; table calls 5.0/5.0 s. Unassisted calls take 586.0–600.4 s under 600 s caps; watchdog overshoot earns no key credit. All four seeds have identical moved-row accuracy, although selected true supports vary 40–42/156 EN and 61–64/156 FI. Restarts do not rescue these cases. The old soft tables' expected widths average 3.74 EN/2.56 FI, ranging 0.01–30.74/0.01–26.06 despite planted width six. Values learned with correct supports and conversion with correct tables both work.

**Fix and freeze.** After the written diagnosis, one change adds cyclic KL projections onto row/column sums and expected moved mass s at initialization and every EM update. Expected mass is exact; the fitted tables remain approximate and need not select an exact support. Counts, prior, damping, annealing, 120 s soft budget, converter (top 8, beam 64), and exact support-s certifier stay unchanged. A numerical helper precheck required raising the projection ceiling from 80 to 512 iterations. Its failed precheck and premature freeze are preserved; no fresh plant was generated under that freeze. Corrected freeze b78da70c9 precedes every fresh plant, with no subsequent recovery tuning. Implementation overlapped the last baseline diagnostic calls without changing them.

Qualification passes: 10 full-size known-key round trips (10,270 characters); two injected faults rejected; three fitted tiny solution sets equal brute force and SAT (domains 4/1,325/10,595, one solution each); fitted 12-card s=6/8 recover original moves in 47.9/46.8 s; the pushed 83-card s=4 input certifies in 125.4 s. Known-key controls are distinct from fitted recovery checks.

|s|Plant moved-row top 1|Shuffle top 1|Certified plants|Key bits vs. 6,550 text bits|
|---|---:|---:|---:|---:|
|5|209/209 (100%)|0/209 (0%)|2/2|786.5|
|6|175/251 (69.72%)|0/251 (0%)|1/2|950.1|

Call seconds in plant/control, EN/FI order: s=5 **124.7/127.3, 126.1/128.3**; s=6 **586.0/128.9, 125.5/129.5**. Production caps are 600 s inclusive, with at most 120 s soft fitting. Pass requires both exact all-message legal replays, plant moved-row accuracy ≥90%, and shuffle accuracy ≤10%. W(6) fails; s=8/12/16 and the cohort are not run under the frozen stop rule. Bits estimate 26 log₂(C(83,s) × !s), before reader exclusions.

**W(6) anatomy.** EN selects 85/156 original support rows and gets 67/143 moved rows right; restricting image ranking to the true support gives 112/143 without refitting. Only 7/26 letters have a query-compatible move in the converter's top eight; all 64 beam checks fail. FI gets 108/108 moved rows, has 26/26 compatible moves, and certifies immediately. Its 111/156 original support overlap includes unqueried entries: missing original support is not itself failure when the legal alternative reproduces every message. Width errors are ≤2.9e−14, but fitted row/column residuals reach 0.00112. Expected width alone does not solve discrete support discovery.

Start **2026-11-10 15:42:31 UTC**; deadline 19:12:31 UTC; report checkpoint 4466.9 measured awake seconds on the nonsleeping Mac. Eight exact-ID works (2 EN + 2 FI pilot, plus 2 EN + 2 FI cohort) were reserved and pushed in 9535c0cca before fresh plants; linked aliases were checked against 1,500 committed metadata records through step 1260. Sources are A27-folded, copy-projected prose; no author/anthology independence claim. Baseline 7890246f2 and 25 pinned files remain intact. Independent replay verifies 20 certificates/20,538 characters and 20 input seeds; no owned worker remains. Initial free disk was 12.8 GiB; no launch below 6 GiB. At most two numerical workers, one thread each; all bulk/cache/temp writes stay under ignored generated/wf1261. Shared ledgers, other lanes and historical artifacts are preserved. No Eye input read/hash/fit or owner recovery-gate credit; capped search is UNKNOWN for family exclusion.

Tracked row: **2026-11-10 | 1261 | width-projected soft pass → 1259 converter/exact replay | version W(s), k=26 | known letters: whole text (1,027) and names | budget 600 s**.

[Compact receipts](../results/tcwidefix_1261_20261110/) contain seals, per-letter anatomy, seed/re-encryption replay and bulk hashes. Restore public bodies with scripts/wf1261_restore.py.

NEXT: Test an exact-six-card support latent with support-level EM on fresh W(6) plants, with whole text and card names supplied.
