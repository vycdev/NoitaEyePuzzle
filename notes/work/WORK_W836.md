# W836 — Do first visits alone rule out memory on printed cards? (Codex worker, GPT-6, 2026-12-15 06:02:17–2026-12-15 06:59:44 UTC)

## Result

Both searches rule out **18 of the 24 settings** using only first visits, even when later visits can choose any ordinary row.
Six D9 settings remain unknown. Only one search finished for IDs 6 and 7 with d. Both searches timed out for IDs 12 and 13 under both rules.
Across all 24 settings, any alphabet formed by putting up to **12 distinct letters** first in any order and leaving the rest in ordinary order fails.
That includes all eight W709 keywords. No text was recovered. Other first-use rules and tables remain open.

## Test as fixed before running

Tier 1, W836 only, batches 46–47 and 58. All nine panels have been seen. The searches of notes/IDEAS.md and data/research-map.json for W756, W790, W821, printed cards or glyphs, SD ranks and first visits with rows found no other matching screen. [W756](WORK_W756.md) gives the fork screen. [W790](WORK_W790.md) uses the clock throughout. [W821 Follow-up 2](WORK_W821.md) asked this **same** first-use question but lacked a paired decision in all 24 cases, even for 7 with zero and 39 with d where one route finished. The new tests use records of compatible partial permutations on short runs, and an independent Boolean encoding across full histories.

Rebuild E1 W1 E2 W2 E3 W3 E4 W4 E5 from the base-five digits in data/derived/trigrams.csv and compare with data/derived/messages.json. Replay results/work/W671/deck.json from identity with s=234899046, p=2147483647. Before each draw set s=16807s mod p and take R(n) nearest to (n−1)s/p. Exchange i with R(i+1) descending to 1. Check slots 74..82 against c0, c1,c2=66,5 and the 24/20 body starts. Take B and continuation together at 9 draws (D9,1465118639), 82 (D,278659395) and 83 including R(1) (D,1914101305). Reset per panel at raw c1 and separately c3, keeping prior fields external. SD rank y is the index after deleting the preceding printed glyph from a fresh B, using B[0] initially at c1 or the retained c2 at c3. A barred read fails.

Reproduce W756's 48 split records by inverse table and physical emission. Use its Q (81 descending exchanges on fresh 0..81 per row, direct or inverted), columns C(j)=j or floor(82j/A), and d[t]=R(A) after all A+1 rows, consuming d[0]. A=30 for decisions, alphabet A–Z ÅÄÖ space. Require y=Q[r][C(j)]. Test the twelve surviving FI30 IDs 6,7,12,13,20,21,22,23,38,39,46,47 with k always zero or always d[t], starting with both for 6. One reset row 0..30 and one permutation π of 0..29 cover all panels. At t>0 require r=(π(previous letter)+k[t]) mod 30 if the preceding printed card is new as a predecessor since reset. Otherwise allow any row 0..29. Equal full body histories still use the same row, including at the first differing print. Keep every emission including terminals. Verify inputs against W821's relaxed hashes.

Route A builds the prefix tree, drops only incoming row equations at releases and enumerates partial injections over runs of up to four constrained transitions, sharing the boundary row and requiring every child at a fork. Filter by images, inverse images, common rows and matching, branch on a smallest remaining domain and reuse checked conflicts. Route B independently imposes exactly one Boolean row choice per history, one entry per letter and per image, and both directions of the transition. Exhaustion by both checks is required for a negative. Verify any anonymous witness in memory by recursive physical replay, with no text or key recorded. A pass establishes feasibility only. NOTHING requires 24 paired negatives. A cap, discrepancy or incomplete check leaves that scope UNKNOWN. No fitted recovery, gate, readable trial, significance or holdout claim.

Controls first. Use Python Random streams labelled by 836 and arm. Exhaust tiny tables and packets against direct enumeration, including releases, shared histories and partial settings. Make 48 Finnish nine-panel practice packets, four per ID, with long gaps, repeated cards across resets and a release at a fork. Verify the true paths and compare both decisions with supplied entries and on reduced packets. Require separately possible runs that are impossible together. Use both whole Kalevala texts from data/reference_texts (pg5186 EN27 and pg7000 FI30), NFC uppercase and nonalphabet runs collapsed to one space, trimmed. For X₄ the relaxation makes no unique prediction. Use two legal completions, continuing the first rule and choosing an independent deterministic row per repeated history. Expect quick returns for the former after the next shared letter, and possible later separation for the latter. Cycle corresponding EN27 and FI30 tables, eight W709 keyed orders, and both first rules. Change each of 1–4 consecutive letters after 20 common letters in 64-letter passages, 2,000 pairs per language and length. Measure the first start of four equal glyphs from the first difference, censored at 40.

