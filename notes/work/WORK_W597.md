# W597 — Count directed triangles assembled across three panels (Codex worker, GPT-6, 2026-12-13 03:35:35–2026-12-13 04:16:06 UTC)

## Result

The prediction was an excess of directed three-step cycles with each edge available on a different panel.
The Eyes have 15 against a shuffle mean of 28.87. All 15 need three panels. The calibrated upper-tail test misses (p=.998).
The unexpected shortage concerns direction. There are 101 unordered opportunities, close to the shuffle mean of 103.06.
Across 1,511 shuffles with the same total number of directed cycles, 236 had 15 or fewer three-panel cycles.
This exploratory deficit does not establish a cipher rule. No plaintext or key was tested.

## Test as fixed before running

Frozen 2026-12-13 03:36:05 UTC. Batch 29 E, M. Use scripts/work/W583/inputs.py to check scripts/corpus.py, physical rows in data/derived/messages.json and data/derived/trigrams.csv independently, drop raw index zero, rank ascending on bodies (head 66), natural panel order. Mask body [0,24) and both legs of all 18 pairs in results/eye_passage_context_atlas_20261029/ATLAS.json. Only edges with consecutive free sites in one panel count. Targeted searches of notes/IDEAS.md and data/research-map.json for directed triangles, three-panel cycles and related terms found mod-step triangle constraints and cipher permutation cycles. W583 compared opposite pairs, W525 used pooled graph counts for classification. Here the prediction concerns directed cycles requiring a matching of edges to distinct panels without geographic selection.

