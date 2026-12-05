# W398 — Measure how many matched columns support the January collision proof (Codex worker, GPT-6.2 Sol, 2026-12-05T07:21:51Z–2026-12-05T08:40:31Z UTC)

## Result

Silencing January's registered one- and two-run collision checks takes at least 17 and at most 24 matched read-column deletions.
Every single-column deletion leaves at least 22 colliding run pairs with integer proofs.
The exact minimum remains UNKNOWN after the capped search. The 24-column mask clears all 55 checks, with the full deck's compatibility still open.

## Test as fixed before running

Frozen at 2026-12-05T07:22:46Z, before opening either derived carrier or running a deletion test. I2159-1 in [IDEAS.md](../IDEAS.md) identifies registration dependence. Targeted searches of that ledger and the research map found the catalogue question and earlier near-copy work on other inventories. [W371](WORK_W371.md) already checked the unchanged January collision inventory and minimized contiguous spans for one selected proof. W398 instead minimizes the number of masked physical matched read columns needed to silence the entire one- and two-run inventory.

Reconstruct January 50/5 by the W371 physical JSON and CSV gap-signature routes. Preserve the whole-core links, zero-based framed E4:68 unlink, natural panel order, shared reset chart and fixed top read immediately after an action. Freeze all W371 maximal forward runs of at least two matched actions, including distinct starts in the same panel and the preceding read when both reads are named. Each deletion masks the unordered pair of physical read coordinates, with zero-based framed panel positions. It removes every occurrence of that exact coordinate pair. Two distinct physical column pairs with the same glyph values remain separate deletion candidates. The action words and run boundaries never change.

For each retained mask, deduplicate identical glyph edges only for testing a run's partial map. Recompute the allowed dihedral signs, with rotation possible for identity edges, disjoint paths or a full prime cycle as applicable, and reflection possible exactly when inversion gives a consistent involution with at most one fixed point. Check each frozen singleton and unordered pair. The registered W371 collision test uses only rotation-forced runs. A subset with any other sign state is inconclusive in this menu. For eligible subsets test whether the homogeneous equations `x_b - x_a = d_r` force `x_g = x_h` over F83 for distinct labels, eliminating offsets per run. Use a sparse incidence or graph implementation for search and a separate explicit-offset Gaussian elimination for audit, including complete forced-equality sets at the upper witness. Check each proof used by the search from its actual retained columns and a reflection obstruction. Record any integer identity by directly summing the original offset rows, with every offset cancelling. Independently replay the published W371 short integer proof through its physical read columns.

Search the exact monotone deletion problem by accumulating verified supports. Any successful mask must hit each support. Optimizer candidates and disjoint-support bounds can guide search. Exactness requires a finite checked cover of every smaller budget, branching on members of an unhit support and permitting checked packing or cardinality leaves. A fully checked upper witness is a mask with no collision in a complete recensus. A cap or failed replay leaves the corresponding endpoint UNKNOWN. This measures distance to silence this finite menu. It does not decide the feasibility of the surviving partial charts or revisit W371's separate full-law proof.

Before the target search, exhaust all deletion masks on deliberately small F3/F5 inventories built from paired partial injections. Use brute coordinate charts and signed rotations to check local signs, and independent explicit-offset elimination to check the linear collision rule; an all-different brute-force failure alone does not count as a certificate. Include a known one-column damaging case and a case that repeats one physical column ID across runs. Audit the eight existing seed-replayed W371 legal dihedral incidence controls and their matched arbitrary-permutation arms. On the legal sheets check the zero mask, every one-column mask and the supplied physical witness; require zero false exclusions. On arbitrary sheets run matching censuses, recording deterministic counts without a tail probability. The control incidence can use the registered Eye action labels, with the target glyph rows held back from the search until qualification. Count all 10 singletons and 45 unordered pairs if the reconstruction agrees with W371.

Cap search at 3,600 CPU seconds and audit at 600 CPU seconds, with at most two heavy processes. Preserve compact results. Start with one structural test, with no cipher-key fit or decryption. A checked positive distance is evidence about the robustness of this specific Eye registration; it makes no statistical or readability claim.

Implementation recorded at 2026-12-05T07:29:54Z before the Eye deletion search or any target census. The fast route uses a spanning forest of the glyph equations to express differences using at most two offsets, then uses a rank-at-most-two cycle basis to eliminate the offsets and return an explicit row sum. The master tries up to 16 deterministic greedy masks, then visits increasing cardinality budgets with exact support branches, memoized states and checked disjoint-support leaves. Each omitted branch and each packing is independently replayed from the serialized supports. Tiny masks with an originally impossible rotation still qualify individual sign and collision decisions. The monotone cover applies when all original runs admit rotation, since removing equations then cannot eliminate the original rotation embedding or create a missing reflection obstruction. No numerical optimizer dependency is needed.

