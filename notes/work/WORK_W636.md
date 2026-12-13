# W636 — Find the shortest local successor wheels (Codex worker, GPT-6, 2026-12-13 22:30:17–23:00:20 UTC)

## Result

One slot per distinct neighbor fails for **37 of 83 signs in bodies and 36 in payloads**, even with independent starts.
The shortest wheels need 925 slots for 843 distinct transitions in bodies and 918 for 842 in payloads.
Pairwise conflicts force each of the 82 and 76 extra slots individually. Sign 5 alone needs seven copies of follower 49.
Two failures survive removal of shared openings and copied passages. Shuffles preserving transition counts show comparable total excesses.
This closes the stated one-slot rule. A repeated-slot wheel can reproduce the observations, but it does not yield plaintext.

## Test as fixed before running

Frozen before opening the Eye sequences. Batch 30 E, natural panel order E1,W1,E2,W2,E3,W3,E4,W4,E5. Use W426/run.py load_eyes with corpus.py on derived messages.json and trigrams.csv, independently regroup physical digits, drop raw index 0 and use sorted body ranks. Two frames, entire bodies and payloads (remove body 0). No transition across a boundary. [W100](WORK_W100.md) examined a given pool partition with omissions and [W426](WORK_W426.md) completed transition graphs without exit order. Targeted ledger/map checks found a broken-rotor idea (868-S3) and hidden-wheel-degree-review, no identical minimum calculation.

For each of 83 sources form nine successor lists in exit order. Require one directed circular word shared across panels per source, advancing one slot on each exit with independent initial offsets per source and panel. Search every length from union support to exit count until feasible, anchoring a longest list at 0, checking wrap conflicts immediately. Empty support costs zero. Save a shortest witness and replay as a walk. Separately decide each tried length by modular incompatibility between phases, and check one-slot feasibility by whether consecutive followers force disjoint paths extendible to a single cycle or already one spanning cycle. For common zero starts require prefix compatibility, then shortest period of the longest list. Sum minimum lengths minus support sizes. Any positive excess kills one-slot in that frame. Zero means feasibility alone. No plaintext search.

Controls before interpretation: compare literal word enumeration on all unordered triples of binary lists length 0–3 and ternary length 0–2, including common start. Generate 24 nine-panel walks of published lengths starting at 66, with distinct non-self neighbors per wheel (sizes 2,3,5,8 cyclically), random phases except common zero every third packet. Both frames must pass independent phases on observed support (unobserved slots may be deleted), common-start body plants must also pass common zero. Run 99 N packets, independent uniform payload permutations per panel with rejection for adjacent equality including the head join. Count one-slot decisions in both frames by both routes, no statistical inference. Use Python Random with big-endian SHA256(W636|arm|replicate), zero-based, arms plant and N. This is the named deterministic family test, not a directional structural scan. Disagreement or cap leaves affected results unresolved.

### Follow-up 1 — independent minima, directions and locally missing slots

Freeze after the primary totals. Compute shortest lengths by maximum cyclic overlap on noncontained lists, with a special single-list period check. Check against exhaustive literal words on the same tiny cases and against every Eye minimum. Give every panel its own direction independently for every sign, a relaxation of whole-panel reversal. Minimize again over all orientations modulo simultaneous reversal and verify the flexible one-slot decision by independent adjacency constraints. Also allow unused distinct neighbors at no cost in the one-slot decision to distinguish premature closed cycles from contradictory arrows. Record smallest panel subsets already forcing a failure at full support, and largest jointly compatible panel subsets across all sources (using their own observed support, plus the version permitting unused neighbors). No new statistical claim. Any residual failure excludes that relaxation, a fit is just compatibility.

### Follow-up 2 — separate transition counts from order

