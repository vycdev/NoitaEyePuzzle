# W725 — Can a short history of letters bring the decks back into step? (Codex worker, GPT-6, 2026-12-14 11:44:48–13:01:24 UTC)

## Result

The list can fall back into step on copied text. None of the 62,976 keyword settings decoded even one full panel.  
With arbitrary letter positions and one permanent bit per letter, all 48 settings fail for alphabets of 30 or fewer symbols.  
At 37 symbols, one and two bits of history are excluded. Three and four remain unresolved without a copy assumption.  
If both returns copy text, four bits also fail at 37. The two forks would need at least six changed letters.  
The puzzle remains unsolved. No unknown-key reading was attempted.

## Test as fixed before running

Tier 1, W725 only. Batch 41 in [the queue](IDEA_QUEUE.md) supplies the raw c-index convention and control seed, overriding the queue defaults. Known deal, shared openings and two E1/W1 returns are exposed. No fitted Eye key recovery, no gate and no blind or statistical claim. Decision tests record counts and contradictions only. I own this note, scripts/work/W725/, results/work/W725/ and generated/work_W725/ in worker 3's checkout.

Targeted searches of notes/IDEAS.md and data/research-map.json for class bits/history, stable deletion, FIFO and finite memory found IM19-GC4 (three previous classes plus the candidate toggle readers) and [step 281](../FINITE_MEMORY_MASK_ENUMERATION_20261029.md) (injective tuple labels, agreement mask alone). [W714](WORK_W714.md) moves a persistent deck on supplied verse, [W715](WORK_W715.md) resets on spaces and [W717](WORK_W717.md) uses persistent card-directed shuffles. No exact duplicate found. Here **only the last m bits and the previous glyph** determine the rebuilt list. A bit is permanent per letter, including space.

- Inputs are data/derived/messages.json in E1 W1 E2 W2 E3 W3 E4 W4 E5 order and independent digit reconstruction from data/derived/trigrams.csv. Check all c0, c1..2 = 66,5, shared lengths 2/5/9/20/24, and 24= 4≠ 4= 4≠ 13= through c49 for E1/W1. Preserve earlier fields verbatim. Check results/work/W671/deck.json and reproduce W714's two tail permutations with zero-based slots. From 234899046 advance by multiplication by 16807 mod p = 2147483647 before each R(n) = floor(((n−1)s + floor(p/2))/p). Shuffle identity 0..82 by swapping i with R(i+1) descending from 82. D9 stops after 9 draws (1465118639), D after 82 (278659395), D1 after the singleton (1914101305). B[74:] gives c0. Continue each cursor to shuffle **two fresh** 0..81 lists successively, 81 draws per list.
- Reset to empty history per panel. Start at c1 with previous B[0] or c3 with previous 5. Delete previous from fresh B stably at every step. For each existing bit oldest first, apply the corresponding row (0 first, 1 second) as a gather new[i]=old[row[i]] or as a scatter new[row[i]]=old[i], same direction throughout. Read fixed zero-based r, replace previous by the glyph, append bit and keep last m. Three stops × two directions × two frames × m=1..4 = 48 cells. Check duplicate laws including exchanging bit names in the free arm.
- Literal menu per cell uses EN27 and FI30 (A–Z, optionally ÅÄÖ, then space), eight KEYWORDS from scripts/work/W709/w709lib.py and 82 offsets. Key order is distinct in-alphabet keyword letters in order followed by unused characters in alphabet order. For keyed position x use r=(a+floor(82x/A)) mod 82 and membership bit. Invert all 62,976 settings, each panel independently. First absent slot is a definitive contradiction, with no arbitrary continuation through missing bits. Read every complete panel and any valid prefix of 20+ characters. Flag sustained English or Finnish anywhere and stop widening on credible text. A solution requires one common readable setting and independent exact encryption of all nine including frames. Zero complete settings closes only the literal menu.
- Free arm permits arbitrary distinct ranks, at most 37 used, with either permanent bit at each. Given history the wire forces r. Merge identical prefixes, share all bindings across panels, branch only at first use, reject a 38th distinct rank. Copy arm additionally requires equal ranks at raw c29..32 and c37..49 inclusive in E1/W1. Require both intervals jointly. Test shared prefixes once, prioritize paired branches in the copy arm. A necessary preliminary check propagates possible paired histories through both forks allowing independent bits except where copying forces equality. Also use a necessary rank-cover bound. Every stable slot seen at full memory needs one rank from its inverse images under all full histories. For m=1 the graph is a union of paths and cycles (loops force their endpoint), so minimum vertex cover is exact for this relaxation. A verified bound above 37 or impossible paired transition rejects at the root. A free rejection also implies copy rejection.
- Budget per cell and arm is 2,000,000 search nodes including root and both children of a new binding, forced steps compressed. A capped search, failed control or disagreement leaves that case UNKNOWN. Verify exclusions independently by inverse permutations and traversal of history states with rank constraints or independent verification of a stronger contradiction. A verified empty free tree refutes every assignment at this size for that cell. A copy-only rejection depends on the identical-text assumption. A survivor establishes only feasibility. No naming, ranking or rendering free paths.
- Controls before interpretation. Check exhaustive tiny rank/bit tables by direct encryption or enumeration against both decisions, including cross-panel constraints, cardinality boundaries and caps. Use Python Random(725), EN then FI, normalized data/reference_texts/kalevala_english_pg5186.txt and kalevala_finnish_pg7000.txt (NFC uppercase with all runs outside the letters collapsed to one space, trim ends). Plant shared prefixes, two equal-length four-character replacements and common suffixes, both matching and differing in class. Check exact forward/inverse with frames, permanent bindings, equality windows and the exact list/next-glyph merge condition, including accidental glyph matches before state agreement. Compare physical lists with positions from inverse permutations. Include supplied-assignment checks on full-size cases and short or small-support true branches for the bounded decision code. Negative controls include illegal ranks, broken copies and over-capacity cases. No owner-gate credit.