Repeat the twelve-ID decisions on eight common uniform relabellings of c1 onward and eight common uniform permutations of B slots 0..73 keeping the stream unchanged. Recompute each packet's filters. Report first conflicts, aliases, coverage and caps descriptively. Per route allow at most five million branches per setting, 1,800 CPU seconds on Eyes and 600 on comparisons. Reserve 1,740 and 465 decision seconds respectively for the main and shuffled grids, dividing remaining time over remaining settings after direct failures. Use at most two heavy processes. Only this note, scripts/work/W836/, results/work/W836/ and generated/work_W836/ are writable.

### Implementation choices before the matched comparisons

As in W790, count one branching point when choosing among alternatives. Report search calls as well, including failed calls. The 5,000,000 cap applies separately to each setting and route. Search in ID order with zero before d. Use the same twelve IDs on comparisons, recomputing the split and barred-read filters. Within a route, share remaining CPU time equally over remaining settings in packet order (relabellings 0–7 then deck heads 0–7, or the one Eye packet). Never recycle time to a prior cap. Log the number of completed alternatives of the first branch for progress only.

Development used synthetic packets, including swapping two supplied images on selected practice cases to exercise pruning. A planted case caught an extra row for a terminal leaf in the first record implementation. Remove that leaf after testing the parent emission. The initial unrestricted practice through c26 capped on p6_0 at one second in the first Boolean build. Keep that diagnostic UNKNOWN. For the required reduced checks, use through c11 unrestricted and through c26 with 15 entries, plus full with 20 entries and full with the true reset and all 30 entries. Neither fewer panels nor shorter prefixes give credit for the unrestricted full decision. First check against explicit enumeration and all practice paths again in the final builds. No Eye result or shuffled decision used to choose the native implementations.

### Follow-up 1 — How much of the alphabet can stay in order?

Fixed during shuffled comparisons, before the Eye decisions. A smaller family may admit a checked bound even when the unrestricted searches cap. Test the same twelve IDs, both rules, all resets and the same releases. Allow any ordered seven distinct FI30 letters at the front followed by the remaining letters in ordinary order. This includes every shorter keyword by padding the front with successive unused letters. The 30×29×…×24 = 10,260,432,000 orders have 2,035,800 front sets. Relax each set further by letting each occurrence of a front letter choose any of the first seven images independently. Every remaining letter still takes its assigned image in the sorted suffix. No shared permutation is inferred from a pass.

Check set families by fixing front membership from opposite ends. Overestimate the possible images or preimages for each unsettled letter, propagating allowed rows on the first-use forest, with local window contradictions permitted before checking the whole tree. Stop on a relaxed witness. Require two complete negatives to rule out this subfamily in a setting. A relaxation pass or cap gives no exclusion. Test against small enumerations and fresh seven-letter front sets on Finnish practice packets first. Use the same shuffled comparisons and direct filters. Count this as a separate subfamily with at most 5 million branches per setting per route. Allow at most 25 CPU seconds per route on Eyes and 30 on shuffled comparisons, shared among remaining cases. No change to the main verdict criterion.

### Follow-up 2 — Where does the ordered-suffix contradiction stop?

Fixed after both checks excluded a seven-letter front everywhere. W709's eight orders have 5,5,5,6,8,7,9,9 distinct keyword letters. Nine therefore covers them all. Measure a bound on the front length needed for the **relaxation**, independently per setting. The relaxation is monotone. From any feasible front, moving the first remaining suffix letter into the front preserves every previously allowed choice. Use the same two set decisions for K=8,9,…,16, stopping at the first relaxed pass by either method, cap or disagreement. Require two negatives at each step for a stronger exclusion. No inference that a feasible front has a single consistent ordering. In particular a relaxation pass can coexist with a complete negative in the original problem.

