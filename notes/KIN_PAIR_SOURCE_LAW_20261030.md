# Kin-pair source law — step 581

**K0: NONE. LF4-TC6: PARTIAL.** Every arm has 0/32 complete frozen-corner matches. LF4 KIN has 4/32 matches without floors, which alone earns PARTIAL; it does not contain every Eye marginal. No unknown readable text appeared or was sought. This is a synthetic source-law test with supplied keys, not Eye plaintext recovery, a cipher-family exclusion, cipher SIGNAL, or recovery-gate credit.

The 32 fresh paired main blocks per family have 16 English and 16 Finnish groups. Each block keeps its trial, book and key across all five arms, and both families receive the same plaintext source per arm. Nine pinned books are cycled within language: main EN allocations 6/5/5 and FI 3/3/3/3/2/2. Pilot blocks are excluded. The protocol was sealed before calibration or new group generation; DIAL seals the chosen edit length before the pilot. Main completed at elapsed 1,728.6 seconds from the conservative 07:42:54 UTC start on 30 October 2026.

## Decomposition and source dial

The independent summation of the published 36-pair table gives 66/1,152 returns: E1/W1 18/32, E4/E5 11/32, and background 37/1,088 = 3.401%. The six long-opening roles carry 35/66 returns. The Eye background is inside every saved reference band below; these are whole-group prediction summaries, not confidence intervals for a mean.

|Saved set|n|Background %: median [2.5%,97.5%]|Eye placement|E1/W1 share %|E4/E5 share %|
|---|---|---|---|---|---|
|569_INDEP|192|5.607 [2.206, 11.857]|inside|0.000 [0.000, 5.000]|1.770 [0.000, 8.824]|
|569_NAT|192|6.434 [2.482, 12.408]|inside|2.000 [0.000, 10.294]|3.636 [0.000, 17.021]|
|saved_K0|384|6.710 [3.217, 13.787]|inside|1.887 [0.000, 12.000]|3.529 [0.000, 14.894]|
|saved_LF4-TC6|32|5.239 [2.574, 14.338]|inside|1.190 [0.000, 21.277]|1.942 [0.000, 12.195]|

The permitted 256 supplied-key K0 calibration pairs allocate 64 pairs to each length, 32 EN/32 FI, on separate seeds. Mean returns out of 32 were L=1: 21.234375, L=2: 13.375000, L=4: 6.015625, L=8: 1.531250. Nearest to the Eye count 11 selects **L=2**, frozen for both families. This is explicitly an Eye-count-set source dial, not an independently predicted parameter.

NAT is the pinned TB3 factory. INDEP preserves factory positions 0–24 and replaces each later body with a separate random same-book window, following 569’s construction with fresh seeds. KIN adds sharing only in the two named roles: E1/W1 has plaintext mask 24 equal, 4 unequal, 4 equal, 4 unequal, 13 equal, then independent windows from position 49; E4/E5 has 20 equal, L unequal, then shared through position 52 inclusive. Each edit is a contiguous same-book fragment rejected until all edited positions differ; opening fork tokens also differ from the third sibling. Incidental equalities outside prescribed spans are allowed.

KINP-E installs equality links at the 18 published passage entries; KINP-S uses the same 18-length multiset with independently uniform legal unordered pairs and uniform starts at or beyond 25. All passage overlaps are made consistent by unioning unprotected position links. Each entry supplies a fresh book fragment, and the first fragment visiting an equality component supplies its token; later overlaps inherit it. Consequently an overlapping passage is a composite of fresh text and earlier copied tokens, rather than 18 mutually independent contiguous book quotations. Dense random overlaps can impose additional repeats. This exact source law and priority rule were frozen in PROTOCOL.

Kin spans take priority. KINP-E drops 60 of 515 intended aligned links per group: the W1/E2 entries at (28,33), length 28, and (31,71), length 25, retain only 7 links each; W4/E5 at (33,32), length 33, retains 12. The other 15 entries are complete. Across 32 source blocks, E drops 1,920 links and S drops 3,448. These totals apply identically to both families. PLACEMENT_AUDIT records each entry; the independently checked 192 main KIN/KINP coordinate patterns all pass. An improvement confined to E would be partly built in by its Eye placement; no E-only joint-floor gain occurred here.