## What was run

The two-bit and wider free and copy trees reached the cap. The primary trees alone leave those cases UNKNOWN. Further tests below have separate decision rules and budgets.

### Follow-up 1 — can enough slots have only one possible history?

Fixed before testing this bound. For m=2 there are 82 possible stable slots y and four histories. Each rank in a bank R covers exactly four (y, history) pairs, counting multiplicity. Every y seen with full history needs coverage. With all 82 present and at most 37 ranks at least 164−148=16 slots must have **exactly one** covering history. For such a y, enumerate the four incoming histories and the two bits of its forced reader. This requires the rank, forbids the other three history incidences and forces the ranks of **all** its observed successors at the resulting next history. Every predecessor with full memory needs one of just two ranks, ending its history with the older bit and emitting the newer bit. Reject contradictory or over-budget joint requirements. Count only necessary conditions. Enumerate sets of required singletons, pruning by coverage, predecessors, rank capacity and the remaining number of possible singletons. No need to decide unknown letter tables. Budget 2,000,000 nodes per cell per proof, with an independent check, exhaustive tiny and planted controls. Zero verified sets rules out the two-bit cell even without copy constraints. A compatible set only passes this bound. Caps or discrepancies are UNKNOWN.

### Follow-up 2 — which bit changes can actually rejoin?

Fixed after the two-bit proof. Local projection for every width, dropping all positions before c25 except the common history of m bits and the known preceding glyph. Allow any common initial history. At each of the two four-glyph forks classify the four-bit XOR mask of the corresponding *letter classes*, oldest as high bit. Require one permanent bit per rank and identical ranks at **both** returns. Project through c32 and through c(36+m) respectively. The histories must then be equal, so a common continuation to c49 always exists locally by assigning a bit to each new forced rank. At most 8+4+8+13 = 33 distinct ranks are used from c25 to c49. This extension statement does not promise a compatible prefix or other panels. Compare block endpoints and join the two blocks by history and rank-bit consistency using bitsets. Count compatible path pairs, not key or language probabilities. Verify by a separate direct traversal with physical or inverse ranks and opposite join order, plus tiny direct enumeration and the planted fork checks. Limit 2,000,000 nodes per cell per traversal, counting both blocks, bitset joins as set operations. A zero mask cell excludes just that pattern under the copy premise, a positive cell is local only. Check whether each fork must finish with equal last m bits under the joint premise. This cannot change the whole-packet decision.