## What was run

Run the following commands at the repository root with the preinstalled Python 3.9.6 and Clang 21, after creating `generated/work_W398/` and `results/work/W398/`. The pure-Python exact search and audits require only the standard library. The W371 scripts are imported without executing their entry points. Each command writes only within the W398 paths.

The tiny inventory uses seed 20261205398. The eight incidence controls replay W371 seed 20261205371 and take the first eight admissible sheets within 64 draws. The native walk and its 32 sampled masks use seed 39820261205, reduced modulo 2³² for the native generator. The disjoint packing tries use seed 398202612. The target selection rule uses no randomly chosen threshold.

| Command | Work | CPU seconds |
|---|---|---:|
| `python3 -B scripts/work/W398/mask_audit.py controls` | Tiny exhaustive masks, two-carrier incidence, and eight matched incidence pairs | 70.423 |
| `python3 -B scripts/work/W398/mask_search.py target` | Primary exact support branch. Process hit the hard cap before export | 3,600 hard cap |
| `python3 -B scripts/work/W398/reflection_cut.py` | Minimum sign cuts, 1,024 restricted run selections, controls, and upper recensus | 5.073 |
| `clang++ -O3 -std=c++17 -Wall -Wextra -Wpedantic scripts/work/W398/repair_walk.cpp -o generated/work_W398/repair_walk` | Build the optional upper-witness helper | — |
| `python3 -B scripts/work/W398/repair_walk.py` | Native score audit and fixed-cardinality walk | 18.799 |
| `python3 -B scripts/work/W398/integer_census.py` | All single-column masks and complete integer row sums | 30.711 |
| `python3 -B scripts/work/W398/bounds_portfolio.py` | Tiny branch-cover qualification, disjoint supports and two-run repairs | 23.726 |
| `python3 -B scripts/work/W398/portfolio_refine.py` | Half-weight cover and one-/two-run neighborhoods | 2.601 |
| `python3 -B scripts/work/W398/portfolio_refine.py --wide` | Three-/four-run neighborhoods | 12.080 |
| `python3 -B scripts/work/W398/mask_audit.py target` | Fresh CSV replay of the verified interval, all 55 checks, and the published short proof | 0.579 |

### Follow-up — Bound the cost of restoring a reflection sign

Fixed at 2026-12-05T07:31:15Z while the primary support search was still producing lower bounds. For each run, enumerate the two-edge reflection obstructions, using all physical copies of each glyph edge. Find the cheapest cut hitting every obstruction by exact branching on these small local graphs and independently verify the surviving sign. Exhaust all 1,024 subsets of neutralized runs and retain the least-cost union that covers every collision in the zero-mask menu, with a full explicit-offset recensus. This gives a concrete upper witness even if the global search caps. It is an exact optimum only for the restricted strategy of neutralizing a run in every initially colliding pair. Qualify against the tiny exhaustive examples and the matching legal incidence controls. Keep the work inside the original cumulative search and audit CPU caps.

### Follow-up — Seek witnesses that keep a run's rotation forced

Fixed at 2026-12-05T07:33:22Z after the 27-column reflection-cut witness and while the branch cover remained open. Start from the two minimum reflection-cut run choices. Try successively smaller budgets by fixed-cardinality swaps, prioritizing columns from a still-colliding run pair. Score only the number of colliding registered subsets. The native oracle must match the independent explicit-offset census on the tiny monotone cases, both 27-column masks, the unmasked Eye and a fixed set of 32 seeded masked Eyes before accepting a new witness. Every proposed improvement gets a fresh full explicit-offset recensus. Failure to improve is UNKNOWN. This bounded heuristic supplies only an upper witness. Use up to 60 additional CPU seconds overall, which fits the original search cap with the primary deadline and the measured reflection-cut cost.

### Follow-up — Census every one-column loss and the integer subinventory

Fixed at 2026-12-05T07:36:49Z before an Eye single-column or complete integer census. Evaluate the unchanged and every one-column mask over the full registered menu. For each F83 equality, use integer row-echelon reduction of the original explicit offset equations to decide whether `x_b - x_a` is an integer row combination. Check each positive with its signed sum and no residual offset. Independently determine integer membership by a spanning forest and the lattice of two-dimensional offset cycles, using gcds of determinants in rank two. On the tiny inventories check the integer positives and their subset relation to the field result. Reproduce the zero-mask field result and test whether any one-column deletion silences the complete menu or the stronger integer-only subinventory. Report counts and ranking of losses descriptively across all columns. Include only permitted target/certification work in the aggregate 600 CPU-second audit cap.

### Follow-up — Seek disjoint proofs and exact two-run repairs