## Pilot gate and main outcomes

Both eight-block pilot contrasts KIN minus NAT have eight positive designated-share differences, W+=36, and exact one-sided signed-rank p=1/256=0.00390625. The 256 sign assignments use whole paired groups; average ranks handle ties and zero differences are excluded. Ten independent forward/reverse physical encoder replays (one arm per family) match 1,027 characters in each direction. Canonical roundtrips and no-adjacent-repeat checks run during every generation. All full groups have 1,152 lag-1–32 opportunities. The final pilot took 12.319 seconds for generation and scoring; its conservative main forecast plus reserve was 1,298.554 seconds, within the remaining cap. It gated on intervention power and runtime only.

The complete corner requires S2 in [45,95], combined designated share ≥.25, background ≤.05, E8 ≤.30, occupancy 1–4 ≤6/144, occupancy 5–8 ≥8/144 and all six graph floors. Verdicts follow the supplied order without reselection. In the following tables, intervals are nearest-rank empirical 2.5/50/97.5 percentiles of 32 groups; for n=32 the endpoints are the observed minimum and maximum. No tick-level uncertainty calculation is used.

|Family/arm|Complete /32|Without floors /32|Floors only /32|Binding corner term|Binding floor|
|---|---|---|---|---|---|
|K0/NAT|0|0|13|designated_share|triangle_agreements|
|K0/INDEP|0|0|0|designated_share|passages|
|K0/KIN|0|1|0|floor_passages|passages|
|K0/KINP-E|0|1|0|floor_passages|passages|
|K0/KINP-S|0|1|4|occ_1_4|triangle_agreements|
|LF4-TC6/NAT|0|0|8|designated_share|triangle_agreements|
|LF4-TC6/INDEP|0|0|0|designated_share|passages|
|LF4-TC6/KIN|0|4|0|floor_passages|passages|
|LF4-TC6/KINP-E|0|4|0|floor_passages|passages|
|LF4-TC6/KINP-S|0|5|3|floor_triangle_agreements|triangle_agreements|

K0 is NONE because no complete corner matches and only 1/32 KIN return-only matches remain; its all-marginal containment route also fails. LF4-TC6 is PARTIAL because KIN has exactly 4/32 return-only matches. KINP-E has 0/32 complete corners and 0/32 joint floors in both families; KINP-S has 4/32 K0 and 3/32 LF4 floor-only matches, all failing at least one return condition. Neither CANDIDATE nor LAYOUT_DEPENDENT applies.

|Family/arm|S2|Background %|Designated share %|E8 %|Occ1–4 ×144|Occ5–8 ×144|
|---|---|---|---|---|---|---|
|K0/NAT|73 [28, 152]|6.342 [2.574, 13.695]|4.762 [0.000, 26.389]|37.179 [15.942, 76.316]|11.000 [2.000, 57.000]|11.000 [2.000, 41.000]|
|K0/INDEP|56 [27, 142]|5.055 [2.390, 12.960]|3.448 [0.000, 10.256]|37.500 [6.522, 86.154]|9.000 [0.000, 57.000]|7.000 [0.000, 39.000]|
|K0/KIN|70 [35, 170]|5.055 [2.298, 13.327]|23.288 [5.505, 37.209]|33.929 [12.727, 78.378]|11.000 [2.000, 55.000]|10.000 [3.000, 43.000]|
|K0/KINP-E|71 [34, 171]|5.055 [2.206, 13.419]|23.596 [5.455, 39.535]|33.929 [12.500, 78.378]|11.000 [2.000, 55.000]|10.000 [3.000, 43.000]|
|K0/KINP-S|73 [37, 170]|5.055 [2.298, 13.327]|22.973 [5.405, 37.209]|34.568 [11.667, 78.378]|11.000 [2.000, 55.000]|10.000 [3.000, 43.000]|
|LF4-TC6/NAT|54 [25, 91]|4.504 [2.206, 7.996]|4.225 [0.000, 30.769]|20.833 [5.000, 54.000]|3.000 [0.000, 20.000]|7.000 [2.000, 24.000]|
|LF4-TC6/INDEP|49 [22, 74]|4.412 [1.746, 6.710]|2.564 [0.000, 17.391]|22.222 [2.222, 57.143]|2.000 [0.000, 20.000]|6.000 [0.000, 22.000]|
|LF4-TC6/KIN|62 [39, 103]|4.412 [2.206, 7.445]|24.324 [16.216, 46.000]|19.608 [4.000, 42.857]|2.000 [0.000, 20.000]|9.000 [2.000, 23.000]|
|LF4-TC6/KINP-E|63 [39, 103]|4.504 [2.114, 7.445]|25.000 [16.000, 44.898]|19.231 [3.922, 44.118]|2.000 [0.000, 20.000]|9.000 [2.000, 23.000]|
|LF4-TC6/KINP-S|61 [38, 101]|4.412 [2.114, 7.169]|25.000 [16.438, 47.826]|18.868 [3.846, 46.875]|2.000 [0.000, 20.000]|8.000 [2.000, 23.000]|

