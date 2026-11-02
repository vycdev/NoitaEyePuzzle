# K0 clean rebuild and return sites at matched dose — step881, lane2

No readable unknown text appeared or was sought. Part A: **REBUILD_AGREES**. Part B: **RUNS_MATTER**. Synthetic Tier1 only; no raw Eye input, Eye fit, recovered plaintext/key, cipher SIGNAL, family exclusion, Tier2 promotion or recovery-gate credit. The owner98% plus proven-equivalence gate is unchanged and unused.

At matched first32-lag dose, BIN_F, RUN_F and PAIR_F retain90.7%, 69.3% and83.6% of REAL’s LATE5 rate. SUM_F retains24.3%, with half-rate p=0.00021239636. Thus the prescribed label is RUNS_MATTER; no family weight changes here.

The K0 constructor was written before inspecting the old K0 implementation. This is not a fully prose-only counter rebuild: while preparing Part B, I read878’s Python card/shape and measurement recipes before writing the observer. The exact pre-output reading list and first-output timestamps are preserved in [PRECOMPARISON.json](../results/k0_redteam_dose_20261102/PRECOMPARISON.json). This is one author using published/shared definitions, not a blind-author replication. The numerical labels below follow the task’s stated rules; this provenance limit remains material.

Timing qualification: the conservative interleaved control window was1221.428s, **21.428s above20 minutes**. Active control pieces total1044.065s. This is disclosed as a timing exception; the hard awake and both main caps pass.

## Part A: implementation agreement

The saved-key check gives **128/128 saved keys replay to byte-identical ciphertext /131456 characters** and128/128 identical action tapes and attempt counts. An additional nine-reset replay checks1152 bodies /131456 characters. Counters agree on **256/256 packets**, including S2, all bins, CMm5, LATE5, maximal windows, exact raw/merged closures and algebra. [Cross-checks](../results/k0_redteam_dose_20261102/A_CROSSCHECKS.json); [reset replay](../results/k0_redteam_dose_20261102/A_ENCODER_RESET_REPLAY.json).

Fresh sampler:128 keys, **69 comparisons**, minimum p=0.0078125; every p>.002. The exact prefix/completion counts agree with exhaustive N5 and N7 enumeration (256 and10908 rooted legal permutations). WF/WN remain14/13 in the Q checks; frame/span/attempt/acceptance/guard summaries and all57 named-letter action-indicator marginal tests are listed in [A_SAMPLER.json](../results/k0_redteam_dose_20261102/A_SAMPLER.json). The per-letter tests use whole-key label permutations of the83-vector of action-vs-frame movement indicators, not independent site tests or a complete test of83×83 transition probabilities. Fresh frames use an independent seeded implementation of the uniform-shuffle reference law; this is not enumeration of TC109’s finite PRNG seed image.

The first encoder/decoder had no active guard on its d0 witnesses. Producer comparison then corrected the virtual guard and opening cuts. Fresh pilot/main namespaces follow those repairs. All8 specified fault types reach their required final labels. Two earlier mutant cohorts were weak under rate-only comparison; their finalizers had omitted the declared sampler guard check. That consumer integration error is logged, and fresh keys test the corrected complete rule.

The fresh wrong-legality control has **1024/1024** keys with active guards versus0/128 in the saved legal reference, two-sided Fisher p=8.0201249e-174; the actual finalA consumer returns **REBUILD_DISAGREES**. The texts are two supplied public-source draws, shared across fresh keys because texts are not under test. Earlier failed/capped instruments are preserved. [Controls](../results/k0_redteam_dose_20261102/A_CONTROLS.json); [fresh instrument](../results/k0_redteam_dose_20261102/A_FAULT_POWER4.json); [repairs](../results/k0_redteam_dose_20261102/REPAIRS.json).

### Fresh main versus the saved factorial

