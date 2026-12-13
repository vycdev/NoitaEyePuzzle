# W582 — Mix rank pairs with four alien clue coordinates (Codex worker, GPT-6, 2026-12-13T00:33:52Z–2026-12-13T01:05:32Z UTC)

## Result
The four alien clue locations give reversible rounds, but none of the 96 readouts contained sustained English or Finnish.
The guide order tied for sixth through ninth out of 24. Its longest run was 13, a score matched or exceeded by 85 of 199 shuffles.
The guide won outright on all 192 known-guide verse packets, so the test could distinguish that order on those controls.
Even an arbitrary fixed pair map needs at least 21 edits to the tested Kalevala sources. This leaves other sources and stateful ciphers open.

## Test as fixed before running

Use batch W571 onward E, L and G2259 F2259-34. W567 load reconciles physical rows via corpus.triangles and a second enumeration against CSV. Natural order E1,W1,E2,W2,E3,W3,E4,W4,E5. Rank the full body inventory ascending, copy raw 0 and body 66 verbatim, reset per payload. W060 ALPHABET, zero-based. Coordinates A=(18,1), B=(16,0), C=(8,11), D=(11,0). For each disjoint pair starting at payload t=0 or t=1 (copy skipped cell), encrypt by ABCD with (x,y) → (y,x+(y+r)²+c) mod 83. Also swap r,c globally. Add 65 (sum of all coordinates) to any leftover last cell. Invert by subtracting in reverse round order. Check every pair against independent forward tables per order/orientation, all singleton ranks, EN/FI K verse packets from W567 sources, and single-wire +1 corruption at every position. Rebuild all original panels independently.

Primary menu is four settings (normal then transposed, start 0 then 1 within each). Score the longest single payload run of letters including lowercase or spaces, taking the maximum over panels and settings. Compare with 199 N1 maxima fixing 66 and uniformly rejection-shuffling each payload without adjacent matches including the join. Python Random seeded by big-endian SHA256 of W582|N1|i, i=1..199, sequential panels and redraws. Inclusive plus-one p≤.05, one primary test. Separately require strict first among all 24 order maxima with the same four settings apiece. Report ties, use listed then lexical order for inspection. Read all distinct outputs and strongest primary null in full. Require coherent EN or FI clauses on two panels continuing on a third, exact replay and no comparable readable null as well as both numerical conditions. A verified finite miss is NOTHING, failed checks or unfinished cells UNCLEAR. No fitted keys.

Targeted Feistel, alien coordinate, digraph round and ID checks of IDEAS and research-map found no identical test. IDEAS 1145-FEISTEL83 concerns reduced block instances, 1103-RANK_FEISTEL permutes complement ranks. I2147-2 concerns a partial dictionary. CHECK_2259 corroborates the scenery precedent only in part. This exact coordinate schedule is the queue's adaptation.

### Follow-up 1 — independent audit and source sensitivity

The four primary runs scored at most 13, with five orders ahead and three tied. Before further tests, replay all 96 output digests and scores and 199×4 N1 cells via CSV and forward-only lookup with a separate run counter. Repeat the score calculation on the W060 HEAD alone (W567 convention, excludes lowercase). Add a second conditional null for both definitions, SHA arm prefix, replicates 1..199, fixing body [0,24), shuffling the remaining payload independently as before. Report descriptive tails, no second chance at L. Test order discrimination on 24 EN and 24 FI packets per guide setting from K. Draw windows uniformly over valid starting positions in each of runos 1–9 respectively with replacement by replicate, rejecting encrypted doubles including 66, SHA arm K-language-swap-start with 0/1 flags, replicate 1..24. Require all true texts top with the full longest panel length and score the number strictly first vs 23 competitors. These are known-key controls, no fitted recovery. No generalization to natural prose beyond these controls.

### Follow-up 2 — fixed digraph obstruction

