# W609 — Use the six missing material initials as route breaks (Codex worker, GPT-6, 2026-12-13T06:12:07Z–2026-12-13T06:30:52Z UTC)

## Result

Neither full reversal nor sorting the six reversed pieces by length produced coherent English or Finnish.
Both peaked at eight consecutive letters or spaces. Of 53,130 six-cut sets ending in Z, 48,066 matched or beat that score.
All eight literal outputs used every rank. Even with an arbitrary repeated 26-position route and any cyclic order of these six offsets, complete blocks require at least 76 distinct plaintext ranks.
This rules out a short one-rank-per-letter alphabet in that model. It leaves other encodings and other uses of the material list open.

## Test as fixed before running

Fixed before decoding at 2026-12-13T06:13:13Z. Follow [W609 and Batch 23 E/K/N/L](IDEA_QUEUE.md#batch-23-2026-12-11t230131z-ranking-job-by-worker-1). [F2208-45](../gather/GATHER_2208.md) reports J K Q X Y Z missing from a historical Cauldron list. [CHECK_2208](../check/CHECK_2208.md) confirms the report only. I2147-3 motivates checking incomplete routes. Targeted searches of notes/IDEAS.md and data/research-map.json for JKQXYZ, spaced/punctuated variants, omitted and material initials, alphabetic strip, 26-cell and six cuts found no matching test. Earlier material-name key extraction and letter-driven deck cuts use different operations. Reuse W605's cross-checked carriers and verse loader, W004's alphabet and W326's fixed-chart perturbation principle.

Read data/derived/messages.json and trigrams.csv in E1 W1 E2 W2 E3 W3 E4 W4 E5 order, verify via corpus.triangles, save raw c0 and first body 66 unchanged, rank payload by ascending distinct body values. Text ranks start with A–Z Å Ä Ö space, then unused printable ASCII in code order through 83 entries. Encryption splits each 26-cell plaintext block after indices 9,10,16,23,24,25, clips at length, reverses each surviving piece, gathers by descending endpoint (R) or stable increasing **unclipped** length (S). Add ± the successive indices mod 83 on source (before) or destination (after), phase zero per payload, continuous across blocks. Eight settings in R,S then before,after then +,− order. Decrypt by undoing these operations. Confirm via a separate source coordinate list on every tail length 0–25 following full blocks, EN/FI K verse plants at all panel sizes, all 83 ranks, +1 wire edits at every plant position and exact nine-panel forward replay. Failure of checks leaves affected conclusions UNKNOWN.

Read every distinct literal output and strongest N output in full. Use maximum contiguous run in the first 30 text ranks within any one panel, maximize over eight, first tie wins. Also show lowercase-inclusive runs as a sensitivity check, reading their strongest N too. Compare R and S maxima. N = 99 independent within-payload multiset shuffles rejecting adjacent equality including the 66 seam. Cut control = 99 distinct uniform five-subsets of A–Y plus Z excluding the target, changing both offsets and boundaries. Use Python Random seeded by big-endian SHA256(W609|arm|case), arms N and cuts, cases 1–99, redrawing duplicates. Repeat all eight selections per control. Inclusive plus-one upper tails for N and cuts with Holm .05 over both, lowercase descriptive. L requires coherent clauses on two panels with supporting continuation on a third, exact replay and no comparable readable null. A material-specific lead requires L and corrected cut superiority. Attribute a routing advantage only if S beats R. Without L, no literal lead regardless of rank. No fitting.

### Follow-up 1 — Attribution and independent replay (2026-12-13T06:14:27Z)

Before further scoring, enumerate all C(25,5) = 53,130 Z-ending cut sets as controls including the target. For each measure the same first-30 maximum and S minus R difference under joint substitution of boundaries and offsets, then vary just boundaries or just offsets to separate their contributions. Also condition joint scores on the target multiset of piece lengths. Report exact inclusive ranks. Keep these diagnostic only, with no selection of an alternative key or decryption. As a second message control preserve 24 body cells (66 and 23 payload) then shuffle the remaining multiset with seam rejection in 999 packets, arm prefix, cases 1–999. Compare the same maxima and differences. Recheck all original scores, text, controls and tails using CSV digits and an inverse destination map. Cross-check all enumeration scores by an independent implementation. Disagreement blocks the affected comparison. These diagnostics cannot promote a failed L.

### Follow-up 2 — Limits independent of the order of the pieces (2026-12-13T06:16:08Z)

Test a stronger counter-hypothesis than a different sort tie or clipped-tail convention. Allow all 720 orders of the six original pieces and independent forward/backward orientation of each nonsingleton piece (8 choices). Truncate each original piece before routing. Use necessary conditions only, with no alternative key chosen or decoded. First allow any of the six offsets separately at each cell, global ± sign, so every continuous, restarted or permuted six-letter clock is covered. For each sign count ciphertext positions no allowed offset can take to the first 30 ranks. Also check the more generous alphabet admitting lowercase and the printable punctuation . , ! ? : ; ' " - ( ) in addition. Compute longest possible ordinary runs and second- and third-largest panel runs under one shared route. Then tighten for the successive clock of W609 with all six possible cyclic phases, continuous or restarted at block boundaries, both stages and signs, counting only ordinary membership. Report maxima of first/second/third panel runs and total ordinary positions, plus counts reaching 20 on at least two panels, a diagnostic proxy only. Check bounds by independent coordinate construction and planted all-ordinary packets, including tails. This is a finite necessary-condition test. It excludes only the corresponding pure palette or stated run lengths, never all readable text. No significance claim.

### Follow-up 3 — Does the alphabet choice explain the failure? (2026-12-13T06:19:37Z)

All eight literal outputs use 83 ranks. Bound the number of distinct plaintext ranks required even for an arbitrary one-to-one naming of them. Use only complete 26-cell blocks and allow any common 26-position permutation, any cyclic permutation schedule visiting each of JKQXYZ once per six ticks in any order, either placement of addition, either sign, any common phase, continuous or block restart. Relax each wire column independently to any of the six starting offsets. Subsequent full blocks either retain it or move two steps through the schedule (two disjoint directed triples). For each of the 40 such successor maps and identity, and each sign, enumerate subsets of missing ranks. A subset is feasible in the relaxation iff every column has some starting offset avoiding that entire subset across panels and blocks. Count by size through the first empty level, pruning supersets of impossible sets. Cross-check via separate bit and set implementations, check all 720 schedules, test small alphabets exhaustively and verify compatibility of planted low-support cases. Report a universal lower bound only, with no route, alphabet or key fitted. If the bound exceeds 30 it excludes any 30-symbol plaintext under these assumptions. Distinguish the relaxed bound from attainability. The earlier shared-additive interval test in REPORT.md addressed a consecutive alphabet.

### Follow-up 4 — Robustness to filler and transcription errors (2026-12-13T06:21:35Z)

Distinct ranks alone could be caused by a few stray characters. For the eight literal settings and the 5,760 routes × 48 successive clocks above, count the minimum cells outside ANY 30-rank palette (and 45, 56 for sensitivity) via top-frequency sums. Separately certify a lower bound for all repeated 26-position permutations and all offset orders in Follow-up 3. Group wire columns into all 26 cyclic windows of five. For each, allow all 6^5 assignments of starting offsets. Sum the minimum number of cells outside a window-specific palette across windows and divide by five, rounding up, because each cell participates five times. Also check constant stride 5 mod 26 instead of unit stride and use the larger valid bound per sign and successor map. Verify both group covers, compare against supplied cases, independently re-evaluate the weakest bounds and audit small instances exhaustively. Use no decoded alternatives, no fitted alphabet, no statistical interpretation. Count exceptions to a common palette only, not edits to a route or ranking.

### Follow-up 5 — Can the cut comparison recognize its own source? (2026-12-13T06:24:04Z)

Calibrate the run statistic on supplied-key K packets obeying the 66 seam and no doubles, unlike arithmetic-only plants. Fixed synthetic identity chart even when not all 83 ranks occur. Take 16 nine-panel packets per language and setting (256). Sample uniform in-runo starts over all windows of the relevant length in normalized verse, independently reject encrypted doubles for each row, at most 50,000 draws per row. Use SHA seeds as above with arm K-EN-j or K-FI-j, zero-based setting j, cases 1–16. Verify the true decoding exactly. The planted maximum is 135, so only E3 can tie. Count ties among all 53,130 six-cut control menus (including true) and the original 99, the frequency of inclusive cut tails ≤ .025, and ties between S and R within the true menu. Use independent mask and coordinate checks. This measures the ability to distinguish cuts and routes under ideal supplied-key conditions only. It is not a new Eye test or gate. If any row caps, report calibration incomplete.

### Follow-up 6 — Distinguishing routes when offsets follow routing (2026-12-13T06:26:22Z)

The 128 after-routing plants all tied because reordering ordinary letters preserves a complete ordinary panel. Test a route-specific diagnostic on joins. Fix EN and FI bigram counts separately on K runos 1–25 only (normalized, never join runos). On first-30 pairs use log of the ratio of add-one joint probability to product of the corresponding smoothed margins. Give pairs involving any other rank weight zero. Use after-routing ± only. Compare S against R on the exact same wire by subtracting total scores. Independently recompute from directed wire-adjacency set differences, which cancel all common within-piece pairs. Count changed joins and contributing ordinary pairs. Calibrate direction (S higher for S, R higher for R, ties failures) on 32 fresh supplied packets per language × route × sign, using only runos 26–50, same no-double procedure as above with arm joins-LANG-j. Require ≥90% direction accuracy separately in every stratum for a useful clean-text discriminator. Test sensitivity on a paired degradation retaining just 26 ordinary plaintext cells per row at a seeded uniform start, independent uniform ranks elsewhere (no adjacency conditioning on degradation, arm degrade-LANG-j). Track correct and wrong directions. On the fixed literal outputs only, compare maximum absolute difference over both signs and languages with the same 999 prefix-preserving controls with selection repeated. Use inclusive plus-one as a diagnostic only, never promote without L. No additional key or alternative Eye decoding.

### Follow-up 7 — Sparse positives and a conditional join control (2026-12-13T06:27:39Z)

The join contrast was perfect even with one 26-cell intact window on all nine panels, while L requires support on only three. Test joint detection and direction with the language and sign unspecified. Draw 64 synthetic packets per language × after-route × sign. Use fresh runos 26–50 windows as in Follow-up 6, three uniformly sampled panels and independent uniform starts. Insert 26,26,13 normalized characters respectively into independent uniform rank noise, then encrypt. Reject and redraw each whole affected row until no adjacent wire doubles including the seam, 50,000 attempts per row. Use sparse-LANG-j, cases 1–64. Calibrate maximum absolute join difference over the same four settings with 999 all-noise no-double packets (arm noise). Count detections by inclusive plus-one ≤ .05, correct sign, language and direction together, and route accuracy alone. To avoid a full-language score freezing the effects of nonletters, also fix every ordinary/nonordinary location in the two after-routing wire decodes of the actual data, and every full or clipped block histogram. Shuffle wire ranks only within panel × block × pair of eligibility flags (ordinary after subtracting and after adding), rejecting doubles for the entire row, 999 packets arm conditional. Repeat all selections and pair checks, report number of movable positions and the inclusive tail. No new Eye keys, recalibration of L or positive claims from diagnostics.

## What was run

Python 3.9.6 standard library and local C++17, no installs. Reproduce sequentially from the repository root. The programs under scripts/work/W609 write compact JSON in results/work/W609. Native programs consume the parent process's data over pipes. Temporary executables can be removed after the run.

```sh
export TMPDIR="$PWD/generated/work_W609"
mkdir -p "$TMPDIR" results/work/W609
for name in exact bounds support filler recheck power; do
  clang++ -O3 -std=c++17 -fmodules-cache-path="$TMPDIR/modules" "scripts/work/W609/$name.cpp" -o "$TMPDIR/$name" || exit 1
done
for name in screen audit609 bounds support filler recheck power joins sparse; do
  python3 -B "scripts/work/W609/$name.py" || exit 1
done
```

| Program | Scope | Elapsed seconds |
|---|---|---:|
| screen | 8 declarations on actual + 99 N + 99 cut controls, plants and edits | 8.86 |
| audit609 + exact | 1,275,120 scores independently computed twice, original controls replayed and 999 prefix shuffles | 412.61 |
| bounds | 5,760 routes × 52 membership tests in two implementations | 67.55 |
| support | 82 transition and sign cases, two enumerators | 21.57 |
| filler | 276,480 piece settings and 33,156,864 five-column combinations | 80.31 |
| recheck | independent order-statistic audit of every filler bound | 97.07 |
| power | 13,601,280 synthetic packet × cut combinations | 32.47 |
| joins | 256 clean and paired degraded packets, actual + 999 controls | 27.54 |
| sparse | 512 partial positives, 999 noise and 999 conditional controls, corrected run | 62.88 |

Elapsed times overlap across processes. The first bounds launch stopped on a module-name collision before scoring. The local audit module was renamed audit609. The compiler launcher reported a blocked external xcrun cache write but returned success and all native checks ran from locally built executables.

### Follow-up 7 implementation correction (2026-12-13T06:29:17Z)

The first conditional shuffle asserted on eligibility before scoring the control. A rank moving between different clock phases need not retain its starting flags. Draw uniformly over labelled assignments within each fixed group that ALSO preserve the flags at each destination, weighting each choice by its number of legal completions. Reject row doubles as before. Report the observed number of positions changing at least once as a lower bound on mobility. Replay the same seeds and sparse calibration unchanged.

## Results

### Literal trial

The two carriers agreed on every triangle, including digits, row pair, orientation and value. The chart was 0–82. Raw c0 values were 50, 80, 36, 76, 63, 34, 27, 77, 33. Payload lengths were 97, 101, 116, 100, 135, 122, 117, 118, 112 (1,018 total). S emits reversed K, Y, Z, L–Q, R–X, A–J, dropping empty parts. R reverses the whole available block, including its clipped tail. The table uses encryption signs and zero-based declaration IDs. The last column counts cells outside even the 30 most frequent ranks.

| ID | Route | Add | Sign | Ordinary run | Including lowercase | Ordinary cells | Outside best 30 |
|---:|:---:|---|:---:|---:|---:|---:|---:|
|0|R|before|+|8|9|341|515|
|1|R|before|−|6|11|367|519|
|2|R|after|+|5|10|350|533|
|3|R|after|−|7|10|387|516|
|4|S|before|+|6|9|347|528|
|5|S|before|−|8|10|375|518|
|6|S|after|+|5|10|350|533|
|7|S|after|−|5|10|387|516|

I read all 72 panel outputs in [screen.json](../../results/work/W609/screen.json). The two longest ordinary runs were W3 [57,65) `MGIEFÄYP` in 0 and E3 [113,121) `AÅZCEZFF` in 5. Neither had coherent continuation. I also read the two N winners (12 at case 1 setting 1, 19 including lowercase at case 34 setting 3), both cut-control winners (11 and 17) and the prefix-control winner (13 at case 344 setting 5). None contained sustained English or Finnish.

All 208 tail tests, 664 constant-rank tests, 144 supplied verse rows and 16,288 single-position edits passed. Every +1 wire edit moved exactly the predicted plaintext cell by +1 mod 83. Independent coordinate replay restored all 72 framed outputs. The arithmetic controls use fixed charts without requiring admissible wire statistics. Follow-up 5 supplies separate legal-adjacency controls.

The primary inclusive upper tails were 73/100 for N and 91/100 for cuts. Both Holm-adjusted values were 1. Lowercase-inclusive counts were 99/100 and 90/100. R and S tied at eight. There is no material-specific or readable lead.

### Follow-up 1 — Exact control ranks

Entries count controls reaching the actual score (8 for either route, 0 for their difference). Enumerations include the target. Monte Carlo rows show raw counts before adding one. Full histograms and ties are in [audit.json](../../results/work/W609/audit.json).

| Control | Size | Overall | R | S | S−R |
|---|---:|---:|---:|---:|---:|
| Both offsets and boundaries |53,130|48,066|45,643|21,327|24,738|
| Same six lengths, any order |120|103|90|58|71|
| Vary boundaries only |53,130|53,130|53,130|21,074|21,074|
| Vary offsets only |53,130|46,475|45,643|23,888|24,706|
| N |99|72|52|47|62|
| Sampled cuts |99|90|85|37|43|
| First 24 body cells fixed |999|553|362|381|686|

Exactly 40,700 joint menus tied at eight. With fixed offsets R is invariant, so no change of boundaries can make the overall maximum worse. The second shuffle gives 554/1,000. C++ destination arithmetic and independent Python byte masks agreed on all scores. The CSV audit used independent digit arithmetic, checked 5,200 coordinate maps (100 cut sets × two routes × 26 tail sizes) and reproduced all original selections.

### Follow-up 2 — Membership bounds

Independent bit masks and direct column tables agreed on all nine panel runs and totals for every declaration. 1,352 all-ordinary controls with clipped tails passed. Maxima across declarations in each row can occur separately. The three run columns refer to the longest, second-longest and third-longest **panel** maxima.

| Allowed shifts and text | First | Second | Third | Most eligible cells / 1,018 |
|---|---:|---:|---:|---:|
| Any of six per cell, +, ordinary |22|14|12|562|
| Any of six per cell, −, ordinary |16|12|10|577|
| Any of six per cell, +, expanded |114|102|99|981|
| Any of six per cell, −, expanded |72|70|68|964|
| All 48 successive clocks, ordinary |16|10|9|423|

At least 441 cells are outside the ordinary alphabet even with unrestricted choices among the six offsets of a common sign. No shared piece order and orientation reaches 20 ordinary characters on two panels. Both generous per-cell punctuation cases reach that proxy on every route, so the proxy cannot reject that broader reading. See [bounds.json](../../results/work/W609/bounds.json).

### Follow-ups 3 and 4 — What survives relabelling

There are 34 complete blocks (884 cells). Under any common permutation a given wire column always takes its shift from the same clock position within each block. Block advance is 26 mod 6 = 2 or zero. Enumerating all 720 offset orders gives 40 distinct maps of two directed triples, plus identity on reset. Allowing each wire column its own starting offset drops the requirement that the choices arise from a single permutation. Every real route still satisfies these relaxed tests.

For each candidate missing rank, record which starts avoid it in each column. Intersect these choices when adding a missing rank. An empty column invalidates every superset. The first empty level was seven missing ranks for 77 of 82 map/sign pairs and eight for five pairs. Therefore **at least 76 ranks** are necessary. The printed order, either sign, continuous or reset, requires at least 77. Two independent enumerators agreed at every level. The check included 80 exhaustive tiny cases and 82 low-support controls. [Counts by level](../../results/work/W609/support.json)

For exceptions, every character outside a fixed alphabet contributes once to each of five windows containing its column. Each window can only lower this count by allowing its own starting offsets and its own best palette. Thus even taking the better of the two lower bounds from the two covers remains valid for each map and sign. The minima below are separate by width.

| Scope | Cells considered | Outside any 30 | Outside any 45 | Outside any 56 |
|---|---:|---:|---:|---:|
| Literal eight |1,018|515|326|203|
| Any piece order and orientation, 48 clocks |1,018|461|284|175|
| Any common permutation and cyclic order, relaxed bound |884|203|70|11|

The last row counts just the complete blocks. No feasibility at the bound is claimed. Twenty-four tiny tests compared top-frequency costs with exhaustive palette choices. Independent Python counters verified the weakest cases. A second native pass using order statistics verified every window minimum and all 48 piece minima. [Error bounds](../../results/work/W609/filler.json)

### Follow-ups 5–7 — Calibration

The 256 K packets took 38,151 row draws, at most 354 attempts for one row. All 256 had inclusive cut tails ≤ .025 both sampled and exact. There were zero rival ties in the sample for 240 packets, one for 16. In the complete enumeration 173 had a unique cut winner and the largest inclusive tie count was 70/53,130. Independent position masks matched all eight threshold flags for each packet and cut set. The two routes tied on all 128 after-routing packets and none of the 128 before-routing packets. With after-routing addition, undoing the offsets gives the same set of ordinary characters in either order. The run score alone cannot identify the correct order in clean all-ordinary packets. [Calibration](../../results/work/W609/power.json)

Changing the route replaced 222 of 1,009 within-panel adjacencies. The held-out contrast got 32/32 directions right in each of eight strata, both clean and with one 26-cell window per panel. On the literal positive sign, only 18 R and 12 S changed pairs were ordinary. The negative sign had 29 on each side. S minus R in natural log units was +10.14 EN and +16.62 FI for +, +34.44 EN and +4.00 FI for −. The selected magnitude gave 87/1,000 against prefix-preserving shuffles. Full pair sums and changed-edge differences agreed. [Join checks](../../results/work/W609/joins.json)

The corrected sparse run took 62.88 seconds and reproduced all eight initial synthetic counts. Of 512 packets with only 65 planted characters across three panels, 383 gave the correct route, 239 got route, sign and language together, 99 exceeded the detection threshold and 73 did both detection and full identification. Thus the join check is insensitive to sparse evidence. The conditional control changed 969 positions at least once and 738.88 per packet on average. Its inclusive tail was 117/1,000. The sampler checked completion counts exhaustively for groups of up to six, then verified both eligibility masks, block histograms and no doubles on every accepted packet. [Sparse checks](../../results/work/W609/sparse.json)

## Limits

This is a negative literal screen for the stated framing, chart, route and arithmetic. The longer bounds keep the fixed ciphertext ranking and common reset. An arbitrary plaintext naming still maps distinct ranks to distinct symbols. Merging ranks as homophones, changing the wire chart, using a stateful substitution or changing the material list is outside the proof. A run threshold is not a definition of natural language. The supplemental comparisons share the same nine exposed panels. They neither rescue a failed reading nor supply holdout evidence. The planted examples use supplied keys and fixed charts, with no unknown-key recovery or gate credit.

## Next

No further W609 trial recommended. I stopped before an hour because the prescribed eight outputs were fully read, the entire cut-control population and all piece orders were exhausted, and the broader repeated-route bounds already cover changes to offset order and one-to-one naming for small alphabets. Another round of random cuts cannot sharpen the exact ranks. Testing a different encoder would require a separate item.

WORK_SUMMARY id=W609 verdict=NOTHING readable=no gate=none eye_data=yes minutes=19