Each row is1024 balanced EN/FI trials with759 book rotation. The FENCED reference is871; the other seven references are870. P/Q IRREG coincide by construction and are counted once. FSL and the871 fenced source have the same plan law but separate source seed namespaces. p values are two-sided, two-sample Fisher; the threshold is p>.002, without multiplicity adjustment. Failure to reject is the requested agreement rule, not an equivalence proof.

|Cell|fresh / old LATE5|p|fresh / old CMm5|p|
|---|---:|---:|---:|---:|
|K0P_D0_FIXED_FENCED|25 / 28|0.78104947|6 / 9|0.60588973|
|K0P_D0_FIXED_FSL|20 / 26|0.45626202|9 / 12|0.66196963|
|K0P_D0_FIXED_SB3L|1 / 1|1|0 / 0|1|
|K0P_D0_IRREG_F1L|24 / 38|0.092873146|1 / 0|1|
|K0P_D3_FIXED_FSL|7 / 13|0.26081981|7 / 12|0.35701987|
|K0P_D3_IRREG_FSL|169 / 182|0.48169254|16 / 10|0.32382799|
|K0P_D3_IRREG_SB3L|274 / 276|0.96023958|35 / 45|0.30464903|
|K0Q_D0_FIXED_FSL|34 / 58|0.013737449|12 / 9|0.66196963|

|Cell|S2 median|raw bin medians|mean gap2 / gap4|first failures in declared order|
|---|---:|---|---:|---|
|K0P_D0_FIXED_FENCED|51|7/11/14/17/17|9.064 / 10.719|332/34/406/37/31/152/7/25|
|K0P_D0_FIXED_FSL|50|6/11/13/17/18|9.006 / 10.735|364/34/380/33/30/158/5/20|
|K0P_D0_FIXED_SB3L|70|14/15/17/20/18|8.896 / 10.924|19/127/850/2/4/21/0/1|
|K0P_D0_IRREG_F1L|127|9/21/33/59/23|19.187 / 11.981|0/920/42/2/27/0/9/24|
|K0P_D3_FIXED_FSL|61|11/15/14/17/18|22.246 / 21.059|148/77/680/7/21/77/7/7|
|K0P_D3_IRREG_FSL|74|3/8/23/36/19|18.729 / 13.828|13/89/181/324/174/38/36/169|
|K0P_D3_IRREG_SB3L|83|5/13/23/39/19|18.878 / 13.748|0/256/182/27/187/39/59/274|
|K0Q_D0_FIXED_FSL|108|8/20/27/48/27|17.414 / 17.702|13/644/178/12/44/51/48/34|

First-failure order: S2<45, S2>95, bin0>6, bin1<8, bin2>24, bin3<28, bin4>24, PASS. Earlier failures can hide later failures. Separate bin medians need not sum to median S2.

**Fence effect (new1120, report only): bin0>6 is the clause.** It is the first failure in850 unfenced packets versus406 fenced packets. Their bin0 medians are14.0 and7.0; LATE5 is1 and25. This identifies the screening clause, not a causal estimate of fencing alone: the settled unfenced source also carries the supplied lead-ins. No result was selected or graded on this explanation.

## Part B: pre-text dose construction

The constructive search adds, removes and moves complete units; it never thins individual sites out of a moved run. BIN_F scatters four-site anchor expansions within the original pair/start-bin categories. RUN_F moves whole REAL run templates within pair and start bin; PAIR_F moves whole templates to a seeded different pair at the same relative lag. Duplicate origin-template draws are allowed and counted as additions. Whole units may overlap; the final union’s run histogram is reported rather than asserted preserved. SUM_F’s proposal receives exactly five counts, mean run length, common framing and seed; it receives no REAL pair or clock. Its closure evaluator still conditions on the supplied map/openings/lead-ins.

All128 pilot plans and512 fresh main plans per intervention were built before any Part B text. The initial128 bank missed RUN_F’s per-plan condition. Continuing the same forced-closure-only search before text repaired the bank; the initial bank/receipt is retained, not silently regraded. No further anatomy attempt is proposed.