Run new tiny all-set enumerations including K near A and verify true Finnish fronts with K=9,12,16 first. Check all returned fronts by physical recursion. Use the same matched comparisons with up to 26 additional CPU seconds per route. On Eyes use the smaller of 240 seconds and the remainder after main search and the seven-letter test with 45 seconds reserved within 1,800 per route. Share remaining CPU allowance between remaining settings, including all steps for a setting. Keep the cumulative five million branching points per setting and direction for the ordered-suffix tests including seven. Do not retry earlier caps.

### Follow-up 3 — Can the first locally feasible front use a single order?

Fixed after the main decisions and Follow-up 2. At the six unresolved settings, take the **first** locally feasible front size on Eyes. The triples (ID, rule, size) are (6,d,12), (7,d,12), (12,zero,12), (12,d,12), (13,zero,12), (13,d,13). Previously each occurrence in a front could choose its own image. Require a single bijection inside that front as well. This is a new bounded subfamily decision. Never extend either full search or treat this as resolving an unrestricted cap.

Enumerate **all** locally feasible front sets up to the cap, passing each sorted tail to Records for ascending sets or Boolean for descending sets. Require exact agreement on the set lists for a paired exclusion, besides two complete negatives. Keep the lists in memory, recording only counts and commitments. Verify any full witness physically in memory. Compare with direct enumeration on tiny alphabets and with Finnish plants whose true front comes first in each direction. Apply the same six sizes to the 16 shuffled comparisons after the same filters. Allow 30 more CPU seconds per route on comparisons and 300 on Eyes, divided over remaining settings. Charge both set branching and inner decisions to the remaining cumulative five million branching points per setting per ordered-suffix route. A cap, incomplete check or disagreement leaves that scope UNKNOWN.

### Follow-up 4 — What breaks the locally possible front sets?

Fixed after the two complete set lists agreed in Follow-up 3. There were no branches inside the exact tail-supplied decisions. Replay the six ascending lists once with the same cap accounting and check their commitments. For each surviving front set take the row options at each history under the locally varying front images. For any transition whose parent must use one letter, intersect that letter's allowed images across such transitions. Separately, when the child requires a single image, intersect its possible preimages. An empty intersection proves an immediate contradiction from common images or common inverse images respectively. Also check perfect matching under both classes of restrictions together. Use **one** round only. Check the row and intersection calculations by a second tree traversal in actual printing coordinates. Verify on the true front sets of the 24 seven-letter practice packets, where all restrictions must retain the true mapping. This is a proof audit on the already enumerated lists only, with no change to any decision. Allow 60 CPU seconds for replay and diagnostics. Do not retain any order, decoded letter or front list.

### Follow-up 5 — Could a solver accept separate rows at one released fork?

Fixed after the proof audit. The original impossible joins were at reset. Move that obstruction to a shared released row and require both halves to work with the very same permutation and reset. For each of 24 ID/rule settings construct a legal prefix printing three distinct cards, then alternate the last two, then print the first card again at t=74. Use the resulting release at t=75. At this fork print two fresh cards via the same letter in two different rows. Require a common legal row for the two ranks in the isolated split screen. Force one identical ordinary row on both sides at t=76 with up to four final emissions per side. In any shared row the distinct ranks require distinct letters, so the two first-use transitions cannot both lead to that one row. Construct a positive counterpart with the same prefix and fork ranks, choosing a single shared row and forcing the two genuinely different next rows. Verify physically. Require both unrestricted programs to accept both separate halves and the positive counterpart and to reject the joint negative. Use at most 5 CPU seconds per route on these extra practice checks. This changes no Eye decision.

## What was run

Python 3.9.6 with bytecode writes disabled and C++17 at -O3, using at most two heavy processes. From the repository root run

```sh
w=scripts/work/W836
python3 -B "$w/build.py"
python3 -B "$w/edits.py"
python3 -B "$w/controls.py" practice
python3 -B "$w/controls.py" tiny
python3 -B "$w/decide.py" null
python3 -B "$w/decide.py" eyes
python3 -B "$w/build.py" suffix recount
python3 -B "$w/suffix.py" tests
python3 -B "$w/suffix.py" null
python3 -B "$w/suffix.py" eyes
python3 -B "$w/ladder.py" tests
python3 -B "$w/ladder.py" null
python3 -B "$w/ladder.py" eyes
python3 -B "$w/exact.py" build
python3 -B "$w/exact.py" tests
python3 -B "$w/exact.py" null
python3 -B "$w/exact.py" eyes
python3 -B "$w/forced.py"
python3 -B "$w/late.py"
python3 -B "$w/audit.py"
python3 -B "$w/summary.py"
```