Keep the same two menus and 99 N, and add 99 Euler controls per frame (arm Euler0 or Euler1), drawing each panel via lag4_isomorph_precision.EulerSampler in panel order. Preserve endpoints and every directed edge multiplicity of the frame. Compute complete minimum totals by overlap and check one-slot decisions by graph. Compare descriptive ranges, no significance calls. At fixed per-panel follower multisets, one-slot implies each panel uses each neighbor either floor(m/d) or ceil(m/d) times for list length m and support d. Count sources violating this test even with arbitrary reorder. For the others decide exactly if the extra-count subsets can all be circular intervals, ignoring global walk consistency. Cross-check by independent permutation or subset-state search. For actual order also lower-bound the multiplicity of each neighbor by the maximum of one, distinct next and distinct previous followers in local lists. Compare summed bounds to true minima to isolate higher-order costs. Recheck all statistics independently where used for conclusions.

### Follow-up 3 — price of phase resets

Keep one direction. Allow a fresh arbitrary phase between consecutive exits of the same source in the same panel, charging one reset per broken link. For every budget from zero through first one-slot feasibility, minimize total extra slots. Enumerate break locations per source, split lists there, solve by cyclic overlap and combine source curves by minimum-sum convolution. The distinct predecessor/successor lower bound may prune ties or worse. Replay improving witnesses by phase placement. Independently check the zero-extra endpoint by maximum retained weight of forced consecutive pairs on a single spanning cycle. Validate the entire curve on tiny triples by enumerating circular words with a minimum segmentation for each list. No inference or plaintext search. A positive residual excludes only the corresponding budget.

### Follow-up 4 — simultaneous resets

A shared restart might explain many local exceptions at once. A cut just before body cell j may independently rephase every wheel at that position, retaining the transition into j. Remove local links whose two exit positions straddle the cut. For unit-step, one-slot wheels find minimum total panel-specific cuts and minimum synchronized cuts (same body offsets across all panels). Test physical row-pair boundaries as a supplied reset schedule. Encode incompatible arrow pairs and proper cycles as clauses requiring some spanning cut. Solve by exact hitting set and independently certify via disjoint clauses or a separate exhaustive search on remaining constraints. Check against direct enumeration on tiny walks, replay witnesses on all panels. A nonzero residual kills only the corresponding schedule. Use up to 5 minutes per optimization, leaving bounds only on a cap.

### Follow-up 5 — regularity and controls for synchronized cuts

For each frame count all minimum synchronized schedules on body offsets trim+1 through the last possible nonterminal exit (134), and their intersection. Compare every equally spaced schedule of periods 1–135 and all residues in that domain, including empty schedules. Report fewest effective cuts and longest feasible period. Replay periodic decisions by direct split and graph as well as clauses, and minimum schedule counts by independent enumeration or inclusion-exclusion. For 99 N and the same 99 Euler per frame compare synchronized minimum and periodic minimum, purely descriptive. Check physical boundaries by independently rebuilding the source lists within each row pair while retaining its outgoing transition. Feasibility does not establish a generator. No inferential test.

### Follow-up 6 — check opening sensitivity of the schedule comparison

Few synchronized resets worked in bodies compared with unconditioned Euler controls, but unconditioned Euler destroys the common opening. Check 999 packets each under (i) Euler trails starting at cell 23 with [0,24) fixed (arm E24), preserving all transitions in both frames, and (ii) M holding [0,24) and both legs of all 18 Batch 30 atlas pairs, shuffling remaining cells per panel with rejection of doubles (arm M). Score the same two whole-frame schedule minima including the full regular menu in each, and count local one-slot failures. Compare descriptive frequencies only, as this follow-up was prompted by inspected controls and fits use all exits. No directional statistic on free spans, no SIGNAL or p-value. Verify selected schedules by direct replay.

### Follow-up 7 — ambiguity of the shortest wheels

