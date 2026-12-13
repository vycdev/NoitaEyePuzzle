# W604 — Decide whether two pairs of signs can bracket clauses (Codex worker, GPT-6, 2026-12-13T05:10:49Z–2026-12-13T06:11:37Z UTC)

## Result

No two ranks occur equally often in every payload. Even a single fixed opening and closing pair fails, ruling out all 22,051,440 assignments of two pairs.
All 1,998 shuffles fail too, so this absence is common under both controls.
Giving each mark several dedicated signs still fails if either type has at most six closing signs. Larger sets remain unresolved.
Letting a sign open or close by context yields one compatible grouping, also common in shuffles. Nothing here identifies plaintext.

## Test as fixed before running

Fixed 2026-12-13T05:11:42Z before reading E.
Use only W604 paths. Use W117 screen.read_eyes and scripts/corpus.py on data/derived/messages.json and trigrams.csv, check every physical triangle against CSV, drop raw index zero, rank the remaining alphabet globally ascending from 0, verify head 66 and no doubles, exclude that head from each payload. Natural order E1 W1 E2 W2 E3 W3 E4 W4 E5. No crossing panel boundaries. These public data have prior exposure.

GATHER_2298 (F2298-21) motivates nonletter roles, I2298-3 in notes/IDEAS.md concerns spacing. W563 tests dedicated spaces. Targeted ledger and research-map searches found no identical two-type test. Dyck source coding (1163-CATALAN32) is a different mechanism.

Exhaust 83×82×81×80/2 assignments (type exchange immaterial, orientations matter). All uses of four distinct ranks must be punctuation. Group ordered mates by identical nine-panel count vectors, require nonnegative running balance per panel, ≥3 panels per type, disjoint types jointly covering nine, a correct typed stack ending empty per panel, no match with adjacent endpoints in the original sequence and at least one unlike nesting anywhere. Nonmarks are ordinary content. Report attrition, including disjoint assignments at count equality, and any witnesses. Independently check by recursive descent and a second count test. No survivor excludes just this convention. A survivor is compatibility only. No fitted key, language score or plaintext.

Before interpreting E require agreement on all strings through length seven over the four roles and ordinary content (all other ranks collapse to content), and brute force assignments on small alphabets. Require 24/24 valid planted packets detected and zero accepts on each matched crossed, missing and empty negative arm, with valid joins and no doubles. Use unique background count vectors on plants to prevent alternative assignments. Repeat the whole screen on 999 N (within-panel) and 999 pooled (uniform permutation of 1,018 cells cut at original lengths), conditioned on no doubles including head joins. Seed SHA256 big endian W604|arm|replicate from zero. Report inclusive plus-one upper tails for survivor counts descriptively only. This is a deterministic family decision, with the two explicit W604 nulls, no inferential contrasts or M-window statistic. Failed checks or incomplete enumeration leave affected results UNKNOWN.

### Follow-up 1 — How many panels can share the convention?
Fixed 2026-12-13T05:14:03Z after finding zero matching vectors.
Exhaust all 511 nonempty subsets of whole payloads. Keep every rule, including support ≥3 in the chosen subset, and separately lower the support floor to one. Count assignments by subset size and find all maximum subsets. Replay independently by enumerating the full oriented menu once, computing masks of panels with a valid nonempty parse using either or both types, then counting submasks. Also give a minimum panel certificate for lack of even one equal-vector pair on all 83 ranks (include zero vectors). This tests whether exceptional panels alone could account for the miss, without reinterpreting a subset fit as evidence.

### Follow-up 2 — Several signs for the same mark
Fixed 2026-12-13T05:14:03Z before testing aliases.
Allow each of the four roles its own nonempty disjoint set of up to five ranks, possibly different sizes. Every occurrence has its assigned role. Preserve all original parse and usage rules across nine panels. Group subsets by summed panel vectors, test disjoint equal sums for both orientations and legal per-type Dyck paths with no empty spans, combine viable types. A zero excludes this expansion only. Independently replay group collisions by a separate summation and ordering method, verify the prefix and adjacency conditions by grammar, include planted alias checks. No statistical claim.

