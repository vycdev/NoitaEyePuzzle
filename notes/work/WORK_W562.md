# W562 — Read the four Kolmisilmä titles as a branching formula (Codex worker, GPT-6, 2026-12-12 20:06:30–20:33:19 UTC)

## Result

No four panels share even the 11-cell stem at a common offset 0–24. The longest four-way prefix has eight cells.
Only one title at a time fits. All 89 individual placements in the fixed menu are SYDÄN, whose token sequence has no repeats.
Even allowing arbitrary starts and arbitrary switching between two signs per letter, SILMÄ alone fails in every window.
Unlimited gaps can manufacture four matches, but the tightest needs 83 skipped cells in one panel. 51.52% of shuffled ending tuples fit as tightly or better.
This rules out the stated contiguous template. It supplies no decipherment or evidence for the names.

## Test as fixed before running

Fixed 2026-12-12 20:07:11 UTC. [G2253 F2253-19](../gather/GATHER_2253.md) gives the four display names. [CHECK_2253](../check/CHECK_2253.md) qualifies the inference about game IDs. No engine mechanism is assumed. Searches for Kolmisilm-, apuri, koipi, occurrence parity and branching formula in notes/IDEAS.md and data/research-map.json found no joint four-title test. The ledger’s inverse-pull deck / KOLMISILMÄ entry and [W337](WORK_W337.md) use keywords. [W258](WORK_W258.md) and [W556](WORK_W556.md) use related parity tags on other texts. Here a single repeat pattern must survive across four different phrases.

Batch 27 E only. Verify JSON rows, triangles and values against scripts/corpus.py and CSV. Take ascending ranks on bodies after removing raw 0, skip body 0 (66) for payload. Natural panel order, zero-based indices. At each common payload start 0..24 take KOLMISILMÄN then either no separator or one space (same choice throughout) then APURI, KOIPI, SILMÄ, SYDÄN in that order. Each character including space carries its count of previous appearances within that phrase mod 2. Require identical token iff identical rank over all 4 phrases. No key fit. Group on identical 11-cell strings, keep groups of every size. Compare first-occurrence codes and pair equality matrices. Enumerate ordered distinct panels and independently count cliques with distinct panels and titles. Record maximum simultaneous names over all subsets, earliest failing cell in stem, optional space then ending order, testing titles in listed order within cell. If no group of four reaches endings, say so and localize the obstruction before them.

Full menu 2 × 25 × 9P4 = 151,200 placements. Verify 24 injected legal packets at both edges and interior and 24 forced errors. For each of 999 N1 packets independently shuffle each payload multiset rejecting adjacent repeats including the head join. For 999 text packets shuffle each ending separately in listed order. Repeat the entire menu. Use Python Random with big-endian SHA256 of W562|arm|case, cases from zero, arms plant, N1, text. Compare total four-hits, inclusive plus-one upper tails, Holm .05 over both, requiring both plus a full hit for SIGNAL. Any hit alone is conditional compatibility. Zero closes this finite menu. Discrepancies or control failures give UNCLEAR. No readable text or gate credit from compatibility.

### Follow-up A — independent starts and carried counts

Fixed 2026-12-12 20:08:45 UTC after the primary group screen. Replay all primary assignments including off-group failures from CSV. Give first-failure histograms, split by title on singleton survivors. Then allow every complete payload window, independent starts, and a separate choice of separator for each title. Test both the original tokens and arbitrary starting parity per panel and letter (e.g. unknown preceding text). In the latter, each letter still alternates its two distinct signs and signs for different letters remain disjoint. Since L, M and I each appear twice in the stem, the unordered rank pairs at (2,7), (3,8), (4,6) must agree across all panels. Count how many panels share these triples anywhere and verify by direct pair comparison. For all surviving subsets require local partition equality, cross-title disjointness between letters, at most two signs per letter, and exact parity reuse in the reset variant. Replay by independent character tests, check 24 plants and broken copies. Record maximum simultaneous names, including the two separate original separator choices. Zero four-hits closes the corresponding relaxation. Any hits are diagnostic compatibility only. No new significance claim.

