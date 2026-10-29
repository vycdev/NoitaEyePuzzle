# Reader-window bursts at N83, step 327

**NOT_EXPLAINED.** No readable Eye text was sought or recovered. The complete main run has 420,000 supplied-key synthetic pairs, 20,000 per reader × cell. LF4 two-substitution mask rates are **0/20,000 (0) with free sites** and **0/20,000 (0) at ticks25,33**. Their frozen pooled 95% binomial reference intervals are [0, 0.000184427] and [0, 0.000184427]. The mask cutoff is .001 free or .01 fixed, together with ≥10-fold separation from both other readers.

The one pre-registered Eye read gives **READER_FINGERPRINT** under the requested descriptive score: LF4 beats the next reader by 2.30831e+07. These are categorical **composite likelihood ratios**, conditional on the frozen synthetic edit mixture; correlated bursts, overlapping pairs and different window lengths prevent interpreting them as calibrated Bayes factors or proof of a reader. There is no key fit, plaintext inference, new cipher SIGNAL, Tier2 promotion or recovery-gate credit.

## Exact law and finite checks

LF4 reads `(previous3 sum − current) mod A`, LF3 uses previous2, and K0 reads the current letter. One isolated substitution changes the raw reader for4/3/1 ticks, respectively, before censoring. Nearby effects overlap and can cancel modulo A. Ciphertext inequality bursts need not have those lengths: the deck difference and the temporary no-repeat guard can create or erase agreements.

With position-to-face decks `E=D Delta`, common-input updates conjugate `Delta` and preserve its support size. The face-coordinate left difference `Q=E D^-1` stays constant on common-input ticks. A TC8 substitution adds at most32 moved sites, so two changes permit support up to64 at N83. Exact guarded equality is `l=j` in [THEORY.md](../results/reader_window_bursts_20261029/THEORY.md). There is no exact equality probability depending only on support size. The finite source/state transfer law supplies exact natural-source probabilities in principle; the main estimates them by Monte Carlo rather than inventing a scalar analytic prediction.

N5–N7/A2–A4 checks have zero mismatches: 1,534,680 guarded predicates, 11,691 fully enumerated five-letter words / 58,455 ticks with two edits and two independent state representations, plus 810 update/support checks. The binary N6 full49 two-change fixture independently reproduces **916259635200 / 562949953421312 = .0016276040696538985**, with nonidentity numerator458129817600. It is the small hidden-action fixture, not a TC8 probability.

## Pilot, seal and measurement controls

The pilot uses namespace327000000 and64 pairs per reader × cell. Pooled complete bursts from k1–k4 give LF4 length4 versus other counts [120, 531], LF3 [98, 688], two-sided Fisher p=0.00189609; versus K0 [51, 981], p=2.21999e-18. Both pass the stipulated .01 rule. Burst dependence within pairs limits this requested burst-level test; it is not a calibrated independent-pair power estimate.

Before the main seal the actual aggregation finalizer processed serialized pilot records, then processed a JSON round-trip copy with exactly identical output. The actual Eye count/likelihood finalizer was rehearsed on synthetic masks, including a right-censored tail and a broken mask. The altered-ciphertext measurement plant has bursts[4,4], the exact mask and a13-run; changing tick41 destroys the exact mask and13-run. These artificial controls are not physical cipher examples. Eight fast/full published key-factory comparisons pass in each worker run. [Protocol](../results/reader_window_bursts_20261029/PROTOCOL.json), [seal](../results/reader_window_bursts_20261029/SEAL.json), [rehearsal](../results/reader_window_bursts_20261029/REHEARSAL.json).

## Fresh main calculation

Namespace327100000; 20,000 matched independent replicate draws, each supplying7 source cells ×3 readers. A natural49-character window supplies the common24-character opening and25-character continuation. Free edits are a uniform distinct k-subset of ticks25–49, with uniformly different alphabet replacements. Fixed2 uses25,33. Free-text uses an independent same-book natural continuation after tick24. English pg1400 and Finnish pg11940 contribute10,000 replicates each. The public reader/guard engine and TC8 actions are unchanged. Cells/readers are matched within a replicate, so counts across cells are not independent.

“Any13” means wholly after the shared opening, including common text before a late edit. “Return13” additionally starts after the first output divergence; no divergence gives false. Inequality spectra include only maximal bursts flanked by an equal tick on both sides; the opening can supply the left flank, and a terminal unequal run is censored.