Count all distinct shortest directed words modulo rotation per source, with phase multiplicities for nonempty lists. For lengths above the longest list, enumerate optimal cyclic orders of the distinct inclusion-maximal lists and deduplicate words. Otherwise a longest list fixes the cycle. Check independently by enumerating every compatible start on the shortest length for those maximal lists and comparing word sets. Validate by brute words on the same tiny triples. Report how many sources have a forced wheel, how many nonempty source-panel lists have a forced next follower over all optimal phases and orders, and whether duplicate symbols and multiplicities are determined. These continuations are logical consequences under the minimum-length assumption only, with no validation or predictive claim. Cap each implementation at 600 seconds per frame, otherwise report only finished comparisons.

### Follow-up 8 — forced duplicates at any length

All shortest words agree in their multiplicities. Test whether this is forced even without minimizing length. For every source and follower, use all corresponding occurrences as vertices. Two cannot use a single slot if some common relative position has different values, or if they are in the same list less than d apart, where d is observed support. Find maximum pairwise incompatible sets and minimum proper coloring sizes. If these meet witness multiplicities, they certify individual lower bounds at all lengths. If short, strengthen by exhaustively checking group partitions into compatible slots: merge each same-slot class at aligned centers, propagate equality at every shared offset through merged lists, reject label conflicts and proper cycles that omit required support. Replay lower certificates from exit coordinates and upper certificates from the shortest words. Any remaining gap stays unresolved. Validate against literal words on tiny triples. No statistical claim.

### Follow-up 9 — different fixed step sizes

Keep one slot per observed neighbor. For each sign allow a different constant stride in each panel, first all units modulo support, then all residues including zero. A panel must read an arithmetic progression of positions. Enumerate phase and stride for lists length at least three, extending an injective placement, then complete shorter lists (check repeats). Independently solve the all-different second-difference congruences by assigning positions directly with propagation. Exhaust tiny triples against all permutations and progressions. Save legal words, phases and strides and replay positives, isolate single-list failures even when unused distinct slots are permitted. A sign that repeats a follower at two consecutive local exits and also uses another follower in the same list excludes every constant stride at every support size. No key fit, no statistical inference.

### Follow-up 10 — remove copied material

To separate the wheel result from the previously known repeated material, keep body cells from 24 onward, first all such cells and then only intact free runs outside both legs of all 18 atlas pairs (M mask). Keep only exits with both ends in a run. Rephase independently at each run, so no adjacency is inferred across a gap. Compute the same exact support and length totals by placement and overlap, verify with context cliques and modular constraints, and give concrete obstructions. Check both observed-only support and all unused distinct slots for one-slot feasibility. These deterministic relaxations do not test statistical enrichment.

### Follow-up 11 — can minimum length predict a withheld exit?

For each nonempty list with at least two followers remove its last follower, one list at a time. Retain the other eight lists unchanged. Count a previously unseen target separately (no way to predict it from the training inventory). Otherwise test every retained neighbor as the next exit, retaining those that do not increase training minimum. A unique candidate matching the removed follower is a forced correct reconstruction, a multiple set containing it is ambiguous, and exclusion is a miss. Independently enumerate all training-minimum circular assemblies and all phases to reproduce candidate sets. Use the same rule with the published 24 planted walks as a sanity control: whenever the target remains in support it must be feasible on these plants. This is retrospective local reconstruction with other lists supplied, not a blind test, language score or literal decoder. No inference.

### Follow-up 12 — repeated-slot positive controls

The original 24 plants all had distinct slots. Check 24 more packets with known duplicates, again both frames and full published lengths. Twelve saturated cases alternate hub 66 and a non-hub follower. Use 3 through 14 distinct followers, repeating the first 2 through 7 times total in a single run and all others once. Since every panel traverses the primitive hub word at least twice, require exact length, exact multiplicity and exact hub order modulo rotation. Twelve sparse cases use all sources, 3, 5 or 8 distinct non-self neighbors per source, one extra slot repeating the first at a uniformly selected insertion gap, and independent phases. Require minima no greater than the supplied lengths, measure how often duplicate slots are provable and how often the full supplied length is needed, and independently compare one-slot decisions by graph and lengths by overlap. Use arms saturated and sparse with indices 0–11. These are controls of the certificate's sensitivity, with no cipher recovery or gate claim.