Matching: first4 bin means within10% of REAL, with at least90% of plans within20% or3 letters in every first4 bin. The33–64 bin is descriptive and was not optimized or matched. REAL is18/35/46/127/2 (then0 above64).

|Pilot-bank cell|mean bins1–4 / 5–8 / 9–16 / 17–32 / 33–64 / >64|individual-plan passes|status|closest first4|
|---|---|---:|---|---|
|BIN_F|18/35/45.9922/126.977/2.54688/0|128/128|MATCHED|18/35/46/127|
|NONE|0/0/0/0/0/0|0/128|NOT_MATCHED|0/0/0/0|
|PAIR_F|18/35.0234/46.0156/127.039/0.65625/0|128/128|MATCHED|18/35/46/127|
|REAL|18/35/46/127/2/0|128/128|MATCHED|18/35/46/127|
|RUN_F|18.0469/34.9844/45.9844/126.992/25.2734/0|127/128|MATCHED|18/35/46/127|
|SUM_F|18/35/46/127.008/47.3906/0.671875|128/128|MATCHED|18/35/46/127|

|Cell|main-bank mean first4; bin33–64|individual-plan passes|status|anchors min / mean / max|sites min / mean / max|added REAL-template runs, total|
|---|---|---:|---|---|---|---:|
|BIN_F|18/35.0117/46/127.002; 2.58398|512/512|MATCHED|24/36.0488/58|94/120.285/170|0|
|PAIR_F|18/35.0234/46.0137/127.012; 0.722656|512/512|MATCHED|17/26.1953/42|67/97.1836/135|4150|
|RUN_F|18.0352/34.9805/46.0137/127.059; 23.5879|509/512|MATCHED|21/39.1387/55|94/126.684/155|8908|
|SUM_F|18/35/46/126.998; 50.2129|512/512|MATCHED|26/40.5508/56|90/125.789/182|0|

REAL has178 selected sites and36 maximal runs; its original return anchors number64. Its per-plan run histogram is{1:1,3:3,4:26,6:1,7:3,16:1,21:1}; NONE has0 anchors/sites and an empty histogram. Added-run counts are totals over512 plans of repeated REAL-template draws: RUN_F8908 (17.40 per plan), PAIR_F4150 (8.11 per plan); SUM_F generates its own units rather than drawing REAL templates. On878’s stated coding, SUM_F is **124 bits versus REAL2686 bits**, excluding common framing, generator and seed equally. This is a conditional coding convention, not an optimal description length or recovered key bits.

Final main-bank maximal-run length histograms (length:count, pooled over512 plans):

- BIN_F: {"1":84,"10":145,"11":100,"12":64,"13":34,"14":24,"15":16,"16":13,"17":6,"18":8,"19":5,"2":83,"20":1,"21":1,"3":69,"4":8387,"5":1118,"6":891,"7":756,"8":575,"9":203}
- PAIR_F: {"1":499,"10":42,"11":51,"12":1,"13":3,"14":1,"15":4,"16":46,"17":1,"18":4,"19":1,"20":1,"21":52,"3":1386,"4":8090,"5":118,"6":469,"7":622,"8":158,"9":73}
- RUN_F: {"1":324,"10":225,"11":158,"12":120,"13":92,"14":82,"15":59,"16":87,"17":56,"18":35,"19":23,"2":52,"20":23,"21":35,"22":16,"23":5,"3":805,"4":6027,"5":941,"6":807,"7":1128,"8":498,"9":306}
- SUM_F: {"1":5744,"10":281,"11":229,"12":187,"13":128,"14":112,"15":88,"16":70,"17":61,"18":33,"19":34,"2":3508,"20":26,"21":20,"22":16,"23":8,"3":2251,"4":1526,"5":1160,"6":798,"7":579,"8":484,"9":364}

