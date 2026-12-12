# W504 — Count how many panels share each repeat-rich formula (Codex worker, GPT-6, 2026-12-12T05:23:01Z–2026-12-12T06:44:40Z UTC)

## Result

No five-repeat equality pattern reached four panels after the opening. The largest panel count was two at all three widths.
All ten multi-panel patterns were already in the atlas. Outside it, none of the 79 qualifying windows shared its code with any other window of the same width.
Each scan detected all 24 four-panel plants and rejected all 48 controls. Independent damage to the repeated positions sharply reduced detection.
Allowing three edits per copy produces four-panel examples, but even a stricter construction worked in 985 of 999 matched shuffles.
This closes the stated exact-pattern prediction. It does not rule out common source text or identify a cipher.

## Test as fixed before running

Fixed 2026-12-12T05:24:05Z UTC after checking atlas coordinates only. [I2301-19 and -3](../IDEAS.md) motivate counting carriers. Targeted ledger and research-map searches for those IDs, four-panel formulas, panel multiplicity, repeat maps and isomorphs found prior pair work. [W346](WORK_W346.md) counts trie nodes, [W471](WORK_W471.md) maximal pairs and body pairs. Here each specific equality string gets one vote per panel, even across many offsets.

Use W346 controls to reconcile physical rows via corpus.triangles with both E files, and A with its table. Drop external raw 0, index from body glyph 66, natural order, sorted ranks. At every complete start ≥24, widths 18,24,28, use first-appearance integer codes from zero, require width minus distinct ≥5. Within each width maximize (distinct panels, total mutually disjoint occurrences) lexicographically, then take least code. Include singletons, empty score (0,0). Disjoint means nonintersecting half-open intervals per panel. Replay by previous distances, direct two-way maps and independent interval DP. Report all winning occurrences, union coverage by A, and whether every cross-panel pair lies on a common registered diagonal covering the windows. Repeat dropping every window intersecting either leg of any A row.

N per Batch 24, 999 packets each fixing first 24 (full) or also A (residual), shuffle free cells afresh per panel in natural order until no adjacent doubles including seams. Python Random seeded by big-endian SHA256 of W504|arm|case, cases from 0, arms full, residual. Recompute all selections. Inclusive plus-one upper tails for tuple maxima, Holm .05 over all six. New SIGNAL only for a significant residual winner in ≥4 panels. Otherwise NOTHING for this prediction if checks and C pass, UNCLEAR for failed calibration or replay.

C before grading E. Plant one width-24 code with six doubletons and twelve singletons across four random eligible distinct panels or two independently drawn different codes across two pairs on four panels. Use A-free starts, shuffle roles rejecting adjacent doubles, inject distinct labels doubles first, fill remaining free cells by shuffle with seam rejection. Use Eye free margins where ≥4 panels support this, otherwise use common synthetic margins on actual geometry with six doubles guaranteed per eligible panel, calibrating N on those margins separately. Also check fresh unplanted N. Arms pos, pairs, blank, 24 each. Grade both scans separately using the same six-test correction and ≥4 requirement at any width in that scan. Require ≥18 positive and ≤2 calls per negative arm, verify planted maps and deliberately break one tie. No recovery, plaintext or gate inference.

Clarification 2026-12-12T05:24:16Z before scores. Five A-free panels support plants with actual margins. Generate separate full and residual C packets with arm prefix full- or residual-, selecting from those five in both, planting outside A but refilling all unfixed cells under the corresponding N (including A in full). For each C packet compute all six p-values using the two fixed Eye reference tables, counting calls only in the matching arm. Also check the conservative sixfold Bonferroni condition in that arm so calibration need not rely on mismatched other-arm margins.

### Follow-up 1 — exhaustive carrier frontier

Fixed 2026-12-12T05:26:21Z after primary. Test whether the five-repeat cutoff, width choices or blanket masking hid a formula. Enumerate *all* post-23 suffix prefixes at all positive widths, with no repeat floor. For ≥2,3,4,...,9 panels maximize (repeats, width) across the entire search, least canonical string on ties. Use three geometries, full, residual and mixed (require at least one fully A-free occurrence among distinct panel witnesses, allowing other legs anywhere). Mixed and residual fix A and opening, full fixes opening. Report also the best four-panel repeat count at each primary width, counts of distinct shapes on that frontier and atlas status. Independently reconstruct every Eye pair's longest compatible extension by forward and reverse maps, compare all-width maxima by complete multipartite match groups, and check primary tie choices via direct equality partitions and exhaustive subsets where small. Include deliberately overlapping toy groups. Compare ≥4 maxima in each geometry to 999 N (same streams as primary) and 999 W346 endpoint and directed-bigram preserving Euler draws per mask (full-Euler and residual-Euler). Holm over six inclusive tuple tails. Check support and movement. A significant four-panel maximum involving fresh material with ≥1 repeat in both laws warrants investigation only. No replacement of primary.