For any shared bijection on 83² blocks, however many coordinate rounds, aligned disjoint pair equality must be identical before and after. Ignore singletons. Test both starts for each panel against every same-length within-runo K window (all 50 per language, W372 boundaries). Separately allow words joined by single spaces. A panel with zero identical equality patterns rules out the respective exact source for that framing. Count exact matches including zero-collision panels. Check indexed matching by independent direct first-occurrence or pair constraints and planted windows. No inference to unrestricted English or Finnish. Also report total distinct aligned pair types and the minimum source alphabet size from their square root, and a necessary bound on out-of-alphabet cells for each literal output even allowing arbitrary renaming (discard everything outside the most frequent 30 ranks). These are deterministic obstructions, no new statistical claim.

Source handling clarification before K scans. The full English runos include É, outside W060 (first audit stopped on encoding, after successful numerical replay). Preserve unsupported characters as holes, never close the gap. Reject any plant or candidate window touching a hole. Also run the W214/W372 palette-filtered variant for sensitivity if the supported stream differs.

### Follow-up 3 — certified distance from verse under arbitrary rounds

Six panels have no compatible window in any Follow-up 2 condition. Quantify robustness without trying to recover any mapping. For any one fixed, deterministic pair map, each output type needs a different source pair type. Substituting one character can create at most one new disjoint pair type. Thus observed diversity minus an upper bound on the union of source types lower-bounds the number of substituted cells (before or after the map). Also bound within-panel losses separately. Use the supported W372 verse streams of Follow-up 2, both languages, both separators, both starts. Enlarge to all full block spans ignoring singleton margins, allow any window per panel, reuse allowed. Separately allow EN and FI and separators to vary by panel with one common pair map.

Use weights w in [0,1] per possible source pair. The union size is at most sum(w) + sum over panels of max over windows of sum(1−w) over distinct pairs in that window. Start with zero and binary common-pair dictionaries, then permit fractional weights chosen using only verse windows and lengths by projected subgradient descent. Keep the smallest rigorously checked upper bound, no optimality claim. Verify every reported certificate independently with integer arithmetic and a second enumeration, and compare tiny instances with exhaustive unions. Report a robust obstruction if gap exceeds 20 substitutions (2% of 1,018 floored), otherwise only the certified gap. This is a fixed-source edit diagnostic, unrelated to qualification for unknown-key runs.

### Follow-up 4 — phase shifts under insertions and deletions

Substitution robustness alone can fail when one source letter moves a pair boundary. Bound ordinary Levenshtein edits to K *before* encryption for the same arbitrary shared fixed pair map. Let each panel choose either start independently, ignore unpaired margins, and minimize observed union size explicitly over all 512 choices. Include the four individual and one mixed source conditions, no chart fitting. Test whether ≤20 edits can suffice. A certified minimum >20 excludes that neighborhood, smaller bounds leave the threshold unresolved. Use weights from Follow-up 3, optimizing only source-side certificate prices. No change to L.

For each panel, align the paired portion to any source substring. Charge a price b per output pair and h per edit, with h≥1. Score each maximal clean run by the distinct pair weight sum of (1−w) within it, and each damaged pair by 1. A deletion between pairs costs h and emits none. One damaged pair consuming 1, 2 or 3 letters can use one edit. Consuming 0 requires two. Extra deleted letters can be moved to the boundary of a damaged pair at no score loss. An empty-source pair was initially assumed unhelpful. See correction below. Bound the maximum net surplus H over all intervals and output lengths by dynamic programming ending at every source boundary, restarting for free. For an observed union U on n blocks, necessarily U ≤ sum(w)+9H+b n+h e, where e is the number of source edits. Use scaled integers. Search a finite grid of b and h, verify the winning inequality via a second implementation and exhaustive small alignments. These are inequalities, no assertion of an optimal distance.

Correction before certification. The pilot recurrence omitted an inserted full pair because its net contribution is negative. Such a pair can nevertheless break a run and let the relaxed score count a type twice. To certify the stated maximal-run score, include that cut explicitly, taking the better of the previous cut and best ending score + 1−b−2h after each source position. More than one consecutive such cut only lowers the score. Retain the same grid and checks. The uncredited pilot gave 34,66,95,91,8 in EN joined/spaced, FI joined/spaced, mixed order.

### Follow-up 5 — resolve the mixed-source gap