### Follow-up 3 — How many punctuation occurrences must lose their role?
Fixed 2026-12-13T05:17:00Z before optimizing exceptions.
Keep four ranks and all nine panels, but permit individual occurrences of the chosen marks to count as ordinary content instead. Charge one per exception. Retain original positions, coverage, support and nesting. Minimize total exceptions over the entire original menu. Count all optimal rank assignments, verify at least one explicit optimum and supply a lower-bound certificate by independent enumeration with per-type pruning. Use interval grammar and a separate subsequence or stack replay. Test against brute force on small packets. This is a deterministic distance to the convention, with no evidentiary credit for a post hoc repair.

### Follow-up 4 — Marks that can open or close
Fixed 2026-12-13T05:19:30Z before testing ambiguous roles.
A quotation mark may serve in both directions. Allow each of two types one or two dedicated ranks, both directions independently at each occurrence, without changing type. Keep support, coverage, original nonempty spans and unlike nesting. Require even per-panel totals per type and try all compatible group pairs. Then relax further to four ranks with no fixed type or direction, testing all four-rank sets for a nonempty noncrossing perfect pairing with nesting and at least ten pairs across all panels. For this last case track whether the pairs can be colored with two types used in three panels each. Compare interval parsing and explicit stack search on small strings and survivors. Any hit is only compatibility. No joining panels.

### Follow-up 5 — Minimum ambiguity of an always-punctuation alphabet
Fixed 2026-12-13T05:20:41Z before inspecting flexible results.
For every compatible four-rank set from the fully flexible parse, assign each rank a fixed nonempty subset of the four possible roles (open A, close A, open B, close B). Keep every occurrence as punctuation. Minimize total permitted roles minus four over all sets and assignments, quotient by swapping A and B. Enumerate roles in increasing cost with a cached typed interval grammar and replay the optimum independently by a stack. Count tied assignments and distinct quartets. A nonzero minimum quantifies dependence on contextual role choice only.

### Follow-up 6 — Does the quotation fit require choosing directions by hand?
Fixed 2026-12-13T05:22:09Z after seeing the fixed-type flexible hit.
For every orientation-flexible fixed-type fit (one or two ranks per type), count all legal direction sequences and give complete witnesses. Test stricter directional rules separately. (i) Alternate opening then closing at successive occurrences of each type in a panel. (ii) Let each rank independently alternate its direction with a fixed starting phase per rank, reset on each panel, exhaust all phases. (iii) Each type has distinct directional ranks but may reverse them independently per panel. (iv) Each rank has a fixed direction, with the fewest individual reversals allowed, first with opposite underlying directions per type and then unrestricted underlying directions. Compare literal direction expansion to stack or interval recurrence. Re-run the fixed-type flexible search and (i)–(iii) on all original N and pooled draws. Report descriptive inclusive upper tails for counts of compatible group pairs only. All variants are retrospective compatibility checks.

### Follow-up 7 — Remove the alias cap
Fixed 2026-12-13T05:23:26Z before unrestricted alias search.
Test arbitrary disjoint sets of opening and closing ranks per type, no size limit. First enumerate one-type assignments. Reject adjacency from opener to closer, require all signed prefixes nonnegative and reverse suffixes nonpositive, including whole panels, plus support ≥3. Branch on fixed membership using upper bounds on these sums, propagating saturated inequalities. Combine surviving types by the full rule. Check small alphabets exhaustively, include planted paths and incompatible negatives. Attempt an independent exhaustive replay by changing the bounds or branching and checking surviving sets by grammar. Budget 1,200 seconds per enumeration including replay separately. If capped, report only verified witnesses or completed bounds. This is a generalization of Follow-up 2, no evidentiary promotion.

### Follow-up 8 — Asymmetric alias bound
Fixed 2026-12-13T05:28:32Z while the uncapped-alphabet searches were still running.
If Follow-up 7 does not finish, test the sharper finite statement that even one type requires at least seven ranks on each side. Enumerate every set of one to six opening ranks, give the closing side all other ranks, and repeat on reversed panels to cover small closing sets. Prune by forbidden adjacency, initial and final occurrences, and available counts. Branch over the remaining closing sets by exact panel count constraints. Recheck by alternative rank order and branching, testing survivors by independent grammar. Use small exhaustive cases. Budget 900 seconds per direction for each of the two runs, mark any capped cell UNKNOWN. This covers asymmetric cases outside the five-per-role search.

### Follow-up 8 — Independent verification plan
Fixed 2026-12-13T06:04:59Z after both reverse runs agreed.
For the completed bound, independently iterate closing subsets directly in physical order without cutting off descendants. Use predecessor, first and last position masks. Enumerate opener sets by a binary include/exclude recursion, pruning by uncovered first-position obligations and remaining count capacity. Compare endpoint survivors by size, equal-count totals and the full witness list. Budget 600 seconds. A timeout is UNKNOWN for this replay.