### Follow-up 2 — imperfect formulas, exact necessary conditions

Fixed 2026-12-12T05:28:12Z. Could a repeat-rich formula be hidden by a different typo in each copy? On residual starts only, test *all* widths for four distinct panels carrying one common base string of ≥5 repeats with up to r=0,1,2 arbitrary substituted cells per carrier, under its own injective relabelling. Allow even adjacent equals in the base. This includes any wildcards counted in the same budget. For every candidate quartet require each leg ≥5−r repeats, each pair ≥5−2r repeats in the zipped tuple string and a maximum common bijective restriction of size ≥width−2r. Enumerate four-partite cliques of the surviving graph and, where needed, common centers by enumerating partitions within r substitutions of a member, with direct feasibility by deleting up to r columns per leg. Replay using pair equality intersections and disagreement graph vertex covers. Count all stage survivors, require a planted witness at each radius, check finite tiny examples. Absence certifies impossibility, any survivor without an exact center check is unresolved. This is a deterministic stress bound, no inference of excess and no change of primary verdict.

### Follow-up 3 — interruptions at arbitrary positions

Fixed 2026-12-12T05:29:45Z. Relax contiguity outside A, still one vote per panel. Any common ordered subsequence with ≥5 repeats can be pruned to exactly five repeats with no singleton classes by stopping at repeat five and dropping singletons. Enumerate these reduced codes separately inside every free interval (no jumping across A). For each code retain shortest enclosing span per panel. Maximize carriers and minimize fourth-smallest span. Report all four-panel reduced codes if few, shortest witnesses otherwise. This gives a necessary span bound independent of gap placement. Verify by choosing five noninitial occurrences and all compatible first occurrences versus choosing disjoint glyph classes and subsets. For widths 18,24,28 and ≥5 repeats additionally check up to three independent inserted cells anywhere per copy, no crossing the mask. Replay by deletion sets and by distinct-subsequence generation or the stronger reduced-code impossibility bound. Test planted interrupted positives and broken labels. Pure combinatorial stress test, no evidence from finding short sparse subsequences after unconstrained skipping.

Follow-up 3 implementation 2026-12-12T05:29:55Z. Only E1,W2,E3,W3,E4 have any free interval with ≥5 repeats. Every quartet must include E1 or E4. Use this cover to replay all potentially four-panel reduced codes by direct matching in each interval. For the global maximum if below four, also enumerate all codes by class subsets to cover anchor-free triples. The fourth-span lower bound may eliminate interrupted arms before deletion enumeration.

### Follow-up 4 — exact maximum after unlimited skipping

Fixed 2026-12-12T05:30:58Z. Follow-up 3 left exactly one reduced ten-cell code on W2,E3,W3,E4, minimum maximum span 53. E4's only qualifying interval has exactly five repeats, so every retained additional cell must be a singleton. Enumerate *all* embeddings of the ten roles per interval. Take componentwise minima of available singleton slots in each of 11 gaps including ends over each embedding combination. Optimize retained length exactly subject to distinct non-core glyphs per panel (bipartite assignment to gap slots), recording one witness at each attainable length ≥18 and the minimum largest number of skipped internal cells for each if feasible. Verify the optimum independently by subsequences of the E4 anchor and per-panel matching, or by a tight capacity certificate and direct bijections. No null or signal claim. If all lengths below 18, report the exact maximum and its witness.

Follow-up 4 replay 2026-12-12T05:31:49Z. For each reported minimum span M, test impossibility at M−1 independently. Enumerate bounded enclosing windows and repeated-role placements within them. Use raw per-gap capacities, then explicit singleton subset enumeration on any feasible profiles, with no bipartite solver. Check every positive directly against E. A setup typo left the capacity dictionary undefined on first invocation, repaired before scoring.

### Follow-up 5 — two general edits per copy