### Follow-up 3 — a capacity bound for arbitrary EN/FI indices

Fixed before the new runs. Widths 3 and 4, every stop, direction and start, unrestricted bits and arbitrary injective ranks. Test the actual alphabet capacities 30 and 27, with 30 implying 27 when empty. Use a dynamic-programming relaxation for the remainder of an exposed prefix. Branch on permanent bits only at first use up to a fixed depth. From that point a path with the same recent history, time and number of additional ranks can merge into another by **union** of the possible additional ranks (optionally separated by bit). On a previously fixed rank require its bit. On any other rank permit reuse when it is in the union, and permit a new rank at unit cost. Discard costs above the remaining capacity. Union may create spurious continuations. Every actual continuation is represented by induction. A dead frontier refutes the prefix, a nonempty frontier is inconclusive. Keep the two-million exact-node ceiling per arm and cell including compressed forced steps as before. Use the first panel as a necessary condition, retaining resets if extended. Keep diagnostics of relaxation work separate from branch counts. Choose state granularity and depth on controls before running this bound on the packet. Independently check emptiness, including by a weaker relaxation if sufficient. Exhaust small instances and retain positive known-rank controls. If capacity 30 fails, report the 27 subtest separately. A verified rejection only at the smaller sizes leaves 37 UNKNOWN.

Settings fixed on two Python Random(725) no-double panels (independent draws from the 82 eligible labels, c1, D9 gather, m=3 then 4). Short recent history alone often let the rank union saturate. Instead group by actual history, number of new ranks and a small checksum of the new (rank, bit) pairs. Each rank carries a subset of {absent, 0, 1}. On using it, constrain this component to the bit taken, charge only transitions from absent, merge componentwise by union. Hash collisions can only weaken this proof. Use E1 alone, branch through 19 first uses (1,048,575 exact nodes at most), then propagate unions. Use 6-bit XOR checksum, refine **only nonempty** abstract results using 8 then 10 bits. Independent audit uses its own modular sums, 7 then 9 then 10 bits. Fixed prefix reused for refinements. Try 30 first and 27 only if 30 is unproved. No 37-rank conclusion from these projections. Count union work explicitly. Controls include all small transitions, true paths crossing the boundary with both repeated and new ranks and projected no-double pilot samples. A final live union is UNKNOWN, never evidence of a feasible key.

### Follow-up 4 — jointly charge two forks at the 37-rank limit

Fixed before testing. Widths four then three, all 12 cells each. Impose both raw copy intervals, keeping the complete common prefix and both forks. To obtain a necessary condition, after c49 retain only E1 (independent audit retains only W1). For each time form a finite table of the forced rank and two possible next states from the paired histories. A fork has two successive rank queries, a copy has a single query with mismatched ranks forbidden. Delete states with no possible continuation and merge equivalent transitions. Replay via direct histories in the opposite panel order, cross-check both encodings and small exhaustive controls including reachable positives. On each table use at most 19 two-way first-use choices before propagating the remaining rank domains. A forced first-use bit still spends one rank. Apply the same union argument, at most 2,000,000 exact search nodes per arm, reporting relaxed work separately. Use checksums sized on controls alone. Zero in both implementations excludes the copied windows at capacity 37. A cap, time limit or surviving abstract frontier remains UNKNOWN. No extension of the *unrestricted* result. Give priority to width four, where the copy restrictions are strongest. Leave at least 15 minutes for closeout within the three-hour limit.