The pilot and corrected mixed-source grid bound is 8, below the 21 threshold. Keep the same edit model and test a sharper dual certificate. Reprice the weights for edit paths themselves. Generate one maximal-surplus path per source run, adding its linear constraint to a working set. Seek weights and prices satisfying all stored constraints and sum(w)+9H+507b+20h < 429 by cyclic half-space projections. Up to 180 separation passes, stop on a verified lower bound >20. Check final rounded prices over all runos using the full integer DP and direct independent replay. Only a verified certificate counts. Failure to cross 20 remains unresolved, never evidence of a feasible key or a feasible edit path.

### Follow-up 6 — can these rounds enforce no doubles by design?

The verse obstruction depends on a book. Check a book-independent property of the printed four-round maps, without any further decryption or fitting. Compute the largest subset of the 83 source ranks such that **every** four-character word over it encrypts without adjacent repeats, first allowing any word, then requiring the input word itself to have no doubles. Only consider the two complete blocks, ignoring singleton margins. Enumerate legal subsets by increasing rank, pruning as soon as either a within-block equality or a legal cross-block equality occurs. For the second mode, a shared output rank across block sides is harmless only when every underlying boundary would repeat a source character. Check by an independent enumeration using forbidden subsets or independent set intersections and tiny brute force. Include the 48 maps and allow independent coordinate transposition in each round as a structural extension (24×16 schedules total, no extra Eye readouts). Use a deterministic threshold of 21 source ranks from ≥429 observed pair types. For a no-double input, 21×20=420, so require 22. Below these thresholds excludes a universal guarantee with the indicated domain, never an accidental no-double output or a restricted source grammar. A cap leaves the affected bound open. No new p-value.

### Follow-up 7 — arbitrary pair vocabulary

The alphabet test assumes a product of permitted ranks. Drop that assumption. Allow any fixed vocabulary of two-rank blocks with arbitrary concatenation, including itself, and require no doubles by design after encryption. The allowed output pairs must form a directed cut. No label may be on both sides, or two blocks can join to make a repeat. Conversely any subset crossing a cut satisfies this condition and has preimages for every W582 permutation. This statement concerns the paired interior only.

For each of the two common starts, measure how many observed paired occurrences must be discarded for this property, also counting distinct types with weight one. Report degree and independently certified stronger bounds, with feasible generic cuts for comparison. No source pairs or schedule recovered. Test whether more than 20 substitutions would be required even for this relaxed vocabulary. Treat as a deterministic obstruction, no p-value. Use a semidefinite upper bound on the maximum cut weight with exact integer positive-definiteness replay, plus feasible local search or exact binary branching as needed. Check tiny weighted graphs against exhaustive enumeration and include legal disjoint-side controls. If the bounds do not meet, distinguish certified intervals from attained optima. No inference to texts with grammatical restrictions across pair boundaries.

### Follow-up 8 — vocabulary changing with pair position

Relax free concatenation further. At each paired position allow a different repertoire, shared by panels reaching that position. Still require any allowed block to join any at the next position without a double. Check each common start, and all 512 independent panel starts. Evaluate the unrestricted position case and nested periods 2,4,8,16,32,64 in complete pairs (count every phase boundary, including the wrap in periodic models). Period 1 for the common starts is Follow-up 7. Use one vertex per observed block occurrence. Join conflicting vertices exactly when the right rank of one equals the left rank of a legal next-phase block. A freely recombinable retained set must be independent. For even periods or absolute position this graph is bipartite by position parity. Compute the minimum deletions via maximum matching, certify with equal-size covers and check a second graph construction, tiny exhaustions and planted clean examples. This counts exceptions, never joins across raw panel boundaries as observations. As above, >20 exceptions excludes ≤20 substitutions. If ≤20, report the surviving relaxation and do not infer a decoder. This is the limit of relaxing stationary vocabularies while retaining a shared clock and free joins.

### Follow-up 9 — resolve the sole 20-block boundary