|Reader|Cell|Exact mask /20,000|95% reference interval|Any13|Return13|
|---|---|---:|---|---:|---:|
|LF4|k0|0|[0, 0.000184427]|20000|0|
|LF4|k1|0|[0, 0.000184427]|9684|107|
|LF4|k2|0|[0, 0.000184427]|4452|34|
|LF4|k3|0|[0, 0.000184427]|1945|7|
|LF4|k4|0|[0, 0.000184427]|802|4|
|LF4|fixed2|0|[0, 0.000184427]|0|0|
|LF4|free_text|0|[0, 0.000184427]|0|0|
|LF3|k0|0|[0, 0.000184427]|20000|0|
|LF3|k1|0|[0, 0.000184427]|9731|154|
|LF3|k2|0|[0, 0.000184427]|4454|36|
|LF3|k3|0|[0, 0.000184427]|1946|8|
|LF3|k4|0|[0, 0.000184427]|804|6|
|LF3|fixed2|0|[0, 0.000184427]|2|2|
|LF3|free_text|0|[0, 0.000184427]|0|0|
|K0|k0|0|[0, 0.000184427]|20000|0|
|K0|k1|0|[0, 0.000184427]|9751|174|
|K0|k2|0|[0, 0.000184427]|4493|75|
|K0|k3|0|[0, 0.000184427]|1966|28|
|K0|k4|0|[0, 0.000184427]|807|9|
|K0|fixed2|0|[0, 0.000184427]|7|7|
|K0|free_text|0|[0, 0.000184427]|0|0|

The zero-edit predictions hold exactly: mask0, post-opening any13=1, return13=0 and no inequality bursts. Every main tick agrees with the exact guarded equality predicate and modular reader-influence law; all support bounds hold. The exact state-conditional uniform-letter probability m/A was checked with fresh physically emitted common-letter probes and reported by (m,A) stratum. Natural-source mask rates have no tractable analytic scalar prediction here. Per-cell rates and complete spectra are in [CELLS.csv](../results/reader_window_bursts_20261029/CELLS.csv) and [MAIN.json](../results/reader_window_bursts_20261029/MAIN.json).

The table follows the frozen pooled binomial reference intervals. Because the two books were balanced rather than drawn iid, their probabilities can differ; separately exact per-language intervals and conservative95% intervals for their balanced mean are supplied in [STRATIFIED_INTERVALS.json](../results/reader_window_bursts_20261029/STRATIFIED_INTERVALS.json). Those use simultaneous97.5% per-language Clopper–Pearson intervals, then average the endpoints. They refine uncertainty without changing the frozen point-rate verdict.

|Reader|Free k2 mask|Fixed2 mask|Free-text mask|Free k2 balanced-mean conservative95|Fixed2 balanced-mean conservative95|
|---|---:|---:|---:|---|---|
|LF4|0/20,000 (0)|0/20,000 (0)|0/20,000 (0)|[0.0, 0.00043810666670277817]|[0.0, 0.00043810666670277817]|
|LF3|0/20,000 (0)|0/20,000 (0)|0/20,000 (0)|[0.0, 0.00043810666670277817]|[0.0, 0.00043810666670277817]|
|K0|0/20,000 (0)|0/20,000 (0)|0/20,000 (0)|[0.0, 0.00043810666670277817]|[0.0, 0.00043810666670277817]|

Zero observed rates cannot supply a measured tenfold ratio against another zero. A finite-prior failure does not prove that every legal N83 key or source cannot make the mask. The headline result concerns this published key/source prior and fixed budgets.

|Reader|Pooled k1–k4 complete inequality-burst spectrum (length:count)|
|---|---|
|LF4|1:67897, 2:24542, 3:10444, 4:42769, 5:20738, 6:11208, 7:7791, 8:6038, 9:4276, 10:2949, 11:2095, 12:1452, 13:1064, 14:800, 15:501, 16:346, 17:260, 18:191, 19:133, 20:84, 21:58, 22:41, 23:18, 24:4|
|LF3|1:79380, 2:29024, 3:56047, 4:27668, 5:14980, 6:10081, 7:6657, 8:4390, 9:2964, 10:1968, 11:1381, 12:888, 13:636, 14:419, 15:328, 16:188, 17:136, 18:91, 19:45, 20:24, 21:25, 22:13, 23:8, 24:5|
|K0|1:173587, 2:71389, 3:33226, 4:16803, 5:9373, 6:5465, 7:3211, 8:1936, 9:1273, 10:809, 11:508, 12:294, 13:194, 14:135, 15:76, 16:38, 17:36, 18:21, 19:15, 20:2, 21:3, 22:1, 23:1|

|Reader /cell|Mean support after25|After33|After49|
|---|---:|---:|---:|
|LF4 /k2|2.2024|18.254|44.7014|
|LF4 /fixed2|26.7877|44.6805|44.6805|
|LF3 /k2|2.2024|18.254|44.7014|
|LF3 /fixed2|26.7877|44.6805|44.6805|
|K0 /k2|2.2024|18.254|44.7014|
|K0 /fixed2|26.7877|44.6805|44.6805|