### Follow-up 9 — Can any witnessed type take a partner?
Fixed 2026-12-13T06:02:26Z after four one-type witnesses in the reordered forward scan.
For every single-type witness found in either direction of Follow-up 8, test extension to a disjoint second type of any size. Every matched first-type interval must have net second-type balance zero to avoid crossings. So must each whole panel. Over the remaining ranks, build these count equations and check whether their matrix has full column rank modulo a prime. Full rank forces all signed memberships to zero. Independently derive equations by assigning each ordinary position to the innermost open interval or panel root and removing child intervals. If deficient, check the nullspace for ternary solutions and replay any feasible second type by the full grammar. Test small nested and crossing controls. This only tests the particular witnesses, and a witness found before a cap does not imply a complete list.

## What was run

Reproduction from the repository root with Python 3.9.6 and Apple clang++, sequentially or at most two processes in parallel. Python uses only the standard library and local W117/corpus imports. The compiler launcher reported an unavailable external xcrun cache, but produced working binaries under generated. No installs.

```sh
export TMPDIR="$PWD/generated/work_W604"
mkdir -p "$TMPDIR" results/work/W604
src=scripts/work/W604
for name in pool subsets aliases free asym closing
do
  clang++ -O3 -std=c++17 "$src/$name.cpp" -o "$TMPDIR/$name"
done
for name in draw run subsets aliases repair replay_repair flexible roles replay_roles quotes
do
  python3 -B "$src/$name.py"
done
python3 -B "$src/free.py" 0
python3 -B "$src/free.py" 1
python3 -B "$src/asym.py" 0
python3 -B "$src/asym.py" 1
python3 -B "$src/closing.py"
python3 -B "$src/extensions.py"
python3 -B "$src/ternary.py"
```

All result paths below are relative to results/work/W604. Input hashes and the generated draws.json size and SHA-256 are in main.json. The first input check misread raw zero as a value and stopped before scoring. The nine first values vary, so I checked that W117 removed exactly raw index 0. Rank 0 inside a payload stays in. The first run of the scorer reached the pooled file while it was still being generated. The completed rerun used identical seeds and rules.

Payload lengths are 97, 101, 116, 100, 135, 122, 117, 118, 112. Each sample uses the big-endian digest described above. Python random.Random drives N and plants. For pool and tiny, feed the eight 32-bit words most significant first to std::seed_seq and mt19937_64. Draw a uniform remaining slot by multiply-high with low-word rejection. Partial Fisher–Yates stops at the first prohibited join or repeat. Starting the next attempt with the same bag in its current order is valid because every order of its distinguishable slots gives the same uniform distribution under new swaps. Every multiset permutation has the same number of slot permutations. Conditioning N panel by panel is equivalent to joint rejection because its constraints factor by panel. Pool restarts the entire packet. It took 545,372,534 attempts for 999 accepted packets (544.72 s). The tiny two-panel sampler reached all 26 legal outcomes in 5,000 draws. Main scorer including controls took 13.57 s.

## Results

### Primary decision

For rank x let v(x) be its counts in the nine payloads. Each legal pair contributes one opening and one closing of its own type inside a panel. With dedicated signs this forces v(open) = v(close), independent of pairing order. **All 83 vectors differ.** Thus all 6,806 ordered single pairs and all 22,051,440 assignments fail. A second implementation grouped by lists of panel IDs repeated once per occurrence. Follow-up 1 also checked the complete four-rank menu directly. The shortest separating certificate is just W1, E2, E3, W3, E4. This is the only five-panel subset whose restricted vectors distinguish all ranks, including zero vectors. See subsets.json for all vectors.

| Packet source | Packets | Any equal pair | Two disjoint equal pairs | Any prefix-valid pair | Full parse |
|---|---:|---:|---:|---:|---:|
| Eyes | 1 | 0 | 0 | 0 | 0 |
| N | 999 | 0 | 0 | 0 | 0 |
| Pool | 999 | 21 | 0 | 0 | 0 |

N cannot change count equality. Exactly one unordered mate pair occurs in each of the 21 pooled exceptions. Neither orientation survives the prefix test. The count obstruction dominates and neither null supplies any opportunity to test unlike nesting on two disjoint pairs. Both descriptive full-count upper tails are 1. This is a deterministic contradiction, with no evidence of an unusual absence of punctuation relative to these controls.

