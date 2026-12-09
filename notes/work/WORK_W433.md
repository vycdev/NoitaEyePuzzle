# W433 — Apply a Hall test to fixed-chart Parker feedback (Codex worker, GPT-6.2 Sol, 2026-12-09 18:33:38–18:59:10 UTC)

## Result

Every occupied displacement has an empty inverse domain in all four registered Eye cells. Two E1 transitions already contradict both contiguous palettes.
With the ascending chart fixed, two displacement supports require at least 31 letter ranks and four require at least 40, even with arbitrary palette placement.
All 720 physical digit chart declarations fail at size 29, and the result survives removing the first 25 body cells.
Each panel also fails on its own with a contiguous palette in every affine chart. Arbitrary glyph permutations, hidden state and the plaintext remain open.

## Test as fixed before running

Recorded 2026-12-09T18:35:02Z before reading either derived Eye carrier or generating controls. Read-only research inputs are the W433 queue and its framing preamble, AGENTS.md, the current research brief, data/README.md, the two derived Eye carriers, and the named prior work and implementations below. The December 3 owner direction and this task authorize one structural screen. No copy-letter identities, recovered Eye keys or linguistic score enter the test.

**Frames and four cells.** Use the ascending canonical trigram ranks in F83, natural panel order E1,W1,E2,W2,E3,W3,E4,W4,E5 and body lengths 98,102,117,101,136,123,118,119,113. Discard raw index 0 from every panel, keep canonical body indexing from zero, and retain either all body edges or all except the first edge out of body-leading glyph 66. Test A=[0,27) and A=[0,29) in both scopes. Use no transitions across panels and keep repeated pair occurrences for coordinates. Decode CSV digit strings for the primary calculation. Separately reconstruct all trigrams from the JSON physical rows, compare to both carriers and rebuild every cited predecessor in that independent route.

**Algebra and exact decision.** For each edge (s,t) put d=t−s mod 83. For each occupied d intersect the sets A−s, obtaining D_d. Since a Parker move has t=s+θ(b−s), the shared inverse u=θ⁻¹(d) lies in D_d, and the two columns u and d−u must each be injective. For each projection compute a maximum matching on the occupied rows. If either fails, report the smallest numeric empty d whenever one exists and its first chronological emptying predecessor, with the supporting physical observations. Also report the first emptying event across all rows in chronological panel and body order. Otherwise return a minimum-cardinality Hall witness for each failing projection, breaking ties by the increasing d tuple. Build the first upper bound from alternating reachability, then search subsets smaller than or equal to that size by cardinality and lexicographic order, pruning when their neighborhood is already too large. Cap the minimum-witness search at 1,000,000 nodes per cell per projection. Independently recompute the domains directly by testing all u, then verify every returned deficient union and minimality by separate exhaustive enumeration at those cardinalities, with a matching 1,000,000-subset verification cap. A cap, failed check or failed positive control leaves the affected conclusion UNKNOWN. A checked empty row or Hall obstruction closes only that exact chart, scope and palette. Two passing matchings keep the cell compatible at the stated relaxation.

**Synthetic oracles.** Only on synthetic data, compare the two projections to exact three-column packing (d,u,d−u), using every field row and giving missing d all u. Enumerate all permutations and complete mappings separately as a truth oracle for both projections and joint feasibility. Check all 8³ F3 domain families. In F5 the four exhaustive menus are all (possibly empty) domains on at most two nominated rows with other rows unrestricted, all singleton-or-unrestricted families, and all families with exactly two or exactly three choices in each row as separate menus. Count the resulting cases once within each menu, with inter-menu overlap allowed. Replay every tiny completed table and Hall certificate and include cases where the projections pass separately but packing fails. For full-size packing use a deterministic minimum-column exact cover with ascending ties and at most 50,000 nodes per cell. A verified supplied table may resolve a capped positive as SAT independently. A completed table must be a permutation in both columns and re-encrypt each synthetic transition. Report solver caps separately from checked supplied completions. Never invoke joint packing on the Eyes or on null packets made from Eye glyphs.