Fixed 2026-12-12T05:33:12Z. Substitutions alone and filled-out subsequences leave a loophole if copies independently *omit* formula cells, or mix edit types. Exhaust all residual carriers for one latent formula of ≥5 repeats allowing up to two unit Levenshtein edits per panel after its own injection. Include all latent widths from 6 to fourth-longest free run + 2. Observed windows may differ in length and must remain inside a free run. Each alignment induces a partial partition on latent positions, with holes for lost or substituted positions and extra observed cells ignored. Require agreement of every equality and inequality observed on both legs. Intersect across distinct panels. For surviving quartets check global consistency and whether any completion reaches five repeats (color inequality graph after forced merges with ≤width−5 colors). Any uncompleted search stays UNKNOWN. Verify alignment coverage by edit grid or literal tiny enumeration, plant each edit type and broken ties, independently check surviving certificates. A deterministic robustness bound only.

### Follow-up 6 — check tightness and independently replay exclusion

Fixed 2026-12-12T05:35:10Z while the two-edit run continues. Independently search for four compatible partial partitions with direct equality bit matrices on grid paths. Every compatible pair shares at least one known tie (each partial has ≥3 repeats, at most two can be lost to the other holes). Index on shared ties and check disagreement masks. Require consistent absence results or direct witness replay. If two edits impossible, seek a constructive three-edit witness to settle the exact minimum over all widths. First try substitution only via four observed two-doubleton strings whose union fits in five disjoint pairs, then permit omissions through compatible gap placements. Any positive requires independent distance and mask verification. Existence only, no significance test or interpretation as a discovery.

### Follow-up 7 — tightness at the requested widths

Fixed 2026-12-12T05:36:26Z. The unrestricted-width witness used 15. For each primary width, seek a radius-three witness by independent omissions and substitutions, including alignments retaining two exact doubletons. Replay by explicit role assignments, distance DP and checking physical masks. If no such simple witness appears, report only the demonstrated upper bound and the universal lower bound. Stop at first verified radius-three construction per width. These exposed certificates have no statistical interpretation.

### Follow-up 8 — how much could the specified screen miss?

Fixed 2026-12-12T05:38:12Z. Quantify mask opportunity separately from detection. Under uniformly chosen distinct panels (4 through 9) and one uniform complete post-opening start in each, compute the exact probability at least four intended spans avoid A. Compare uniform placement over all configurations of distinct panels and starts. Also check common-clock starts uniform on the intersection of full supports given chosen panels. Enumerate subsets and verify by coefficient recurrence or direct enumeration. This is hypothetical placement, no source prior claim.

For sensitivity conditional on eligible starts, plant width 24 as in residual C with four or five copies and six doubletons. Independently break 0,1,2 uniformly chosen doubleton roles per leg by turning one random occurrence of each into a fresh singleton, bind with the same margin and seam checks. Include a shared single broken role as a positive, and one randomly chosen damaged leg only. Arms dose-k-kind for k=4,5 and kind=clean,one,two,shared,single. Use 256 independent packets per arm. Replay the entire residual menu. The fixed primary N tables imply any ≥4 hit passes even Bonferroni. Also tabulate hits at the exact intended width and positions, and any same-offset width-18 subwindow within the plant. Check exact-position rates by enumerating the occupancy law of role subsets under uniform damage, and direct pattern comparisons. A sensitivity study only. No reclassification of the Eyes.

Follow-up 8 correction 2026-12-12T05:39:12Z. The first plant assertion caught an accidental packet slice instead of panel slice before any tally. Fixed the verification slice and restarted from case zero.

### Follow-up 9 — atlas completeness and shifted detections

Fixed 2026-12-12T05:39:59Z. Classify every full multi-panel shape at the primary floor, including tied and losing shapes, by exact registration of all cross-panel pairs. For each of the 44 calls in the four-copy single-damage simulation, check if at least one ≥4 hit has the same shift relative to all four intended starts, contains a strict common subspan of the intended window, and avoids the broken tie by dropping at least one endpoint. Compare offsets by direct maps and count any unrelated hits. Explanatory only.

### Follow-up 10 — are three-edit constructions easy under N?

Fixed 2026-12-12T05:41:05Z. An Eye upper bound of three edits is hard to interpret without knowing whether shuffles routinely admit similarly cheap explanations. Compute a conservative lower bound on null success by requiring something stricter. Use 999 fresh residual N packets (arm cost-N). Try widths 18,24,28 in order. Require five nonadjacent doubletons (each pair separated by at least one position) and four injections at ≤3 substitutions each, no indels. Use the same restriction as the first stage of widthcert.py, exactly two doubletons still present after discarding the three affected positions in each leg. Validate every selected construction by direct bijections and distance. This is a union event, stop at first certificate in each packet. A miss in this narrower search does not exclude other edit constructions. Report inclusive plus-one upper tail on the binary event and exact binomial lower 95% confidence bound for its probability, with one contrast. A lower bound above 0.5 establishes that even these restricted constructions occur in a majority under this null. Independent replay by checking every certificate directly, plus literal small controls and checking negatives against the original join if practical. No new Eye scoring rule.