Exactly one start assignment permits ≤20 omitted blocks at absolute positions, all start 1. Every periodic restriction contains the absolute-position conflicts, so test only this surviving assignment for periods 1 through 67 (the largest number of blocks) and absolute time. Require ≤20 deletions, using exact bounded vertex cover including odd periods. Report all feasible periods and the first, no monotonicity assumption except along multiples. Repeat with the copied first singleton freely joining any first block and each encrypted odd singleton freely joining any block allowed at the preceding phase. Left/right singleton roles stay separate. Head 66 is fixed and is already unequal to all copied first cells. Verify positive covers by direct joins and negative decisions by disjoint edges when possible or independent branching. Score exceptions only, without searching for repair text. No finer phase partition than absolute position is needed under a shared clock.

### Follow-up 10 — switching among the printed maps

A final direct counter-hypothesis is that the four locations are used once per pair but their order changes. Without selecting any schedules, union the forward images of every allowed plaintext pair. Test guide alone, guide with global transpose available per pair, all 24 orders in either fixed orientation, all 48, and all 384 with independently swappable coordinate roles. Every set uses only the printed constants. No changing the pair boundaries inside panels. Use the fixed contiguous W060 prefixes of sizes 26 (EN), 29 (FI), 30 (FI plus space), also the EN letters plus space, and separately all 45 letters and spaces of L. Count the blocks outside each image union and all invalid singletons for each start. A miss excludes pure output over that palette even for arbitrary per-block switching. Zero misses only preserves a necessary condition. Also report the minimum mandatory out-of-palette cells by distance to any allowed plaintext, computed from forward images only, checking the same distances by independent enumeration of rank pairs. Controls include all ranks, a known included image and manufactured misses when holes exist. Do not recover a schedule or print adaptive plaintext.

### Follow-up 11 — can one changing order serve the panels together?

The 48-map union admits every paired block for FI plus space when blocks vary independently. Require the map at each pair index to be shared across panels. Compute a lower bound without selecting maps or producing text. For each clock, intersect precomputed image-membership sets for every subset of the observed blocks. Charge the number of blocks minus the largest subset with nonempty intersection. Sum over clocks, verify via independent arithmetic counts, ignore margins entirely to favor the alternative. Use the 24 normal, 24 transposed, 48 joint and 384 extended maps from Follow-up 10, FI plus space and L (all smaller palettes nested), all 512 start masks. A strictly positive bound excludes a completely in-palette paired interior, >20 excludes that many substituted cells. Empty intersections are the sole evidence. No clock key, seed, or candidate text will be recovered. Check true common-map and all-rank controls.

## What was run

From the repository root, using the existing Python 3.9.6 standard library and Apple clang. Run each line in sequence. No dependency installs. The compiler driver warned that it could not cache an xcrun lookup outside the workspace. All builds succeeded. Shell process listing was unavailable when checking the first slow control, so completion was checked from the job itself.

```sh
set -e
mkdir -p generated/work_W582 results/work/W582
printf '*\n' > generated/work_W582/.gitignore
export TMPDIR="$PWD/generated/work_W582"
src=scripts/work/W582
for name in pattern cover verify edit edit_replay separate domain domain_replay cut
do
  clang++ -O3 -std=c++17 "$src/$name.cpp" -o "$TMPDIR/$name"
done
for name in trial audit pattern cover verify edit edit_replay separate domain domain_replay cut cut_replay phases periods switch common inspect_readouts
do
  python3 -B "$src/$name.py"
done
clang -fno-modules -framework AppKit "$src/render.m" -o "$TMPDIR/render"
(cd "$TMPDIR" && ./render)
```

All result paths below are relative to `results/work/W582/`. The raw inspection files `read.txt` and `null.txt` and the optional eight macOS text sheets stay in `generated/work_W582/`. Each actual packet is nine lines after the order, swap and start flags. See `inspection.json` for the two complete file hashes. The per-packet JSON digests cover the UTF-8 lines separated by LF, without a final LF. Elapsed script seconds below exclude compilation and are individual timings, some concurrent.

## Results

### Literal test and Follow-up 1

All 48 maps were permutations on all 6,889 inputs (330,672 exhaustive comparisons). The inverse subtracts (x+r)²+c from y before swapping, with rounds taken backwards. Replay instead tabulates successive right halves using expanded squares. All 96 arms passed 83 tail checks, two nine-panel known-text round trips and every one-cell perturbation (195,456 total). Re-encryption restored all 864 actual panels including their heads. The independently enumerated chart was 0–82. The second CSV route recovered every digest and all 796 N1 scores. See `trial.json` (82.21 s) and `audit.json` (20.94 s).