**Follow-up 4 settings fixed before the paired packet runs.** Use 10, 12, 14-bit residues on both passes, refining only a live result. The first uses modular addition, the audit XOR, each on new (rank, bit) pairs. Use 150 seconds per cell per pass, no retry. In development the first small-support control alphabet left a class without a distinct substitute. I replaced it with AIMNOSTU plus space before target use. The initial tiny batch was all negative, so I included additional cases with true copies. In the first cost pilot three of four no-double pairs died before any search due to the positions of the two holes. I therefore constrained the first common glyph after each fork to fall outside both holes and the interval between them for the cost estimate. Those timings select the computational representation only.

### Follow-up 5 — last differing bit as a direct check on the local result

Fixed before evaluating the slot coincidences. For each stop, direction and start, tabulate equality of the two single-move inverse images at the stable slots of c29..32 and c37..40. Let j be the zero-based clock in the return at which the last differing retained fork bit would be oldest. Under copying the two indices must agree then. If the stable slots are equal and all newer bits match, the common newer permutations cancel, leaving the two inverse images at that slot equal. A mismatch eliminates this last-difference position. Compare the resulting necessary mask superset with Follow-up 2. Equality would give a short necessity proof. Any gap leaves the exact enumeration controlling. Verify against forward rows and swapped labels. This check is conditional throughout.

Follow-up 5 refinement, fixed after seeing a gap at c31 with D9 scatter. Step back to c30. A bit that will be the last difference at c31 must then be second oldest. Cancel newer shared moves and check all four two-bit inverse images at the c30 stable slot. Disjoint pairs grouped by the second bit would exclude this difference irrespective of the oldest bits. Otherwise keep the enumeration.

### Follow-up 6 — can a single changed letter cause a four-glyph fork?

Fixed before measuring rank differences. Repeat the local c25..49 projection of Follow-up 2, this time retaining both the four bits of rank **inequality** in each fork and the four class XOR bits. A differing rank is a changed letter under injectivity. Require the exact same copy intervals, common but otherwise arbitrary incoming history, one permanent bit per rank and both forks together. Compute the set of change masks and minimum changed positions, including whether either or both forks can be single substitutions. Verify via the independent bit-string construction, opposite join order, small full-table enumeration and projection back to every prior mask count. Same two-million bound per cell per traversal. This states only conditional local requirements. It cannot certify the prefix or any whole packet.

### Reproduction

Run at repository root with Python 3.9.6 standard library and Apple clang++ 21.0.0. No new dependencies or downloads. The 15 compact result files total 372,423 bytes, largest 247,436. The local check covers these unstaged files directly. The repository staged checker saw zero staged results. Paths below write native executables only in the worker's temporary folder. No generated data are needed for replay. Each script checks its controls internally or compares both data routes. Commands are shown sequentially. The two capacity passes can run concurrently, at most two heavy processes.

```sh
src=scripts/work/W725
out=generated/work_W725
mkdir -p "$out" results/work/W725
export TMPDIR="$PWD/$out"
for name in search single second project audit copy copy_audit
do
  clang++ -O3 -std=c++17 "$src/$name.cpp" -o "$out/$name"
done
python3 -B "$src/literal.py"
python3 -B "$src/faults.py"
python3 -B "$src/bounds.py"
python3 -B "$src/decision.py"
python3 -B "$src/single.py"
python3 -B "$src/single.py" other
python3 -B "$src/rejoin.py"
python3 -B "$src/coincide.py"
python3 -B "$src/capacity.py"
python3 -B "$src/capacity.py" other
python3 -B "$src/conditional.py" 10 150
python3 -B "$src/conditional.py" 10 150 other
python3 -B "$src/changes.py"
python3 -B "$src/check.py"
```

[Receipts](../../results/work/W725/) include input hashes and timings. In literal.json, rows run EN then FI in keyword order and give maximum length, complete panels and valid character total over offsets then panels. The first-fault stream hash commits two bytes per attempt, prefix length and forced absent slot (255 would mean success). In trees.json, the first failure uses zero-based panel and payload offset. Reason 1 means unequal copied ranks, 2 means rank overflow. Earliest and farthest count from one in prefix traversal order. The two singleton receipts start with status, node count. The first then has conflicts, over-budget, coverage failures, required singleton count and depth histogram. The second has maximum selected depth, required count and number of possible singletons with history/bit labels.