Eye comparison: 66; 3.401%; 43.939%; 22.727%; 4; 11. Every one of the ten background bands contains the Eye; **BACKGROUND_SPLIT=false**. In KIN the Eye E1/W1 share 27.273% exceeds the K0 maximum 8.333% and LF4 maximum 10.000%. Eye long-opening share 53.030% also exceeds both KIN bands. Thus LF4 PARTIAL does not mean the observed pair attribution is reproduced; its gains largely come from the E4/E5 role.

|Family/arm|E1/W1 share %|E4/E5 share %|Long-opening share %|Masked plaintext ≥16 coverage %|Lmax (report only)|
|---|---|---|---|---|---|
|K0/NAT|1.449 [0.000, 16.667]|2.899 [0.000, 9.722]|19.178 [3.896, 41.667]|32.717 [18.890, 44.304]|3 [2, 6]|
|K0/INDEP|0.704 [0.000, 3.659]|1.802 [0.000, 10.256]|8.163 [1.538, 20.513]|0.000 [0.000, 10.127]|3 [1, 6]|
|K0/KIN|1.905 [0.000, 8.333]|18.095 [5.505, 37.209]|27.143 [8.257, 46.512]|6.037 [6.037, 16.358]|4 [2, 8]|
|K0/KINP-E|2.174 [0.000, 8.772]|18.095 [5.455, 37.209]|27.778 [9.091, 46.512]|33.009 [32.717, 43.038]|4 [2, 8]|
|K0/KINP-S|2.817 [0.000, 10.345]|18.269 [5.405, 37.209]|27.632 [9.910, 43.103]|49.757 [37.877, 58.033]|4 [2, 8]|
|LF4-TC6/NAT|1.667 [0.000, 30.769]|2.041 [0.000, 12.500]|17.500 [1.149, 43.590]|32.717 [18.890, 44.304]|2 [1, 11]|
|LF4-TC6/INDEP|0.000 [0.000, 8.696]|0.000 [0.000, 9.677]|9.434 [1.754, 21.739]|0.000 [0.000, 10.127]|2 [1, 6]|
|LF4-TC6/KIN|2.439 [0.000, 10.000]|22.535 [10.811, 40.816]|30.769 [17.568, 50.000]|6.037 [6.037, 16.358]|4 [2, 8]|
|LF4-TC6/KINP-E|2.500 [0.000, 9.434]|23.188 [10.667, 40.816]|30.303 [18.667, 52.830]|33.009 [32.717, 43.038]|4 [2, 8]|
|LF4-TC6/KINP-S|2.970 [0.000, 10.204]|23.188 [10.959, 43.478]|30.000 [16.438, 53.061]|49.757 [37.877, 58.033]|4 [2, 9]|