| ABCD roles | Start | Letters and spaces | W060 HEAD only | Outside best 30 ranks |
|---|---:|---:|---:|---:|
| printed | 0 | 13 | 7 | 548 |
| printed | 1 | 10 | 5 | 501 |
| transposed | 0 | 8 | 6 | 510 |
| transposed | 1 | 11 | 5 | 520 |

I read all 96 distinct nine-panel outputs and the strongest N1 packet. The guide maximum was W3 payload [96,109), `DiUIkKBJÖZXfY`. The top alternative was CBDA transposed, start 1, E1 [33,53), `YXmaTcHbGMgRBdCfXZÖQ`. Null 108, printed start 1, had W3 [78,100), `KafUlZjUjoEGmTjhIgiYdl`. The repeated openings survived as repeated strings of mixed punctuation, numbers and letters. No coherent clauses or continuation appeared anywhere. All 96 outputs use all 83 ranks. At least 489 of 1,018 cells fall outside even the most frequent 30 in any one packet.

| Order | Max | Order | Max | Order | Max | Order | Max |
|---|---:|---|---:|---|---:|---|---:|
| ABCD | 13 | BACD | 11 | CABD | 10 | DABC | 9 |
| ABDC | 17 | BADC | 11 | CADB | 11 | DACB | 13 |
| ACBD | 18 | BCAD | 13 | CBAD | 10 | DBAC | 11 |
| ACDB | 12 | BCDA | 11 | CBDA | 20 | DBCA | 13 |
| ADBC | 17 | BDAC | 10 | CDAB | 12 | DCAB | 14 |
| ADCB | 11 | BDCA | 12 | CDBA | 12 | DCBA | 10 |

Guide tied for places 6–9, with 9/24 at least as high including itself. N1 gave 85/199 at least 13, inclusive p=86/200=.430. Prefix-fixed tail .395. I also read the three supplementary winners (N1 HEAD 123, prefix L 56 and prefix HEAD 29). All were unreadable. With lowercase excluded the corresponding tails were .880 and .810. Only the original four-setting N1 maximum enters the primary family. All 192 known-guide K packets scored 135 and beat every wrong order strictly (largest wrong 31). This demonstrates order sensitivity on continuous verse letters. No unknown-key gate was attempted.

### Follow-ups 2–5. How far is a common pair map from K?

At start 0 there are 507 blocks and 432 distinct types. Only W2 and E5 repeat one type each within a panel. At start 1 the counts are 502 and 435, with no within-panel repeats. The difference between within-panel and pooled repeats matters because several panels share openings.

`patterns.json` (22.90 s) covers 63,322,502 window comparisons including two filtered English variants. A previous-occurrence distance test and reverse index scan with the opposite radix agreed, with 5,400 relabelled positive checks. Counts below list E1, W1, W2. The other six panels had zero matches throughout. The four English holes have no effect on these counts when removed.

| K convention | Start 0 hits | Start 1 hits | Substitutions at least, 0 / 1 | Edits at least, any starts |
|---|---|---|---|---:|
| English joined | 48, 18, 0 | 48, 18, 31 | 109 / 113 | 34 |
| English spaced | 10, 2, 0 | 10, 2, 5 | 145 / 149 | 66 |
| Finnish joined | 5, 1, 0 | 5, 1, 2 | 172 / 175 | 95 |
| Finnish spaced | 0, 0, 0 | 0, 0, 0 | 169 / 173 | 91 |
| Mixed by panel | — | — | 67 / 71 | 21 |

Distances use only uninterrupted supported windows, without closing holes. In the JSON, EN0/FI0 denote joined and EN1/FI1 spaced. For the substitution bound each source type seen k≥1 times across windows contributes at least w+k(1−w)≥1 when counted once per window containing it. Weights used units of 1/10000. `cover.json` (78.83 s) includes unweighted, top 40/80/120 by frequency and 32 further working-set passes of 100 steps per condition. `verified.json` (33.32 s) rechecks every winning maximum from scratch by extending each possible start, plus 2,592 tiny weighted controls. For example, even mixing conventions, the union is at most floor(365.2288)=365 at start 0.