The stack and recursive grammar in parse.py agreed on all 97,656 strings through length seven with four role symbols plus a content symbol, including 48 with unlike nesting and 146 other well-formed strings. Every assignment on a larger ordinary alphabet reduces to this test. Brute force on all 1,156 equality patterns through length seven (18,852 assignments, 89 passes using support one) also agreed. Empty spans use actual cell positions, so two consecutive punctuation events separated by ordinary content are legal.

Each of 24 independent full-length plants (arm plant) yielded exactly its planted assignment. Controls had a nested pair in E1 and one to three pairs in every other panel, unique background count vectors and both types present in five panels each. All 24 crossings passed per-type prefix tests then failed the stack, all 24 missing closes failed disjoint count equality, and all 24 empty mates passed typed balance then failed the span check. No negative passed. This exercises the filters the eyes never reached.

### Follow-up 1 results

Whole-panel subset counts from recursive descent and the independent C++ assignment scan agreed for both floors on all 511 masks (118.98 s together). The scan formed a validity mask, a nesting mask and two support masks per assignment, then enumerated qualifying submasks.

| Panels retained | Assignments × subsets, floor three | Distinct subsets, floor three | Assignments × subsets, floor one | Distinct subsets, floor one |
|---|---:|---:|---:|---:|
| 1 | 0 | 0 | 408,345 | 9 |
| 2 | 0 | 0 | 49,179 | 36 |
| 3 | 161 | 48 | 2,684 | 84 |
| 4 | 22 | 14 | 96 | 49 |
| 5 | 0 | 0 | 1 | 1 |
| 6–9 | 0 | 0 | 0 | 0 |

The sole five-panel assignment is 12→82 and 48→70 on E2, W2, E3, W3, E4. With the original support floor at least five panels would need to be exempt. All maximum witnesses are in subsets.json.

### Follow-up 2 results

Both enumerators visited 30,967,383 nonempty subsets of up to five signs, obtaining 1,160,978 unordered disjoint equal-sum pairs. Neither found any orientation meeting prefix, nonemptiness and support together (aliases.json, 23.20 s). Deleting the other type while leaving its cells as ordinary content preserves every necessary one-type condition. An immediate opener followed by a closer of its own type is always empty. Hence zero viable types suffices. One implementation uses forward recursion and seven-bit panel fields, the other fixed-size combination generation and reversed six-bit fields. No field can overflow since the largest cell count is six. A forward balance scan and reverse stack agree. The 24 two-alias plants (arm alias) passed at their planted assignments, and crossing the two closes broke all 24.

### Follow-up 3 results

A minimum of **10 ordinary readings out of 38 occurrences** is necessary and sufficient. The two optima are 15→44 with either 50→53 or 76→53. They retain 14 pairs and use the types in 8 and 3 or 8 and 4 panels respectively. Coordinates in repair.json are zero-based payload offsets. As an example, the first assignment ignores W1 39, E2 16 and 112, E3 31, W3 46 and 68, E4 61, W4 51 and E5 22 and 49.

The interval recurrence either skips the first mark or pairs it with a later matching closer, combining legal interiors and tails. It keeps longest subsequences by type-use and nesting flags, then combines panels by saturated support counts. Independent single-type minima add to a lower bound since the two sets of ignored occurrences are disjoint. Of 4,741 directed pairs with possible support, only two joint assignments needed the full recurrence. Brute subsequences agreed on all 97,656 short role strings and 80 small packets (62 feasible, arm repair). A second bound greedily pairs closes with prior available opens even if adjacent, relaxing emptiness. Among 4,812 potential single pairs this left only two combinations at cost ≤10 with possible coverage and overlap. Explicit subsequence enumeration and the stack confirmed both (replay_repair.json, 45.00 + 9.33 s).

### Follow-up 4 results

Types with flexible directions require even panel totals. No singleton qualifies and only six two-rank groups do, giving 15 disjoint combinations. Precisely one works, {13,33} and {27,80}. If each occurrence can also change type, 3,595 of 1,837,620 four-rank sets have even totals, 3,344 also pass coverage and the ten-pair minimum and 3,295 parse. Each surviving quartet is in flexible.json. A matched-endpoint interval recursion and a direct push/pop enumeration agreed on the reached panels and all 21,845 strings through length seven with ordinary, A, B and either-type tokens (110.61 s).