## What was run

From repository root, with the installed Python 3.9.6 standard library, run `python3 -B scripts/work/W504/NAME.py` in the order below. Use `cost.py 2 0` and `cost.py 2 1` for the even and odd cases. No dependency installation. [Scripts](../../scripts/work/W504/) and [JSON receipts](../../results/work/W504/) have matching stems except the two cost shards and `summarize.py` → `summary.json`. Wall seconds per process from perf_counter include checks and can overlap.

| Script | Scope | Seconds |
|---|---|---:|
| screen | E, 2 × 999 N, 144 C packets | 49.58 |
| frontier | all-width E and 3,996 N/Euler packets, direct pair replay | 121.17 |
| typo | 3 radii, 27 widths per radius, 13,005 tiny pair checks | 3.83 |
| gaps | class subsets and independent anchored embeddings | 14.38 |
| retain, replay | exact retained-length and footprint bounds | 1.99, 0.95 |
| edits, matrix | two-edit alignment search and independent replay | 74.22, 294.57 |
| tight, widthcert | explicit three-edit upper bounds | 0.11, 102.70 |
| power, audit | exact placements, 2,560 sensitivity packets, 256 replays and all multi-panel groups | 39.96, 1.60 |
| cost | 999 further residual shuffles | 3322.98, 3702.81 |
| summarize | aggregate and replay all 14 misses | 77.69 |

The corpus checks use [W346 controls](../../scripts/work/W346/controls.py) and [W471 previous distances](../../scripts/work/W471/match.py). All 1,027 body values reconcile with the physical rows and CSV, and all 18 [atlas](../EYE_PASSAGE_CONTEXT_ATLAS_20261029.md) entries agree with the table and bijections. The 216 opening cells and 363 atlas cells are disjoint, leaving 448 free cells. No window joins panels or crosses a protected span in the residual analysis.

## Results

### Fixed six comparisons

The score is (panels, disjoint occurrences). Starts below are zero-based body clocks. Eligible counts include overlapping starts before grouping. The complete integer codes, group histograms, registered legs and aligned pairs are in [screen.json](../../results/work/W504/screen.json).

| Mask | Width | Eligible / starts | Distinct codes | Score | Winner starts | Raw p | Holm |
|---|---:|---:|---:|---|---|---:|---:|
| Opening | 18 | 7 / 658 | 3 | (2,4) | W1 33,63 and E2 38,73 | .001 | .006 |
| Opening | 24 | 102 / 604 | 78 | (2,4) | W1 32,62 and E2 37,72 | .001 | .006 |
| Opening | 28 | 210 / 568 | 196 | (2,2) | W1 28 and E2 33 | .001 | .006 |
| Opening + A | 18 | 0 / 226 | 0 | (0,0) | none | 1 | 1 |
| Opening + A | 24 | 23 / 182 | 23 | (1,1) | W3 75 | .966 | 1 |
| Opening + A | 28 | 56 / 158 | 56 | (1,1) | W3 75 | 1 | 1 |

**All three full winners are entirely registered.** For widths 18 and 24, the four W1 to E2 combinations in start order lie in P03, P05, P02 and P04. Width 28 is P03. At width 24 the other (2,4) pattern starts one cell earlier on every leg. The two disjoint copies on each of W1 and E2 never give four panel votes. In follow-up 9 all 1, 7 and 2 multi-panel groups respectively have every cross-panel match on a registered diagonal, including the other width-24 score tie and a width-28 W4/E5 tie. See [audit.json](../../results/work/W504/audit.json).

No N maximum exceeded (1,1). Empty maxima by width were 266,0,0 full and 678,34,0 residual. C passed independently in both arms. Each called 24/24 four-panel plants, 0/24 unrelated two-pair packets and 0/24 blanks, identically under the Bonferroni check. Direct maps verified every planted shape and rejected its broken tie. Calibration conditions on deliberate placement on eligible panels. It carries no plaintext recovery credit.

Greedy earliest finishes are optimal here because replacing the first chosen interval by an earlier finisher cannot remove a later choice. A predecessor DP reproduced scores, including 10,230 toy start-set and width combinations. The separate replay extended each of 328,455 unordered post-opening start pairs with two direct dictionaries, merged matches from longest to shortest, and enumerated disjoint subsets for all primary groups. Scores, winning codes, starts and carrier bounds agreed.