Masked coverage unions cross-body positions in each body, clips both occurrences at the pair-specific planned opening, and divides by all 1,027 positions, matching 567’s definition. Source coverage is identical across cipher families by design. Plaintext coverage has no permitted Eye value and is not a corner term.

|Family/arm|Passages ≥18|Extras ≥13|Offsets ≥4|Closures ≥69|Noncommuting ≥119|Triangle ≥25|
|---|---|---|---|---|---|---|
|K0/NAT|29|30|30|28|28|13|
|K0/INDEP|0|0|0|0|0|0|
|K0/KIN|0|0|0|0|0|0|
|K0/KINP-E|0|11|0|2|16|28|
|K0/KINP-S|20|25|12|16|23|9|
|LF4-TC6/NAT|27|28|26|27|28|8|
|LF4-TC6/INDEP|0|0|0|0|0|0|
|LF4-TC6/KIN|0|0|0|0|0|0|
|LF4-TC6/KINP-E|0|3|0|2|4|20|
|LF4-TC6/KINP-S|16|24|10|9|16|5|

The most frequently failed individual corner term across all 160 arm records in each family is designated share for K0 (119/160), and triangle agreements for LF4-TC6 (127/160). In KIN alone the binding floor is passage count in both families (0/32 reach 18). Ties follow the protocol’s fixed order. Full graph-value group bands, Eye placements, per-group corner/floor outcomes and all marginal placements are in TABLES.json and compact ROWS.json. Closure bands summarize computed counts: AT_LEAST is capped at 70 and UNKNOWN is a lower bound. KINP-S has one UNKNOWN closure result in each family at the unchanged 20-million-node cap; other failed terms already make both complete corners false. No cap is interpreted as a family exclusion.

|Family/arm|Lag1 %|Lag2 %|Lag3 %|Lag4 %|Lag5–8 %|Lag9–16 %|Lag17–32 %|Lag33–64 %|
|---|---|---|---|---|---|---|---|---|
|K0/NAT|5.556 [0.000, 58.333]|5.556 [0.000, 52.778]|5.556 [0.000, 47.222]|8.333 [0.000, 55.556]|7.639 [1.389, 28.472]|6.250 [1.042, 18.750]|3.472 [0.694, 7.292]|1.736 [0.694, 3.472]|
|K0/INDEP|2.778 [0.000, 63.889]|2.778 [0.000, 52.778]|2.778 [0.000, 44.444]|8.333 [0.000, 55.556]|4.861 [0.000, 27.083]|6.250 [1.389, 17.708]|2.083 [0.694, 5.903]|1.562 [0.781, 3.038]|
|K0/KIN|2.778 [0.000, 55.556]|5.556 [0.000, 52.778]|2.778 [0.000, 47.222]|8.333 [0.000, 52.778]|6.944 [2.083, 29.861]|7.292 [2.431, 19.444]|3.299 [1.562, 7.292]|1.649 [0.868, 2.778]|
|K0/KINP-E|2.778 [0.000, 55.556]|5.556 [0.000, 52.778]|2.778 [0.000, 47.222]|8.333 [0.000, 52.778]|6.944 [2.083, 29.861]|7.292 [2.431, 19.444]|3.299 [1.389, 7.292]|1.302 [0.781, 3.038]|
|K0/KINP-S|2.778 [0.000, 55.556]|5.556 [0.000, 52.778]|2.778 [0.000, 47.222]|8.333 [0.000, 52.778]|6.944 [2.083, 29.861]|7.292 [2.431, 19.792]|3.125 [1.389, 7.812]|1.649 [0.521, 2.951]|
|LF4-TC6/NAT|0.000 [0.000, 50.000]|0.000 [0.000, 50.000]|0.000 [0.000, 33.333]|0.000 [0.000, 36.111]|4.861 [1.389, 16.667]|6.597 [1.736, 18.056]|3.299 [1.910, 6.597]|1.910 [1.042, 3.733]|
|LF4-TC6/INDEP|0.000 [0.000, 50.000]|0.000 [0.000, 50.000]|0.000 [0.000, 33.333]|0.000 [0.000, 36.111]|4.167 [0.000, 15.278]|6.250 [1.736, 17.361]|2.604 [0.694, 4.340]|1.823 [0.694, 3.559]|
|LF4-TC6/KIN|0.000 [0.000, 50.000]|0.000 [0.000, 50.000]|0.000 [0.000, 36.111]|0.000 [0.000, 33.333]|6.250 [1.389, 15.972]|7.292 [3.125, 18.403]|4.514 [1.910, 7.812]|1.649 [0.521, 3.212]|
|LF4-TC6/KINP-E|0.000 [0.000, 50.000]|0.000 [0.000, 50.000]|0.000 [0.000, 36.111]|0.000 [0.000, 33.333]|6.250 [1.389, 15.972]|7.292 [3.125, 18.403]|4.340 [1.910, 7.639]|1.562 [0.868, 2.865]|
|LF4-TC6/KINP-S|0.000 [0.000, 50.000]|0.000 [0.000, 50.000]|0.000 [0.000, 36.111]|0.000 [0.000, 33.333]|5.556 [1.389, 15.972]|7.292 [3.125, 18.403]|4.167 [1.910, 7.639]|1.562 [0.694, 3.733]|