For each ordered rank pair store its panel bitset. Count each directed cycle (a,b,c) of distinct ranks once with a smallest, keeping reverse orientation separate, iff three different panels can represent its three successive edges (Hall's conditions). Also report the subset with pairwise disjoint masks, all nine leave-one-panel losses without changing any other panel, and witnesses. Replay by sparse Boolean matrix products for ordered distinct panel triples, deduplicating rotations and assignments. Verify exact sets. No score selection by subset or omission.

One upper-tail test, Holm .05 for one. M independently uniformly shuffles each panel's free cells, rejecting doubles including seams, 100000 proposals per panel then UNKNOWN. Python Random seeded by big-endian SHA256(W597|arm|replicate), zero-based. First 24 negatives (neg) and 24 positives (pos-i, take first maximum among 64 independent M packets for case i per W597, no additional edits), each against its own 199 independent M surrogates (ref-neg-i, ref-pos-i). Selection only for positives. Require ≥18 positive and ≤2 negative calls at inclusive (1+#≥)/(1+n) ≤.05. If calibrated, compare E against 999 M (eye), significant excess SIGNAL, else NOTHING. Failed controls UNCLEAR. No fitted key, text, or recovery claim.

### Follow-up 1 — does direction matter once unordered contacts are known?

Use W583's uniform independent free-run reversals conditional on both joins remaining legal. Count the entire orbit exactly including identity, weighting palindromes once. This is a conditional M null. Compute both the primary and forced counts by independently (i) testing the possible oriented cycles across reversal assignments by truth tables and (ii) rebuilding directed edge sets and trying all representative triples. Report the total number of undirected candidate triangles admitting distinct panels and the count that could never close in any legal reversal. Use inclusive exact upper fractions (Holm two, descriptive only). Do not change the primary call.

### Follow-up 2 — diagnose the unexpectedly low count

Exploratory only. In the 999 M sample just 5 counts were ≤15. Preserve the one-sided primary. Estimate the other tail on 99,999 independent M packets (deep), and compare with three more restrictive nulls, 49,999 each. In run, permute inside each run. In ends, also keep the first and last cells of each run, preserving indegrees and outdegrees exactly with multiplicity. In names, permute each panel's free names within equal-frequency groups, preserving the free equality pattern. Reject all doubles as in M. Check every constraint, independently recount E and the first 128 packets per arm by Python sparse replay. Use C++ mt19937_64 seeded via seed_seq with the eight big-endian uint32 words of the same SHA digest. No additional key or panel choice.

Measure T (primary), F (forced), U (unordered triangles with distinct representatives) and 4T−U (direction contrast, 1/4 is the cycle fraction with three independent fair orientations of single contacts). Use inclusive lower tails, Holm over all 16 plus original upper and two orbit upper tests, only as a sensitivity summary. Also record assignment counts with and without site multiplicity and losses on deletion under M. For attribution show how unusual each remaining eight-panel T is within M, inclusive lower with Holm nine, no selection or promotion. Check the post hoc lower-tail procedure on 24 min-of-64 and 24 negative M packets (low-i, lowneg), each against its own 199 independent M (lref-i, nref-i), same thresholds as primary for the single T lower test. This cannot turn a directional miss into a discovery.

### Follow-up 3 — distinguish global reversal from internal direction

The reversal orbit has just 344/262144 T≤15. Keep the same unordered contacts. For all 512 whole-panel sign choices reverse every free run of each chosen panel in place. Separately draw 49,999 uniform undirected Euler trails within each free run with ordered endpoints fixed (trail), and 49,999 with endpoints randomly swapped (fliptrail, independent fair coins on unequal endpoints). All run reversals have legal seams here. Match incident half-edges uniformly at each rank with start and end stubs, reject disconnected cycles as in W583/trail.py. Cap 100000 per run. Verify full unordered multisets and endpoints, compare against brute force for small trails, replay E, 512 signs and first 128 per random arm. Measure T lower only under each and the original full run reversal, Holm four, exploratory. Show single-panel reversals, ties, global min and max and symmetry under global reversal. For localization compare the observed T with each panel's directions independently randomized in isolation by the fliptrail law (9999 per panel, solo-j), lower Holm nine. No claim of independent evidence.

### Follow-up 4 — exact deletion and selection audit

W2 deletion leaves 3 directed triangles. To account directly for seeing that deletion, use the same exact legal run reversal orbit. Compute the full nine-panel and all nine eight-panel T distributions. For each of the 262144 states, compute its own minimum inclusive one-sided tail over all ten settings and **both** directions. Compare E's minimum with that exact distribution including ties. Use no other selection. Separately report each deleted graph's U and available site triples, observed cyclic and transitive split by multiplicity, and the histogram of how many panels a cycle needs. Replay via enumeration of compatible runs with a second method (local truth tables on only the incident runs, deduplicating by rank and orientation). Show whether E is still low without any one panel via the worst lower tail. Fixed unordered contact conditioning does not address the retrospective choice of question.

### Follow-up 5 — could a pooled scarcity or duplicated contacts explain it?

There are 44 distinct directed cycles before requiring the panel matching. Fix P, the pooled count ignoring panels, and see if T still looks low. Also check T given U=101 and among only unordered triangles with a unique site realization across different panels (S successes in H possibilities, compare 4S−H). To isolate recurrence from an orientation effect, condition on the **number** of distinct reciprocal unordered pairs anywhere in the directed graph and, separately, on that plus the number of distinct directed types. For a stricter paired control, fix all same and reversed cross-panel type coincidences *at the site level* by constraining the sign orbit. Require identical equivalence and reverse relations between free edges under the correspondence taking each site to its mirrored site on reversal. This fixes directions relative to every parallel contact, even within a panel. Report its exact size, tail resolution and T distribution, verify by independent union-find and direct feature comparisons.

Use a fixed 299999 M (pool), report even small conditional denominators (<999 accepted means low precision), inclusive lower tails for P, T given P, T given U, 4S−H, T given reciprocals, T given both pair counts, T on the constrained orbit. Holm seven, exploratory only. Tabulate minimum and maximum panel requirements across all pooled cycles. Independent replay of E and first 128 simulations including site multiplicities. Do not equate conditioning on pooled count with preserving the pooled graph.

### Follow-up 6 — isolate direction on contacts appearing only once

The exact duplicate-constrained reversal orbit ties most long runs together and resolves only 64 states. Instead condition on ordered endpoints and the unordered edge multiset of each run, **plus the original directions of every contact repeated anywhere** (unordered multiplicity >1 over all free edges). A legal reorientation reverses a balanced subset of the remaining arcs. Count possibilities per run by enumerating balanced subsets with propagation (5 million nodes/run, cap UNKNOWN), and verify the counts independently by splitting off forced arcs and using a second search. Weight each orientation by its number of directed Euler trails, via the directed matrix tree theorem and the last-exit construction. Check against exhaustive short trails. If feasible, draw 49999 independent weighted packets (pinned), reconstruct legal paths for the first 128, and compare T lower with inclusive plus-one. If the joint product has ≤1 million states, instead compute the exact weighted tail. Report how many triangles are fixed and how many can change. One exploratory contrast. This stricter null changes no counts of repeated ordered or reversed types.

### Follow-up 7 — is anything left after accounting for the overall cycle shortage?

Only 66 M draws had P=44. Generate a fresh fixed 6,000,000 M draws (matchpool, C++ seeds as in Follow-up 2), retain **every** P=44 case, replay each retained packet independently in Python including its pooled count. No adaptive stopping or reuse of the small pool arm. Compare T and F lower given P, Holm two, ≥999 retained required for the planned precision. Report binomial 95% Wilson intervals for the conditional rates and the observed and mean breakdown by minimum and maximum panel requirements. This tests whether assembly across three panels contributes to the shortage beyond the pooled count. Conditioning removes some of the very variation tested, so a miss would not prove independence.

### Follow-up 8 — exact conditional distribution under pinned contacts

The 11,079,936,000 joint reorientations in Follow-up 6 collapse when restricted to triangle edges. Compute the exact path-weighted bivariate distribution of (P,T) via variable elimination over the runs. Represent a triangle by a conjunction of orientation requirements. Merge assignments with identical effects, tracking already completed counts and remaining viable triangles. Cap 3 million frontier states, unresolved UNKNOWN. Check the T marginal independently by a different variable order, verify the analytic expectation, replay the full bivariate event logic against explicit directed graph counts on sampled states, and check total mass. Compare T lower, P lower, T lower given P=44 with Holm three, exploratory. As an independent count check for the trail weights, enumerate by direct DFS on small enough real runs and compare tree minors by modular elimination and independently selected primes with product above the determinant bound on all runs.

### Follow-up 9 — preserve synchronous structure across panels

M destroys alignment even when related messages use the same body clock. Permute whole free column vectors jointly among body clocks with identical free panel sets, rejecting adjacent doubles including seams. For a stronger conditional version shuffle only within each maximal constant-set interval. Keep the masked data unchanged. This preserves the multiset of simultaneous rank tuples at each exposure pattern and all pairwise same-clock matches among free panels. As a dependence control, within each such interval permute consecutive pairs of columns as units, starting at its left end and leaving any odd remainder fixed. For independent uniform sampling, factor rejection into independent connected components of permutation groups linked by a tested adjacency. Cap 100000 proposals per component, UNKNOWN on failure. Record moved capacity and actual changed-edge fractions. Check multiset, alignment and seams and replay first 128 per arm independently. Use 19999 packets for each of sync, interval and paired, T and P lower Holm six, descriptive only. These are additional M conditionings, no use of masked contacts in scores.

### Follow-up 10 — phase and effective perturbation

The adjacent-column control changes ~226 of 429 edge **sites**, but many intact ordered edges simply move. Count the minimum number of lost edge occurrences by per-panel directed multiset difference. Use two globally defined phases (pairs starting at even or odd body clocks, only complete pairs within each constant free-set interval) and the original local phase. Also shuffle complete pairs within free runs independently per panel in both global phases. As an unpaired alternative, independently exchange or retain the first two individual columns in each four-column block within a constant-set interval (include a final complete two-column prefix), and repeat shifted by two, rejecting doubles. The last two controls are intended to perturb comparable numbers of contacts. Use 9999 independent draws each, phase-local, phase-even, phase-odd, free-even, free-odd, swap-0, swap-2. Verify as above and compare T lower (Holm seven, original local phase is a repeated estimate, not another discovery). Report descriptive means and fractions T≤15 in common 20-contact loss bins (zero-based, ≥100 observations per reported arm and bin). Those restricted fractions are **not** randomization p-values. Characterize which observed cycles have at least one distinct-panel assignment wholly carried on intact pairs for each phase. Check whether the loss controls actually match. No inference from post-selected phases.

### Follow-up 11 — test the apparent phase split directly

The two independent-panel pair shuffles replace nearly the same number of directed contacts yet give different tails. A difference of p-values cannot establish a phase effect. Define B as T restricted to even-start edges minus T restricted to odd-start edges (start in body clocks). Each triangle can count on both sides if there are different witnesses. Define D analogously for all-even versus all-odd unordered contact triangles and C=4B−D. Use |B| and |C| upper against 99999 M (parity), also the exact run-reversal orbit **conditional on T=15**, accounting for motion of the sites under reversal. Holm four, descriptive. Check all orbit states at T=15 by independent sparse panel-triple joins. Also tabulate site-level mixed-phase assignments without selecting them. No claims about physical orientation from body-clock parity.

### Follow-up 12 — power against actual disjoint cycles

Use 128 new M bases (dosebase), never select on T. For each, maintain two coupled packets. Sample three distinct panels in order, then one rank per adjacent intersection of as-yet untouched free inventories (uniform among distinct available ranks, require three distinct names). In each panel swap two distinct matching donors into a uniformly selected disjoint internal free target edge with four untouched sites total. Require each swap to change its target and every panel clean after both simultaneous swaps in both packets. The cyclic version installs x→y, y→z, z→x. The transitive control reverses the last installed edge by interchanging its donors. Lock targets and donors permanently. Reject repeated unordered rank triples. Use doseedit per replicate, 10000 proposals total per base, retain underfill. Both arms guarantee the same planted unordered triples. Changes to neighboring edges can differ. At 0,1,4,8,12,16,20,24 requested triples replay both counts and all placements independently, verify counts, mask and seams. Use 199 independent M references (doseref-i) per base shared across doses and both arms. Report upper calls at the original single-test .05 cutoff, paired differences, achieved dose and U. Also report whether the cyclic arm reaches 75% detection and the transitive arm stays within 2/24 as fractions (descriptive benchmarks). No refitting or additional tests on E in this calibration.

### Follow-up 13 — account for the entire descriptive menu

As a conservative check in addition to the one frozen test and the diagnostic families above, apply Holm .05 jointly to all recorded Eye tail comparisons. Include primary T and F upper and the noticed T lower, both run-orbit tails for T and F, all 15 recorded lower tails in each of the four sensitivity arms (including assignment and deletion tables), three additional direction tests and nine solo tests, both exact tails for the nine deletions plus the joint best-of-20 orbit result, all seven pool tests, one simulated and three exact pinned tests, both new matched tests, six timing, seven phase and four parity tests. Count repeated estimates too. Calibration frequencies, histograms, confidence intervals, overlap bins and exact expectations are descriptions, no additional tests. This is a within-item accounting exercise. It cannot retroactively predeclare a lower-tail hypothesis, correct for other items, or change the primary verdict.

### Follow-up 14 — independent replay of the exact table

No new score or test. Reconstruct the feasible pooled cycles and the subset that admits distinct panels from sparse joins on union graphs, ignoring orientation correlations initially. Replace one run at a time by each of its allowed orientations and record the surviving cycle identities. Check that panel ambiguity on an ordered edge is fixed across all choices, so intersecting the resulting sets over runs is exact. Merge only identical single-run survival signatures, then directly enumerate the full Cartesian product of signatures without frontier elimination. Accumulate path-weighted (P,T) cells with unsigned 128-bit integers after checking the total bound, and require equality of every cell with Follow-up 8. This independently checks the conditional P=44 calculation.

### Follow-up 15 — check for false rejections in the rare-event filter

Replay all 6 million matchpool seeds through a separate implementation that shuffles compact free arrays, checks joins directly and never builds panel support masks. For the pooled graph form 83-bit incoming and outgoing neighbor sets. Sum the common-neighbor counts over distinct directed edges and divide by three. Require the exact same accepted replicate IDs as matched.json, check total divisibility on every packet, and independently compare P,T,F for accepted draws using sparse matrix products on their full sequences. No change of sample or inferential menu.

### Follow-up 16 — does W2 matter once T is fixed?

The only four Holm-128 comparisons below .05 concern the same W2 deletion. Distinguish an exceptional loss of cycles on removing W2 from a shortage in the complete graph. Use 1,999,999 new M packets (influence), condition on T=15, retain all nine losses for each accepted packet. Require ≥999 accepted for precision. Compare **every** deletion by its remaining count lower tail given T, Holm nine, then repeat Holm across all 137 comparisons retaining the original 128, no claim of independent evidence. Also tabulate conditional mean losses and raw per-panel intervals. Recompute the same nine descriptive fractions on the 292 reversal states with T=15 as a second check, include those nine too in a final 146-way Holm table. Verify T independently with explicit representative loops and replay each accepted deletion on complete sequences. This post hoc panel check cannot upgrade the primary.

## What was run

From the repository root, system Python 3.9.6 with assertions and Apple clang 21, C++17, -O3, single threaded. No NumPy dependency. The compiler launcher reported refusal of an external xcrun cache write. Builds succeeded with temporary files and executables under generated/work_W597. Only compact receipts under results/work/W597 are needed. To reproduce serially, run the following.

```sh
sh scripts/work/W597/build.sh
for f in screen orbit sensitivity direction deletions pool pinned weighted exact audit cartesian matched trace sync phase parity dose menu influence
do
  python3 -B "scripts/work/W597/$f.py" || exit 1
done
```

All suffixes below denote .py under scripts/work/W597, with the same JSON stem except screen → primary and pinned → weights. SHA256 seed strings use decimal indices without leading zeros. The lower negatives use lowneg-i|0 after the work prefix. M reference draws shuffle from the original packet, whose panel inventories and frozen cells are shared by all cases. Fisher–Yates on labelled copies is uniform over multiset permutations because each sequence has the same number of labellings. Rejection conditions on legality separately by panel. Within a panel even new proposals starting from a prior rejection are uniform from any permutation. C++ streams use the standard library on this machine, so identical stream replay may require the same library.

| Scripts | Main work | Elapsed seconds |
|---|---|---:|
| screen | 12,111 randomized packets plus E, 4,096 tiny matching checks | 86.36 |
| orbit, deletions | 262,144 signs, intact and nine deletions | 97.99, 5.32 |
| sensitivity | 249,996 main packets, 11,112 calibration packets | 70.14 |
| direction | 512 panel signs, 99,998 joint and 89,991 solo trails | 56.20 |
| pool | 299,999 M and 64 constrained directions | 65.66 |
| pinned, weighted, audit | 19 runs, 49,999 joint draws and determinant checks | 30.14, 12.61, 21.83 |
| exact, cartesian | Joint distribution and independent complete replay | 127.25, 48.04 |
| matched | 6,000,000 M with P=44 retention | 1202.16 |
| trace | All 6,000,000 seeds checked by common neighbors | 419.91 |
| sync, phase, parity | 59,997 aligned, 69,993 phase, 99,999 M plus 292 signs | 21.87, 31.12, 40.59 |
| dose | 128 coupled plants at eight doses with 25,472 references | 38.81 |
| menu | First 128 comparisons | 0.18 |
| influence | 1,999,999 M and 292 signs, final 146 comparisons | 371.92 |

Runtimes are elapsed within successful scripts and overlap. The initial exact implementation lacked an operator import. After that fix, I interrupted its impractically large last multiplication before an answer, grouped remaining masks and moved the final sum to finish.cpp without changing the state limit, weights or test. No capped result was treated as evidence. sim.cpp includes trails.h. sync.cpp and parity.cpp share its graph counter. The direct replay uses cartesian.cpp. The independent pooled verifier uses trace.cpp. influence.cpp checks every packet with both matching rules.

## Results

### Frozen comparison

There were 448 free sites in 19 runs, yielding 429 internal transitions. For nonempty ordered edge supports A,B,C, every two must jointly cover at least two panels, and their union at least three. These are precisely the matching conditions on three sets. Disjoint supports mean no one panel can supply even two edges. Independently, for each ordered pair of different panels the replay joins the first panel's incoming edges at the middle rank to the second's outgoing edges. It closes the product with every distinct third panel having the reverse endpoint edge. Canonical rotation and set union remove duplicates. The replay matched the cycle and representative sets on E and every primary draw.

- Positive maxima ranged from 37 to 45. **22/24** called, with two misses at .060 and .105. **2/24** negatives called, at .015 and .020. Calibration passed. The best-of-64 step never enters the Eye comparison.
- **T=15**, reference mean 28.872, SD 5.110, range 14–49. There were 2 below, 3 tied and 994 above. Upper p = (997+1)/1000 = **.998**. All 15 were forced (F), compared with a reference mean of 25.474.
- The 15 cycles have 16 distinct panel assignments and 17 site realizations. Ranks (9,46,20) allow either E3 or W4 on 46→20. In (9,34,25), 34→25 occurs twice on W2. The complete rank triples, zero-based body edge starts and panel matches are in primary.json under witnesses. No decrypted output was produced.

### Influence without reselection

Loss counts a cycle only when every assignment uses the removed panel. The last two columns are exploratory **lower** tails in the 99,999 M series and the exact run-reversal series, respectively. U ignores edge direction but still requires three different panels.

| Omit | Free sites / edges removed | Lost | T left | U left | M mean T left | M lower | Reversal lower |
|---|---:|---:|---:|---:|---:|---:|---:|
| E1 | 49 / 47 | 2 | 13 | 60 | 18.24 | .11775 | .182861 |
| W1 | 23 / 20 | 4 | 11 | 85 | 24.10 | .00144 | .001465 |
| E2 | 33 / 30 | 2 | 13 | 76 | 20.90 | .03724 | .030029 |
| W2 | 77 / 76 | 12 | 3 | 42 | 14.71 | .00012 | .003967 |
| E3 | 84 / 82 | 5 | 10 | 61 | 15.64 | .08015 | .024475 |
| W3 | 99 / 98 | 10 | 5 | 49 | 13.16 | .00740 | .000824 |
| E4 | 43 / 41 | 5 | 10 | 72 | 18.27 | .02152 | .008789 |
| W4 | 19 / 16 | 2 | 13 | 89 | 25.26 | .00389 | .003296 |
| E5 | 21 / 19 | 2 | 13 | 87 | 23.65 | .00886 | .004333 |

Removing W2 gives 11/99,999 M draws at or below 3 (Holm nine .00108). It also leaves just 42 unordered opportunities. On the fixed-contact orbit the smallest tail comes from removing W3, 216/262144. Searching either tail over ten settings including no deletion gives 1408/262144 = .0053711 by exact reranking. Removing E1 leaves a lower-tail fraction of .183 on this orbit, so the finding is not stable under every omission.

### Why the direction looks unusual (Follow-ups 1–4)

Five of the original 999 M draws were at or below 15. That observation prompted the following diagnostics. All subsequent tails address an unplanned deficit. The independent lower calibration gave 21/24 calls for minima and 2/24 for negatives.

| Shuffle | Mean T | Lower T | Mean F | Lower F | Mean U | Lower U | Lower 4T−U |
|---|---:|---:|---:|---:|---:|---:|---:|
| M | 28.688 | .00231 | 25.380 | .01672 | 103.059 | .44210 | .00081 |
| Within runs | 28.533 | .00266 | 25.399 | .01690 | 102.855 | .45254 | .00078 |
| Keep run endpoints | 28.034 | .00276 | 24.936 | .01912 | 101.394 | .50894 | .00090 |
| Preserve equality patterns | 28.665 | .00232 | 25.352 | .01738 | 104.400 | .38676 | .00116 |

The Eyes have U=101 and 4T−U=−41. The reference mean of this contrast is +11.69 under M. Multiple assignments make the simple fair-direction expectation inexact. Across the 101 triples there are 121 distinct site choices, 17 cyclic and 104 transitive. All 101 can close in either direction under suitable reversals, with no requirement that those reversals work simultaneously. The 19-test Holm values for T are .03465 in each row, for the direction contrast .01482–.01856. See the wider correction below.

All 18 nonsingleton runs can reverse independently without seam doubles. Each orbit state is equally likely conditional on the runs up to reversal. Direct bit tables and a Gray-order replay agreed at each state. T ranges 14–40 with mean 27.4375, F averages 22.96875. Exact upper numerators are 262092 and 260992 out of 262144 (both Holm two 1), lower numerators 344 and 3152. Whole-panel signs give 6 ties at the minimum of 15, maximum 37, exact lower 6/512. Single-panel reversals in natural order give 26,15,25,19,24,26,17,16,20.

Within a run, random local pairings with distinguished endpoints generate uniform connected trails after rejecting disconnected components. Each actual trail has the same product of factorials of parallel-edge multiplicities in labelled realizations. Ordered endpoints gave 68/49999 draws T≤15, randomized endpoints 49/49999. Holm four gives .004 for the two trail tests and individual-run signs, .01172 for panel signs. The strongest single-panel change was W3, .0159 raw and .1431 after nine. These conditional comparisons all reuse the same observed directions.

### Is the shortfall specific to crossing panels? (Follow-ups 5–8, 14)

Ignoring panels gives **P=44** cycles against 68.048 on average, with 181/299999 at or below 44 (plus-one .000607). Every observed cycle has a unique panel count, even when it admits several assignments. The table gives minimum and maximum panel counts, with M means from the full pool series.

| Min–max | 1–1 | 1–2 | 1–3 | 2–2 | 2–3 | 3–3 |
|---|---:|---:|---:|---:|---:|---:|
| Eyes | 8 | 0 | 0 | 21 | 0 | 15 |
| M mean | 6.57 | 1.19 | 0.06 | 31.63 | 3.23 | 25.37 |

- With U fixed at 101, 9/11975 had T≤15. Given 18 reciprocal unordered pairs, 76/30258 did. Given both 18 reciprocal pairs and 412 ordered types, 12/1942 did. Respective plus-one p values .000835, .00254, .00669. Of H=83 single-realization unordered triples, S=11 closed. For 4S−H=−39 the lower p is .00440.
- Fixing repeated site relationships ties the 18 direction bits into six components since two occurrences of the same unordered edge must flip together. Direct enumeration and components agreed. This gives just 64 legal states, 4 tied at the minimum (p=.0625). In the initial P=44 subsample just 7/66 had T≤15 (.1194 with the correction). Both of these tails adjust to .125 within the seven-test family. The other five adjust to .00425–.02008.
- The larger sample retained 1,511 of 6,000,000 at P=44. Mean T 18.790, with 236 at or below 15, lower p=.15675 (Holm two .31349). Mean F 16.034, 666 at or below 15, p=.44114 (adjusted .44114). Wilson 95% intervals for the simulated conditional rates are [.13876,.17536] and [.41592,.46592]. Mean counts in the six columns above are 4.14, 0.97, 0.07, 20.10, 2.68 and 16.03. The independent incoming–outgoing neighbor trace found exactly the same 1,511 IDs among all six million seeds and agreed on every retained cycle breakdown.

**Exact check with all duplicate directions fixed.** Keep endpoints and each run's unordered multiset fixed. On contacts of global multiplicity one, reversing a subset preserves degrees exactly when its incoming and outgoing counts balance at each rank. Connectivity of the underlying graph is unchanged, so the resulting directed graph admits an Euler trail with those endpoints. Enumerating by eliminating vertices gave exactly the same subsets as removing arcs outside strong components, taking binary sums of undirected fundamental cycles and testing balance. The largest binary basis had dimension 20. Across runs 3,330 individual orientations gave 11,079,936,000 joint choices.

A uniform legal word does not generally induce a uniform orientation. For terminal rank b, let A be the number of directed spanning trees toward b, d the outgoing counts, m the directed multiplicities. Each nonterminal vertex needs its final departure on a tree toward b to avoid prematurely cutting off a component. Ordering the other departures freely then traverses all edges. Dividing by the labellings of parallel arcs gives the number of vertex sequences

```
A × product_v (d_v − 1 + [v=b])! / product_xy m_xy!
```

The singleton convention is one. The tree count comes from the out-Laplacian minor deleting b. A transposed modular calculation checked all minors with prime products above the product of nonterminal outdegrees, an upper bound from independent choices of final exits. Direct path enumeration checked the 32 orientations on runs of length ≤32, with separate tiny brute-force controls in weights.json. The path sampler gave 35/49999 T≤15 (.00072). Its analytic mean, summing probabilities for triangles with independently variable sides in distinct panels, agrees with the exact distribution.

Only 70 directed cross-panel cycles are possible under these constraints. Four are fixed present, (25,63,60), (1,25,35), (1,25,63), (2,66,62). The other 66 vary. The joint calculation tracked surviving oriented cycles after each run and accumulated completed P,T values. Peak 914,328 states. T also matched under a second elimination order. Separately, cartesian reconstructed the union graph and intersected survival sets over 4,134,758,400 combinations. This works because only contacts occurring once can change direction. Multiple supports never change, so the eligibility of a surviving directed cycle is fixed. All **955** nonempty cells matched, total mass 499244297153162618004172052417740800 legal packets.

| Exact pinned comparison | Observed | Mean | Lower fraction | Holm three |
|---|---:|---:|---:|---:|
| T | 15 | 27.234 | .000521 | .00156 |
| P | 44 | 56.863 | .007996 | .01599 |
| T given P=44 | 15 | 19.518 | .020349 | .02035 |

These conditionings address different questions. Pinning the observed unordered graph retains information about panel membership that a pooled count alone loses.

### Timing and short blocks (Follow-ups 9–11)

Permuting aligned free columns together gave mean T 27.35 and lower .0047. Within constant exposure intervals the figures were 27.67 and .0037. With adjacent pairs of columns moved intact they were 20.67 and .06665. The corresponding pooled tails were .0021, .0014 and .06925. The first four comparisons stay below .015 after Holm six. Both paired tails adjust to .1333. At most 38 proposals were needed per component in these arms.

| Control | Changed edge sites | Lost ordered contacts | Intact cyclic triples | Mean T | Lower T |
|---|---:|---:|---:|---:|---:|
| Aligned pairs, local phase | 226.3 | 112.9 | 0 | 20.69 | .0696 |
| Aligned pairs, even | 207.8 | 100.6 | 3 | 20.42 | .0696 |
| Aligned pairs, odd | 162.6 | 80.9 | 0 | 16.45 | .3865 |
| Independent pairs, even | 404.5 | 188.2 | 4 | 28.05 | .0012 |
| Independent pairs, odd | 401.1 | 191.9 | 0 | 22.45 | .0513 |
| Single-column exchanges, offset 0 | 161.3 | 159.9 | — | 25.98 | .0127 |
| Single-column exchanges, offset 2 | 96.0 | 96.0 | — | 20.60 | .0506 |

A contact moved intact can change two site readings while retaining its direction. Offset 2 approximates aligned-even contact loss. Offset 0 overshoots aligned loss. In the 100–119 loss bin, T≤15 occurred in 297/4039 local, 198/4380 even, 396/664 odd, 40/796 offset 0 and 68/2662 offset 2. At 180–199 losses the independent phases gave 11/9699 and 488/9525. These are descriptive bins. Only independent even survives Holm seven (.0084).

Actual all-even and all-odd counts were 4 and 0, with 18 and 10 unordered opportunities. The 17 site witnesses use 0/1/2/3 odd starts in 4/7/6/0 cases. Direct two-sided phase contrasts give .18612 and .41485 under M and .32192 and .44521 on the 292 reversal states with T=15. Minimum adjusted .74448. The difference between the two shuffle tails does not establish a parity effect.

### How large a planted effect is detectable? (Follow-up 12)

All 128 paired cases reached every requested dose, at most 1,068 proposals through dose 24. A new placement uses 12 untouched free cells. An intact planted triangle can already have been counted before a swap, and other triangles can be lost. The achieved number of placements therefore differs from the gain in T.

| Placed | Mean T cyclic / transitive | Mean U cyclic / transitive | Calls cyclic / transitive out of 128 |
|---:|---:|---:|---:|
| 0 | 29.17 / 29.17 | 103.23 / 103.23 | 7 / 7 |
| 1 | 29.97 / 28.98 | 104.53 / 104.59 | 11 / 8 |
| 4 | 31.91 / 28.61 | 106.45 / 106.35 | 19 / 9 |
| 8 | 35.09 / 28.35 | 109.89 / 110.38 | 34 / 2 |
| 12 | 38.64 / 28.70 | 113.63 / 113.35 | 77 / 6 |
| 16 | 42.59 / 29.10 | 115.63 / 116.10 | 108 / 5 |
| 20 | 46.18 / 28.13 | 118.16 / 118.00 | 123 / 1 |
| 24 | 49.53 / 28.72 | 122.23 / 121.23 | 127 / 2 |

The first **tested** dose to meet both descriptive benchmarks is 16. At that dose mean paired T difference is 13.49 (SD 5.68). A few planted cycles can go undetected. The matched transitive control is a constructed alternative and can still produce incidental cycles.


### Full menu and conditional panel influence (Follow-ups 13, 16)

In menu.json, only four of 128 tests survive the joint correction. All four describe **three remaining cycles when W2 is omitted**, with the same ranks, directions and masks. These are repeated analyses of the same observation. M, name permutations, within-run shuffles and fixed-endpoint shuffles gave adjusted fractions .01536, .02540, .03024 and .03250. The next comparison was the exact pinned T deficit at .06458. The full-panel M shortage adjusted to .24024.

The conditional check retained 2,634 of 1,999,999 fresh M packets at T=15. Representative enumeration agreed on all draws. The table shows how many cycles disappear when omitting each panel, plus the conditional probability of losing at least the observed number. Intervals are Wilson 95% for the raw simulation fraction. The last column uses the complete orbit conditional on T=15.

| Panel | Actual loss | M mean loss | M plus-one | Raw interval | Sign fraction |
|---|---:|---:|---:|---:|---:|
| E1 | 2 | 5.42 | .9875 | .9825–.9911 | 292/292 |
| W1 | 4 | 2.42 | .2080 | .1926–.2236 | 128/292 |
| E2 | 2 | 4.04 | .9408 | .9311–.9492 | 292/292 |
| W2 | 12 | 7.32 | .0171 | .0125–.0223 | 24/292 |
| E3 | 5 | 6.86 | .8896 | .8770–.9010 | 260/292 |
| W3 | 10 | 8.04 | .2300 | .2140–.2461 | 24/292 |
| E4 | 5 | 5.43 | .6748 | .6565–.6923 | 284/292 |
| W4 | 2 | 1.77 | .5491 | .5299–.5679 | 240/292 |
| E5 | 2 | 2.67 | .7742 | .7577–.7897 | 236/292 |

The three surviving cycles without W2 are (5,36,75), (13,81,15) and (20,40,51). Only 44 M matches lost at least 12 on removing W2. Correcting for nine panels gives .1537, or .7397 under the sign conditioning. The same four **unconditional** W2 omissions remain below .05 with 137 and 146 tests. Their final adjusted values for M, name, run and endpoint shuffles are .01752, .02900, .03456, .03718. No other comparison clears .05. Thus the eight-panel count is worth recording, but the data give weaker support for a special role for W2 once the overall low count is fixed.

## Limits

The calibrated prediction concerned **more** cycles on all nine panels. It failed. Every deficit, omission tail and conditioning on the low count was explored after seeing the direction. Holm here accounts for the recorded comparisons within this item. It cannot cover the decision to investigate this observation across the research queue. Repeated nulls on the same nine panels provide no independent replication. The conditional experiments hold different features fixed and need not agree. M is a model of order given observed counts, masks and legal seams. Its alternatives are not a population of Noita encoders. This result excludes no cipher family. There was no fitted recovery, plaintext selection, gate or unmasking.

The screen stopped before an hour because both requested counters, every control, the full reversal and pinned distributions, the rare conditional samples and the panel-selection checks were complete. Further cuts on these same exposed edges would add selection without fresh evidence.

## Next

No further Eye scan proposed. If independent synthetic encoder predictions become available, compare their predeclared joint (P,T) distribution and all nine deletion counts against M on 1,000 packets per source (roughly 10 minutes for the graph comparisons, plus generation). That would test a mechanism for the shortage without choosing a panel afterward.

WORK_SUMMARY id=W597 verdict=NOTHING readable=no gate=none eye_data=yes minutes=41