### Follow-up 13 — carry phases between panels

Remove independent offsets without forcing a common zero. Carry the cursor for each source to the next panel at its next unused exit, still omitting every terminal visit and never adding an edge across panels. Compare natural order to the best single shared linear ordering among all 9! permutations. Per source, the required length is the shortest period of the concatenation of its exit lists, allowing a partial last wrap. Sum these lengths, counting every tie. Independently recompute by longest proper prefix/suffix overlap versus direct wrap checks, replay first minimizing order and natural order by walk. This only tests a deterministic phase rule, with no inference. A greater minimum than the independent-start total proves that carry alone cannot realize that total.

## What was run

From the repository root, `python3 -B scripts/work/W636/reproduce.py` runs the [scripts](../../scripts/work/W636/) in two single-process sequences and rebuilds the [28 compact receipts](../../results/work/W636/). Use Python 3.9.6 with assertions enabled. To check the main result without any search, run `python3 -B scripts/work/W636/verify.py`. It reads only the trigram CSV, `body.json`, `payload.json` and `cliques{0,1}.json`. Frame 0 is body and frame 1 payload. Arrays use zero-based natural panel order and source ranks. Coordinates in the certificates are body cells of the **source** of an exit, including in payload mode.

The physical reconstruction agreed for 3,108 digits, 1,036 triangles including frames and 1,027 body labels. The body inventory is already 0–82, so identity is the sorted rank map. Plant wheels are sampled in rank order, then phases in panel and rank order. N samples without replacement from the original payload on each rejection attempt. The atlas mask follows W622. All later randomized arms use the same SHA256 seed convention with their named arms and zero-based replicate indices.

The final replay took 225.22 seconds wall time and reproduced all 28 files byte for byte (456,475 bytes combined). Individual elapsed seconds, with two processes at most, were as follows.

| Scripts in execution order within each group | Seconds |
|---|---|
| run636, overlap, counts, resets, schedule | 27.20, 13.92, 51.18, 3.79, 3.03 |
| regular, ambiguity, cliques, stride, free | 34.04, 32.72, 2.24, 2.32, 0.68 |
| withhold, duplicates, verify, audit | 32.43, 6.76, 0.15, 14.75 |
| matched, carry (parallel to the preceding sequence) | 75.46, 135.01 |

The primary search uses wheels.py. The independent physical checks reuse W426/run.py and scripts/corpus.py. Euler draws reuse scripts/lag4_isomorph_precision.py. All runs completed under the stated limits after the development corrections below.

Development checks caught a zero-period bug for nonempty words before the Eye run, a tuple versus substring check in the tiny segmentation oracle and a negative-budget base case in the schedule checker. The installed Python is `python3` and lacks `int.bit_count`, so the schedule code counts binary ones. An inefficient stride search and its diagnostic were stopped and replaced with forward filtering under the same constraints. A cleanup dropped the Counter import needed for the opening-preserving control. The combined replay stopped there, the import was restored, and the full sequence was restarted. A byte comparison found unstable ordering of the count keys in the two ambiguity files. Sorting these keys changed no parsed values in either file. Only completed checks are credited.

## Results

### Exact certificate

| Frame | Exits | Distinct directed edges | Minimum slots | Extra slots | Signs needing copies | Lengths tested | Signs failing common start |
|---|---:|---:|---:|---:|---:|---:|---:|
| Body | 1,018 | 843 | 925 | **82** | 37 | 165 | 83 |
| Payload | 1,009 | 842 | 918 | **76** | 36 | 159 | 83 |