The literal fault replay in `faults.py` reproduces every hash. In faults.json, programs are zero-based signature IDs in EN then FI, keyword then offset order. Each of the 444 signatures is nine consecutive (length, missing rank) pairs in natural panel order. Capacity and conditional counts have fields in order of status (0 empty, 1 live, −1 capped), exact nodes, projection calls at initial precision, bins read, transitions written, merged transitions, final live prefixes, exact completions before projection, furthest query, calls per precision and, for conditional, exact early contradictions. A null counts field denotes a wall timeout.

The literal plants reset Random(725) once, use EN then FI, and iterate D9/D/D1, gather/scatter, c1/c3, widths increasing, keyword order, matched then opposite classes. Each draw chooses offset a, then a book start, then alternatives in alphabet order at c25..28 and c33..36. Plant lengths including frame are 112. Other synthetic drivers reset the same seed separately. The decision controls draw ten ranks, their bits and nine book starts. The singleton controls sample ranks, bits and nine strings of 120 indices per size. The pilot nulls used solely for selecting a computational representation are not a test of statistical significance.

Measured primary timings in seconds were 7.17 for bilingual controls, 6.87 for literal trials, 0.17 for root bounds, 20.27 for exhaustive/packet controls, and 1.64 for the primary trees. Follow-up 1 took 2.01 and 1.43 seconds including controls. Follow-up 2 took 9.03 seconds. Follow-up 5 took under a second.

## Results

### Reading and input checks

Both input routes give raw lengths 99, 103, 118, 102, 137, 124, 119, 120 and 114. They agree on all 1,036 labels. This leaves 1,027 queries for the c1 start or 1,009 for c3. After prefix sharing these become 918 or 916 queries. All shared lengths and the two return intervals check. The W671 rounded draw stream, deck, nine-card tail and the two W714 rows at each cursor agree with jump-ahead modular powers and inverse swaps. The D and D1 base decks coincide but the rows differ. No pair of cells becomes the same law even after exchanging the two bit names. The 1,312 named programs per cell reduce to 820 distinct maps of slot to bit when names are removed. Several keywords have the same number of in-alphabet characters.

**0 of 566,784 panel inversions finished**, hence 0 of 62,976 settings. The inverse-position replay matched the first absent rank and text of every attempted prefix. Physical forward replay verified the frames, all 283,770 valid characters and all first bad glyphs (the latter at their unassigned slots). Here is the full distribution up to the first contradiction. A prefix of length t means failure on raw c(start+t).

| t | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Panels | 369,792 | 143,160 | 32,181 | 13,879 | 5,321 | 1,507 | 850 | 65 | 24 | 5 |

I read the five longest fragments. All are EN27, D gather c1, m=3, W3, with rank 37 missing at c10. The last keyword is the eighth one in W709.

| Keyword | a | Prefix |
|---|---:|---|
| SALAKIELI | 20 | `HCZYESJUC` |
| KIRJOKANSI | 17 | `FB ZNIGVB` |
| TAIVAANNUPPI | 17 | `GC ZPAHSC` |
| TAIVAANNUPPI | 20 | `FBZYUTGRB` |
| EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE | 17 | `GA ZDIHSA` |

No sustained reading. FI30 stops by eight valid characters.

### When do the two panels synchronize?

Write p for the previous glyph's index in B. Let y be the **unshuffled** surviving index selected by reading r after the history moves. The emitted index in B is y + [y ≥ p]. Thus the exact two-output test is equality of these inflated indices. With equal histories and a common letter the y's are equal, and outputs agree iff y falls **outside** [min(p₁,p₂), max(p₁,p₂)). After m common letters the histories must agree. The previous glyphs can still differ. With common future text, the first equal glyph whose updated histories also agree guarantees lockstep from then on.

