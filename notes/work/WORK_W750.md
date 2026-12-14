# W750 — Did the author shuffle the alphabet just before the deal? (Codex worker 4, GPT-6, 2026-12-14 14:10:12–15:09:55 UTC)

## Result

**No seed works for any of the 480 specified setups.** Only 12 can finish the last row, and none can finish the row before it.
Even changing the held label, sampler and stopping rule independently at every row allows at most two rows. The shortest requested table needs 27.
The same 480 settings work at 169 of 999 random endpoints and at 15.754% of all nonzero generator states.
Different bin widths can allow a 30-letter shuffle including the singleton. In one wider family, every viable prescribed setup predicts index 19 instead of 20 on the unobserved twelfth swap.
This excludes the stated row-building procedures before those shuffles. It does not identify how the author prepared the deal or decode any message.

Run `python3 -B scripts/work/W750/certificate.py` from the repository root for the short independent proof and four alternative constructions. It uses only the standard library, the two c0 data formats and no stored results.

## Test as fixed before running

Fixed 2026-12-14 14:12:20 UTC.

Use only c0 in engine order E1,W1,E2,W2,E3,W3,E4,W4,E5 per [W750](IDEA_QUEUE.md#W750--did-the-author-shuffle-the-alphabet-just-before-the-deal). Verify JSON against base-five CSV digits. From the already selected S = 234899046, p = 2147483647, advance x ← 16807x mod p before each draw. Rebuild results/work/W671/deck.json, increasing slots 74..82, D9/D, states 1465118639, 278659395 and the further singleton 1914101305. No body input, unknown-key fit, gate, word search or new discovery credit for this deal.

Targeted grep of notes/IDEAS.md and data/research-map.json for first arrivals, alphabet shuffle, rejection sampling, deal, 16807, 234899046 and W681/W718 found other arrival statistics and October's CRC XGAK removal sampler. [W681](WORK_W681.md) follow-ups 4,5,8 test fixed shuffles, immediate retry rows and free holds. [W718](WORK_W718.md) admits asymmetric rules immediately at S. [W688](WORK_W688.md) motivates consuming the singleton. The new test puts a **complete input shuffle after the rows**, with no other gap. Use W681/retry_inverse.py's boundaries, the forward design of retry_forward.py and retry.cpp (no historical seed file), held.py's explicit controls and W718/base.py and verify.py's physical replay and local boundary checks.

* A ∈ {27,30,37}. Make K = A or A+1 rows, extra start row last. Each uses 82 bins or 83 with hold h = 0,82,j,82−j, one policy throughout and chronological j = 0..K−1. For the entire table choose R(n) = floor(((n−1)x+floor(p/2))/p) or F(n) = floor(nx/p). Keep first occurrences in arrival order, rejecting holds and duplicates. Draw all 82 eligible labels or stop at 81 and append the last unused one without advancing, fixed throughout. Shuffle a fresh identity of m = A or 82 with swaps i ↔ R(i+1) for i = m−1 down to 1, optionally through 0. Thus 3 × 2 × 5 × 2 × 2 × 2 × 2 = 480 cells, eight possible costs 26,27,29,30,36,37,81,82. No other draws or reseeds.
* Rewind each exact cost, propagate the full interval of possible pre-row states using first completion in reverse order with the prescribed hold. Verify each layer independently via sliding counts of distinct eligible labels. Require a monotone coverage proof beyond the finite window, at most 4,096 draws per row and 1,500 CPU seconds per traversal. Failed checks, truncations and caps leave affected cells UNKNOWN. Count unique predecessors and chronological row tables (both original labels and ranks within sorted eligible labels), as well as table plus input permutation, comparing actual arrays before merging. For every Eye survivor replay from its start by physical rejection, the shuffle and the deal. Record sampler, holds, call lengths and SHA-256 of byte permutations for later reuse.
* Compare to exhaustive forward enumeration on tiny full periods, including leading rejects and both final-label rules. Test full-size generated positives across all 480 settings with exact replay, plus zero-gap controls at S. Use Python Random(750), first 999 randrange(1,p) draws with replacement as the uniform endpoints, then the 480 plant seeds in declared order. On each null repeat the whole union-existence screen, checking intervals independently. Report the hit fraction for context only. A complete independently verified empty Eye menu is NOTHING for these shuffles. Any physical survival is UNCLEAR for authorship, no SIGNAL or plaintext claim. No statistical selection.

<details>
<summary>Follow-up rules recorded before each calculation, including a correction to the relaxed model</summary>

### Follow-up 1 — Can a different hold or mixed policy rescue the eight shuffles?

Fixed 2026-12-14 14:15:29 UTC after the primary exclusion.

Keep the eight exact costs. Allow each row independently to change R/F, 82 ordinary or 83 with **any** one hold, and draw/force. Carry all possible endpoints backward to 38 rows or extinction. Check against W681's direct and explicit last-occurrence windows, with 83-bin no-hold aliases removed or proved redundant, and a separate forward set-cover check of reachable boundaries. Replay one full chain if any. Stop at 100,000 distinct endpoints per layer, same time and row caps. An empty layer excludes every longer chain in this relaxation. A survivor in the relaxation cannot regrade the 480 cells.

### Follow-up 2 — Full-cycle incidence and seed-weighted control

Fixed 2026-12-14 14:15:29 UTC.

The uniform endpoint screen estimates how specific a positive would be. Replace sampling error by an exact count over all p−1 nonzero states if possible. For the original 480 cells only, measure the union, the histogram of how many cells reach each state, and support and mass by setting. Count how often only one setting is compatible under (i) uniform endpoint and (ii) a true program drawn uniformly across the 480 cells and seeded uniformly. Also separate the two shuffle sizes and singleton choices. No inference about an author's prior. Use last-occurrence order statistics and monotone composition, then independently count by first future completions, checking that the total mass in each cell is p−1. Require tiny full-period brute force, agreement with S and the 999 controls, and agreement between directions before exact credit. A 4,096 cap for required windows or a 25 CPU minute cap per traversal leaves that count UNKNOWN. No new gaps, table choices or provenance tests.

### Follow-up 3 — Every reflection-symmetric interpolation between R and F

Fixed 2026-12-14 14:19:23 UTC.

The two tested samplers are opposite ends of W718's symmetric segment. At exactly these eight shuffle costs keep the shuffle and deal rounded, but let each row use floor((n−1+a)x/p+(1−a)/2), 0 ≤ a ≤ 1, n=82 or 83. Again allow any hold when n=83 and either last rule. First relax to independent a per row, merging all histories at identical endpoints. If this survives to the requested sizes, isolate shared-a feasibility for each prescribed schedule. Include both sides of crossings and exact ties (high), including coincident thresholds. Use the recent occurrence of the final bin to bound possible starts and verify by a separate cut decomposition with direct distinct counts or physical replay. Test tiny exhaustive periods including tied thresholds. Stop at 100,000 distinct endpoints per layer, 38 rows and the same CPU and row caps. For the independent relaxation only, also stop after 1,000 distinct local (end,n) subdivisions if it grows too quickly, then handle the common parameter separately. A verified empty layer rules out any longer table in the affected family. An escape does not undo a primary negative.

### Follow-up 3 implementation detail — One symmetric sampler for the entire table

Fixed 2026-12-14 14:21:39 UTC after the independent relaxation reached its cap.

Collapse the two sampler choices into one continuous segment for each of the 240 otherwise unchanged settings. Split at every threshold in a common reverse word, recording exact ties separately. Start with a 1,024-call word, increase through 38 × 4,096 plus shuffle and one boundary draw if needed. A completed pass must settle every branch without looking outside its word. Cross-check by independent direct arithmetic and sliding, and replay the first witness in any surviving setting. Also test a larger family with fixed n but arbitrary holds and draw/force per row using the union of raw distinct-count ranks 81 and 82. Same exclusions and caps. The independent-per-row cap stands.

### Follow-up 4 — What symmetric rounding could work?

Fixed 2026-12-14 14:23:05 UTC while the common-segment pass was running.

The 83-bin pass needed more than 8,192 calls of history. If any long symmetric setup is possible, determine its exact interval(s) of a, including open/closed ends, for W750 and for free holds. A free hold can enforce raw target 81 or 82 at will in the force case. Check all six table sizes at the corresponding shuffle costs. For free-hold positives give an explicit chain at the simplest rational in each component (lowest denominator then numerator), independently replayed and hashed. Test whether any permitted a would also reproduce the **nine published deal indices** if the program used that very sampler for every random choice including the shuffle and deal. This variant needs its own permutation hashes. Verify interval decisions by two distinct approaches to ranking first occurrences. A failure to find rational examples within denominator 65,536 leaves simplicity UNKNOWN, with a midpoint or endpoint for replay. Report compatibility only. Same caps.

### Follow-up 5 — Independent physical completion map and predecessor union

Fixed 2026-12-14 14:25:36 UTC after the first segment sweep.

The segment sweep suggests survival outside R and F. For every prescribed setting and every symmetric parameter cell obtain the exact predecessor distances, including ties. Check the first and last starts against an independent forward composition at each parameter, by monotone search over the physical completion map. Obtain the union over points, simplest rational per component, and actual unique ordered tables and input permutations at those selected points by replaying every predecessor (deduplicate exact arrays). For free holds verify existence with a separate forward reachability recurrence. Bound starts beyond the word using a full-completion check at its oldest offset and monotonicity. Check witnesses with identity-shuffle replay and rounded nine-card deal. No new gaps. The same 4,096 and 25 CPU minute caps apply per traversal. Report any feasible alternative separately without attributing it to the author or regrading the frozen primary.

### Follow-up 6 — Can a single equal-width rule produce the deal too?

Fixed 2026-12-14 14:29:55 UTC after the symmetric witnesses.

W718 allowed an asymmetric equal-width family. Demand the same floor((n−1+a)x/p+b), a,b ≥ 0 and a+b ≤ 1 for the table, intervening shuffle and deal. Require all nine exact indices from S, no restriction on unobserved slots. Use exactly the eight costs. Overestimate the original schedules by allowing arbitrary holds and draw/force per row, n fixed as 82 or 83. Carry the intersection of exact comparison half-planes, stopping when every row chain dies or reaches the relevant size. If the relaxation survives, test the actual schedules separately. Use the same tie convention, row and CPU caps, at most two million polygon nodes per traversal. Verify with a separate exact geometric enumeration or a checked covering certificate. Any positive requires physical replay from its seed through all three operations. Test the domain on R, F, the symmetric intercept and small plants. A negative concerns this single-sampler model only, leaving the known differing-sampler witnesses intact.

### Follow-up 7 — Prescribed schedules with the same sampler in all phases

Fixed 2026-12-14 14:31:38 UTC after the shared free-hold witness.

The only remaining cost and bin count are 30 and 83. For each of its 16 prescribed settings (two sizes, four holds, both last policies), compute the area of the exact common-sampler region for each attained depth using first-arrival bounds, then recompute with a separate distinct-count enclosure. Include the two free-hold sizes. Verify exact area and the treatment of all boundary points before counting an exclusion, using the tie-to-high perturbation. For each positive seek a simplest rational (increasing common denominator through 256, then a, then b). Replay the first rational for each surviving policy, or an exact interior witness if necessary, with independent arithmetic. Record state, call lengths, held labels, permutation hashes and following deal. Only c0 and the nine indices constrain the deal. Check the unobserved rest against D separately and label it a prediction. Do not rank positives using unobserved outputs. Same 4,096 and 1,500 CPU second limits, two million polygon nodes per traversal. Same feasibility-only standard.

### Follow-up 8 — Is the input permutation determined?

Fixed 2026-12-14 14:33:13 UTC after the five simple witnesses produced the same input shuffle and deal.

For the surviving shared-sampler shapes, including free holds, partition every feasible point by all 30 shuffle calls and all 82 deal indices. Count distinct input permutations, final decks, pairs and first departures from R. Test R's input permutation and full D for membership. Determine any individually forced index changes. The first nine remain known controls, the rest are conditional implications. Verify independently by partitioning the entire deal-compatible domain **first** by these same indices and intersecting it against the second calculation's feasible regions. Require exact agreement of areas, all arrays and physical replay for each paired outcome. Also check the first 30 rounded swaps from the fixed pre-shuffle state in the original problem by swap-pop. Same caps. Multiple possible continuations are not ranked by later data.

### Follow-up 9 — How many different tables does the symmetric escape actually leave?

Fixed 2026-12-14 14:34:38 UTC.

The simple examples are only a slice of the viable symmetric starts. Count complete chronological tables for the **entire symmetric segment**, prescribed schedules only, all feasible points, holding the input shuffle and deal to R. Partition by all raw labels at offsets 30..10495 from S (maximum certified start 10496). Merge identical entire raw words, retaining one exact parameter each. For every admitted (word, schedule, start) replay forward through the deal, intern exact ordered arrays and count aliases on ranked tables and tables with input permutation. Check independently by sorting the times of first available arrivals, and on the 17 simplest choices against the recorded primary hashes of those examples. Ensure exact simultaneous coverage of the full segment and boundary points, check all starts against the previous two methods, and keep compact digests and reproduction code in lieu of a bulk table dump. Stop each traversal at 25 CPU minutes or 4 GiB working storage. Incomplete counts stay UNKNOWN.

### Follow-up 10 — Matched comparison for sampler flexibility

Fixed 2026-12-14 14:34:38 UTC.

Use the **same 999** uniform endpoints and all eight costs to measure the effect of replacing R/F by the allowed symmetric segment. Count whether any of the 240 prescribed schedules works anywhere on that segment. Compare to the original 480 cells on exactly the same endpoint, including overlap and incremental hits, without optimizing a single value after seeing that endpoint. Use two implementations, adaptive constant-word intervals versus a sweep and exact first-completion windows, and replay a witness for every positive. Require all primary hits and the positive extension at S. Same row and CPU limits. This is descriptive only, with no small-tail discovery criterion or regrading of the frozen menu.

### Follow-up 11 — Can the extra start row use a different rounding rule?

Fixed 2026-12-14 14:38:55 UTC.

The capped independent-row experiment at cost 29 left a specific question. All other costs either fail on the last row for every symmetric sampler or already have a fixed-parameter free-hold witness. For A=30, K=31, cost 29 only, separate a start row using a different symmetric rule. Keep one parameter for all 30 earlier rows. Test n=83 throughout, any one of the four prescribed holds throughout or arbitrary holds, draw/force fixed. Use every possible final-row boundary and intersect with the full symmetric segment for the earlier rows. Verify continuity and exact ties for the first row separately, check the earlier table by independent window and chronology bounds and replay witnesses. If this restricted variant does not produce a free-hold witness, seek one with a finite menu of symmetric parameters of reduced denominator ≤8, selectable per row. A positive suffices to show existence under the earlier relaxation. A miss cannot close it. Same caps. No effect on W750's common R/F rule.

### Follow-up 12 — How often could one common sampler explain a rounded deal by chance?

Fixed 2026-12-14 14:40:54 UTC.

At each of the same 999 uniform endpoints, generate its own nine rounded indices. Require one common equal-width pair in the triangle to produce those indices, as well as a complete W750 table followed by the exact intervening alphabet shuffle. Use the same 240 discrete settings as in the shared-sampler test (fixed holds or no hold, no free schedules). Count existence in the full union. Compare to the R-only control subset, which must be contained. Require agreement on decisions by two traversals using different orderings and independent cutoff logic, a verified positive for S, and physical three-phase replay of at least one route for every success. Use tiny and full-size controls, separate any unknowns, and keep the original caps per traversal, with two million polygon nodes per endpoint for either implementation. Report proportions descriptively. A random endpoint here gets its own compatible deal region. The screen does not condition on the actual nine selected indices or claim a discovery.

### Follow-up 13 — Exact table count when all stages use one sampler

Fixed 2026-12-14 14:44:40 UTC.

Use the three prescribed settings surviving Follow-up 7. As for the symmetric segment, count the exact set of different rows, complete ranked tables, tables with intervening permutation, and tables with permutation and continuation. Split successful regions by all relevant draw-label thresholds through the maximum certified distance, including every shuffle and deck decision. Compare a second subdivision or independent sign-history coverage test, exact membership of every representative and first-completion boundaries. Replay the distinct row edges by membership and independently by first-arrival dates. Retain the ability to reconstruct any representative without a seed or language search. Count the restriction to R's exact alphabet permutation separately. Same 4,096 and 25 CPU minute caps per traversal, 4 GiB working storage and two million distinct parameter pieces. A cap cannot affect earlier existence statements.

### Follow-up 14 — Could numerical rounding invalidate the primary exclusion?

Fixed 2026-12-14 14:48:43 UTC.

The viable interpolations change the row sampler. Quantify how much any implementation would have to move individual row draws away from one fixed R or F rule for a W750 setup to exist. Keep all original schedules and costs. On each row draw allow an independent integer error e in [−D,D] in the numerator of floor(((n−r)x+r floor(p/2)+e)/p), r=1 for R and 0 for F. Discard out-of-range bins. This adversarial relaxation contains many nonphysical procedures. It is an exclusion test, never a new candidate sampler. First check D=ceil(p/16384), with a separate elementary error bound for binary32 evaluation of x/p then multiplication, adding 1/2 for R. Then find the smallest admitting D through floor(p/2) by monotone search if practical. At these radii a draw offers at most two adjacent bins. Require the terminal draw to be eligible and absent earlier. Test exact attainability of the preceding distinct count by maximum matching and minimum coverage, with exhaustive short-word comparisons and a direct physical witness. Check negative boundaries independently by a second algorithm or a verified necessary relaxation that excludes them. Same 4,096 and 25 CPU minute caps per traversal, any incomplete decisions UNKNOWN. There is no changed shuffle or fitting to the body.

### Follow-up 15 — Is the numerical escape a single changed call?

Fixed 2026-12-14 14:51:49 UTC after the minimum radius.

At exactly D=18,566,772, find the minimum number of row draws whose sampled labels must differ from the unperturbed rule to permit a complete setup anywhere among the 480 cells. Count each changed label once including a leading reject, never charge an appended label. Carry minimum costs over exact preceding boundaries with per-window dynamic programming. Independently bound the minimum over a covering set of starts by enumerating the possible counts assigned to adjacent bins (or exhaustive choices), and replay a minimum witness. Report all surviving settings, minimum changes and indispensability of the observed limiting change at offset 180 by forbidding it. Same caps. This probes robustness only.

### Follow-up 16 — Does the minimum perturbation require an exceptional call?

Fixed 2026-12-14 14:54:39 UTC after the one-label witness.

Only offset 180 changed in the two cheapest paths, from F(83) value 63 to 62. Test whether a deterministic partition that shifts this **one** F(83) cut by the minimum numerator D realizes an endpoint, applying it on every row draw. Separately test a uniform shift by that amount on all cuts, clamping at zero. Use all 384 held-bin settings after replacing the two sampler slots by these two diagnostics. Compare to the original F on every changed position, verify by exact thresholds and sliding windows, replay every predecessor through both rounded shuffles, and deduplicate arrays. Include the maximum signed discrepancy across these two partitions. This is post hoc stress testing of an exclusion bound. Neither a tuned boundary nor its rarity is evidence of a sampler used in the puzzle. No attribution, language trials, or regrading. Same caps.

### Follow-up 17 — Does one arbitrary wrong bin have to occur at that position?

Fixed 2026-12-14 14:56:15 UTC after the stationary perturbation check.

The precision-minimizing error need not be the only possible error. Under the exact 480 settings, allow **one existing draw anywhere in row construction** to be recorded as any different in-range bin. No change to a draw count except through the resulting first completion. Count all settings, offsets and replacement values permitting that, including held draws and terminal changes. An untouched suffix can have at most one row by the primary proof. The earlier unaltered prefix must itself finish at the boundary of the altered row. Use a two-coverage bound on how long a row could be after one substitution, monotone prefix preimages and direct frequency updates. Independently validate the unaltered preimages by earliest physical completions and the substitutions by explicit forward first completion. Replay each type of success from an actual start. Limit each traversal as before. No hypothesis that an error actually occurred.

### Follow-up 18 — Physical audit of every primary control hit

Fixed 2026-12-14 14:56:15 UTC.

All 1,242 nonempty cell/endpoint intervals in the original 999 controls were checked by two inverse methods and by both complete-cycle traversals. Also physically generate every one of their 464,734 (setting, start) pairs and both neighboring starts per interval using a fresh streaming forward implementation. Require agreement with both inclusive ends, adjacent misses, complete input-shuffle cost and nine swaps from the endpoint. Check the outside starts by actual end state, including starts taking a different number of draws. No empirical rates change. Same caps.

### Follow-up correction — Mixed final rules

Recorded 2026-12-14 15:00:58 UTC before the corrected calculation.

The additional free-hold interval shortcut in Follow-ups 3–8 covers raw ranks 81 and 82, which is exactly the **forced-last** free-hold model. If the last rule can change too, 83 raw arrivals are possible when the skipped bin was seen and the last eligible label was drawn. Keep the two-rank calculation under its correct label. Recompute the actual overestimate with all three ranks for the symmetric segment and the shared deal-compatible triangle. Check the mixed union against direct physical chronology or distinct-count enclosures. Recover and replay mixed histories and check for additional input shuffles or deals if the shared region grows. The eight costs, caps and thresholds stand. W750's fixed schedules test both rules explicitly, as does the 29-call start-row extension. The initial local terminal tests already included all three ranks.

</details>

## What was run

From the repository root run `bash scripts/work/W750/replay.sh` for the whole study or append `build` for just the native tools. [Scripts](../../scripts/work/W750/) use Python 3.12.15 from the existing eyeloop environment, NumPy 2.5.4 and Apple clang++ 21.0.0, arm64, C++17 -O3 with assertions. No software or source downloads. The script puts compiled tools in generated/work_W750/. At most two CPU processes ran concurrently. [Receipts](../../results/work/W750/) include timings and complete settings. No tracking changes, commit or push here.

| Stage and scripts in scripts/work/W750/ | Work | Measured seconds |
|---|---|---:|
| model.py, bounds.py, screen.py | Tiny and planted controls, 480 target cells, 479,520 null cells | 11.63 + 0.36 + 52.01 CPU |
| free.py, certificate.py | 120 relaxed local checks, direct terminal proof | 0.46 CPU, standalone under 1 |
| census.py, past.cpp, future.cpp | Full cycle, two directions | 93.42 and 101.13 CPU |
| null_forward.cpp and .py | 5,549,444,763 actual row calls | 32.56 CPU |
| symmetric.py, common_segment.py | Adaptive mixed attempt, fixed segment and sliding verification | 11.80 and 396.33 CPU |
| regions.py, segment.cpp, chronology.cpp | Exact segment components and starts | 1.98 and 23.27 native CPU |
| witnesses.py, orders.py and .cpp | Selected and full symmetric table sets | 4.18 and 8.03 elapsed |
| deal_domain.py, shared.py, prescribed.py | Deal domain, free and fixed coverage in two ways | 4.87, 1.95 + 3.48, 1.06 + 1.71 CPU |
| shared_witness.py, outcomes.py, shared_orders.py and .cpp | Rational examples, possible decks, all orders | 0.37, 9.36, 12.45 elapsed |
| mixed_segment.py, mixed_domain.py, mixed_witness.py | Corrected free-hold unions and replay | 1.18 + 17.56, 1.44 + 2.64, 4.22 CPU |
| null_segment.cpp and .py, triangle.cpp and .py, tiny_null.py | Matched extended controls | 3.16 + 36.13, 7.93 + 24.98, 3.23 CPU |
| split.cpp and .py | Different final start-row sampler | 7.34 native CPU |
| radius.cpp, radius_tiny.cpp, radius_check.py, changes.py, assignments.cpp and .py, partition.py, substitutions.cpp and .py | Numerical and one-label stress tests | 0.82, 3.18, 0.06, 0.88, 4.67 elapsed or native CPU |
| recipe.py check, audit.py, recheck.py | Reconstruct examples, cross-receipt checks and verify header refactor | 0.18 and 3.15 CPU, refactor timings included above |

Timings describe completed calculations, with rerun times for the three jobs checked again after sharing native headers. All substantive fields matched. The first independent-sampler run stopped at the declared cap and was repeated to save its partial counts. Earlier failed controls and the mixed-rule correction are described below. No elapsed time was turned into exclusion credit.

## Results

### Why no requested table fits

I recovered c0 = **50 80 36 76 63 34 27 77 33** from both formats. The first nine rounded indices are **33 77 27 34 63 76 36 27 50**. The first nine swaps and full deck, including the truncation counterexample and the three continuation states, agree with W671. These are known labels. No other Eye values entered the calculation.

Let x(d) be S × 16807⁻ᵈ modulo p, so a cost-g shuffle begins at x(g). A terminal draw has to be new and eligible. Any earlier occurrence of its label makes it impossible to include that occurrence in the same row. Counting the terminal itself and scanning back to just before its previous copy must yield at least 81 distinct **raw** labels, even with a free last label. That simple test kills six costs without any table assumptions. The final column counts distinct earlier boundaries after each added row in a larger class that can change n, R/F, any hold and the last rule on every row.

| Calls g | x(g) | Cells | Peaks R82 / F82 / R83 / F83 | Cells admitting one row | Relaxed boundary counts |
|---:|---:|---:|---|---:|---|
| 26 | 315037197 | 40 | 46 / 57 / 48 / 59 | 0 | 0 |
| 27 | 416942594 | 40 | 68 / 67 / 65 / 55 | 0 | 0 |
| 29 | 1152981028 | 40 | 5 / 28 / 79 / 81 | 2 | 1 → 0 |
| 30 | 1649875756 | 40 | 79 / 69 / 82 / 68 | 10 | 9 → 12 → 0 |
| 36 | 1478083958 | 40 | 74 / 76 / 54 / 76 | 0 | 0 |
| 37 | 1785206885 | 40 | 28 / 67 / 43 / 28 | 0 | 0 |
| 81 | 54854256 | 120 | 8 / 58 / 8 / 59 | 0 | 0 |
| 82 | 733165706 | 120 | 47 / 52 / 46 / 44 | 0 | 0 |

For 29 calls, only F83, hold 82 and append last survives one row, for 240 draws. For 30 calls, R83 allows 309–310 draws with hold 82 and append last, or 311–317 draws with hold 82 and draw last or with the other three holds and append last. Both row counts behave the same. The relaxed two-row exception changes from F83 to R83. [Exact layers](../../results/work/W750/eye.json) and [mixed paths](../../results/work/W750/free.json) leave **zero** complete predecessors, chronological row orders, ranked tables or table/permutation pairs. No variable wait or reseed was tried.

For the interval proof, take a fixed hold and let C(e) be the first exclusive cutoff d where draws at offsets e through d−1 contain 82−f eligible labels, f=1 when appending. A start at x(d) first completes at x(e) exactly for C(e) ≤ d < C(e+1). The upper inequality excludes completing before the terminal. Removing a draw cannot increase coverage, so C is nondecreasing. Over a whole half-open interval of ends [l,r), the inverse is exactly [C(l), C(r)). This also retains leading held draws. Once both cutoffs are known, no earlier start outside the interval can qualify. Apply the chronological holds in reverse order starting at [g,g+1). Independently, the second traversal adds older draws and removes newer ones while a frequency window still contains enough labels. The resulting first completions reproduce every layer. The largest target and null cutoff scans were 539 and 1,649. The complete-cycle verification below certifies that 4,096 is ample even for interior windows.

### How selective is the endpoint? Follow-ups 1, 2 and 18

* [Controls](../../results/work/W750/controls.json) include 39,360 tiny endpoint comparisons over complete periods 10, 30 and 42, also checking 640 noncompleting forward cases, 14,220 period wraps and 11,752 leading rejections. All 480 full-size plants passed, spanning 15,280 rows, 7,640 forced completions and 116 leading held rejections on 103 plants. The longest physical row took 1,328 calls. None of the 120 zero-gap prescribed programs passed its first reverse layer. The free-hold control at zero gap admits the two single-row F83 starts from W681.
* [Uniform controls](../../results/work/W750/null.json) gave 169/999 endpoints with at least one match and 1,242 nonempty cell intervals. Every layer agreed across 534,073 boundary requests per method. [Fresh physical replay](../../results/work/W750/null_forward.json) reproduced all 464,734 (setting, start) pairs and rejected both adjacent starts in all 1,242 intervals. The physical replay includes 14,725,071 rows with the neighboring misses counted.
* The [past](../../results/work/W750/past.json) and [future](../../results/work/W750/future.json) counts agree exactly. Of 2,147,483,646 states, **338,317,372** are possible (15.7541303%). A single setting can reach 4,631,796–6,585,420 endpoints. Each alphabet-size singleton convention separately reaches 130,773,834 over its settings, and each 82-position convention 48,075,726. Those sets overlap. Only 18,488,554 endpoints (0.861% of all) admit exactly one setting. If a legal seed and one of the 480 settings are sampled uniformly, the chance of identifying that single setting from its endpoint is 6,824,192,866 / (480 × 2,147,483,646) = **0.662%**. The uniform-endpoint and uniform-seed questions differ because many starts first finish together.

The past traversal composes the latest possible pre-row start by each time t. Increments count the starts finishing exactly at t. The future traversal walks backward with separate chronological first-arrival windows and groups starts by actual end. Both shift the endpoints by the exact shuffle lengths, counting each setting once per reachable endpoint. Both use the half-period complement x ↔ p−x, which reflects every bin, permutes the paired hold schedules and preserves the union. The generator has full order, checked by modular powers at each prime divisor of p−1. Both censuses match all direct intervals at S and the 999 controls, both recover exactly p−1 input starts per setting, and brute force at p=31,43 reproduces the complete small histograms. The longest full-bin window anywhere in either real-period traversal was 2,752 calls.

### What if only row construction changes? Follow-ups 3–5, 9 and 11

Allow one common symmetric interpolation parameter a throughout the rows, keeping rounded swaps. This changes the answer. Of 240 discrete settings **eight** admit a table. All eight require A=30, 30 shuffle calls including the singleton, 83 bins and appending the last label. Both row counts and all four holds work somewhere. Across the settings there are 17 parameter components and **1,240** distinct starting states, exactly x(9257) through x(10496). The [exact regions](../../results/work/W750/regions.json) retain endpoint inclusion and rational cuts. These are counts of possible histories. The data do not determine a.

* For 82 bins, even one row fails at every cost. For 83 bins, the [first sweep](../../results/work/W750/common_segment.json) tested 8,221 threshold and interior points through offset 16,383. The [extended check](../../results/work/W750/regions.json) tested 16,463 through offset 32,767. The small-period segment controls covered 480 sections including 156 ties. The largest raw window was 1,201. First-arrival inversion and a separate chronological sliding scan with binary search for both extremes of each interval agree. The oldest tested start completes early enough to bound all older starts by monotonicity.
* Free holds with forced last allow only g=30 and 81. Their respective parameter ranges are [80046163/915632701, 1075865619/1112999161) and (604499327/699726331, 1127998741/1269496341]. The corrected mixed final rules give the same ranges. Using that same parameter for the deal would require **a < 19429925/260917877**, since the ninth swap rises from 50 to 51 there. Neither range qualifies.
* At the simplest fractions for the 17 prescribed components, replay found 5,323 histories, 1,026 seeds and 5,179 distinct ranked tables. For example, a=1/2, hold 0, K=30 and seed 1426586550 take 9,335 row calls then 30 shuffle calls. [Examples and lengths](../../results/work/W750/witnesses.json) include eight additional free-hold examples.
* Across the entire viable word at offsets 30..10495, 2,622 cuts yield 2,623 different raw words, 868 active. The [complete count](../../results/work/W750/orders.json) gives 3,705 word/setting groups and 1,237,222 (word, setting, start) triples. Exact byte equality leaves **417,869** unique chronological tables whether using original or ranked labels, also 417,869 with the input permutation. This uses actual arrays, with independent sorting by arrival dates and physical edge replay. Rounded swaps give the same input permutation throughout.
* Letting each row pick a separate parameter reached the 1,000-subdivision cap at g=29 after layers with 17, 52, 380 and 575 reachable offsets. Its enumeration remains **UNKNOWN**. For this gap the [separate start-row test](../../results/work/W750/split.json) used 12,003 probes. If only the last row may differ from the first 30, all four prescribed holds still fail. Free holds admit the boundary x(266) after 237 final-row calls. The preceding rows can use a=0 starting at x(9016) = 1163417797, with a=266744847995627448/514037052946195525 for the last row. This supplies existence in the larger relaxation without counting all its possibilities.

### What if the rows, shuffle and deal all use the same rule? Follow-ups 6–8 and 13

For the common equal-width family floor((n−1+a)x/p+b), the nine swaps leave 4.445759% of the triangle a,b ≥ 0, a+b ≤ 1. Its area measures geometric size only. Of the 240 discrete settings, only **three** work. They again need A=30, the singleton, 83 bins and forced last. The union is x(9625) through x(10826), **1,202** states.

| Rows | Hold | % of whole triangle | Inclusive offsets | Starts | Example (a,b) | Seed | Row calls |
|---:|---|---:|---|---:|---|---:|---:|
| 30 | 82 | 0.0660629366 | 9625–9898 | 274 | (1/3, 2/7) | 833735531 | 9595 |
| 31 | 82 | 0.0660629366 | 9883–10336 | 454 | (1/3, 2/7) | 1553746165 | 9853 |
| 31 | 82−j | 0.0255031417 | 10205–10826 | 622 | (7/25, 8/25) | 1535475011 | 10307 |

Two routes to the terminal domain used a vertical sweep and polygon clipping (4,180 terminal sign paths, 92,327 probes). Only g=30 with 83 bins survives. For longer histories [first possible and certain arrival dates](../../results/work/W750/dates.json) and [prefix distinct counts](../../results/work/W750/counts.json) bound the completion cutoffs independently. Ambiguous regions split exactly on a·x + p·b ≥ p−((n−1)x mod p). A point on ties can move slightly toward (0,1), resolving all tied calls upward while preserving every strict sign of a finite word, then move into the interior. This justifies dropping zero-area pieces. The [block audit](../../results/work/W750/audit.json) certified 332,913 label occurrences across 573 pieces, seven aligned 2,048-call blocks and 83 labels. Two adjacent blocks suffice to bound any intervening window within 4,096 calls.

[Simple examples](../../results/work/W750/shared_witness.json) were selected by increasing common denominator, then numerators, with 109 admissible among 2,446 tested. A free-hold example uses (4/17,6/17). Refining the regions in both orders by the 30 shuffle and 82 deal calls gives the following [observable differences](../../results/work/W750/outcomes.json).

| Hold policy | Input permutations | Full decks | Pairs | First swap differing from R |
|---|---:|---:|---:|---|
| 82, either K separately | 4 | 3 | 6 | 12 |
| 82−j, K=31 | 5 | 4 | 7 | 12 |
| Free, K=31 | 8 | 9 | 15 | 12 or 34 |

Across prescribed survivors there are seven input permutations and four decks. **Swap 12 always chooses zero-based index 19 where R chooses 20.** Here x=591725320 and 71x/p lies between 19 and 20. The common rule can add at most one to that real value, so a change from 20 must give 19. Hold 82 also always differs at swap 34. None gives the full rounded deck. These later swap choices are unobserved, so they supply a way to distinguish the constructions only if new evidence arrives.

The [complete refinement](../../results/work/W750/shared_orders.json) in opposite line orders gave 16,841 pieces each, 7,853 raw words and 4,849,625 (word, schedule, start) triples. We get **464,047** ranked tables, **471,669** with the input permutation, **483,158** including the resulting deck. Requiring the rounded input permutation leaves 5,324 tables, all with hold 82. The two wider searches use different constraints and their counts should not be added.

**Correction to free holds.** With 83 bins, a freely selected omitted label can make the terminal the 81st or 82nd distinct raw label under forced completion. Drawing the last one instead allows ranks 82 and 83. The initial interval shortcut only covered forced completion. The corrected calculation includes all three. Adjacent rank intervals leave no gap. If the later window gets q labels before the earlier gets q+1, the q-label sets then coincide and the higher cutoff agrees. Otherwise the adjacent ranges touch or overlap. Independent chronological and distinct-count checks support the union. For K=31 the [corrected shared area](../../results/work/W750/mixed_domain.json) rises from 0.29147413% to 0.29846930% of the triangle. The 26 additional pieces [replay to one pair already present](../../results/work/W750/mixed_witness.json). No prescribed result depends on this shortcut.

The shared count used 6,491 distinct ranked rows. For example, run `python -B scripts/work/W750/recipe.py shared 2 --all-rows` or replace `shared 2` with `symmetric 0` for the first symmetric example. After building, `python -B scripts/work/W750/shared_orders.py 0 -1 0` selects the first joint word. [All 65 recipes](../../results/work/W750/recipe_check.json) replayed. Each ranked row uses byte indices into the sorted eligible labels and the table digest is SHA-256 of their chronological concatenation. The first symmetric example's table digest is `840d0dde63311cb8ee17d8d91885e1e52f345f81f6663aaae785841b17579969`. The compact records and scripts preserve the call counts and permutations without a bulk table dump.

### How often do the wider rules fit? Follow-ups 10 and 12

| Existence anywhere in the menu | Hits / 999 | Also hit by primary | At S |
|---|---:|---:|---|
| Original 480 settings | 169 | 169 | No |
| 240 settings × continuous symmetric row sampler | 362 | 169 | Yes |
| 240 settings × continuous common triangle, same nine indices as rounded | 444 | 148 | Yes |

For the third row each random endpoint gets its **own** nine rounded indices. All 103 rounded-only positives are included. Across the three menus, 500 controls hit none. The [overlap counts](../../results/work/W750/audit.json) show why a feasible wider construction is weak evidence. The two extensions are distinct, since the triangle also constrains the deal. These are descriptive controls, with no tail claim.

Both segment traversals agreed (adaptive word boundaries and a separate sweep). For the triangle, two different branch orders and cutoff methods agreed, with forward examples on all positive endpoints and 240/240 full-size planted controls recovered. Under p=167 and multiplier 5, 134 of 166 endpoints worked. For the other 32, [direct enumeration](../../results/work/W750/tiny_null.json) checked all seeds over 6,922 and 7,386 sign cells for 82 and 83 bins respectively, including missing labels. No control decision is truncated.

### Could ordinary rounding change the answer? Follow-ups 14–17

**No, under the stated arithmetic.** With the generator exact and every row draw independently movable by D numerator units, the first possible D is **18,566,772**, about 0.008646 of one bin. Even D−1 leaves 468 cells failing immediately and 12 after one row. For round-to-nearest binary32 conversion of x and p, division, multiplication by a number at most 83 and addition of 0.5 if needed, take u=2⁻²⁴. A conservative error bound including the half-unit numerator adjustment is 84((1+u)⁵/(1−u)−1)+0.5/p < 1/16384. The [empty test at D=131072](../../results/work/W750/radius.json) covers that error. This assumes the exact state sequence and the same number of shuffle calls.

Each draw offers at most two adjacent bins. Exclude the selected eligible terminal from the preceding offers and require exactly 81−f earlier distinct eligible labels. The minimum uses a hitting set for adjacent choices after allowing held rejections. Maximum matching gives the maximum distinct coverage. Changing one assignment at a time connects the extremes without skipping a count. The check used 5,097,802 tiny comparisons and a separate enumeration of reachable sets at D−1.

* At the threshold [seven settings](../../results/work/W750/assignments.json) work. Five require three changes each. Only F83 with hold 82, A=30, either K, forced last and the singleton needs just one. All seven require the change at x(180)=1630241404 from 63 to 62. Forbidding it removes every fit. A grouped assignment search checked 352,803 leaves against the minimum-cost calculation.
* Raising only cut 63 by D in numerator units for **all** row draws works at 595 seeds giving 578 ordered tables. Moving all cuts by D and clamping at zero fails, reaching at most four rows. Both [deterministic partitions](../../results/work/W750/partition.json) differ from F83 by −1 or 0, at most one label. Each had 192 scheduled tests.
* Allowing one arbitrary different label anywhere in the 480 settings admits [42 settings at 17 offsets](../../results/work/W750/substitutions.json) and 418 (setting, offset, replacement) choices. The clean suffix can have at most one row. Two earlier occurrences of every eligible label protect against any single replacement, bounding the altered window at 677 calls here. After exact clean-prefix inversion, 478 window queries were checked by 11,008,530 independent forward tests. This last experiment drops the numerical bound. These are post hoc sensitivity diagnostics, with no evidence of an actual error.

### Verification notes

Tiny controls caught a surplus-count error in two sliding implementations. Corrected versions distinguish surplus from deficit and retain missing-bin identities. An early native free-hold rank calculation used 82/83 where forced completion needed 81/82. The later extension to both final rules is documented above. A one-position boundary error in the radius draft and a singleton count in the first physical control replay also failed checks and were corrected before credit. Near the ends of the sampler range the matched sweep can fall back to all cuts when the latest occurrence alone gives no uniform bracket. Only completed, cross-checked runs support the reported exclusions.

## Limits

This is a negative for the named procedures with this generator, endpoint, input sizes, holds, draw order and exact intervening costs. Other gaps, random generators, reseeds and different row builders remain open. The common-sampler examples show why the negative cannot exclude the alphabet shuffle on its own. The independent-per-row continuous search remains incomplete. Neither geometric area nor endpoint incidence is a probability of authorship. The endpoint and opening labels were already known. No message bodies were used, no plaintext was selected or read, and no unknown-key recovery or gate run was attempted.

## Next

If an independent author-side shuffle trace becomes available, compare its twelfth swap and full input permutation against the recorded possibilities (about 10–15 minutes). Without another observation, more sampler choices would only add feasible tables to a question already settled for the requested menu.

WORK_SUMMARY id=W750 verdict=NOTHING readable=no gate=none eye_data=yes minutes=60