All result paths below are under results/work/W836/. In common.py the W821 imports redirect file writes into W836 before loading. Reuse W821 core, run, practice, tiny and relax, W790 inputs, controls and common.h, and the W756, W720 and W721 public helpers. W821 forest, W790 rows and segments supply the precedent for cutting incoming links, using row-minus-digit coordinates and propagating in both directions. The W836 decisions are separate implementations. Python Random seeds are slash-separated, starting with 836. The next fields are body or head and index 0..7, plant and ID and draw 0..3, partial and tag, mixed, edit or free and language and length, suffix or release and ID and rule, ladder and K and ID and rule, or exact and direction and ID_rule. Body permutations apply to all 83 labels from c1, including the predecessor retained for c3. Head permutations reorder the same slots in D and D9.

The commands give the final reproduction order. The seven-letter tests ran while the second main decision was still finishing. The first seven-letter control run stopped when saving mixed numeric and text field names. Converting the field names to strings and rerunning the controls fixed that before any seven-letter comparisons. The later cumulative budget option defaults to the original limit. The main source hashes in `null_run.json` and `eyes_run.json` agree. CPU caps are checked periodically in the native decision code. Results near the limits may change on another machine.

| Decision CPU seconds | Records or ascending | Boolean or descending |
|---|---:|---:|
| Main Eyes | 909.243 | 1,193.796 |
| Seven-letter Eyes | 0.081 | 0.106 |
| Longer local fronts | 15.558 | 11.144 |
| Single order at first feasible size | 6.902 | 12.378 |
| Replay of front lists | 6.713 | — |
| All Eye decisions and front replay | 938.497 | 1,217.425 |
| Main shuffled | 464.999 | 464.999 |
| Shuffled with all front tests included | 509.166 | 515.826 |

These totals cover the decision grids. Development, compilation, practice, input preparation, checks and writing are separate. The reverse recount used 0.382 CPU seconds and the Python forced-row audit 4.047. Final tiny and Finnish practice decisions together used under three seconds per main route. The 28 JSON receipts total 482,413 bytes, with a largest file of 134,246 bytes. See `summary.json` for the source hashes, combined counts and decision times, and `audit.json` for the independent input checks. Temporary input copies, builds and development files were removed after verification. No installation, external source, private input, historical answer or fitted Eye recovery was used.

### Why the tests apply

SD gives the same tree of histories whether grouped by ranks or printed cards, since the initial deleted card is common and each subsequent step is invertible given the predecessor. W836 groups by the whole history before a print, including the empty history. Each possible row must emit **all** the ranks observed there. A repeated card removes the corresponding link into the next history. It cannot remove a required rank or give two different rows to the same history.

**Records.** Cut at forks and every four links along longer runs. On a constrained link the parent row gives the letter x and the stored child value u is its printing row minus k, modulo 30. Each record enumerates rows and checks x→u against a partial injection. A repeated x must give the same u. Each unused letter can still take any unused image. Project the records onto each row and each possible permutation entry, intersect at shared rows, then discard the long lists. During search a binding removes rows with no supporting record. A domain of up to five possible bindings uses the union of their projections. These projections can retain incompatible combinations. The search therefore enforces the original individual links again, following fixed images and inverse images and checking every outgoing branch. Small row domains get an additional support test in both directions. When greedy matching fails, augmenting paths decide whether the remaining letters can take distinct images. A cached conflict must specify bindings whose projections have empty intersection at a single layer. Contextual deletions are excluded from that cache. Branch on a smallest active image, preimage or exposed row domain. When those finish, expose remaining runs by smallest row domain.

**Boolean.** Intern entire prefixes directly. Use one Boolean per legal row of a history, with exactly one true, and a Boolean P[x,u] for each permutation entry, with exactly one true in each row and column. The code stores groups as bit masks. For a transition let H(x) be the disjunction of parent rows yielding x. Assert P[x,u] implies that H(x) and child choice u have the same truth value. Hence the selected parent and child must agree through P in both directions. Unit groups restrict P, with simultaneous obligations intersected across all panels. A disjunction with at most four possible P entries removes any row contradicted by all of them. Further passes check unsettled rows against positive P entries and surviving possibilities for each active letter and image. Branch over live group members. Both methods check isolated emissions, omit unused terminal successors and allow arbitrary completion of unused entries. A successful order is checked by recursion over common histories using physical deletion lists. The Python check tries all ordinary rows at a release and requires every child of a split to work.