Eye lag-bin rates in this order are 2.778%, 0%, 2.778%, 5.556%, 7.639%, 5.903%, 5.903%, 1.476%, with denominators 36,36,36,36,144,288,576,1,152.

## Validation, scope and receipts

Eight main group packets covering both families and all arms were regenerated into an initially absent directory; complete canonical packets and independently recounted score rows match. The full TABLES rebuild from compact ROWS matches canonical JSON. The replay generator emits the five arms for each chosen block (40 packets), and compares the selected eight. Calibration also replays all 256 rows exactly. The compiled closure implementation matches the Python reference on eight saved groups and 24 tiny graph cases; canonical encoders roundtrip every packet. REPLAY, CALIBRATION_REPLAY, CLOSURE_VALIDATION and PILOT preserve these checks.

FIXES preserves every harness correction and interrupted attempt. The first pilot aborted because the K0 wrapper does not implement TC6; TC6 dispatch was corrected to the exact copied 570 encoder. Before interpreting a completed pilot, review removed an unintended rejection against E2[32] in the second E1/W1 edit, fixed binding-term tie order, and replaced Python closure traversal with its exact compiled equivalent. A new tiny closure fixture initially omitted the scorer’s required nine-body framing; it was embedded in nine bodies and the validation rerun once. The PARTIAL aggregation was corrected to include all eight lag marginals under the already frozen all-marginals rule; initial aggregates remain ignored. No repeated instance of a corrected failure occurred. Numerical thresholds, source dial, keys, trials and test direction were not tuned on pilot resemblance.

Input-scope correction: an initial display of the historical canonical detector receipt included label maps beyond the requested layout fields. Those maps were not used in source generation or scoring; subsequent extraction retained only body pairs, two starts and lengths. No raw Eye file or ciphertext projection was opened or hashed. This incidental published-map exposure is recorded rather than represented as strict layout-only discovery. The Eye comparison is descriptive and was never a fresh held-out cipher test. No running 548/552/573/576 output, private fixture, historical plaintext answer, game/save/login, external post/contact, global installation, power setting or event log was used. An attempted own-worker PID lookup was unavailable; the task’s scoring worker was interrupted through its own tool session. No other process was intervened in.

All writes are in this repository; temporary files, public-book copies, keys, plaintext/ciphertext bulk, executables and caches remain under ignored generated storage. One computational worker and one numerical thread were used; the sandbox denied the requested nice priority change. Start, stage checks and checkpoints are in CLOCK.jsonl. FACTORY_PINS and GENERATED_MANIFEST retain byte sizes/hashes, and REPRODUCE gives commands. Shared ledgers, other pending files and other clones were not modified. The owner’s 98% plus proven-equivalence recovery gate is unchanged and earns no credit here.

NEXT: Test a frozen same-book word-substitution kin law for E1/W1’s 18/32 return rate and low early occupancy on fresh supplied-key K0 and LF4-TC6 pairs.