### Follow-up 5 results

The minimum total number of allowed roles is six, two beyond a fixed reading per sign. Two optimal sets of permissions survive up to exchanging type names.

| Ranks in order | Roles allowed respectively |
|---|---|
| 3, 30, 49, 53 | close A · either B · open A or B · close B |
| 12, 26, 49, 53 | close A · either A · open A or B · close B |

For each flexible quartet the menu has 20,791 nonempty role assignments covering the four roles up to type exchange. Each bit in the interval computation represents one assignment, intersected at required endpoints and unioned over alternatives. After an incumbent, only cheaper or tied assignments need testing. There are 1,352 through the optimum. Stack replay checks the winners (roles.json, 3.11 s).

The separate replay_roles.py reconstructed all four-rank candidates from panel parities, including sets rejected by the first flexible parser. Every first mark must be allowed to open and every last mark to close. These endpoint tests left 51,264 rank-set/permission combinations through cost two over 92 different endpoint patterns evaluated. A nondeterministic stack recovered exactly the same two optima (15.65 s).

### Follow-up 6 results

The sole fixed-type flexible solution uses 46 punctuation cells. Per-panel legal direction counts are 2, 5, 2, 1, 1, 1, 1, 1, 1. All 20 combinations pass. W2 forces the nested pattern B A B b a b, where lowercase denotes closing. Simply toggling by type would close B while A is still open. Neither toggling by rank with any of 16 starting phases nor choosing which rank opens per panel works. Even with unrestricted baseline directions, at least 20 individual reversals are needed, the same minimum as with opposite baseline directions. Explicit enumeration across all 20 parses and 16 baselines checked the dynamic minimum. quotes.json includes the positions and complete direction witnesses, 1 for opening.

| Rule | Eye fits | N packets with fits | Pooled packets with fits | Descriptive upper tails N / pooled |
|---|---:|---:|---:|---|
| Independent directions | 1 | 371 | 409 | .372 / .410 |
| Alternate by type | 0 | 195 | 216 | 1 / 1 |
| Alternate by rank | 0 | 0 | 1 | 1 / 1 |
| Per-panel direction reversal | 0 | 0 | 0 | 1 / 1 |

The search counted compatible group pairs with one or two dedicated ranks per type, selected anew on each draw. The two null columns show packets with at least one such pair (23.29 s). The permissive result is common under both controls. No punctuation reading is supported by this comparison.

### Follow-up 7 results

For one type write U,V for possible opening and closing ranks and A,B for required ones. A prefix has balance at most its count from U minus its count from B. If negative, reject. If zero, every possible opening rank in it is required and all optional closing ranks there are forbidden. Apply the same rule backwards with signs reversed. This enforces total balance by the two whole-panel inequalities. For every forced opener, forbid its own rank and all observed immediate successors as closers, and apply the converse for forced closers. These are necessary regardless of other types.

The forward run used the whole-panel counts first and branched on total conflict degree. Replay reversed panel order, positions and rank names, omitted the initial whole-panel pass and used maximum one-sided degree. Both agreed with literal enumeration on 24 small plants and their broken counterparts (arm free, 30 legal one-type assignments across the 48 controls). The full searches reached 168 million and 175 million nodes respectively with no witness at the first million-node checkpoint after 1,200 seconds (1,204.03 and 1,201.83 s). **UNKNOWN** for unrestricted aliases. Counts overlap and cannot be added as distinct coverage. See free0.json and free1.json.


### Follow-up 8 results

A single type **can** work with five opening and six closing signs. The stronger conjecture about one type is false. The distinction between one type and two matters here.

For fixed openers in scan order, remove them and all their immediate successors from possible closers. In each used panel exclude ranks appearing before the first opener, require some candidate after the last opener, and solve for exact residual counts. If no possible closer follows the last opener even before the first-position filter, adding more openers cannot help. This justifies cutting descendants. Force or branch on the ranks still available to satisfy a tight panel and reject negative final balances or prefixes. Reversal exchanges openers and closers. The alternate method permutes ranks (arm order, replicate 0), reverses the panel list and branches on the fewest options. Both agree with exhaustive enumeration on 24 small plants and their broken counterparts (arm asym, 96 valid one-type assignments across the 48 packets).