## Results

### The 24 Eye decisions

The 1,036 glyphs, three continuation states and both opening lengths agree. All fields of W756's 48 split records reproduce. First impossible splits were raw c3 in 2 settings, c6 in 14, c10 in 4, c21 in 14 and c25 in 2. The remaining twelve IDs have no isolated split contradiction. The 24 input descriptions are distinct, including the row tables, ranks and per-panel digits with releases. Independent reconstruction from CSV digits, column motion through transpositions and physical SD lists matched the hashes of both W821 relaxed inputs.

At c1 there are 1,027 observations and 463 releases before merging equal histories. At c3 there are 1,009 and 446. The merged geometry below counts histories with at least one print, including the reset. A history without an incident constraint still has to permit every print. The last column counts runs of length one through four **links** after cuts.

| Reset | Histories | With links | Constrained links | Runs by length |
|---|---:|---:|---:|---|
| c1 | 910 | 648 | 458 | 111, 47, 23, 46 |
| c3 | 908 | 662 | 469 | 113, 45, 26, 47 |

The independent reverse count in `recount.cpp` required equal letters precisely at pairs of equal images. It reproduced every segment-length histogram and every setting's record total, **108,004,181** records overall. The two full decision grids used 145,448,132 and 105,872,350 search calls and 48,665,770 and 38,882,980 branching points. The `extra` fields count 2,059,532 exact conflict reuses in Records and 104,573,855 unit choices in Boolean.

Each cell below gives Records and Boolean branching points. Plain numbers mean two exhaustive negatives. A dagger marks the individual route that **timed out**, leaving that whole cell UNKNOWN. No case hit the branch cap. The last column gives the first locally feasible front length in Follow-up 2, zero then d. This column does not test a single consistent order.

| ID | Deck, rows, columns, reset | Zero | d | First local K |
|---|---|---:|---:|---:|
| 6 | D9, direct, spread, c1 | 927,554 / 681,176 | 2,648,639 / 2,084,466† | 11, 12 |
| 7 | D9, direct, spread, c3 | 596,209 / 531,933 | 2,741,658 / 1,955,699† | 11, 12 |
| 12 | D9, inverse, ordinary, c1 | 3,849,646† / 2,156,971† | 3,771,929† / 2,378,365† | 12, 12 |
| 13 | D9, inverse, ordinary, c3 | 4,852,582† / 2,873,380† | 4,730,552† / 2,853,326† | 12, 13 |
| 20 | D, direct, ordinary, c1 | 1,495,240 / 786,171 | 3,467,469 / 1,868,834 | 13, 13 |
| 21 | D, direct, ordinary, c3 | 808,750 / 542,106 | 1,700,409 / 1,195,909 | 12, 14 |
| 22 | D, direct, spread, c1 | 1,247,315 / 785,618 | 2,740,645 / 2,475,333 | 13, 13 |
| 23 | D, direct, spread, c3 | 1,284,291 / 958,962 | 2,624,792 / 2,451,467 | 14, 14 |
| 38 | D + R(1), direct, spread, c1 | 1,642,018 / 1,675,294 | 2,306,232 / 4,522,416 | 13, 13 |
| 39 | D + R(1), direct, spread, c3 | 924,964 / 890,974 | 504,454 / 510,052 | 14, 12 |
| 46 | D + R(1), inverse, spread, c1 | 716,985 / 999,050 | 1,607,558 / 1,820,792 | 13, 12 |
| 47 | D + R(1), inverse, spread, c3 | 508,811 / 814,149 | 967,068 / 1,070,537 | 13, 12 |

Both W821 single-route negatives are confirmed. In particular ID 6 closes under zero and remains unresolved under d. In `eyes_records.json` and `eyes_boolean.json`, suffixes `_0` and `_1` denote zero and d. The first branch had two alternatives in the six unresolved cases. In order 6/d, 7/d, 12/zero, 12/d, 13/zero and 13/d, Records finished 2, 2, 0, 1, 1, 1 alternatives and Boolean finished 1, 0, 0, 1, 0, 0. Branch order can differ between methods. These counts give no estimate of the fraction of all permutations rejected. A full-packet contradiction need not identify a first impossible column.

### Comparisons