Fixed at 2026-12-05T07:39:45Z after the 26-column swap search produced no witness. Use up to 35 remaining search CPU seconds. First build disjoint packs of short supports, starting disjoint recensus from the empty mask and favoring supports that consume few of the per-run reflection-cut columns. Each verified disjoint pack of size N is a branch-cover leaf excluding budgets below N. Also construct one integer-only pack. Then hold all columns outside one or two chosen runs fixed at each 27-column witness and use the exact same support branches to see whether fewer within-run deletions can work. A failed trial refers only to the frozen outside mask. Check any improvement by full independent field recensus. Exhaustive tiny optima still qualify the underlying selector and branch verifier. No endpoint change or extra transport menu.

At 2026-12-05T07:42:21Z, the portfolio had produced packs of 16 field and 15 integer supports and a 24-column upper. Within 14 further search CPU seconds, try replacing one unit-weight support with a group of half-weight supports disjoint from the other fifteen. Check that the total weight charged to every column is at most one. Every deletion must still hit each support, so the rounded-up total weight is a checked lower bound. Independently reprise the restricted repair search from the 24-column witness, restoring the full menu at each proposed improvement. Neither test changes the main minimum or implies an exact disposition unless the checked endpoints meet.

At 2026-12-05T07:44:19Z, the weighted leaf had proved a lower bound of 17 and all 49 nonempty one- or two-run neighborhoods of the 24-column witness had been closed. Spend at most 14 final supplementary search CPU seconds on neighborhoods of three and four runs, revisiting the same cardinality rule and independent verification. An exhausted neighborhood is conditional on the outside mask. The remaining search allocation belongs to the primary branch cover.

## Results

### Qualification and frozen inventory

| Field | Tiny examples | Deletion masks | Masks with a registered collision | Verified concrete supports |
|---|---:|---:|---:|---:|
| F3 | 33 | 2,384 | 0 | 0 |
| F5 | 35 | 6,564 | 821 | 1,061 |

Literal injective charts and both signs qualified the tiny local decision. Explicit offset elimination agreed on all 67,372 tiny subset checks. The known shared-column example has minimum one. A field test with four runs of two different shapes has minimum two despite cross-pair certificates. Two copies of the same glyph edge at distinct physical columns survived either single copy's deletion. The monotone cover also matched the exhaustive optimum on all 32 tiny examples where every original run admitted rotation.

The eight W371 legal incidence sheets replayed 8,216 supplied post-action reads. They produced zero exclusions in 113,960 checks across their 2,072 zero-/one-column masks. Their eight matched arbitrary-permutation partners used the same menu and number of masks. They produced 181 colliding subsets at zero deletion and 46,793 across all masks, including at least one collision on each mask. These are deterministic control counts over overlapping subsets. [Controls](../../results/work/W398/controls.json).

The independent reconstructions agree on 1,036 framed values, 1,027 post-action reads, 18 patterns, 39 instances, 248 direct action links, 862 action classes and 165 repeated-action ties. The ten frozen runs carry 258 distinct physical read-column pairs. Every run admits rotation and rules out reflection on the unmasked input. There are ten singletons and 45 unordered pairs. The upper and lower witnesses use this full 55-check menu.

| Run | First matched framed step | Second matched framed step | Actions | Read columns | Minimum deletions admitting reflection |
|---:|---|---|---:|---:|---:|
| 1 | W1:30 | E2:35 | 22 | 23 | 4 |
| 2 | W1:34 | W1:64 | 26 | 27 | 3 |
| 3 | W1:34 | E2:74 | 18 | 19 | 1 |
| 4 | W1:64 | E2:39 | 18 | 19 | 4 |
| 5 | W1:64 | E2:74 | 18 | 19 | 1 |
| 6 | E2:39 | E2:74 | 24 | 25 | 2 |
| 7 | E4:69 | W4:72 | 32 | 33 | 6 |
| 8 | E4:69 | E5:70 | 29 | 30 | 6 |
| 9 | W4:36 | E5:35 | 31 | 32 | 5 |
| 10 | W4:71 | E5:69 | 30 | 31 | 9 |

The preceding observations participate in each run, including at an unlinked action when its read precedes a registered common run. All positions are zero-based in the framed panel. The table numbers runs from one, while the JSON receipts index runs and physical column IDs from zero. [Column inventory](../../results/work/W398/controls.json).

### Single-column loss and exact integer sums

The unchanged field census reproduces W371's 0 colliding singletons and 25 colliding pairs, with 1,200 forced glyph equalities counted across the pairs. The complete integer lattice finds an original-row sum in each of the 25 pairs. W371 had lifted one selected field equality in 20 pairs. Three of the remaining pairs have an integer lift of W371's selected equality, `x₃ = x₁₁` in each of (7,8), (7,10), and (8,10). In the other two, `x₅ = x₆₇` in (2,10) and `x₁₁ = x₁₈` in (6,7) give different integer witnesses. The complete integer count is 1,133. Run pairs (2,10), (3,10), (6,7), and (6,8) account for all 67 field equalities without an integer lift in their corresponding row lattices. The two integer methods agreed on all masks.