The pilot-bank histograms and anchor/site counts are also complete in [B_PLANS.json](../results/k0_redteam_dose_20261102/B_PLANS.json); the fresh-bank census is [B_MAINPLANS.json](../results/k0_redteam_dose_20261102/B_MAINPLANS.json). In particular, matching the first32 lags does not match the much larger33–64 closure doses in RUN_F/SUM_F.

### Controls, pilot and power

The initial runtime source fence failed a retained-function control. Its failed receipt is preserved in B_CONTROLS_INITIAL.json; the native sampler boundary was then protected and controls rerun on fresh draws before the pilot. The off-dose control is physically generated and remains ungraded as ANATOMY_NOT_MATCHED. Actual runtime source/file access is denied during planning; split movement removes a selected site, the SUM input fault injects forbidden pair/clock fields, an unmatched grade is rejected, a genuinely capped count is independently recounted, and the self-reference fault aliases REAL inputs to the actual half-rate function. Clean builders and source/key/encoder/separate-decoder/detector/final-label paths pass. [B_CONTROLS.json](../results/k0_redteam_dose_20261102/B_CONTROLS.json).

Pilot128 paired trials per cell. Whole-rule measured-point power is **0.9030**, lower95%=0.8830, expected label=RUNS_MATTER; simulated labels={"ANATOMY_MIXED":97,"RUNS_MATTER":903}. This is conditional plug-in first-match-label stability, not uniform power near arbitrary boundaries. All label frequencies and book/language-phase pairing are retained in [B_POWER.json](../results/k0_redteam_dose_20261102/B_POWER.json).

|Pilot cell|LATE5|CMm5|S2 band /128|first failures in declared order|
|---|---:|---:|---:|---|
|BIN_F|39|5|109|6/13/24/11/21/13/1/39|
|NONE|0|0|6|122/0/3/1/0/2/0/0|
|PAIR_F|29|5|103|16/9/34/9/11/19/1/29|
|REAL|35|7|116|1/11/35/9/17/17/3/35|
|RUN_F|18|2|96|11/21/25/11/14/17/11/18|
|SUM_F|8|2|92|32/4/25/34/9/11/5/8|

### Fresh anatomy main

REAL was run first and passes its two-sample Fisher checks against878’s CMm5=40 and LATE5=283: p=0.82282236 /0.92115512. Only then were the remaining anatomy cells run. REAL has1024; others512, paired by trial/key/book. NONE is the floor, not a matched-dose intervention.

|Cell|n|LATE5|CMm5|S2 median; in band|raw bin medians|mean gap2 / gap4|JOINT51 share|
|---|---:|---:|---:|---|---|---|---|
|BIN_F|512|127|18|72; 428/512|4/12/20/33/16|18.982 / 13.367|1/512|
|NONE|512|0|0|26; 37/512|3/3/6/11/16|18.600 / 13.635|0/512|
|PAIR_F|512|117|18|66; 406/512|4/12/16/31.5/16|18.799 / 13.295|1/512|
|REAL|1024|280|43|75; 911/1024|4/13/21/33/17|19.158 / 13.340|5/1024|
|RUN_F|512|97|18|71; 432/512|4/13/19/31/20|18.268 / 13.629|0/512|
|SUM_F|512|34|11|56; 378/512|3/8/15/26/23|18.527 / 13.457|0/512|

|Cell|first failures in declared order|raw LATE5 ratio to REAL|875 half-rate p|graded|
|---|---|---:|---:|---|
|BIN_F|17/67/101/62/72/61/5/127|0.907143|1|True|
|NONE|475/0/33/0/0/4/0/0|0|1.0842e-19|False|
|PAIR_F|52/54/86/82/59/53/9/117|0.835714|0.999901|True|
|REAL|7/106/237/49/201/109/35/280|NA|NA|reference|
|RUN_F|22/58/103/41/78/71/42/97|0.692857|0.998926|True|
|SUM_F|115/19/105/112/38/57/32/34|0.242857|0.000212396|True|