Equal previous glyph and history suffice for identical lists. They are necessary here too. The excluded glyph is missing from the list, and in each cell all history permutations, including the shorter starts, were distinct. A single equal output is weaker. With identical histories but distinct previous glyphs there is no universal finite deadline for the glyphs to agree. After any disagreement at equal histories and a common letter, the emitted B positions are adjacent, y and y+1. A further disagreement requires exactly the same stable index y, so the two glyphs must keep exchanging places. For example, with all bits zero, fork from a full history by choosing adjacent cards on one side of the common hole. Then repeat the rank mapping to the lower B position of that pair in the deleted list. That index keeps interchanging the holes. This uses at most three ranks.

All 1,536 planted pairs round-tripped, 337,920 characters. Independent digit/position inversion, physical lists and the inflated-index prediction agree. All 1,536 deliberately unused first slots failed. In each pair all four letters in **each** fork changed and both copied intervals were true plaintext copies.

| Planted replacement | Pairs | All c29..32 equal | All c37..49 equal | Both intervals equal |
|---|---:|---:|---:|---:|
| EN same bits | 384 | 260 | 250 | 171 |
| FI same bits | 384 | 235 | 240 | 148 |
| EN opposite bits | 384 | 2 | 1 | 0 |
| FI opposite bits | 384 | 4 | 2 | 0 |

All pairs matched by c49 and synchronized by the end. At c32, just 8 of 192 opposite-bit width-four pairs had the same glyph. There were 56 glyph agreements during unequal histories in the tested suffixes, and 1,008 disagreements with equal histories due to deletion. These are control outcomes, with no inference about the probability of the Eye pattern.

### Whole-packet trees and two independent rank bounds

The primary search on stable-slot prefixes and the alternate history traversal agree with 1,679,616 tiny full-table evaluations. These cover 209,952 decisions across all three-slot row pairs, both three-event wires, all widths and both arms, varying the limit 1..3. There were 53,298 free and 5,220 copy positives. Both traversals accepted all 192 small-support nine-panel positives, rejected all 96 broken copies and 96 capacity-one negatives, and returned UNKNOWN for 96 forced one-node caps.

| m | Free, 37 ranks | Copy, 37 ranks | Primary reason |
|---|---|---|---|
| 1 | 12 excluded | 12 excluded | Slot cover at root |
| 2 | 12 capped | 12 capped | 2,000,000 nodes each |
| 3 | 12 capped | 12 capped | Same |
| 4 | 12 capped | 12 capped | Same |

Across the capped free traversals 35,999,496 leaves hit rank 38. In the copy arm 18,167,290 hit rank 38 and 17,832,273 failed a copy. No inference from these truncated counts. The paired-history necessary test by itself passes every cell in forward and backward order.

**Width one.** Each full-history y needs one endpoint of the edge joining its two inverse ranks. Every y occurs. Each row is a permutation, so the directed edges form cycles. A cycle of length d costs at least ceil(d/2) ranks, including loops. Direct cycle counting and an independent two-state cover DP give these bounds for either direction and start.

| B cursor | Cycle lengths | Minimum |
|---|---|---:|
| D9 | 30, 28, 16, 4, 1, 1, 1, 1 | 43 |
| D | 64, 17, 1 | 42 |
| D1 | 28, 22, 20, 10, 1, 1 | 42 |

**Follow-up 1, width two.** For a unique history ab at y with rank bit d, every successor slot z needs its rank at history bd. Every full-history predecessor x needs its rank at 0a or 1a with bit b. The primary proof propagates singletons in these predecessor pairs, packs disjoint residual requirements and increases the minimum of 16 unique slots by any already forced excess over two incidences per slot. The audit drops the predecessor bit constraints and excess correction. It orders by successor count, packs disjoint predecessor pairs and uncovered slot domains, and tests for just 16 choices. Both fail in **all 12 cells**. No copy assumption. The primary used 166,634–311,913 nodes per cell, the audit 33,100–99,520 after filtering candidate additions. Every audit died by six selected singletons. Both retained all 936 three-slot nonempty bank/bit cases and 72 full-size plants at sizes 10, 18, 24, 27, 30 and 37. This proof resolves the capped width-two cases separately.