| Side limited to six | Order | Visited subsets | Passed position filters | Equal counts | Legal types | Seconds | Status |
|---|---|---:|---:|---:|---:|---:|---|
| Opening | Natural | 13,000,000 | 2,662,681 | 97,822 | 0 | 902.67 | UNKNOWN |
| Opening | Permuted | 18,000,000 | 3,279,519 | 113,630 | 4 | 936.06 | UNKNOWN |
| Closing | Natural | 268,278,224 | 87,741,135 | 4,496 | 3 | 225.86 | Complete |
| Closing | Permuted | 271,404,902 | 87,741,135 | 4,496 | 3 | 245.95 | Complete |

The 900 s cutoff was checked every million subsets. The two forward runs overshot by 2.67 and 36.06 s, so use only independently validated witnesses, with no bound from those runs. Capped counts can vary with hardware. The reverse runs completed with exactly the same three types, each with six closing signs. Rank lists and counts by size are in asym0.json and asym1.json. The two directions overlap on one witness.

A third implementation (closing.cpp and closing.py) visited all 408,414,531 closing sets directly, without descendant pruning. It intersects predecessor exclusions with first and last position masks. The endpoint test requires at least one possible opener before the first closer in each used panel. Each possible opener must finish before the last closer there. Binary inclusion and exclusion over the remaining ranks compares nine packed residuals against available counts. After three tiny brute checks, 17,073,371,688 search nodes gave the same position-filter counts by size, the same 4,496 equal-count candidates and exactly the same three witnesses (345.08 s, closing.json).

### Follow-up 9 results

A second type cannot cross a matched first-type interval. Each remaining rank has a fixed signed membership in the second type, +1 for open, −1 for close, 0 otherwise. Its dot product with each interval count vector and each whole-panel vector must vanish. Equivalently, subtract each node's child spans to leave only content directly in that node. Each second-type match has both endpoints in the same such region.

The six distinct first-type witnesses give these linear systems. The first three rows exhaust the case where a type has at most six closing signs. The last three are additional witnesses from the partial forward search.

| Opening ranks | Closing ranks | Equations | Variables | Rank mod 1009 | Nonzero ternary solutions |
|---|---|---:|---:|---:|---:|
| 4 29 55 76 81 | 0 33 35 44 63 77 | 66 | 72 | 64 | 0 |
| 22 52 55 75 81 | 7 17 24 31 45 73 | 68 | 72 | 66 | 0 |
| 28 29 55 56 76 81 | 33 38 44 53 64 71 | 70 | 71 | 70 | 0 |
| 2 15 29 55 67 76 | 3 22 41 44 68 73 82 | 83 | 70 | 70 | 0 |
| 5 15 23 29 39 75 | 0 30 33 45 53 63 66 68 | 96 | 69 | 69 | 0 |
| 6 29 49 55 69 75 | 4 12 25 30 45 53 73 77 | 93 | 69 | 69 | 0 |

extensions.py found identical reduced systems from whole intervals and direct regions. It exhausts −1,0,+1 on free columns, checks the forced pivot residues and verifies any possible lifts exactly. It accepts a nested control and rejects its crossing. Independently ternary.py builds columns by position paths and reduces over the field of three elements, where each residue has exactly one such integer representative. Of 6,560 + 728 + 2 nonzero kernel vectors in the three deficient cases, none lifts to zero integer sums. Full-rank cases have only the zero solution already. See extensions.json and ternary.json (1.37 + 4.57 s). Thus **each type in a two-type solution needs at least seven distinct closing ranks**, regardless of opening set size. This argument never imposes a size bound on the second type.

## Limits

All exclusions require panel-local balance, every occurrence of each reserved rank serving the same role, and the declared nonempty and usage rules. The count obstruction for the original four ranks alone needs only fixed roles and panel-local balance. It survives any reordering within panels. It does not cover interrupted clauses spanning multiple panels, marks hidden by a changing cipher, or signs doing double duty. Both unrestricted searches and both forward asymmetric searches were incomplete. No conclusion about existence when both closing sets exceed six follows from the six individual obstructions. All flexible fits are compatibility only. No language was decoded or judged, no key fitted and no gate attempted.

## Next

A seven-closing-sign extension would test the next uncovered size. Reuse the reverse enumeration and exact partner test, budgeting several CPU hours for over four billion candidate subsets and a replay. The growth in candidates puts that outside this screen.

WORK_SUMMARY id=W604 verdict=NOTHING readable=no gate=none eye_data=yes minutes=61