### Follow-up B — arbitrary interleaving

Fixed 2026-12-12 20:10:13 UTC. Allow every phrase to be a subsequence of its own payload, independent starts, unlimited unrelated intervening cells ignored by the parity counters. Retain the joint iff rule. Dropping the optional space is a relaxation of including it, so test the 16 essential cells first. Any solution requires 11 distinct ranks in common order across four panels, each leaving ≥5 cells. Enumerate distinct common stems by earliest subsequence embeddings on all 126 quartets. Check independently by reverse enumeration on truncated tapes. Count quartets and distinct stem sequences per quartet, then screen all 24 title assignments using necessary returns of I, L, M in order after the stem. If returns survive, decide exact existence by testing the remaining joint equalities and inequalities, independently replay any survivors. Check positive gapped plants and impossible controls. Report existential feasibility, no significance test or decoder. If no candidate survives this also excludes any common intervening space. If any survive, separate the spaced version. No fixed algorithm for choosing intervening cells is inferred.

### Follow-up C — cost of any gapped compatibility

Fixed 2026-12-12 20:11:20 UTC after the return filter and before the joint ending test. For any full gapped hits, count stem/order combinations admitting at least one embedding, separately with and without a space. Measure the minimum possible worst per-panel number of skipped cells inside a phrase (last index minus first plus one minus phrase length). Minimize over all embeddings of those combinations, not just the first start. Supply one attaining coordinate witness and verify by direct pair comparison. Cost is descriptive only. No credit for language or significance from choosing arbitrary subsequences.

### Follow-up D — specificity of the arbitrary gaps

Fixed 2026-12-12 20:18:09 UTC after observing the minimax costs. Independently test bounds 82/83 (no space) and 85/86 (space), and replay the attaining coordinates. At bound 83 on **both** arms compare the actual text with the full distribution of independent ending permutations. Collapse private characters to wildcards but enforce that their selected ranks are all different and fresh. There are 20 choices for the ordered positions of I and P in APURI, 30 for both I cells in order and P in KOIPI, 120 for SILMÄ, 20 for S and Ä in SYDÄN. Thus 1,440,000 equiprobable joint equality patterns (each represents 6×2×1×6 distinct spelling tuples). Cover all four-panel placements and skip counts ≤83. Verify on independently checked planted and corrupted examples. Report the exact fraction achieving this cost or better, including ties. This is a retrospective text-specificity diagnostic only. It cannot change the primary verdict. If enumeration is impractical report bounds and label the remainder unknown.

Correction to D before the orbit run. A fixed positive plant gives **two** parameter tuples with the same partition. Simultaneously exchanging the S and Ä columns in both affected endings preserves every equality (their second occurrences have no other anchors). Retain the uniform 1,440,000 indexed cases and verify symmetry. These are 720,000 distinct partitions with multiplicity two. The denominator for uniform spelling tuples is unchanged.

### Follow-up E — can a different occurrence schedule rescue contiguous titles?

Fixed 2026-12-12 20:22:21 UTC. Return to contiguous titles, all starts, independent spaces, four distinct panels. Drop alternation completely. Check the necessary condition that each letter occupies at most two ranks across all titles, even allowing different letters to collide. This covers any switching between two signs, regardless of preceding context. Then require signs disjoint between letters and find the smallest possible worst per-letter inventory, by enumerating compatible four-tuples. Count minimum and all feasible tuples by cap and separator pattern. Include the primary common-start domain separately. No rank naming, fit, decoding, or statistical credit. A rank count above two closes that relaxation. Verify with a different search order and independent cell checks, plus planted and forced cases. Test all subsets for the two-sign maximum if four fail.

### Follow-up F — what makes gaps necessary?