Circularity: the relocated BIN_F/RUN_F/PAIR_F rates show that exact Eye return positions and pairs are not required for this conditional late card, while the supplied Eye map/openings/lead-ins, exposed thresholds and different33–64 doses leave broader circularity unresolved.

## Recount, timing and limitations

The during-main performance repair preserves301 complete frozen trial indices and the original25-minute clock. The old and accelerated uncapped counters agree on58 preserved packets; exact pre-performance source hashes match the before-main pins. [Repair](../results/k0_redteam_dose_20261102/A_PERFORMANCE_REPAIR.json); [source archive](../results/k0_redteam_dose_20261102/A_SOURCE_ARCHIVE.json).

Plan choices are reproducible independently of machine speed: literal search-chunk counts are committed in PLAN_REPLAY.json. A separate replay regenerated155 plans with exact physical-plan and metadata hashes, including every pilot refinement and16 main plans per intervention. [Replay validation](../results/k0_redteam_dose_20261102/PLAN_REPLAY_VALIDATION.json). The original878 physical I_ARC encoder separately matches all selected main blocks/corners. [Physical replay](../results/k0_redteam_dose_20261102/B_OLD_PHYSICAL_REPLAY.json).

Sixteen balanced blocks per completed pilot/main cell and every fresh CMm5 corner are separately recounted using previous-occurrence maximal-window detection, BFS components and an oriented uncapped cycle enumeration. Decoder checks every generated packet, and independent recount repeats decoding on selected blocks/corners. Serialized rows rebuild every completed verdict table once. [A validation](../results/k0_redteam_dose_20261102/A_MAIN_VALIDATION.json); [B validation](../results/k0_redteam_dose_20261102/B_MAIN_VALIDATION.json). Where a main is gate-stopped, its validation link is intentionally absent and pilot validation remains available.

Post hoc choices are explicit: the matching tolerances and half-rate thresholds were written with875/878 exposed, and the Part A cell list was selected because it carries the current reading of870. Map, opening tree, source laws, support sizes and late-card targets are also exposed-target-informed. Pre-text search refinement used closure doses already exposed; no text or ciphertext outcome selected a plan. No main result changed a law, threshold, cell, sample size or label.

Start2026-11-02T05:27:08Z; all UTC elapsed is charged awake on the never-sleeping Mac. At most two numerical workers, with one-thread libraries, were active. Exact clocks and all stage pieces are retained in [CLOCK.jsonl](../results/k0_redteam_dose_20261102/CLOCK.jsonl); [budget accounting](../results/k0_redteam_dose_20261102/STAGE_BUDGET.json) includes active controls and their wider interleaved elapsed window. The early weak/capped mutants are not omitted from accounting.

No raw Eye file, private fixture or historical plaintext answer was read/hashed/searched; no879 naming-window result was inspected. Old870/878 files remain read-only. Public corpora and explicitly named saved keys/packets were read from lane1. All task/temp/cache/bulk writes remain task-local. No install/download, game/save/login, external research posting/contact, unrelated-process intervention, settings/power change or power/event-log access occurred. Git push is the requested repository delivery; lane1 alone owns the shared ledger/map/README/AGENTS.

Unbuilt follow-ups; none started:

1. Build a source-driven return-run law that receives no Eye equality map or return sites, and test its predeclared late-bin predictions on synthetic packets.
2. Derive source/reader-queue predictions for the late-clause profile from accepted K0 actions, separating legality diagnostics from output-card sensitivity.
3. Characterize the joint finite-seed TC109 frame/deck/read prior separately from the uniform-shuffle conditional reference, without an Eye fit or new anatomy attempt.

NEXT: Build a source-driven return-run generator without Eye equality classes or return sites and test frozen synthetic late-bin predictions.