For insertions and deletions the run score restarts at edits. The corrected DP includes a cut after a fully inserted pair. Charging one for each damaged pair upper-bounds its contribution regardless of the changed characters. The 154 price trials in `edit.json` (64.47 s) used the grid in `edit.py`. `edit_replay.json` (49.97 s) checks 558 tiny alignments/price cases via exhaustive edit paths and verifies the five maxima by reverse direct run extension. All 512 start masks have 429–471 distinct blocks.

The mixed certificate in `separate.json` (44.65 s) reached the predeclared threshold on separation pass 14 with 910 stored constraints. Weights sum to 168.6761, b=.3306, h=2.0111 and verified H=5.8106. Even combining the smallest observed support with the largest block count, 20 edits allow at most

```
168.6761 + 9 × 5.8106 + 507 × .3306 + 20 × 2.0111 = 428.8077 < 429.
```

The independent replay checked 1,191,952,244 run extensions. No optimality claim about the weights is necessary. A static pair map cannot increase the number of types. This conclusion requires no assumption about which letters the ranks stand for beyond a consistent source chart.

### Follow-up 6. Universal no-double guarantees

`domain.json` and `domain_replay.json` (43.40 and 45.03 s) agree on counts at every subset size in all 768 schedule/domain combinations. One route inverts every output join (u,q),(q,v) to mark forbidden subsets of up to four input ranks. The other builds forward output buckets and updates compatibility in reverse rank order. Direct word checks validated every maximum witness. Full powerset checks used moduli 5, 7 and 9 across 24 orders and both domains.

| Domain | Required ranks | All 48 global orientations | All 384 schedules including local swaps |
|---|---:|---|---|
| unrestricted words | 21 | max 6 in 48 | max 6 in 381, 7 in 3 |
| no input doubles | 22 | max 7 in 48 | max 7 in 383, 8 in 1 |

The thresholds follow from m² or m(m−1) ≥429. For printed ABCD, 195 unrestricted six-rank sets and 99 restricted seven-rank sets attain the respective maxima. No schedule can guarantee no doubles on these full domains and also supply enough distinct observed pair types.

### Follow-ups 7–9. How much freedom can a pair vocabulary have?

A permissible output edge must point from a first-position label to a second-position label, with disjoint label sets. For example, including both (u,q) and (q,v) in a freely combinable vocabulary would permit a double q. For each column below the maximizing partition is independent.

| Start and weighting | Total | Degree lower bound on removals | Maximum kept | Exact removals |
|---|---:|---:|---:|---:|
| 0 occurrences | 507 | 182 | 230 | 277 |
| 1 occurrences | 502 | 183 | 224 | 278 |
| 0 distinct | 432 | 162 | 189 | 243 |
| 1 distinct | 435 | 166 | 181 | 254 |

The degree bound sums min(in,out) at every label and halves with upward rounding because a removed edge can pay at two ends. For exactness, `cut.json` (2.11 s) gives a feasible side assignment, and `cells{0,1}.txt` and `types{0,1}.txt` give complete upper-bound trees. A sign sᵢ on the same side as the reference z designates a first-position rank. Eight times the contribution of i→j is 2(z+sᵢ)(z−sⱼ). The search branches on sign agreement and disagreement. At a leaf with folded quadratic matrix A and constant 2 per occurrence, the certificate has diag(λ)−A positive definite and sum(λ)+constant below eight times the next integer objective. Each λ uses units of 1/1000000. `cut_replay.py` rebuilt the matrices from the CSV and verified every leading principal minor by fraction-free elimination for all 562 leaves (285.53 s). All 24 tiny weighted optima matched exhaustive cuts, including eight disjoint-side plants. The vector heuristic only finds bounds to certify.

| Period in pairs | All start 0 | All start 1 | Minimum exceptions across 512 starts |
|---|---:|---:|---:|
| 2 | 244 | 240 | 234 |
| 4 | 203 | 192 | 187 |
| 8 | 147 | 137 | 131 |
| 16 | 93 | 77 | 77 |
| 32 | 50 | 45 | 45 |
| 64 | 36 | 20 | 20 |
| Absolute position | 36 | 20 | 20 |