### Follow-up 2, local copy conditions

The following table gives **necessary and sufficient** class constraints for the restricted c25..49 problem with free incoming common history. Entries give the number of final changes in each four-letter fork that must keep their original bit. Earlier changes may match or differ independently. Every combination allowed by this table occurs. Neither c1 nor c3 supplies the earlier history to this projection.

| Cursor and direction | c25..28 | c33..36 | Allowed mask pairs for m=1,2,3,4 out of 256 |
|---|---:|---:|---|
| D9 gather | m−1 | m | 128, 32, 8, 2 |
| D9 scatter | m | m−1 | 128, 32, 8, 2 |
| D and D1, either | m | m | 64, 16, 4, 1 |

The E1 and W1 stable indices already coincide on both returns, including c29 and c37. The D9 exception permits one older bit still in memory to differ when both pulls give the same rank for the returning slot. The paired histories then flush that difference. This local possibility does not imply a solution with the actual prefix. Enumeration and the opposite bitset join agree on every count. The largest traversals including joins were 33,649 and 136,576 operations per cell. All 144 tiny checks agree with full bit-table enumeration after weighting unused entries, including 50 impossible and 94 possible cases.

### Follow-up 3, E1 alone excludes both alphabet sizes

**24 of 24 cells at widths three and four are impossible with 30 ranks, including every 27-rank subset.** The conclusion uses no E1/W1 copy assumption. Any legal packet would have a legal E1 prefix in the same bank.

To see why the projection is sound, follow an arbitrary legal path. At the prefix boundary every new rank is absent. Its first use increments cost, updates the residue and changes that rank's component to its actual bit. A repeated rank can take its actual bit at no cost. For a merge, every component of every entering path remains among the permitted values. Thus the legal path would still occupy a live bin at the end, regardless of checksum collisions. Both engines have zero such bins. This argument needs only existence and makes no uniqueness assertion.

| Pass | Exact prefix nodes per cell | Prefixes at depth 19, total | Relaxed state updates | Of these merged | Prefixes needing a second projection | Third |
|---|---:|---:|---:|---:|---:|---:|
| XOR, 685.84 s | 1,048,575 | 12,582,912 | 78,125,926,280 | 7,686,816,643 | 135,155 | 0 |
| Modular sum, 998.41 s | 1,048,575 | 12,582,912 | 77,538,399,850 | 4,191,597,080 | 484 | 0 |

These are separate follow-up computations. The two-million limit counts branch-tree nodes, with **billions of additional DP operations** over the merged arrays. The original 37-rank trees stay capped. The audit uses reversed bit order and stores the intersection of mandatory ranks instead of the union of possible absences. Both controls agree with brute force on 9,748 tiny decisions including 6,850 positive, and preserve the true continuation in all 48 deliberately restricted first-prefix controls. Those positive controls check projection from known paths, without a claim to have searched every prefix.

### Follow-up 4, paired capacity

**All 12 width-four cells fail even at 37 arbitrary ranks under the copy assumption.** This uses one full wire plus the other through c49. Neither the 17 equal glyphs alone nor the local mask result suffices. The common opening and the cost of the different ranks in both forks matter. The forward compiler expands reachable pairs of histories. The reverse compiler starts with all suffixes of the right lengths and works backwards. They agree on the resulting queries and possible bit transitions up to renumbering. Paired updates have one query for a required equal rank and two at a fork. The output alphabet and class bits are never chosen by a language score.

| m=4 pass | Exact nodes per cell | Total projected prefixes | Union transitions | Merged | Third projections |
|---|---:|---:|---:|---:|---:|
| Retain E1, modular sum | 1,030,707–1,048,381 | 6,081,494 | 45,433,569,904 | 143,754,227 | 7 |
| Retain W1, XOR | 1,032,997–1,048,413 | 6,109,457 | 45,435,354,582 | 142,885,889 | 2 |