Fixed 2026-12-12 20:24:30 UTC. Independently certify the disjoint-sign result from E with inverted cell postings, counting extendible prefixes of the list of titles and the maximum simultaneous subset. Separately compute the smallest possible largest single skip (cells strictly between consecutive selected cells) for the original joint parity rule in B. This asks whether regular sampling or short interruptions could explain compatibility. Decide both separator arms, even if they differ. Reuse the complete returning-stem list, since a local gap bound cannot add a stem. Verify each optimum with a witness and a second feasibility check one below. Also test whether all four placements can have the same relative pattern of selected stem indices, with no bound on gaps, by intersecting their possible steps. If impossible this rules out a common mask even with free starts. Check gapped planted and broken examples. These are deterministic bounds, no statistical credit.

## What was run

From the repository root, run `sh scripts/work/W562/rerun.sh` and then `python3 -B scripts/work/W562/verify.py`. Python 3.9.6 standard library, C++17 with Clang -O3, sequential. Only the two locally built helpers go under `generated/work_W562/`. JSON receipts are under `results/work/W562/`. In receipts panel indices 0–8 denote E1,W1,E2,W2,E3,W3,E4,W4,E5 and title indices 0–3 denote APURI, KOIPI, SILMÄ, SYDÄN. Indices in all witnesses count from payload 0 = body 1 = raw 2.

- `screen.py` checks physical rows twice (the corpus reader and a separate row weave), all 1,036 triangles against JSON and base-5 CSV, the 1,027 body values, 83-sign inventory, nine heads and 1,018 payload values. It compares codes of first occurrences with cliques of marked windows. Each graph vertex must match its own equality matrix. An edge requires the cross-matrix and different panels and titles. Pair matrices suffice because every equality or inequality concerns at most two windows.
- `replay.py` rereads CSV digits and tries every assignment, even outside literal groups. The group screen and every replayed hit agree. The independent-start extension compares all repeated-letter pair signatures directly and checks the surviving tuples a second way by gathering private letter sequences.
- `gaps.py` enumerates distinct common stem sequences, with all four tails truncated by five before enumeration. For a fixed sign sequence, taking the earliest next occurrence leaves every later continuation available. The reverse search uses latest positions and checks set equality. `join.py` checks the return filter backward. For bounded span, try every first occurrence and retain its earliest possible full stem within the limit. `intervals.py` tests all shared ending anchors and checks distinct available signs in the intervals between them by Hall’s condition. Private cells in an interval can take the selected signs in position order. A separate backward search checks existence. Binary search gives the minimum skip cost for each compatible stem and order.
- `bounds.py` starts instead from each possible last stem cell and takes the latest preceding start. `permutation.py` checks anonymous private cells by augmenting paths. `confirm.py` and `confirm.cpp` regenerate frames from first cells and check all ending permutations by descending through the individual cells. The two complete 1,440,000-byte indicator vectors have identical SHA-256 digests (orbit.json and confirm.json). Intermediate vectors stay in memory.
- `capacity.py` and `capacity.cpp` intersect sets of compatible windows in both title orders, compare counts and tuple fingerprints, and check small Cartesian products. `disjoint.py` independently indexes every window containing each rank and removes windows holding it at any other letter. `jumps.py` compares relative positions and shifted bitsets, then checks bounded jumps by position search and backward suffix reachability. `verify.py` gives short CSV certificates, checks the receipts and compares every cell pair in all four optimum witnesses.

The complete rerun took 321.53 seconds summed over the ten timed stages, excluding compilation and the small final verifier. Stage seconds in receipt order were screen 6.15, replay 5.37, gaps 14.09, exact 112.36, bounds 52.92, orbit 24.41, confirm 100.25, capacity 2.40, disjoint 0.61, jumps 2.97. The two temporary executables were removed after verification.

### Controls and corrections

Seeds are as above. Panel order is natural. In the 24 primary plants, alternate spacing, cycle through starts 0, 24 and a random interior position in pairs, sample ordered panels, shuffle the non-head ranks, fill legal backgrounds and insert the joint pattern. Replace the last I in KOIPI by an unused sign for the negative. All 24 positives gave exactly one assignment and all 24 negatives gave zero. The first forced conflict was ending cell 4 with stem cell 6. N1 retries each full payload permutation until the head join and all adjacencies are legal. Each text case draws four shuffles from a fresh stream, reusing that tuple for both separator choices. No group can be rescued by changing only endings, so control scans discard undersized groups immediately.