The entire difference comes from source 66. Its body wheel costs 17 slots for 11 neighbors. Removing the initial 66→5 edges gives 10 for 10. For common starts, 82 body sources already disagree at their first exit and 66 disagrees at the second. All 83 disagree at the first payload exit. No length can fix a disagreement at the same local index.

**A short proof of both totals.** Two visits to one slot see the same follower at every common relative exit index, including backward. Also two exits in one list fewer than the support size apart cannot use the same slot. For each source and follower, the certificate lists a set of visits that are pairwise incompatible by these tests. They require that many separate copies. The stored words use exactly those counts and reproduce every exit from the given phases. Summing is exact because each sign has its own independent wheel and phases. Even permitting extra unobserved neighbors cannot remove these lower bounds.

For example, the seven exits 5→49 occur at body cell 1 in W2, E3, W3, E4, W4 and E5, and at cell 35 in E5. Their next one or two local followers start with 43, 36, 38, (47,11), (47,37), (47,49) and 23 respectively. No two can share a slot. The whole wheel for 5 needs 25 slots for 16 neighbors.

| Copies forced per source–follower pair | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Body pairs | 787 | 41 | 10 | 2 | 1 | 1 | 1 |
| Payload pairs | 788 | 40 | 10 | 2 | 1 | 0 | 1 |

The main solver tries phases against a partial word. Its independent check forbids a relative phase equal to the difference of two local indices carrying distinct labels, modulo candidate length. At support length equal labels must also coincide. These pairwise tests suffice because every slot then has at most one required value. For the one-slot graph test, each consecutive pair of followers forces a directed arrow. Two outputs, two inputs, or a proper cycle make a single cycle impossible. Otherwise concatenate disjoint paths and isolated vertices, or use the existing spanning cycle. The first detected conflicts split into 27 forks, 8 merges and 2 proper cycles for bodies, and 26, 8 and 2 for payloads. Types depend on check order.

### Controls and order

The exhaustive oracle checked 680 binary and 455 ternary triples, 15,928 length/start decisions. All 24 distinct-slot walks passed both frames, including all eight required zero-start bodies. All 12 saturated repeated-slot controls recovered the hub order and multiplicities in both frames. In sparse duplicate plants 963 source wheels were observed per frame. Only 488 and 484 were provably duplicated, and only 364 and 359 needed their entire planted lengths. Sparse observations can substantially understate wheel size.

All 99 N packets failed in each frame, with 2,582 and 2,508 failed sign decisions out of 8,217 each. The two 99-packet comparisons below give minimum / median / maximum. All 83 sources were checked in both frames on every packet. N changes the number of distinct transitions. Euler preserves each panel’s entire directed edge multiset and endpoints.

| Frame | Control | Failing signs | Distinct edges | Minimum slots | Extra |
|---|---|---|---|---|---|
| Body | N | 19 / 26 / 34 | 915 / 938 / 952 | 961 / 976 / 988 | 27 / 39 / 55 |
| Body | Euler | 32 / 36 / 40 | 843 | 909 / 922 / 933 | 66 / 79 / 90 |
| Payload | N | 18 / 26 / 33 | 908 / 930 / 944 | 951 / 966 / 981 | 26 / 37 / 54 |
| Payload | Euler | 31 / 35 / 39 | 842 | 905 / 915 / 928 | 63 / 73 / 86 |

At fixed counts, nine signs in each frame violate the floor/ceiling condition. Another 11 and 10 fail the circular interval condition. Cutting at a chosen neighbor and complementing sets that contain it gives ordinary intervals. A partial order must keep extending any started but unfinished interval. A second search explicitly placed the blocks on a ring for negatives, and positive words were replayed against the multisets. Thus at least 20 and 19 failures persist even under arbitrary reordering, before requiring a single coherent walk. Counting distinct immediate predecessor and successor constraints alone gives 911 and 904 slots. Longer contexts and within-list distances supply the missing 14 in each frame.

### How much freedom is left?