### Follow-up 1 results

Each entry maximizes repeat count first and width second over every length. A dash in the fixed-width discussion means no common code even with zero repeats. [Frontier receipt](../../results/work/W504/frontier.json).

| At least this many panels | Full | All legs free | At least one free |
|---:|---|---|---|
| 2 | 7,34 | 2,16 | 5,22 |
| 3 | 5,30 | 1,20 | 5,21 |
| 4 | 3,28 | 1,15 | 2,18 |
| 5 | 1,23 | 1,10 | 1,23 |
| 6 | 1,20 | 0,14 | 1,20 |
| 7 | 1,14 | 0,13 | 1,14 |
| 8 | 1,14 | 0,9 | 1,14 |
| 9 | 1,11 | 0,9 | 1,11 |

The four-panel full maximum starts at E3 62, E4 71, W4 74 and E5 72. Its six pairings are P06–08, P09, P14 and P17. The residual maximum starts at E1 31, W2 85, E3 92 and W3 108 and repeats only offsets 10 and 13. The mixed maximum starts at E1 57, W1 59, E2 69 and E3 90. Its first three spans are covered by P01 and P04. At widths 18,24,28 the four-panel full maxima in repeats are 2,2,3 (4,5,1 codes), residual 0,–,– (1,0,0 codes) and mixed 2,1,– (1,3,0 codes).

| Four-panel maximum | N raw / Holm | Euler raw / Holm |
|---|---|---|
| Full | .001 / .006 | .001 / .006 |
| Residual | .294 / .346 | .173 / .346 |
| Mixed | .039 / .156 | .104 / .312 |

The mixed result misses after correction and is sensitive to the null. Euler draws retained each free interval's endpoints and directed bigrams. They moved 690–766 and 217–312 cells per full and residual packet, respectively, versus 775–804 and 419–444 for N. Products of interval trail supports exceed 10^94 and 10^25. All added comparisons are exploratory.

### Follow-ups 2, 5, 6 and 7 results

**Exactly three independent edits per copy are necessary in the worst leg and sufficient for four carriers outside A**, minimizing that worst cost over formulas with at least five repeats. This holds both across all widths and at each requested width. A copy can have its own relabelling. The counts measure edit feasibility only.

For substitutions, deleting one position reduces repeat count by at most one. Two legs each differing in at most r positions must therefore retain at least 5−2r repeats together on the unchanged positions. These give at least as many repeats among aligned ordered pairs of glyphs. Also, removing at most 2r positions must make the legs bijective. At r=0,1,2 the eligible cross-panel pair counts were 11,524, 36,848 and 71,086. The shared-repeat filter left 0,0,4,947. Weighted assignment and disagreement-graph vertex covers agreed on 1,492 remaining edges at r=2, with 143 triangles and no four-clique. The [substitution replay](../../results/work/W504/typo.json) includes planted, broken and exhaustive small checks.

Allowing insertions and omissions, a latent width cannot exceed 32+2 because the fourth-longest panel capacity is 32. Widths below six cannot have five repeats. Across widths 6–34 the edit grid reproduced 61,741 distinct alignment maps counted by width and observed length. A map leaves at most two holes on the latent side. The observed part must retain at least five minus the number of holes in repeats. The 2,991,404 distinct panel/width partial partitions gave 152,727 candidate starting partitions when starting each quartet on its smallest bank. Just 232 had compatible neighbors on three more panels. None extended to a mutually compatible quartet, so completion was unnecessary. The independent replay indexed equality matrices by shared ties. At least one tie must survive because three repeats cannot all be lost to two holes. Both searches agree at every width. A mixed-edit plant passed and the broken leg was rejected. Direct tiny compatibility and 400 completion tests passed. See [edits](../../results/work/W504/edits.json) and [matrix](../../results/work/W504/matrix.json).

| Latent width | Observed starts | Edits in the witness |
|---:|---|---|
| 15 | E2 98, W3 26, E3 109, W2 66 | Three substitutions each |
| 18 | E2 96, W3 26, E3 32, W2 70 | Three substitutions each |
| 24 | E1 28, E3 110, W3 76, W2 71 | Three substitutions each |
| 28 | E4 24, E3 30, W2 39, W3 48 | E3 omits latent offset 16, W3 omits 20, each with two substitutions. Others use three substitutions |