Each row starts with eight shuffled packets × twelve IDs. The first five numeric columns count ID settings before the two rules. Each remaining ID goes through both rules. Four barred settings and 98 split failures remove 204 of 384 decisions directly. The 376 non-barred descriptions are distinct. All comparisons use their own ranks, forks and releases.

| Change | Barred | c6 | c10 | c21 | c25 | Decisions left | Both reject | Records only | Both cap |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Body labels | 2 | 24 | 2 | 19 | 8 | 82 | 4 | 5 | 73 |
| Deck head | 2 | 21 | 0 | 8 | 16 | 98 | 7 | 3 | 88 |

There was no full witness. Comparison time per surviving decision was much shorter, so comparing rejection rates would confound compute with content. No significance inference.

### Practice results

Both routes match all 156,090 exact decisions in `tiny.json`. These include 216 two-letter, three-rank tables times every four-print rank string and both rules (19,776 feasible of 34,992), all pairs of length-five strings and both rules on one table (25,837 of 118,098), and 3,000 varied three- to five-letter packets with prefixes and partial assignments (618 feasible). Direct enumeration tries each admissible permutation and reset, then recursively tries released rows. The pair and mixed sets include 1,512 and 1,025 released forks. Both zero allowances returned CAP.

In `practice.json` every Finnish plant uses W756 lengths adjusted to frame and W821's imposed splits at raw c3,6,10,21,25. Draw a uniform permutation and cycle the two rules twice. Repeat the passage draw until a fork has a released row, taking 1–5 draws. Each packet has 447–516 releases including 26–46 gaps of at least 70 clocks and 80–83 cards used afresh after a panel reset. The true paths regenerate physically. Both decisions accept all 48 each with the true entries and reset, with 20 entries, through c26 with 15 entries, and through c11 unrestricted. Both accept all 48 separate halves and reject all 24 joins. The two first ranks require distinct letters in any common reset row. The next emissions on each side force the same row with the same offset, demanding equal images.

### Paired edits

In `edits.json` each of 2,000 pairs per row uses a 64-letter passage with the first change at index 20. Cycle eight keyed orders × twelve corresponding tables × two first rules, last index fastest. Use the extra reset row. After first visits, either continue the same rule or choose a uniform ordinary row once per repeated full history, sharing the choices between both versions. The first changed letter always changes the print. The table gives median X₄ and number returning within four, then the number in the second completion that returned before the limit and later differed again.

| Language | Changes | Continue median | ≤4 | Free median | ≤4 | Differ again |
|---|---:|---:|---:|---:|---:|---:|
| EN | 1 | 2 | 2,000 | 10 | 574 | 1,477 |
| EN | 2 | 3 | 1,997 | 12 | 458 | 1,379 |
| EN | 3 | 4 | 1,323 | 16 | 212 | 1,294 |
| EN | 4 | 5 | 24 | 19 | 15 | 1,209 |
| FI | 1 | 2 | 2,000 | 11 | 539 | 1,366 |
| FI | 2 | 3 | 1,995 | 13 | 406 | 1,378 |
| FI | 3 | 4 | 1,358 | 17 | 245 | 1,262 |
| FI | 4 | 5 | 21 | 21 | 13 | 1,193 |

With continuation there were no later separations after a return. The letter index and preceding card then agree and the remaining letters are shared. Release can break that agreement. Neither completion is assumed on the Eyes.

### Follow-ups 1 and 2 — Ordered suffix

Write S for the K letters moved to the front. For x outside S its forced image is x plus the number of members of S greater than x. For x in S allow any image 0 through K−1 at every use. Releasing a row still cuts just its incoming constraint. Under these local choices a tree can be checked bottom-up by keeping the rows that can reach some legal child row on **each** outgoing link. Components can be combined independently once S is fixed.

The ascending route fixes the smallest members of S first. If h members remain to be chosen, an unsettled letter x kept in the suffix can move at most h places to the right. It must also come after the already fixed retained letters. Use this interval together with the possible front images. Check necessary paths, then the joint tree at a complete set. The descending route fixes the largest members of S first. The j-th remaining retained letter, numbered from zero, must have index between j and j+h. Propagate possible preimages using physical row numbers and the inverse offsets. A failed interval test excludes all completions of that partial set. This permits checking the family without listing each permutation. Every locally successful set is verified in memory by a separate traversal of the printing rows and physical deletion lists.