For an independent length calculation, first try all periods up to the longest list length, which fixes the cycle up to rotation. Above that length discard contained lists and duplicate lists. In any feasible circle, choose one occurrence of each remaining list. Their starts and ends have the same cyclic order since none contains another. Each start distance is at least the preceding list length less the largest suffix/prefix overlap. Conversely, placing starts at these minimum distances is consistent. Each added interval agrees with the previous one throughout their intersection and extends its end, so the construction works on the infinite periodic lift too. A subset dynamic program minimizes the sum around a tour. At a minimum every distance must be tight, so enumerating minimizing tours suffices for all words. Direct modular placements of maximal lists gave exactly the same sets.

* Only source 27 has a unique shortest cycle, two singleton observations 39 and 12. Source 44 has 40,320 optimal words. The products of the per-source word counts have base-two logarithms 556.75 and 554.43, or 569.66 and 567.34 including phases on nonempty lists. Each minimum word is primitive, since a shorter period would suffice. These are counts of representations, not information about a key.
* Among 555 nonempty lists per frame, 52 and 47 have one possible next follower over every minimum solution. For the last-exit reconstruction, the table below separates unknown inventory from failures of order. All eight forced hits in each frame are in E1 or W1, and every full list in those hits already occurs as a prefix in another panel. The planted one-slot controls had zero misses on retained support, with 6,353 and 6,276 forced correct answers.

| Frame | Lists with ≥2 exits | Target absent from training support | Target excluded despite support | Included ambiguously | Forced correct |
|---|---:|---:|---:|---:|---:|
| Body | 307 | 247 | 22 | 30 | 8 |
| Payload | 300 | 244 | 21 | 27 | 8 |

### Reversal, steps and trimming

For a reversible one-slot circle of size above two, local walks cannot immediately backtrack or stay put. Undirected degree must be at most two with no proper cycle. These conditions suffice by joining paths. At size two only alternation is required, at size one all followers coincide. This check agreed with 1,379 and 1,125 orientation trials after removing simultaneous reversal symmetry. The independent audit checked both orientations too.

| Allowed movement | Body signs failing | Payload signs failing | Extra slots at minimum, body / payload |
|---|---:|---:|---|
| Forward | 37 | 36 | 82 / 76 |
| Per-panel and per-sign reversal | 26 | 25 | 45 / 42 |
| Any coprime constant stride per panel and sign | 15 | 15 | One-slot decision only |
| Any constant stride, including zero | 10 | 10 | One-slot decision only |

The last row fails on 5, 13, 21, 29, 54, 58, 60, 62, 78 and 81. Even changing the support size cannot rescue source 58 in E3, whose followers are 9,56,56,18, or 78 in E4 with 26,26,19. Equal consecutive followers require a zero stride with unique slots, contradicting the different follower. Independent checking enforced distinct positions, zero second differences modulo support and coprimality where required.

At full support, 9 forward failures have single-panel witnesses in each frame and 28 / 27 need two panels. With reversal the minimum witness sizes 1, 2, 3 occur 9, 12, 5 times for bodies and 9, 11, 5 for payloads. Of all 511 nonempty subsets tested on their own support, six singletons pass (E1,W1,E2,W2,W3,W4). No body pair passes forward. E2 plus W3 passes forward in payloads and with reversal in either frame. No larger set passes. Allowing extra unused distinct neighbors never repairs a conflict, since deleting unvisited slots preserves the used consecutive steps.

Trimming [0,24) leaves 802 exits, 738 distinct edges, 758 slots and 16 failures. Removing both legs of all 18 copied cores as well leaves 448 cells in 19 runs, 429 exits, 412 edges and 414 slots. Both remaining contradictions are checkable by hand.

* W2 source 34 at body cells 25 and 53 exits to 25 twice in succession. W1 cell 100 requires neighbor 18 too.
* W2 source 62 at 34,55,59,65 exits to 13,18,64,13. This closes a three-cycle. W1 cell 88 requires neighbor 2 outside it.