Follow-up A uses 24 phase packets (arm `phase`, 12 reset and 12 forced phase differences) and 24 damaged copies. B uses 24 gapped cases (arm `gap`) and fourth panels with only ten distinct signs. The exact join uses 24 more (arm `join`) and isolated broken final I cells. D, E and F reuse the 24 primary plants with targeted corruptions, including a broken shared Ä for D and an inserted cell for F. All final control assertions passed. These checks test compatibility, with no attempt to qualify a recovery method.

During development, two slow unrestricted ending searches were stopped and replaced with interval pruning. A planted pair-matrix check then caught an omitted shared Ä in an intermediate ending implementation. Both final ending searches explicitly require P shared by APURI/KOIPI and S **and Ä** shared by SILMÄ/SYDÄN. An initial control expected one indexed text tuple per injected partition. The twofold symmetry in D explains why it got two. A tuple/list comparison in a jump witness check was corrected. No unfinished attempts receive credit. All reported menus completed from scratch with the original pass rules.

## Results

### Fixed menu

| Simultaneous titles | Ordered placements across both arms | Full hits without space | Full hits with space |
|---|---:|---:|---:|
| 1 | 1,800 | 52 | 37 |
| 2 | 21,600 | 0 | 0 |
| 3 | 100,800 | 0 | 0 |
| 4 | 151,200 | 0 | 0 |

**No four-title assignment reaches an ending.** At each start, take groups of panels sharing the same literal 11 glyphs. Across the 25 starts there are 159 singletons and 22 triples, no pairs or larger groups. The sole quartet reaching eight common cells is E3,E4,W4,E5 at start 0. Its first eight numeric glyphs are `5 49 75 54 2 60 29 40`. At stem cell 8 the values are `78 2 2 2`. Even the three panels showing 2 would reuse the sign at cell 4 for a different token.

| First failing stem cell (zero-based) | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Four titles, per spacing arm | 71,136 | 3,288 | 360 | 360 | 360 | 24 | 24 | 24 | 24 |

For smaller groups the earliest ending failure is **cell 0**. Of 528 three-title assignments inside literal triples per arm, 168 already fail the stem. Without space, 348 fail at ending cell 0 and 12 at cell 1. With space, 72 fail at the separator, 276 at ending cell 0 and 12 at cell 1. A pair can reach ending cell 4. For example, E4/E5 at start 8 without space for APURI/KOIPI fails there because APURI requires the sign from stem cell 4 (rank 59) and gets 18. Full subset histograms and witnesses are in replay.json. No decoder or plaintext was selected.

Every N1 replicate and every shuffled-ending replicate returned zero four-hits. The two inclusive upper-tail p-values and both Holm-adjusted values are 1. This statistic is tied throughout. The exclusion follows from direct contradictions, with no power here to attribute any particular ending by its null rank.

### Contiguous relaxations (A and E)

There are 883 unspaced and 874 spaced windows per title over the full payloads. Of 883 potential starts the three unordered L/M/I pair signatures give 789 groups represented on one panel, eight on two and 26 on three. None occurs on four. Even with arbitrary entry parity there are no pairs of complete distinct titles. The 327 singleton hits consist of one unspaced APURI and 326 SYDÄN.

A shorter proof covers arbitrary two-sign choices. For the complete title ending in SILMÄ, test phrase positions (4,6,12), (2,7,13), (3,8,14) for I,L,M, respectively, shifting each last position by one if spaced. Each triple must contain a repeat. Of 883 unspaced windows, 800 fail all three, 80 fail two and three fail one. Of 874 spaced windows, 785 fail all three and 89 fail two. This contradiction uses only one window at a time and holds under any switching schedule, even with sign collisions between letters.

| Rule per window across all starts | APURI | KOIPI | SILMÄ | SYDÄN |
|---|---:|---:|---:|---:|
| Exact parity partition | 1 | 0 | 0 | 326 |
| At most two signs per letter, collisions allowed | 48 | 1 | 0 | 1,757 |
| Unlimited signs per letter, disjoint | 360 | 381 | 384 | 363 |