Both passes matched the 357 positive and 3,531 negative tiny decisions, preserved 48 bilingual small-support copies (37 with unequal glyphs somewhere in the copied text) and retained all 24 first-prefix controls using all 37 ranks. Through width four including those controls, the respective runs took 496.19 s and 747.12 s. Both use a separate 150 s wall cap per cell.

**All 12 width-three cases remain UNKNOWN at 37 even with the copy assumption.** With the E1 tail, D gather at c1 and c3 ended empty in 144.64 and 114.14 s. D scatter at c3 left one live prefix at the finest precision in 110.90 s, which may be an artifact of merging. The other nine timed out. The W1 audit timed out on all 12, so neither of the two one-sided negatives receives exclusion credit. The complete passes took 2,216.09 and 2,547.38 seconds including widths four and three, with no retries.

| Final verified exclusions | m=1 | m=2 | m=3 | m=4 |
|---|---:|---:|---:|---:|
| At most 30 ranks | 12/12 | 12/12 | 12/12 | 12/12 |
| At most 37 ranks | 12/12 | 12/12 | 0/12 | 0/12 |
| At most 37, both copies required | 12/12 | 12/12 | 0/12 | 12/12 |

Every cell outside these exclusions is UNKNOWN. No cell has been shown feasible on the full packet.

### Follow-up 5, the last differing bit

The single-move inverse test explains 44 of 48 cells immediately. For D9 gather the only such coincidence in the two four-slot lists is c29 (stable slot 36). For D9 scatter it is c37 (14) and potentially c31 (19). But c30 has stable slot 21 and D9 scatter gives the four two-bit images 47, 1, 3, 30 in 00, 01, 10, 11 order. They are all different, ruling out c31 in the four remaining cells. Neither D cursor has any such coincidence. This also supplies a direct check on which unequal histories the paired test can discard.

### Follow-up 6, how many letters change?

Under the same **local** assumptions, every admissible pair of forks changes at least two letters in c25..28, at least three in c33..36 and **at least six in total**. Across the 48 cells, 30 require eight changes, 16 require seven, and two admit six. For the still-open width-three copy cases, the minimum counts are below. Both starts have the same local bounds because the initial history is free.

| Cursor | Gather, first + second | Scatter, first + second |
|---|---|---|
| D9 | 3 + 4 | 4 + 3 |
| D | 3 + 4 | 4 + 4 |
| D1 | 2 + 4 | 4 + 3 |

Only D1 gather m=3 reaches six, changing c25 and c27, then all of c33..36. Even in that case, the first fork's class bits differ **only at c25**. No single-letter replacement can cause either four-glyph fork here. This says nothing about edits if the copy premise fails or text is shifted. The high nibble of each code in changes.json marks rank differences, the low nibble class differences. Both checks and all 144 tiny cases agree, and summing out the high nibble recovers every Follow-up 2 count (18.90 s).

## Limits

The exclusions concern the specified seeded rows, order of composition, two starts, stable deletion, empty reset and injective fixed letter positions with permanent binary classes. Distinct indices cap the number of used symbols, regardless of which alphabet characters were absent. Homophones, other rows, longer histories, different deletions and nonpermanent classes are outside scope. Equal glyphs do not establish equal letters. The copy results explicitly assume both returns are identical text. A capped search or a live union cannot distinguish an impossible model from a viable one. No statistical lead, plaintext, fitted Eye key or gate credit.

## Next

- For the open three-bit copy arm, propagate a shared rank domain **backward** from both panels' later segments before projecting forward. Test on small exact controls and full 37-rank plants first. Estimated 2–3 CPU hours for development and a first comparison.
- For unrestricted widths three and four, test whether partitioning the rank union by remaining class capacities and combining independent panel bounds can certify a threshold above 30. Estimated 1–2 CPU hours for a synthetic pilot.

WORK_SUMMARY id=W725 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=77