### How many resets would repair the one-slot rule?

There are 463 and 454 links between consecutive exits from the same source within a panel. With free choice of a new phase per broken link, the minimum is **69 and 64 resets** respectively. The independent check maximized the weight of compatible arrows, where weight counts occurrences and proper cycles are forbidden. For intermediate budgets, 24,623 and 23,152 cut sets with positive claimed excess and all 2,756 and 2,248 directed orientation assignments were independently lower-bounded by context conflicts. The saved words attain these bounds. The table shows selected points of the exact combined curves in `resets{0,1}.json`.

| Local resets allowed | 0 | 1 | 5 | 10 | 20 | 40 | 60 | 64 | 69 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Body extra slots | 82 | 78 | 70 | 60 | 49 | 29 | 9 | 5 | 0 |
| Payload extra slots | 76 | 72 | 64 | 54 | 44 | 24 | 4 | 0 | 0 |

A simultaneous cut restarts all local phases independently. It preserves the transition into the cut. For each contradictory pair of arrows or proper cycle, at least one of the corresponding time intervals between exits must be cut. Hitting every such clause is sufficient by the path criterion. Minimum hitting sets were checked by separate include/exclude search and direct walk constraints, plus 2,048 tiny packet/schedule comparisons.

* Panel-specific cuts cost **13 total** in either frame. Synchronized offsets cost **four distinct times** applied everywhere, e.g. 15,35,46,83 in body coordinates. This compares different cost units. Inclusion-exclusion and a direct subset recurrence both find 3,832 minimum synchronized schedules per frame, with empty intersection. Native row-pair boundaries leave 2,54,60 incompatible.
* Among 9,180 period/residue choices per frame, 60 pass, using at least six cuts. The seven six-cut settings use period 20, 21 or 22 with residue 15 or 16, or period 23 with residue 15. No larger period works. Coincident schedules were replayed once per distinct set (4,624 and 4,556).
* The control counts below show why the low cost relative to unconditioned Euler trails is fragile. Preserving the first 24 cells changes the comparison substantially. All control packets were scored over the full choices for both minima.

| Packets | At most four synchronized cuts, body / payload | At most six regular cuts, body / payload |
|---|---:|---:|
| N, 99 | 50 / 59 | 39 / 41 |
| Euler, 99 per frame | 1 / 4 | 0 / 6 |
| Euler preserving opening, 999 | 231 / 231 | 176 / 176 |
| M, 999 | 621 / 621 | 348 / 348 |

### Phase carry

Carrying the exit cursor through the natural order needs one slot for every exit, 1,018 and 1,009 slots. No source wraps even once at its own minimum in that order. Both totals are the largest seen and are attained by 48,530 of 362,880 orders. The best common order needs 990 and 982 slots, still 65 and 64 above the independent-start minima. Exactly two orders per frame attain the best cost. The first is E1,E4,E3,W2,W4,W3,E2,E5,W1 in both. The carry calculation compared direct suffix/prefix equality with the prefix function for every distinct projected order and replayed the natural and first minimizing walks using modular indexing.

## Limits

The original one-slot rule fails deterministically. The tests allow completely free starting offsets and count only observed exits. A wheel with arbitrary repeated slots can always concatenate the lists. The fitted length alone gives no independent evidence of a generator. These are descriptive controls on already examined data, with no calibrated statistical claim. No plaintext was produced or called readable, no unknown cipher key was fitted and no recovery gate was run.

## Next

No further W636 search is needed. The witnesses and equal lower bounds settle all lengths, the ambiguity calculation exhausts all shortest orders, and the strongest tested relaxations have explicit counterexamples or replayable schedules. More shuffles cannot alter the deterministic verdict. Choosing a mechanism for phase resets or inferring hidden inputs would require a separate hypothesis.

WORK_SUMMARY id=W636 verdict=NOTHING readable=no gate=none eye_data=yes minutes=30