## One sealed Eye count read

All18 distinct published shared-opening pairs with opening lengths5,9,20 or24 were registered before access. For each full aligned overlap, the window starts after its opening and ends after its final equality; the first tick whose entire remaining suffix is unequal is excluded. Complete inequality bursts are listed below. This literal truncation can retain late accidental equalities and long intervening gaps. The spectra pool main k1–k4 complete bursts with equal pair counts per k, fixed before the Eye read. Jeffreys .5 smoothing uses bins1–24 and ≥25. The main post-opening window is25 ticks, while Eye windows vary; this is a material transfer limitation. Fourteen of50 Eye bursts have length≥25: this bin has zero observed main bursts and only the frozen .5 smoothing count for every reader.

|Pair|Opening|Counted through tick|Inequality bursts|LF4/K0|LF3/K0|LF4/LF3|
|---|---:|---:|---|---:|---:|---:|
|east1/west1|24|97|4,4,5,30,10|463.988|45.7735|10.1366|
|east1/east2|24|81|21,2,31|21.3084|7.15059|2.97995|
|west1/east2|24|82|21,2,32|21.3084|7.15059|2.97995|
|west2/east3|5|20|14|9.14425|4.1531|2.20179|
|west2/west3|5|68|7,19,34|77.4892|14.69|5.27495|
|west2/east4|5|20|14|9.14425|4.1531|2.20179|
|west2/west4|5|22|14,1|5.53617|2.5477|2.17301|
|west2/east5|5|73|14,1,50|8.56911|3.41765|2.50731|
|east3/west3|5|63|8,48|7.47074|4.07996|1.83108|
|east3/east4|9|52|10,17,13|527.777|71.8417|7.34639|
|east3/west4|9|61|10,40|8.72939|4.37601|1.99483|
|east3/east5|9|110|10,17,71|96.4328|21.9532|4.39265|
|west3/east4|5|107|19,58,22|883.659|63.7767|13.8555|
|west3/west4|5|88|82|1.54784|1.34147|1.15384|
|west3/east5|5|101|19,75|20.6349|5.2825|3.90627|
|east4/west4|20|63|3,38|0.753104|3.03551|0.248098|
|east4/east5|20|42|4,1,3,2,1|0.373872|1.02584|0.364456|
|west4/east5|20|111|1,32,2,5,7,38|9.92579|3.58949|2.76524|

Across 50 listed bursts, aggregate LF4/K0=1.69538e+22, LF3/K0=7.3447e+14, LF4/LF3=2.30831e+07. Their reciprocals give reverse comparisons; every pairwise ratio and log score is retained in [EYE.json](../results/reader_window_bursts_20261029/EYE.json). No settings, source weights, windows or verdict thresholds changed after access. These published counts were already partly exposed in the assignment, so this is not fresh held-out Eye evidence.

## Verification, scope and delivery

All 420,000 pair records are independently recounted, with 20,580,000 per-tick equality predictions checked during generation and 41,160,000 plaintext characters checked by encoder/decode round-trips. Independent face-location Python encoding/decoding replays 168 complete pairs /16,464 characters and their support traces. All frozen code and input pins match. [Audit](../results/reader_window_bursts_20261029/AUDIT.json), [main closed seal](../results/reader_window_bursts_20261029/MAIN_CLOSED_SEAL.json), [regeneration](../results/reader_window_bursts_20261029/REPRODUCE.md) and [ignored bulk manifest](../results/reader_window_bursts_20261029/GENERATED_MANIFEST.json).

Start2026-10-29T21:46:39Z; 3.5-hour measured-awake cap. CLOCK.jsonl records stage/checkpoint times using the maximum of anchored monotonic and UTC elapsed on the owner-described never-sleeping Mac. One serial Node worker and numerical pools1 were used. The sandbox denied the own-process nice+10 request; inherited priority was retained. No packages or public downloads were needed. No helper remains running at delivery.

Only task-owned result/note/pending files were written. Shared ledgers/maps and AGENTS.md were unchanged. No forbidden running-step path, scratch/private fixture, historical answer, game/save/login, external post/contact, other-process intervention, global installation, settings/power change or power/event-log access occurred. Stage4 was the only Eye file read, for pre-registered descriptive counts; no key or plaintext was fitted.

Scoreboard recommendation only: Keep this source/key prior conditional; apply no automatic family promotion or exclusion. Treat the Eye composite score as descriptive until whole-group reader-identification calibration uses matched windows and edit uncertainty.

NEXT: Calibrate the frozen burst reader score on fresh full-length synthetic message groups with unknown edit counts and the same truncation rule.