With two signs and collisions allowed, only APURI/SYDÄN can pair (14 placements, six under primary offsets and spacing), no triple. With unrestricted disjoint inventories there are 756, 595, 474 and 662 triples for subsets 012, 013, 023 and 123, yet zero four-tuples. Thus there is no feasible minimum cap in the disjoint case. This search covers 4,347,120,747,216 ordered choices before filtering, the sum over distinct ordered panels of the product of their individual window counts. None of these relaxations requires fitting a key.

### Gapped compatibility (B, C, D and F)

In the unbounded search, 16 of 126 quartets share at least one 11-sign distinct subsequence leaving five cells in each panel. There are 88,658 quartet/stem pairs, so 2,127,792 ordered tests. Only E3,E4,W4,E5 survives the stem-to-ending returns. Its 87,942 common stems reduce to 140 distinct stems in 500 combinations of stem and title order, always with SYDÄN on E3. The required returns are I from stem index 4 in APURI, both I signs from 4 and 6 in KOIPI, and I,L,M from 4,2,3 in SILMÄ.

| Full joint test | Compatible stem/order pairs | Minimum worst total skips | Minimum worst consecutive skips |
|---|---:|---:|---:|
| Unspaced | 294 | 83 | 25 |
| Spaced | 78 | 86 | 25 |

The two minima are optimized separately. The total-skip winners put APURI, KOIPI, SILMÄ, SYDÄN on W4, E4, E5, E3. For example, the following unspaced indices give 4, 80, 63 and 83 skipped cells within their respective spans. The replay compared all 2,016 pairs of selected cells.

| Panel | Selected payload indices |
|---|---|
| W4 | 0 1 2 3 5 6 7 8 9 10 13 14 15 16 18 19 |
| E4 | 0 1 2 3 5 6 7 8 9 10 13 22 27 28 87 95 |
| E5 | 0 1 2 3 5 6 7 8 9 10 13 21 28 65 66 78 |
| E3 | 0 1 2 3 5 6 7 15 52 63 90 93 94 95 97 98 |

No returning candidate has the same set of relative stem indices on all four panels, even with separate starts. With at most 24 consecutive skips, even the weaker requirement of returning only the prescribed stem signs fails in all 500 candidates on each arm. The exact witnesses at 25 have APURI, KOIPI, SILMÄ, SYDÄN on W4, E5, E4, E3 (jumps.json). In particular, interleaving by any single common regular stride fails.

At the retrospective total-skip bound of 83, covering all ordered windows and either spacing, **741,912 / 1,440,000 = 51.5217%** of the indexed shuffles pass. This equals 53,417,664 of 103,680,000 distinct spelling tuples. All hits are unspaced. The compulsory return inventory alone reduced the unspaced search to 12 bounded stem/order frames before checking ending order. For the spaced search 14 frames yielded 28 possible tails after a common space. Every indexed decision was checked independently, including simultaneous S/Ä reversal. The large freedom to skip signs admits ordinary scrambled controls. This fraction measures specificity to the text order conditional on these panels and the chosen cost.

## Limits

All nine panels are public calibration data. The fixed screen tests exact spellings, one common chart of token equalities, forward payloads and shared offsets. Each extension varies only the stated constraints. E and the gap tests are separate relaxations. In B–D and F skipped signs do not update occurrence counters. The bounds say nothing about a transformation that changes letter order or changes the sign inventory as it goes. They also leave different names, spellings and grammatical forms open.

The gapped analysis is retrospective and its control holds the panels fixed. It cannot provide a fresh significance claim about the Eyes. No readable output was produced, no unknown key was fitted and no planted recovery gate was run.

## Next

No further W562 run is warranted without an independent placement rule or different source evidence. The full fixed menu, every forward contiguous start, unrestricted interleaving under the original tokens and the complete shuffled-ending control for its best cost have been exhausted. More draws or a new hand-picked gap sequence would add no discriminating evidence. This is why the item closes before the hour.

WORK_SUMMARY id=W562 verdict=NOTHING readable=no gate=none eye_data=yes minutes=27