**Full-geometry plants.** Four groups at each supplied width 27 and 29, two replicates each in the order affine, affine with palette edges forced, nonaffine, nonaffine with palette edges forced. Seed 20261203433, loop by width, group and replicate. Draw an affine slope uniformly from 2–82, or a W013 uniform legal ordered pair of distinct slopes from the same interval for squares and nonsquares. Draw shift c uniformly from the 83 ranks, redrawing c in the palette-edge groups only if the first two scheduled actions 0 and k−1 would introduce a repeat from 66. Draw the remaining action uniformly over the palette conditional on t≠s. Use an independent reset 66 for each body, the exact panel and row geometry, and synthetic raw frame rank 0. Check the generating forward table independently by recomputing all its cells and then encrypting the complete supplied action sequence. In the concealed-action checks every positive with sufficient palette width must pass both projections and admit that supplied table. Width 27 on width-29 plants is a deliberate cross-palette diagnostic with no required rejection rate. The tiny census and full controls must agree with the exact predicates before an Eye decision is reported.

**Matched comparison.** Use 39 W426-style independent histogram controls, seed 20261203434, fixing each body's first 25 cells and final cell, shuffling the intervening multiset and rejecting adjacent doubles. Keep identities, cap at 10,000 attempts per panel and verify endpoints, histograms and the common-prefix lengths. Compute the number of empty occupied domains in all four declared cells. Lower is more compatible. Pool Eyes and nulls, take the inclusive lower tail in each cell and the minimum of four ranks for each packet, then count pooled packets whose minimum rank is no greater than the Eye minimum. A positive compatibility lead requires an adjusted tail ≤.05 and a checked passing Eye cell attaining the minimum rank. All four checked exclusions give NOTHING within the menu, regardless of the diagnostic rank. Other nonexceptional passes are UNCLEAR. Use eight endpoint-fixed Euler samples of the suffix beginning at body index 24, seed 20261203435, retaining the preceding 24 cells. Preserve both per-panel directed pair multisets and check identical occupied supports, domains and matching sizes in both scopes. Euler samples test invariance only and are outside the rank pool.