[Width 15](../../results/work/W504/tight.json) and [requested widths](../../results/work/W504/widthcert.json) include the abstract codes and local injections. Direct substitution counts and independent edit-distance DP verified every leg. The width-28 example leaves the substitution-only optimum there open.

### Follow-ups 3 and 4 results

An exact sequence may also be interrupted by arbitrary filler. Removing singletons after the fifth repeat preserves all five repeat constraints. Only five panels even have enough repeats inside a free run. Every quartet must use E1 or E4. Their reduced patterns gave six candidates to verify independently by matching their repeated roles into every run. Among 2,435 reduced patterns, 657 occurred on one panel, 1,353 on two, 424 on three and one on four. The sole four-panel code was `0 1 2 3 1 4 3 4 0 2`. Its shortest spans on W2, E3, W3 and E4 have lengths 53,28,49,25. Even its ten essential cells need a span of 53 on W2, ruling out all three requested widths with up to three inserted cells.

E4 uses every repeat in its free interval, so any extra retained cells must be singletons. The core has 96 embeddings on W2, two on E3, 1,272 on W3 and one on E4. Taking the minimum capacity per gap across the four legs bounds the length by 23 even ignoring duplicate labels. Matching distinct labels to gap slots attains 23. For lengths 18 through 23 the least possible largest spans are 56,57,58,59,60,62. Thus retaining 18 needs at least 38 skipped cells on one leg. No amount of filler can produce 24 or 28. Independent enumeration at each span minus one left zero feasible gap profiles. [Reduced patterns](../../results/work/W504/gaps.json) · [Retained positions](../../results/work/W504/retain.json) · [Independent replay](../../results/work/W504/replay.json).

### Follow-ups 8 and 9 results

A-free placement is a strong condition. For exactly four random panels, the probability all four intended windows survive under independent uniform starts is 0.3415%, 0.0945%, 0.0290% at 18,24,28. Giving every configuration equal weight yields 0.3589%, 0.1036%, 0.0351%. At a common random clock the probabilities are 0.8111%, 0.4435%, 0.1469%. These are hypothetical opportunity calculations. Full screening still includes every masked location.

| Lost doubletons in width-24 plants | 4 copies, calls / 256 | 5 copies, calls / 256 |
|---|---:|---:|
| None | 256 | 256 |
| Same one on every leg | 256 | 256 |
| One on a single leg | 44 | 256 |
| Independent one on each leg | 1 | 8 |
| Independent two on each leg | 0 | 0 |

For one independent loss per leg, four copies must lose the same one of six roles to agree at their planted starts. Exact probabilities are 1/216 with four copies and 156/7776 with five. Observed counts there were 1 and 8. Breaking two leaves only four repeats. With one damaged leg among four, the exact planted starts never pass. All 72 four-way hits across the 44 calls shift together or truncate to avoid at least one endpoint of the damaged tie, retaining ≥17 planted cells. No unrelated hits were found. See [power.json](../../results/work/W504/power.json) and [audit.json](../../results/work/W504/audit.json).

### Follow-up 10 results

The three-edit witnesses do not distinguish the Eyes from shuffles. Of 999 fresh A-fixed shuffles, **985** admit even the stricter substitution construction. The first successful width was 18 in 942 packets and 24 in another 43, with no first successes at 28. These are sequential counts, not marginal width rates. The inclusive binary tail is .986. The one-sided 95% Clopper–Pearson lower bound is .97818, well above the predeclared .5. The 14 remaining packets are misses only for this construction. An independent join on retained pair sets and changed endpoints confirmed all 14 misses. Each positive passed direct bijection and Hamming checks in addition to the constructor's edit DP. See [even cases](../../results/work/W504/cost0.json), [odd cases](../../results/work/W504/cost1.json) and [summary](../../results/work/W504/summary.json).

## Limits

All nine panels and the published passage coordinates were exposed. The shuffle laws condition on those choices. Their small full-scan tails recover known structure. The A-free test has few placement opportunities and exact equality is fragile to independent damage. The edit bounds assume one local injection per carrier and no crossing of protected cells. Unrestricted indels, changing maps within a copy and unrelated cipher families remain open. No readable output was sought or selected. No fitted key, planted recovery gate or decryption was attempted.

## Next

No further W504 run proposed. The exact all-width ceiling, the tight two-versus-three edit boundary, the unlimited-filler bound and the null frequency resolve the carrier question under the tested definitions.

WORK_SUMMARY id=W504 verdict=NOTHING readable=no gate=none eye_data=yes minutes=82