| Colliding run pairs remaining | Field masks | Integer masks |
|---:|---:|---:|
| 25 | 239 | 238 |
| 24 | 18 | 19 |
| 22 | 1 | 1 |

The sole deletion leaving 22 pairs is W1:43 paired with E2:83. The published short proof has eight distinct physical columns after cancelling its intermediate explicit-offset rows and including its two sign obstructions. Masking any one of those eight columns leaves 17 to 25 colliding equalities within the same pair of runs. No single-column mask silences either inventory. [Complete census and row sums](../../results/work/W398/integer_census.json).

### Global bounds

For an eligible run, each retained edge imposes `x_b − x_a − d_r = 0`. Path sums express coordinates in each connected component using a free origin and the two run offsets. Cycles then give homogeneous equations in the offsets. Two glyphs in the same component collide exactly when their offset difference belongs to the cycle row span. Distinct components have independently free origins. The separate explicit-offset matrix checks both these decisions, and the integer census replaces the field span with the original integer row lattice.

Each saved support contains the two-column reflection obstruction for every participating run and the columns in its collision sum. Removing columns leaves any earlier legal rotation available, and every untouched support still proves a collision. In the exact cover, a deletion mask must take some column from an unhit support, so every such column gets a branch. A state can also close by exhibiting more pairwise disjoint unhit supports than remaining deletions.

The reflection-cut construction exhausts all 1,024 run subsets and finds two choices of cost 27. The native oracle agrees with 5,100 tiny mask censuses and 35 Eye mask censuses. Its 215,296 proposals at budget 26 reach one remaining colliding pair and yield no upper improvement. The structured repair changes four deletions in run 9 to one and leaves run 7 unchanged in the 24-column witness. The later exact one-/two-run neighborhood screen closes 49 nonempty conditional neighborhoods at that witness. The three-/four-run trial hits its time cap before completing a neighborhood. [Reflection cuts](../../results/work/W398/reflection_cut.json), [Native walk](../../results/work/W398/repair_walk.json), [Repairs](../../results/work/W398/bounds_portfolio.json), [Refinement](../../results/work/W398/portfolio_refine.json), [Wider probe](../../results/work/W398/portfolio_wide.json).

The 16 disjoint field supports and 15 disjoint integer supports produce separate checked packing leaves. Replacing one unit-weight field support by three half-weight supports yields total weight 33/2. Every column has total weight at most one, so even 16 deletions cannot hit all the weighted supports. The integer rows alone contribute weight 31/2 and require at least 16 deletions. The fractional leaf loads 105 columns at one and ten at a half. A 17-column solution therefore lies entirely among those 115 columns, with one deletion in each unit-weight support and two for the three half-weight supports. The weighted bounds and 24-column upper hold independently of the primary search outcome. The 24-column witness leaves runs 4, 5, 9 and 10 rotation-forced. The six remaining eligible pairs have no forced equality over F83.

The primary search used 218 learned supports and printed an internal lower bound of 18 after processing budget 17. Its 3,530-second search deadline left 70 CPU seconds inside the process cap for proof handling, but the process exited with status 152 before saving the cover or a target receipt. That internal bound has no independent replay and earns no credit. The supplemental search commands used 62.278 CPU seconds. The independent proof and upper witness in the compact receipts give the verified interval `[17, 24]`. The older short certificate also replays from CSV, and deleting one of its row terms is rejected. [Weighted proof](../../results/work/W398/portfolio_refine.json), [Independent interval audit](../../results/work/W398/target_audit.json).

I added a checkpoint after the capped attempt so a future run saves each lower bound's support premises before trimming its full cover. This checkpoint explicitly requires cover replay. A tiny one-column case exercised the new callback. The Eye results above are from the original execution. The eight compact receipts total 113,821 bytes, and the native test binary was removed.

## Limits

The measured quantity is the minimum for silencing the registered one- and two-run, rotation-forced collision inventory under deletion of aligned physical column pairs. The original January 50/5 action graph, the E4:68 unlink, the common reset chart, and fixed post-action read stay in force. A collision-free mask can still violate higher-order transport constraints, different sign constraints, or the full model. No key fitting, plaintext search, recovery-gate work or new decryption output took place.

## Next

Resume at budget 17 using the 115-column reduction and the 24-column witness. Use incremental support constraints with a checkable cover, and preserve each lower proof before advancing. Estimated cost 60–90 minutes.

WORK_SUMMARY id=W398 verdict=SIGNAL readable=no gate=none eye_data=yes minutes=79