**Prior overlap.** I2246-14/15 and the 2246 audit state the shared difference law and fixed-point/cycle invariants, and warn that copy arrows do not identify letter moves. W013 qualified true transitions with supplied action labels and used exact cover for partially specified θ; W433 keeps only a contiguous allowed palette and uses unknown letters solely as existential membership constraints. W426 verified that a much looser bank of 29 disjoint permutation rows can cover all Eye pairs; this item tests the shared Parker displacement law. Targeted Parker, orthomorphism and complete-mapping searches found no previous fixed-palette Eye Hall screen in the research map or idea ledger. [W433 queue](IDEA_QUEUE.md#w433--apply-a-hall-test-to-fixed-chart-parker-feedback), [2246 check](../check/CHECK_2246.md), [W013](WORK_W013.md), [W426](WORK_W426.md).

### Follow-up 1 — Contiguous palettes under every affine chart

Fixed 2026-12-09T18:46:06Z while the main controls ran, conditional on checked exclusion in all four main cells. Keep both scopes. For every nonzero multiplier a, recompute differences and predecessor supports in the chart x(g)=a·g. The additive origin can be arbitrary because adding a common c to states adds no difference and only translates both matching alphabets. Translating the contiguous palette has the same invariance. Find the smallest palette width at which every occupied row is nonempty, and separately the smallest widths at which each projection has a full matching. Use the maximum of the two projection minima as the first passing width. The local width is the largest shortest covering arc across occupied rows, where width counts both endpoints. Binary search each monotone matching threshold. Independently validate a checked matching at that width and a checked deficient set one width below, rebuilding supports in relabelled physical packets. Recompute the zero-domain thresholds from direct membership at their boundary. Check equality of the results for a and −a and retain all 82 scales per scope. The four original exclusions extend to every affine chart if even the least passing width exceeds the corresponding supply. There is no statistical claim.

At widths 27 and 29 also compute the exact minimum number of edge types and separately edge occurrences to remove before every independent difference row has an allowed inverse. For each d keep the adjacent observations with predecessors in its heaviest cyclic interval of the nominated width, then sum across rows. Check every sliding interval optimum by literal enumeration of all translations. Ignore both cross-row injectivity requirements, so the resulting loss is a lower bound for any complete Parker explanation. Convert the least occurrence loss over scales to a fixed-length glyph-substitution lower bound by dividing by two and rounding up. Also find the minimum number of changed chart labels whose summed incident counts can reach the deletion lower bound, using types and occurrences separately, and take the stronger bound. These are lower bounds under the named changes, with no attempt to choose an Eye mapping. Check the interval calculation on all nonempty predecessor sets over F3/F5 and their dilations and widths. Scramble the first replicate of each of the eight plant groups with affine pairs drawn from seed 20261203436 and require its known chart to pass at the supplied width with zero losses in both scopes.

### Follow-up 2 — Drop contiguity and bound the whole palette size

Fixed 2026-12-09T18:46:06Z under the same condition. Keep both scopes, test all nine panels and each of the nine leave-one-panel-out packets, and allow the shared palette to be any subset of F83. For each packet rank occupied differences by decreasing number of distinct predecessors, breaking ties by increasing numeric difference, and take the four highest-ranked predecessor sets. For each prefix of one to four sets compute the minimum possible union size of their translates. The first translation can be zero because translating the union preserves its size. Enumerate the remaining 83^(j−1) relative translations by bitset branch-and-bound, then recompute the minimum by independent literal set unions over the whole menu. The union is contained in the palette for every legal table, so a verified minimum above 27 or 29 excludes even a noncontiguous palette of that size. The minimum optimizes an independent-row relaxation and a smaller bound is only inconclusive. An affine change of chart carries translated support unions bijectively to translated support unions, preserving their size. Report selected physical predecessor sets, exact prefix minima and the range across omissions. No cross-d injectivity, table search or statistical selection. Validate the union calculation against a direct tiny palette census on every nonempty support pair in F3/F5 and 64 three- and 64 four-row support draws per field, in that order from seed 20261203437 after the exhaustive pairs. The 16 supplied F83 tables must cover the selected translates in both scopes and bound their computed minima by the supplied palette width.

### Follow-up 3 — Test charts from physical digit conventions

Fixed 2026-12-09T18:50:14Z after the arbitrary-palette certificates. Relabel the five pupil orientation values by one common permutation and reorder the three positions of every canonical trigram by one common permutation. Rank the 83 distinct transformed triples lexicographically. Exhaust 5!×3!=720 literal declarations. Compare charts independently by digit-by-digit rank counts on the physical triangles. Deduplicate identical charts and group affine-equivalent charts by sending the chart ranks of glyphs 0 and 1 to 0 and 1, using the proved arbitrary-palette invariance. Apply the same four largest predecessor supports per representative and per scope. Decide whether their independent translates can fit in any palette of size 29, which also covers size 27. Use set unions with a size cutoff, independently replaying the complete threshold search with literal residue sets. For each affine class cite all declarations, the selected supports and the smallest tested growing prefix that rules out width 29. A surviving class only passes this relaxation. Cap the class scan at 900 CPU seconds and count any unfinished classes UNKNOWN. Validate on the first replicate of all eight supplied plant groups after scrambling their display labels by declarations drawn from seed 20261203438. The generating chart must pass at the true palette width in each scope. This is a fixed chart menu without source or key selection.

### Follow-up 4 — Scope the obstruction to independent panels

Fixed 2026-12-09T18:50:14Z. Permit each panel its own Parker table, affine chart and contiguous palette. For each panel, both scopes, widths 27 and 29, and all 82 nonzero chart slopes, compute the earliest body edge making any inverse row empty. If every slope fails, the latest of these first emptying events is the shortest prefix that excludes all affine charts by this local rule. If any slope passes the complete panel, leave it compatible at this relaxation. Independently compute each row's time of failure as the last of the first incompatible observations for each u, and verify physical coordinates for the chart that survives longest. The event is a body edge with the original canonical coordinates, even in the trimmed scope. Validate all 16 supplied plants at their known chart and palette in both scopes and all nine panels. No aggregate chart sharing, matching or language claim enters this test.

### Follow-up 5 — Remove the protected opening entirely

Fixed 2026-12-09T18:52:04Z after the digit-chart and panel checks. Remove canonical body cells [0,25) and score only pairs wholly in the suffix. Repeat the 720-declaration arbitrary-palette threshold at width 29 and the 82-stride independent-panel checks at widths 27 and 29. Also keep the four fixed ascending-chart differences 65, 7, 28 and 10 identified in Follow-up 2. Through common leading crops from zero to one short of the shortest panel, find the first crop where those four supports can fit together, independently shifted, in each palette size. With fixed rows, feasibility is monotone as predecessors are dropped, so binary search is exhaustive for the boundary. Drop empty rows. Independently check both neighboring crops by exact minimum union size. This boundary is specific to those four rows. Validate the post-opening checks at the generating charts on the first replicate of all eight plant groups, in all panels and for their supplied width. Retain the same 900 CPU second cap on the digit-chart scan.

### Follow-up 6 — Certify resistance to wrong chart ranks

Fixed 2026-12-09T18:52:04Z. For each of the 41 ± slope pairs, both original scopes and width 29, enumerate all pairs of distinct edges with the same displacement and circular predecessor distance at least 29 in that chart. Each pair forbids both edges when all its glyph coordinates are unchanged. Keep one witness per set of involved glyphs. Seek as many vertex-disjoint witnesses as possible using a degree-based greedy order, 128 seeded shuffled orders and a deterministic one-for-two improvement. The seed per scope and representative slope a is 20261203439+83·trim+a. Independently validate every retained pair by reconstructing its two physical edges and enumerating both inverse domains. Verify that every original pair also works at the reflected slope and that no glyph label occurs in two witnesses for one chart. Take the smallest witnessed packing size over slopes as a lower bound on the number of ranks an altered chart must change relative to any affine chart. Do not claim optimality of the packing. A legal supplied plant must have no contradictory pair at its true chart and palette, for all 16 cases and both scopes. This uses no table fits and introduces no statistical claim.

## What was run

One registered four-cell Eye screen, 39 protected-opening histogram packets, eight endpoint-fixed Euler samples, and 16 full-geometry plants. The full synthetic comparison tests 64 planted scope-and-palette cells. The implementation uses Python 3.9.6 and the standard library, reuses W013's translated move and the repository's Euler sampler, and does joint packing only on synthetic data. Run from the repository root with `python3 -B scripts/work/W433/<script>` and the indicated arguments.

| Script and arguments | Wall seconds | CPU seconds | Result file |
|---|---:|---:|---|
| `run.py preflight` | 67.75 | 67.30 | [Tiny census](../../results/work/W433/tiny.json) |
| `run.py main` | 349.95 | 347.86 | [Eye proofs](../../results/work/W433/eye.json), [plants](../../results/work/W433/plants.json), [matched controls](../../results/work/W433/controls.json) |
| `affine.py` | 49.33 | 48.85 | [Affine thresholds](../../results/work/W433/affine.json) |
| `palette.py` | 33.31 | 33.11 | [Palette union bounds](../../results/work/W433/palette.json) |
| `digit_charts.py` | 11.00 | 10.79 | [Digit chart menu](../../results/work/W433/digit_charts.json) |
| `panels.py` | 12.84 | 12.76 | [Panel prefixes](../../results/work/W433/panels.json) |
| `opening.py` | 24.16 | 24.08 | [Opening crop](../../results/work/W433/opening.json) |
| `chart_faults.py` | 17.87 | 17.53 | [Disjoint physical proofs](../../results/work/W433/chart_faults.json) |
| `audit.py` | 1.09 | 1.07 | [Independent evidence audit](../../results/work/W433/audit.json) |

The first affine run completed the calculations and failed to serialize a dictionary containing both numeric and string keys. The retry changed the receipt's key types and reproduced the results with the same test. The table shows the successful retry. The run used at most two CPU-heavy processes at once.

## Results

### Registered Eye screen

The physical replay reconstructed 1,036 raw trigrams from 3,108 pupils and matched the JSON records and CSV digits. Removing nine raw frame glyphs leaves 1,027 body glyphs. The retained/trimmed comparison removes nine copies of `66→5`.

| Scope | Width | Edge occurrences | Distinct edge types | Occupied differences | Empty domains | Matching sizes for u and d−u |
|---|---:|---:|---:|---:|---:|---|
| Retained | 27 | 1,018 | 843 | 82 | 82 | 0 and 0 |
| Retained | 29 | 1,018 | 843 | 82 | 82 | 0 and 0 |
| Trimmed | 27 | 1,009 | 842 | 82 | 82 | 0 and 0 |
| Trimmed | 29 | 1,009 | 842 | 82 | 82 | 0 and 0 |

In all four cells the first empty row is `d=37`, completed by the second of these two transitions. Body indices below are zero-based source-to-target pairs. At width 29 the first predecessor permits u from 8 through 36, and the second permits 59 through 82 or 0 through 4. These sets are disjoint, and the width-27 sets are contained in them.

| Panel and body indices | Glyphs | Canonical pupil digits |
|---|---|---|
| E1 5→6 | 75→29 | 300→104 |
| E1 7→8 | 24→61 | 044→221 |

The lexicographically first minimum Hall witness in both projections is the singleton set `{1}` with an empty neighborhood. At width 27 its first emptying prefix contains E1:85 `15→16`, W1:32 `25→26` and E3:96 `81→82`. At width 29 add W3:24 `18→19` and W3:59 `69→70`. Every cited predecessor and target is replayed from its physical coordinates. [Registered certificates](../../results/work/W433/eye.json).

### Small fields, full-size plants and matched packets

The census found three complete inverse maps in F3 and 15 in F5. All 218,054 menu entries agreed with separately enumerated projections and joint feasibility. Counts overlap across the F5 menus. The last column counts cases that pass both projections with impossible joint packing.

| Field and menu | Entries | Joint packings feasible | Both projections pass, packing fails |
|---|---:|---:|---:|
| F3 all domains | 512 | 169 | 27 |
| F5 up to two restricted rows | 9,766 | 8,951 | 100 |
| F5 singleton or unrestricted | 7,776 | 416 | 100 |
| F5 two choices in each row | 100,000 | 15,030 | 17,900 |
| F5 three choices in each row | 100,000 | 78,280 | 11,300 |

For an explicit F3 gap, the domains for d=0, 1, 2 are `{0}, {0,1}, {0,2}`. Each projection has a perfect matching. The only possible injection in u assigns u=d, giving three copies of zero in the complementary column. [Tiny census](../../results/work/W433/tiny.json).

The 16 supplied full tables replayed 16,288 generating transitions and 49,728 physical pupils. At the planted widths, all 32 cells passed both projections and exact cover found verified legal tables in 84–2,924 nodes. In the 16 narrower tests on width-29 plants, 18–28 domains were empty and exact packing rejected at setup. In the 16 widened tests on width-27 plants, both projections passed and the isolated packing search reached 50,000 nodes. All 16 wider cells had checked supplied witnesses, and the independent audit also re-encrypted their 16,216 transitions using the solver-discovered width-27 completions. The frozen isolated search statuses remain UNKNOWN for those caps. [Plants and completions](../../results/work/W433/plants.json), [independent replay](../../results/work/W433/audit.json).

| Cell | Empty domains in Eyes | Number of null packets with 79 / 80 / 81 / 82 empty domains |
|---|---:|---|
| Retained, 27 | 82 | 1 / 0 / 14 / 24 |
| Retained, 29 | 82 | 1 / 0 / 19 / 19 |
| Trimmed, 27 | 82 | 1 / 1 / 13 / 24 |
| Trimmed, 29 | 82 | 1 / 1 / 18 / 19 |

All 351 histogram panels completed in 988 proposals, at most 25 for one panel. The four inclusive lower ranks and the menu-adjusted tail are all 40/40. The eight endpoint-fixed Euler packets changed 711–744 body glyphs apiece while preserving both scopes' counted supports, domains and matching conclusions. The independent audit regenerated all 39 histogram packets and ranks using circular arcs. No plaintext was produced or read. [Matched packets](../../results/work/W433/controls.json), [independent audit](../../results/work/W433/audit.json).

### Follow-up results

**1. Affine charts and deletion margins.** In both scopes, the minimum width across all strides is 70 for both the empty-domain relaxation and the two Hall projections. The maximum over strides is 76. Strides 6 and 77 attain 70, and ascending rank needs 73. Hall strengthens the local width from 71 to 72 for strides 18 and 65 in both scopes. For example, at stride 18 and width 71, differences 22 and 49 both have the singleton inverse domain `{41}`. All 662 small weighted interval comparisons passed, and the eight affine-scrambled plants had verified passing source widths and zero losses in both scopes.

| Scope and width | Ascending chart minimum dropped types / occurrences | Best affine chart minimum dropped types / occurrences | Glyph positions that must change, at least |
|---|---:|---:|---:|
| Retained, 27 | 378 / 427 | 349 / 391 | 196 |
| Retained, 29 | 360 / 405 | 325 / 360 | 180 |
| Trimmed, 27 | 377 / 426 | 348 / 390 | 195 |
| Trimmed, 29 | 359 / 404 | 325 / 360 | 180 |

The deletion columns are exact for the independent-domain relaxation. The substitution bound uses the loss of at most two original edges per changed glyph position. Changing chart ranks instead requires at least 11 changed labels by the incident-edge count, strengthened by the disjoint proofs below. [Affine certificates](../../results/work/W433/affine.json).

**2. Arbitrary shared palette.** The top supports are differences 65, 7, 28 and 10 with 21, 19, 17 and 15 distinct predecessors. Their one-to-four exact union minima are 21, 31, 37 and 40 in both scopes. The best overlap of the first two translates is nine. Thus two differences already exclude both palette sizes, and the four-support bound requires at least 40 ranks. Across the nine individual panel omissions, the four-support minima are 36–40 in either scope. All 1,266 tiny palette checks and 32 supplied-table comparisons passed. [Union bounds and physical supports](../../results/work/W433/palette.json).

**3. Physical digit chart menu.** The 720 distinct declarations reduce to 360 affine classes, checked in both scopes. All classes fail at arbitrary palette size 29. One can certify all retained classes with two, three and four supports for 34, 318 and 8 classes respectively, or 33, 319 and 8 in the trimmed scope. The known charts passed for all eight positive scrambles in both scopes. [Chart declarations and supports](../../results/work/W433/digit_charts.json).

**4. Independent panels.** All 2,952 separate panel/scope/width/affine-stride cells have a checked first empty intersection. The shortest prefixes that close every affine chart in one panel range from 28–51 cells at width 27 and 35–51 at width 29 with 66 retained. With 66 removed the corresponding ranges are 27–50 and 34–50 retained body cells. All 288 supplied panel controls passed. [Prefix proofs](../../results/work/W433/panels.json).

**5. Post-opening suffixes.** After removing body cells [0,25), all 360 physical chart classes still fail at arbitrary palette size 29, and all 1,476 independent panel and affine-stride checks at widths 27 and 29 fail. Their smallest closing suffix prefixes range from 34–51 and 39–58 cells respectively. The four fixed differences require a palette of at least 36 after this crop and still exclude widths 27 and 29 after removing the first 52 and 46 cells respectively. At crops 53 and 47 their minima become exactly 27 and 29. All 72 supplied panel-suffix controls passed. [Crop boundary and chart replay](../../results/work/W433/opening.json).

**6. Chart-rank perturbations.** For every affine chart and in each original scope, there are at least 20 pair obstructions with disjoint sets of involved glyphs. The chart-by-chart recorded bounds range from 20–23. A chart that could support either contiguous palette has to differ at 20 or more glyph labels from every affine chart. Every pair was checked on both reflected strides and physically replayed. There were zero false obstructions across 32 supplied packet/scope controls. [Chart-rank certificates](../../results/work/W433/chart_faults.json).

The separate final audit rechecked 5,065 recorded edge entries by reading their pupil digits at the cited raw physical coordinates and comparing the adjacent CSV cells. It independently re-encrypted every stored synthetic packing used in the conclusions. Eleven compact result files total 1,529,385 bytes, with a largest file of 616,269 bytes. [Audit counts](../../results/work/W433/audit.json).

## Limits

The exclusions concern the previous visible glyph as the entire feedback state and the declared Parker complete-mapping law. The arbitrary-palette certificates apply to a shared palette and table, with a fixed chart from the tested classes. The independent-panel certificates allow separate tables and chart parameters with the contiguous alphabets. Wider palettes, state-dependent palettes, arbitrary nonlinear chart permutations outside the fixed chart menu, and different state or feedback laws remain open. The 70–76 figure is a threshold for two projections, and the union minima characterize the selected independent supports. Complete-packing feasibility on the Eyes remains untested. The exact edit counts describe relaxed deletion, and the disjoint witness counts are certified lower bounds. No owner recovery gate was run.

## Next

The fixed-chart screen finished early because every registered cell has a direct falsifier, and the wider chart, palette, independent-panel, crop and corruption checks each reached a certified bound. The remaining Parker variants change the chart family, enlarge the palette, give panels separate noncontiguous tables, or change the observation law. A new task could test one independently motivated nonlinear chart family using the checked support filter, at an estimated 60–80 minutes.

WORK_SUMMARY id=W433 verdict=NOTHING readable=no gate=none eye_data=yes minutes=26