Both seven-letter checks reject all 24 Eye and 180 nontrivial shuffled decisions. In the 135 paired Eye steps after seven, both methods first pass at K=11 in two settings, 12 in nine, 13 in nine and 14 in four. They agree on all earlier negatives. These are minima for the local relaxation only. In 745 paired comparison steps, 17 settings ended with two local passes and four with rejection through 16. The other 159 stopped on at least one cap, including ten with a single local pass. See `suffix_*.json` and `ladder_*.json`.

The two local tests matched direct enumeration in 3,600 checks at K=0..5 across the two rounds. Both found and replayed all 24 seven-letter practice cases. At K=9,12,16 the true random sets all replayed in 72 practice cases. A further 144 checks put the true front first in the relevant enumeration direction. All succeeded at K branching points and capped at K−1.

### Follow-ups 3 and 4 — What a common order adds

For each locally possible front, supply just the forced tail to the two original solvers. Every completion maps the front letters bijectively to the front images. A shorter front can be padded to this size without changing the order. The exact enumeration at the first possible K in each unresolved case therefore also covers all smaller sizes.

| ID | Offset | K | Possible front sets before consistency | After consistency |
|---|---|---:|---:|---:|
| 6 | d | 12 | 2 | 0 |
| 7 | d | 12 | 1 | 0 |
| 12 | zero | 12 | 94 | 0 |
| 12 | d | 12 | 27 | 0 |
| 13 | zero | 12 | 105 | 0 |
| 13 | d | 13 | 13 | 0 |

The complete lists agreed exactly in memory. All **242** failed before another branching choice was needed. This excludes every ordering of up to twelve distinct front letters across all 24 settings, including the eight supplied keywords. There are 30!/18! = 41,430,393,164,160,000 distinct orders in that subfamily. ID 13 with d also excludes a thirteen-letter front. There is no general conclusion for longer or unrelated orders.

On 1,200 further small cases the joint methods matched direct ordered-front enumeration (305 feasible). All twelve fresh full-size endpoint controls passed. Of 96 shuffled decisions at the six corresponding sizes, 53 failed direct filters. Of the 43 remaining, 28 had two complete negatives, seven had only the ascending negative and eight capped twice. See `exact_*.json`.

For the explanation in `forced.json`, filter rows bottom-up under the local relaxation, then restrict each child to the rows reachable from surviving parents. The replay traverses actual card histories and constructs printing maps from Q and C instead of using the rank decoder. Each method gives identical row sets and identical image and preimage intersections. Whenever a link has just one possible parent letter, its child's rows minus k give the only places that letter could go. A child with a single possible image likewise restricts which letters could go there. Across every one of the 242 front sets, **both** a letter's common image set and an image's common preimage set were empty after just one round. The true mappings survived both checks and matching on all 24 seven-letter controls. The largest cumulative numbers of ordered-suffix branching points on one Eye setting, including this replay, were 1,164,919 and 410,561.

### Follow-up 5 — Shared row at a release

All 24 delayed-fork negatives pass the isolated split screen. Both unrestricted methods accept the 48 halves and 24 positive joins and reject all 24 negative joins. The predecessor first printed at t=0 returns at t=74. Its row is free at t=75, yet both arms must use the same one. Each arm prints a new card there, so both t=76 transitions are compulsory. The negative forces two distinct letters to take the same image. All accepted cases regenerated with physical lists. The two routes used 0.055 and 0.003 CPU seconds, with maxima of six and seven branching points per packet. See `late.json`.

## Limits

Only first uses under the specified W756 tables, common reset, matched streams, SD framing and common bijection have been tested. The 18 contradictions cover every later memory rule that retains the common-history and ordinary-row requirements. The two unilateral negatives and four double timeouts give **six UNKNOWN** cases. No order has been found for them. The ordered-suffix bounds narrow them without resolving full feasibility. The release model also permits choices that a particular small memory would never realize. No fitted text, recovery gate, literal panel or readability claim.

## Next

1. For the six unresolved D9 cases, derive a branch proof checker that can consume individual row and matching contradictions without searching the same tree again. Start with the one-sided 6/d and 7/d negatives. Estimated 1–2 hours including fresh proof-producing runs.
2. On IDs 12 and 13, test whether repeatedly removing unsupported letter-image pairs and rechecking the whole first-use forest before branching improves paired coverage. Estimated 1–2 hours with independent tiny enumeration and the same controls.

WORK_SUMMARY id=W836 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=57