`phases.json` (33.94 s) covers 3,584 graphs and 168 tiny checks. The matching and equal-size cover prove the minima because every conflict edge needs an endpoint removed and matched edges share none. Only all-start-1 attains 20 at absolute position. Each of the 20 disjoint edges must lose exactly one endpoint. That gives 20 Boolean choices. All other conflicts become two-literal or unit requirements, or fail immediately if neither endpoint is available. Implication closure and separate vertex-cover branching agreed on all 136 period/margin cases. Feasible at 20 exceptions were absolute time and periods 54, 58 and 61–67, unchanged with singleton joins. `periods.json` took 219.65 s originally. Greedy matching pruning and isolated-edge simplification reproduced identical covers in 0.66 s. None of these hypothetical deletions are made in the literal trial.

### Follow-ups 10–11. Changing the coordinate order

`switch.json` (52.98 s) covers every rank pair twice, using forward images and separate inverse tables. Below are paired occurrences with no allowed preimage, as start 0 / start 1. EN and FI use 26 and 29 uppercase letters. L includes the 15 available lowercase letters and space. Odd tails add four more exceptions for either common start on every restricted alphabet. Each start-1 copied first cell was F.

| Maps available independently per block | EN | FI | EN + space | FI + space | L |
|---|---:|---:|---:|---:|---:|
| ABCD printed | 468 / 458 | 459 / 450 | 464 / 451 | 455 / 443 | 361 / 347 |
| ABCD either orientation | 425 / 420 | 404 / 394 | 419 / 413 | 399 / 390 | 265 / 246 |
| 24 normal | 36 / 48 | 17 / 27 | 31 / 36 | 13 / 19 | 0 / 0 |
| 24 transposed | 53 / 36 | 32 / 18 | 40 / 30 | 24 / 15 | 0 / 0 |
| 48 combined | 2 / 4 | 1 / 1 | 1 / 2 | 0 / 0 | 0 / 0 |
| 384 independent flips | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 |

An adaptive union rapidly loses discrimination. Even 24 normal orders cover all 6,889 possible pairs for L. But requiring the same choice at a given block index across panels forces many exceptions. Here each entry is the mandatory number of failed blocks, in order of common start 0, common start 1, then the best of 512 independently chosen starts. No singleton costs are included.

| Choices per shared index | FI + space | L |
|---|---:|---:|
| 24 normal | 281 / 291 / 277 | 178 / 173 / 165 |
| 24 transposed | 287 / 268 / 264 | 179 / 165 / 157 |
| 48 combined | 263 / 250 / 246 | 150 / 149 / 141 |
| 384 independent flips | 196 / 192 / 189 | 95 / 84 / 80 |

`common.json` (81.90 s) uses intersections by subset size. A second calculation added bit columns as hexadecimal digits with no inter-column carry. The two counts agree on all 25,564 distinct input groups per menu and alphabet. The full 83-character alphabet always passed, as did common-map images of nine chosen pairs per schedule.

## Limits

The literal result closes the prescribed finite rule with the published alphabet, pairing and singleton handling. The distance certificates apply to normalized within-runo K windows and a common deterministic pair map. Other prose, altered encodings and stateful pair maps remain open. No-double certificates assume the guarantee must hold on the declared input domain. A grammar may forbid the troublesome joins. A real sample can also avoid doubles by chance. The switching bounds address pure character sets. They do not measure intelligibility. No schedule or unknown key was fitted. The only statistical test for a lead was the original N1 maximum, with the separate strict order requirement.

I stopped short of an hour because all printed settings, all orders, the full pair domain, two nulls and independent replays were complete. The extensions reached arbitrary fixed pair maps for K, arbitrary phase-specific freely composable vocabularies, and all per-block choices of the printed rounds. Further widening would require a new key source, text representation or state rule outside W582.

## Next

No further W582 run recommended without independent evidence for a new framing or rule.

WORK_SUMMARY id=W582 verdict=NOTHING readable=no gate=none eye_data=yes minutes=32
