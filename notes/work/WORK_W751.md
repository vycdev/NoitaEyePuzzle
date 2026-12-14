# W751 — Cancel a common mask across four-letter verse blocks (Codex worker, GPT-6, 2026-12-14 14:13:06–15:12:16 UTC)

## Result

No pair of word-start passages from either Kalevala edition fits E1 and E4 for 20 blocks in any of the 15,552 settings.
Counting ordered pairs and repeated settings, 236 matches survive 14 blocks and none survive 15.
Even allowing arbitrary starting positions, both with and without spaces, at least five of 30 aligned blocks would have to change under the tested charts.
This excludes those excerpts under the stated rules. It gives no reading and leaves other sources and unrelated ciphers open.

## Test as fixed before running

Protocol written 2026-12-14 14:13:48–14:14:22 UTC, before loading the Eye data. [Batch 44 and W751](IDEA_QUEUE.md#batch-44-2026-12-14t134902z-ranking-job-by-worker-1), Tier 1. This is a supplied-excerpt decision. All nine panels and the openings were exposed previously. No held-out claim, key or mask recovery, inference of uncribbed letters, gate trial or statistical selection. Only the worker's W751 note, scripts, results and ignored generated directory are writable for this job.

Targeted grep of notes/IDEAS.md and data/research-map.json for W728, W733, four-letter blocks, twelve trits, GF(3), right kernels and masked Kalevala found no exact prior. IDEAS 1158-TERNARY81 and 1169-GOLAY81 use a fixed inventory. [W728](WORK_W728.md) tests packing and positional permutations and [W733](WORK_W733.md) cancels a common mask with feedback on scalar letters. Here the mask is a vector, with arbitrary invertible linear mixing of all twelve digits.

* Use scripts/work/W728/packing.py and independent.py with W709 and W721. Check every data/derived/messages.json glyph in E1 W1 E2 W2 E3 W3 E4 W4 E5 order against separate base-five reconstruction from data/derived/trigrams.csv. Check c1,c2 = 66,5 and common prefixes of 24 and 20 from c1 on the first and last triples. Replay results/work/W671/deck.json from identity with s = 234899046, p = 2147483647. Before each descending swap i = 82..1 advance s = 16807s mod p and swap i with floor((i s + floor(p/2))/p). Check c0 from slots 74..82, external. The deal is a control only.
* Use B = D9 after nine draws at 1465118639, D after 82 at 278659395 or D after one further R(1) at 1914101305. From each continuation shuffle a fresh identity 0..81 once by the same law, i = 81..1. Use that list or its inverse consistently as code to slot. Reset each panel. Preserve fields before c1 or c3, with t=0 there. SD takes the zero-based slot y in fresh B omitting the previous glyph, initially B[0] or 5 respectively. Verify all traces by independent forward operations. Invert slots to codes, replace 81 by one v = 0..80 common throughout. Both spellings always allowed. Use 60 then 90 payload glyphs of E1 and E4, no tails or padding. Three codes per block in order, four high-first trits each.
* Use data/reference_texts/kalevala_english_pg5186.txt and kalevala_finnish_pg7000.txt separately including front matter, NFC uppercase, runs outside A–Z (FI adds ÅÄÖ, omits Q,X,Z from the allowed set before normalization) to one space, trim ends. Space last. Move distinct allowed letters of each of W709's eight KEYWORDS to the front in encounter order, preserving unused order. Every word start with 120 characters available, including offset zero, all ordered pairs in the same book and key, equal and overlapping offsets and repeated passages included. Four successive letters make each column of X, three high-first trits per letter. Menu 3 × 2 directions × 2 frames × 81 values × 2 books × 8 keywords = 15,552 cells.
* Require output Mx + k[i] over GF(3) with one invertible 12 by 12 M and any common vector per block. Subtract E4 from E1 to get Y. Join X on equality of XN for a basis N of the right kernel of Y at 20 blocks, using two independent vectors first and caching identical kernels. Require rank(X1−X4) = rank(Y). Count ordered pairs by stage. Only extend these same pairs to 30 blocks at the same parameters, allowing any M consistent with the whole span. A second index uses pivot dependencies with direct row reduction and checks full joins and decisions. Include diagonals analytically where possible. No text or parameter selection.
* Necessity follows by subtraction and invertibility. Conversely let T = X1−X4. TN = 0 implies ker Y ⊆ ker T, so Yu ↦ Tu is well defined on im Y. Rank equality gives equality of the kernels by nullity, hence a bijection. Extend its inverse to an invertible map of the ambient spaces by completing bases on each side. The residual of either panel under this map is then the same vector at each block. This proves sufficiency even below full rank, since the spelling of v carries no other constraint.
* Controls seeded by Python Random(751). Exhaust tiny GF(3) matrices against explicit invertible maps. Plant English and Finnish supplied passages with nonperiodic masks, both spellings, deficient and full ranks, changed columns, repeated and equal offsets. Check both indexes against direct enumeration on small lists. Require all checks to pass. Cap at 2,000,000 candidate joins per cell and 1,800 CPU seconds per traversal. A cutoff, failed control or disagreement leaves affected results UNKNOWN. An empty verified tier rules out exactly the corresponding supplied passage family. Any 30-block match warrants follow-up only, no positive claim from agreement. No p-values or literal decryption trials.

### Follow-up 1 — arbitrary offsets and damaged blocks

Fixed 2026-12-14 14:21:26 UTC after both primary counts. Keep E1/E4, 30 blocks, the 12 mechanical cells, each book and each key. Take **all** 120-character windows, both in the normalized book and separately after removing spaces without changing the rank chart. Allow any corruption of the difference in up to four whole blocks, even a different error in each coordinate. Also drop every block in which either panel uses code 81, allowing even unrelated values at these positions. No fit or reporting of the error positions. A rejection here bounds the number of substituted letters at fixed alignment too, since each letter affects at most one block. It is not a glyph edit distance.

For n remaining positions precompute a deterministic cover of all sets of four deletions by supersets leaving at least 15 intact positions. Use grouped subsets or greedy covering and independently enumerate all four-sets to certify coverage. For every retained set test equality of row spaces on just those columns. Any true pair surviving four deletions must pass on some retained set, by restriction of M. If needed, check surviving pairs by exact deletion on the full n positions. A zero count across the cover excludes even four arbitrary errors. No extrapolation from positive subset counts. Equal offsets may be eliminated analytically by nonzero rank. Count unordered nontrivial candidate joins by set, include both directions in any final pair counts.

Use two independent projections and indexes with complete signature checks for collisions and exact rank verification. Check against small exhaustive pair lists, both books with four bad blocks, repeated passages and direct coverage. Up to two million candidate joins per index cell and 1,800 CPU seconds per full traversal. Time a pilot on the same inputs to choose implementation only. If four is infeasible, prioritize certified coverage of three, then two, then zero deletions and mark larger unfinished claims UNKNOWN. No statistical claims. Fresh Python Random(751).

Implementation fixed before running Follow-up 1. Label remaining blocks 32−n through 31 in five binary coordinates. Every four labels admit a nonzero common orthogonal vector over GF(2). Retain blocks with dot product one. There are 31 such tests, each retaining 13 to 16 labels since at least 27 labels remain and 1,2,3 cannot all have dot product one. If short, branch on adding any one of five distinct omitted blocks, at least one of which is clean. Repeat until size 15. Use any common 14-column subtest as a prefilter before checking each such extension. This use of binary labels is only to cover omissions, all text and code calculations are ternary.

### Follow-up 2 — unknown alphabets on both sides

Fixed 2026-12-14 14:26:38 UTC while the damage test runs, before enumerating these joins. Add the opening partners W1,E2 and W4,E5 to E1 and E4. This strengthens the source assumption but removes **both** chart choices. Keep SD on D9,D × c1,c3, 30 complete blocks per panel in a single edition, 120 characters from every offset, spaced and separately unspaced. Permit any fixed permutation of slots to codes, one arbitrary duplicated value and free spelling. Permit arbitrary injective letter charts, even different charts by letter position. Keep a common invertible M and arbitrary common k[i]. Test necessary conditions only. W728's pooled tests rely on exposed individual letter positions, which unrestricted mixing hides.

1. For each triple require equal four-letter blocks if and only if all three slots in the corresponding output block are equal after collapsing one common unordered pair of slots. Use the raw shared prefix of complete blocks to index every possible triple, then test this equivalence including later returns, equal offsets, overlaps and repeated text. Unequal slot pairs in comparisons with equal text force the same collapsed pair. In comparisons with unequal text, already identical slots contradict and a single distinct unequal slot pair forbids that collapse. If two triples survive separately, require the same pair constraints on their union, including E1 versus E4 and all other cross comparisons.
2. Further, any legal mixed block is an additive sum of four functions of the individual letters plus k[i]. Relax the functions to arbitrary 12-vectors. Let D have columns of **one-hot letter differences** stacked by position for all five other panels versus a reference at matching clocks. For output phase j let S_j have corresponding one-hot slot differences. For every u in ker D the unknown slot chart must send S_j u to zero, in every trit. Stack all three sets of constraints. Slot rows identical in the common solution space force identical values. More than one forced pair, a forced pair conflicting with the block conditions, or too little dimension for 81 distinct values is impossible. Do not recover any chart. A contradiction at an earlier necessary test suffices. Failure excludes this six-excerpt extension only, a survivor is inconclusive.
3. Independently index repeats and check equality patterns by explicit merges or direct graph constraints. Verify any linear rejection by a separate elimination order or replayable dependencies. Exhaust miniature collapses and use bilingual supplied examples with common openings, arbitrary maps, masks and both spellings. Check planted linear constraints including a true collapse and a forced collision. Keep 2 million candidate joins per cell per stage and 1,800 CPU seconds per traversal. If joint counts exceed cap, also test the two directions separately on the individual triples. For fixed Y and unknown letters require each position's letter differences to annihilate ker Y, forbidding forced equalities of distinct letters. For fixed keyed text and unknown Y substitute the 12 trit text rows for D above. Report any residual UNKNOWN explicitly. No decipherment or statistical claim.

Implementation note, after the direct triple loop reached its cap on E4/W4/E5. The capped enumeration is UNKNOWN. A preliminary forward pass on the D9 first triple was empty. To certify counts without increasing the cap, count by three pairwise equality masks. Each distinct legal mask triple defines three graphs on offsets in a common prefix group. Count triangles by adjacency bit sets and independently by matrix products. Compute counts even for the second triple, but stop the six-panel test at the first certified contradiction. Limit actual offset-pair joins per cell to the original two million. Aggregated counts include implicit triples.

### Follow-up 3 — any common deck and nonlinear block mixing

Fixed 2026-12-14 14:32:27 UTC after the first triple failed on the supplied decks. Test E1/W1 alone, then if needed E1/W1/E2. Keep the two frames, four book variants and all offsets. Allow any fixed 83-card deck, one arbitrary fixed merged slot pair, and **any common injection at each block** from four letters to three values, including changing nonlinear tables. Same SD deletion. Test 30 blocks and the shortening to 16 (48 glyphs and 64 letters, all starts with just that many available). These are separate conditional tests of aligned excerpts.

* Equal predecessor and current glyphs imply equal slots. Start with common omissions. If this forces all three slots in one block equal, the four letters must agree. On every block with four letters equal, each pair of observed slots must be equal or special (the two sides of the common merge). Apply W728's four-card argument only to these blocks. The two special slots touch a union U of at most four deck cards. A differing output after an equal omission forces both outputs into U. Across two consecutive differences within required equal values, unless the second is the reverse of the first, at least one pair must be inside U. Indeed unequal outputs of one ordinary shared slot are neighboring cards. Removing them next only changes the read at their common gap, reversing the pair. Enforce all such clauses jointly. For a triple, three different outputs at the same clock from the same omission cannot have just one value.
* For every test count the pairs surviving the forced matches and cover. If needed join a third offset from the same prefix groups with the same tests and a common U. Verify by independent indexing and explicit clause search, tiny physical alphabets, arbitrary supplied deck plants and W728's prefix thresholds. Two million candidate joins per cell, 1,800 CPU seconds per traversal. Empty certified counts exclude these excerpt assignments. A relaxed witness is inconclusive. This does not imply anything about a free text pair. No deck recovery.

### Follow-up 4 — previous output and unequal masks

Fixed 2026-12-14 14:35:35 UTC after the damage and unknown-deck tests. Return to E1/E4 only. Use all 32 complete blocks at the shorter panel (96 payload glyphs), every contiguous 128-character window, the same four book forms, eight keyword orders, 12 mechanical cells and all 81 duplicate values. No source errors here. Test a common invertible M plus any linear transformation H of the previous **decoded trit block** at one lag d = 1..31 (earlier prehistory common). Keep the free common clock mask and additionally allow each panel its own two arbitrary offset vectors alternating by block. Separately omit feedback and allow arbitrary differences periodic with any period 1..16. Both are decision tests. No key reconstruction.

For each v form A by stacking the zero-left-padded lagged Y with the even and odd indicator rows, or just period indicators. Require row([T; A]) = row([Y; A]). Indeed on ker A the old criterion is necessary and sufficient for an invertible map. Its residual vanishes on ker A, so each row belongs to row(A), precisely the allowed feedback and independent offsets. Thus project to ker A and apply the original test. Earlier code 81 values are collapsed before feedback.

Index two independent vectors of ker [Y; A]. Pre-filter all v together using the intersection, obtained by augmenting v=0 with one signed indicator of 81 appearances by code phase and their shifts. If needed split v or use individual kernels. Compare exact rank decisions by two traversals with opposite pivot orders and independent indexes, also checking finite quotient cases by explicit maps, rank-deficient plants, nonzero feedback and unequal masks on both books. Verify any residual candidates independently. All ordered pairs including the diagonal, with rank-impossible identical differences handled analytically. Two million candidate joins per index cell and 1,800 CPU seconds per traversal. Time a pilot on full windows if needed. If infeasible, prioritize the unequal mask alone, then lag 1 and ascending lags. All unfinished cases UNKNOWN. A verified empty result excludes the listed extensions at 32 blocks only.

For the common prefilter, call the augmented nuisance rows K (A at zero plus the indicator rows and their lags). Equality modulo A(v) implies equality modulo K, since A(v) is contained in K and Y(v) and Y(0) agree modulo K. Thus equality after this extra projection can be tested once per family before checking any surviving pairs at the individual v. Drop a pair with fewer differing text columns than the required quotient rank. All 32-block inputs use at most two spare phases, so rank([Y; K]) ≤ 30, leaving at least two independent filters.

### Follow-up 5 — where does the exact prefix test become decisive?

Fixed 2026-12-14 14:39:34 UTC after the primary negative. On the original 15,552 cells and original word starts with 120 characters available, count all exact ordered pairs at 13, 14 and 15 blocks (39, 42, 45 payload glyphs). If any survive, extend until the first globally empty horizon through 20. This measures the shortest joint contradiction, with no change to the original success rule. A nonempty tier proves existence for its shorter prefixes as well. At 13 use a single dependency when rank is 12. Otherwise use two. Check equality of kernels and rank fully. Cache equal row spaces, including aliases across v and any tails. Two implementations, independent orderings of the index and rank calculation. Direct comparison with brute force on small lists including repeated windows, symmetric pairs, deficiency, known full and changed continuations. Two million candidate joins per index cell and 1,800 CPU seconds per traversal. A capped tier stays UNKNOWN. No statistical interpretation, plaintext or settings from a match.

### Follow-up 6 — unknown header lengths and all block phases

Fixed 2026-12-14 14:42:37 UTC while the feedback runs continue. Test the original common-mask law on **every possible pair of 60-glyph windows** of E1 and E4 after c0. Start u = 1..39 and w = 1..59 independently. Keep earlier fields as headers, with B[0] omitted only at c1 and the preceding printed glyph otherwise. Reset the common block clock at the two window starts. Same three matched continuations and two directions, all 81 v, both normalized books with spaces, eight charts, every word start with at least 80 characters. 39 × 59 × 6 mechanical combinations. Cover u ≤ 25 and w ≤ 21 first (inside or immediately after the known openings), then the remainder. No tail or padding test.

Use the common indicator relaxation of Follow-up 4 without feedback or mask differences. The 12 observed rows and at most three phase indicators leave at least five independent filters. Use two for the initial index. An unchanged four-letter block with a nonzero output difference and neither code 81 there is impossible. Check all remaining dependencies and projected ranks, then test any survivors at every v. Independent binary-plane and base-32 arithmetic, hash collision checking, direct comparisons on short lists and supplied cases with unequal header lengths. Two million candidate joins per index cell and 1,800 CPU seconds per full traversal. Pilot for throughput and optimize without changing the coverage order or decisions. A verified empty result excludes just these aligned word starts and window rules. Unfinished scope UNKNOWN. No key or offset selection.

### Follow-up 7 — different mixers and editions

Fixed 2026-12-14 14:54:22 UTC before this index. The earlier projections assume the same M on both sides. At 32 blocks allow two independently chosen invertible 12-by-12 mixers, independent constant offsets, any common mask, independent keyword choices and either edition independently per panel. Use all normalized word starts with 128 characters available, spaces retained. Keep all 12 mechanical cells. Drop every block containing 81 in either panel, so v no longer matters. This is a necessary-condition screen only. Include identical and overlapping windows. No fitted key or matrix recovery.

Let U be the rows of Y and a constant row on retained columns. From Y = M1 X1 − M4 X4 + constant we need row([U;X1]) = row([U;X4]) by invertibility, and Y contained in row([1; X1; X4]). This second check matters even for identical starts. Join canonical spaces in two ways, by direct elimination and by projecting onto ker U. Hash collisions trigger exact checks. Rank greater than 13 in the augmented space already rules out a diagonal match. Verify all potentially compatible pairs and both orientations, with direct small-list comparisons and planted independent mixers, including bilingual inputs. Up to 2 million candidate joins per index cell and 1,800 CPU seconds per traversal. Empty verified sets exclude only these generalized supplied excerpts. Surviving necessary conditions remain inconclusive.

### Follow-up 8 — require the known deal in the unknown-deck test

Fixed 2026-12-14 15:01:41 UTC. Keep the 30-block first triple and exact source rules from Follow-up 3. Pin B[74..82] to the published nine cards and leave all 74 earlier cards arbitrary. Recompute the surviving equality patterns. For every equal four-letter group, every emitted pair must have equal slots or use the one merged pair. For each single aligned emission classify all possible slot pairs under these pins, keeping cards at distinct positions locally. If no ordinary equal slot is possible, require an actual merge there. Preserve the consecutive-difference disjunction from Follow-up 3. For unequal text require an attainable unequal value pair somewhere in the group after the collapse. Enforce one common merge pair and the four-card bound jointly, including which pinned cards can touch the two special slots. No attempt to reconstruct a deck. These local tests can still admit inconsistent total orders.

Independently verify per-event possibilities by predecessor inequalities and direct position enumeration or compressed local order types. Check global constraints by two traversals or exhaustive merge sets. Require agreement and physical supplied controls with pinned tails, both books and both spellings. Same two-million join and 1,800 CPU second caps per traversal. Empty excludes these pinned-deck excerpts only. A surviving relaxation remains UNKNOWN for realizability.

### Follow-up 8 diagnostic — isolate the English c1 contradiction

Fixed 2026-12-14 15:03:53 UTC after the pinned counts. The ten remaining spaced English triples at c1 share one whole-block equality pattern. Recover only this pattern, never offsets or text. Test which of its equalities are physically forced by the known tail and which unequal-block requirements need a special slot. Seek a short contradiction by dropping constraints without changing the existing decision. Recheck all reported forced events by a separate local argument and keep the aggregate decision if a short explanation is unavailable.

### Follow-up 9 — is invertibility actually needed?

Fixed 2026-12-14 15:04:48 UTC. For the primary 20 and 30 blocks compute rank Y for all 972 mechanical/v choices. For the damage extension erase all columns containing 81 and find the minimum number of additional column deletions that could make the remaining Y rank deficient. A rank of 12 forces any common 12-by-12 M to be invertible, even if not originally required. The exact deletion number is the minimum Hamming weight among nonzero row combinations, since a left annihilator must vanish on all retained columns. Evaluate all nonzero ternary coefficients up to scalar, with a second implementation using a different arithmetic representation and explicit rank checks after deletion. Also record how many of the 564 × 81 feedback/period cells have rank 12 after their exact nuisance projection. No new excerpt search. Extend the earlier conclusions to singular mixers only where rank forces it. Otherwise leave singular cases open. Same 1,800 CPU seconds per traversal.

### Follow-up 10 — resolve the rank-11 nuisance cases

Fixed 2026-12-14 15:06:33 UTC after the rank audit revealed 31 rank-11 cases. Keep exactly Follow-up 4's menu, offsets, framing and budget, relaxing M to an arbitrary square matrix. A necessary and sufficient condition is row(Y) ⊆ row([T; A]) since each output row can use any combination of input and nuisance rows. A rank-11 Y after projection modulo A can fit only if T adds at least 11 dimensions modulo A and at most one dimension beyond [Y; A]. Hence for any three independent vectors N from ker [Y; A], TN has rank at most one. Every such matrix has its rows on one of the 13 lines of the ternary three-space, including the zero matrix by containment. For each line apply two annihilating combinations of N in the index. Use common vectors over v whenever available. Check the full containment on the union of candidate pairs. Count any final survivors just once. Independently check by ranks versus direct inclusion and exhaust ternary line tests and bilingual singular plants. Same join and CPU caps as before. Empty verified results complete the singular generalization here only. No new decryption hypothesis or statistical selection.

### Primary diagnostic — what passed the dependency test?

Fixed 2026-12-14 15:10:42 UTC after the main count. For the 216 cells per language with excess XN matches, count by rank of T and number of columns with unequal four-letter groups. Check whether a shared four-letter group with different outputs directly contradicts each pair. Require agreement with both recorded excess counts and direct row reduction. This is diagnostic only, with the original join and CPU caps and no passage selection.

## What was run

Scripts in [scripts/work/W751](../../scripts/work/W751/), receipts in [results/work/W751](../../results/work/W751/). Commands below use the existing eyeloop Python 3.12.15 with NumPy 2.5.4 and the installed Clang compiler. Run at repository root on macOS, with assertions enabled. The two routes can be run sequentially. I ran no more than two CPU-heavy processes at once. Timings are process CPU seconds per completed traversal, excluding pilots, abandoned attempts and separate controls. [manifest.json](../../results/work/W751/manifest.json) records the source files, compact receipts and ignored native libraries. I verified all 64 entries and checked the 35 result files against the size limits (782,940 bytes total, largest 281,784 bytes).

```sh
D=scripts/work/W751
G=generated/work_W751
mkdir -p "$G" results/work/W751
export PATH="$HOME/eyeloop/venv/bin:$PATH" TMPDIR="$PWD/$G"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 CLANG_MODULE_CACHE_PATH="$PWD/$G/modules"
for name in index packed boundary window separate
do
  clang++ -O3 -std=c++17 -dynamiclib "$D/$name.cpp" -o "$G/$name.dylib"
done
clang++ -O3 -std=c++17 -DLONG_RELATIONS -dynamiclib "$D/packed.cpp" -o "$G/long.dylib"
python -B "$D/common.py"
python -B "$D/controls.py"
python -B "$D/openings.py" controls
python -B "$D/feedback_check.py"
for route in a b
do
  python -B "$D/primary.py" "$route"
  python -B "$D/cover.py" "$route" controls
  python -B "$D/cover.py" "$route" full
  python -B "$D/openings.py" "$route"
  python -B "$D/feedback.py" "$route"
  python -B "$D/boundary.py" "$route"
  python -B "$D/window.py" "$route" check
  python -B "$D/window.py" "$route"
done
python -B "$D/primary.py" compare
python -B "$D/opening_plants.py"
python -B "$D/anydeck.py"
python -B "$D/separate.py"
python -B "$D/pinned.py"
python -B "$D/witness.py"
python -B "$D/distance.py"
python -B "$D/singular.py" a
python -B "$D/singular.py" b
python -B "$D/excess.py"
python -B "$D/verify.py"
```

[inputs.json](../../results/work/W751/inputs.json) pins both books, the two glyph files and the deal. Every glyph, 1,036 including headers, agrees. E1 and E4 have 99 and 119 glyphs respectively. W728's two deal constructions, forward SD replay, fixed tail and opening checks passed. The two input routes agree on all code traces, all initial difference matrices, the word starts, normalized books and eight distinct keyword orders per language. The reference shuffle stops are alternatives, with no inference about which was used. No literal decryption was attempted and no text was selected.

## Results

### Original decision

There are 804,424 English and 539,794 Finnish characters after normalization. Any fixed permutation of the twelve input or output coordinates, including reversing each letter's or code's trits, can be absorbed in M and the mask. No menu factor is needed for these conventions.

| Book | Word starts | Ordered trials over 7,776 settings | Full XN matches at 20 | Equal rank at 20 | Same pairs at 30 |
|---|---:|---:|---:|---:|---:|
| EN | 145,973 | 165,691,915,684,704 | 1,145,320,128 | 0 | 0 |
| FI | 71,561 | 39,820,714,982,496 | 566,942,544 | 0 | 0 |

Counts weight settings and offsets, including aliases. The two c1/c3 inverse-direction D cases never use 81 in these 90 glyphs. Two D1 forward cases first use it after 60. The 972 mechanical and v choices reduce to 652 distinct 20-block row spaces and 812 joint 20/30-block classes. Over all 81 values together, zero out the affected columns in a dependency by appending their coordinate rows to Y before taking the kernel. This gives at least six independent common dependencies. Two were used first. Route A sorts packed projections from left-to-right row elimination. B uses right-to-left pivot insertions and an independent two-plane chained hash index, then checks the other common dependencies before direct row reduction. Negating the difference preserves its row space, so both orientations are counted from one unordered test. The largest initial candidate counts, including diagonals, were 149,043 and 147,783. Times were 75.79 and 64.17 seconds.

The size of the XN column is mostly a consequence of identical texts. Per setting there were 1,316 EN and 1,348 FI ordered off-diagonal pairs with equal initial 80 characters, in addition to the diagonal. Only 216 settings per language admitted any unequal excerpts through the kernel test. These added 864 EN and 2,160 FI ordered pairs in total. **Every one had rank one instead of twelve.** Both [diagnostic traversals](../../results/work/W751/excess.json) confirmed that these pairs differed in just one four-letter group. The other 19 groups were identical despite different outputs, a direct contradiction of the shared mask at every one of those positions. The diagnostic took 2.12 seconds in total. No pair could be extended and there was no independent re-selection at 30.

[controls.json](../../results/work/W751/controls.json) records agreement on all 6,561 pairs of 2-by-2 ternary matrices against 48 explicit invertible transformations. The 24 full-rank, 24 deficient and 24 zero-rank planted examples used mask vectors with no shorter period, both spellings and physical SD. Both indexes agreed with direct enumeration on 7,776 ordered comparisons including 144 changed-column packets. A change at block index 19 rejected the planted pair and a change at 29 preserved only the shorter tier. The zero-rank control caught an incorrect diagonal count in A and confusion of rank with nullity in B before the primary searches. The original combined launch returned only A's receipt. I added the other common pivot checks as an early filter in B, repeated the controls and ran B separately. No decision or cap was relaxed.

### Follow-up 1 results

| Book form | Starts with 120 available | Base-set matches before required extensions |
|---|---:|---:|
| EN spaced | 804,305 | 1,209 |
| EN unspaced | 658,312 | 820 |
| FI spaced | 539,675 | 564 |
| FI unspaced | 468,094 | 434 |

Across 384 cells, the two searches agree on **3,027** unordered base-set matches over 14,976 indexes, then **zero** over all 49,792 final sets. Base counts include repetitions across tests. The 27–30 retained positions give 17,550–27,405 four-deletion patterns per mechanical cell, each explicitly covered. Any aligned source pair under the requested charts must therefore disagree in at least **five of the 30 blocks**, even excluding blocks with 81. Five substitutions are necessary under fixed alignment, with no assertion that five suffice.

A uses 12 base-32 lanes, ternary digit sums and open addressing, B two bit planes and chained buckets. Extra fingerprint collisions only add work. Matching a nonzero Y column with an equal four-letter group is impossible and was pruned before rank checks. Totals were 34,194,079 and 34,036,126 unordered initial candidates, maxima 11,048 and 11,236. Times were 220.95 and 551.74 seconds. Each route verified eight bilingual cases with four damaged blocks over 344 indexes, with direct small-list oracles on 32. During setup the imported W728 helper's path ordering caused two calls intended for local controls to start W709's control module. I interrupted both before its write at the end, confirmed its directory was unchanged and restored local import precedence. No output from those attempts was used.

### Follow-up 2 results

Both routes gave **zero E1/W1/E2 triples in all 16 cells**. On both decks, the unmerged E1/W1 slots at c1 force agreement in blocks 0–7 and 12–15, numbering from zero. At c3 they require blocks 0–6, 9 and 12–14. The check allows extra equalities from the duplicate, and also checks both pairings with E2. This obstruction already holds for any common injective four-letter transformation at each clock. It preempts the six-panel linear test. No conclusion that the second triple alone fails follows from this.

| E4/W4/E5 compatible triples | D9 c1 | D9 c3 | D c1 | D c3 |
|---|---:|---:|---:|---:|
| EN spaced | 1,552,390 | 1,401,574 | 4,174 | 1,409,706 |
| EN unspaced | 286,252 | 260,196 | 78 | 260,958 |
| FI spaced | 30,496,378 | 27,586,564 | 35,298 | 27,641,388 |
| FI unspaced | 1,135,084 | 1,045,650 | 802 | 1,046,590 |

These are ordered triples passing the whole-block equality check only. A counts triangles by intersecting bit sets of neighbors for allowed equality masks. B explicitly merges all 3,321 possible slot pairs, deduplicates masks and uses adjacency matrix products. Both avoid enumerating the capped Cartesian product. Largest pair bound 568,780. Times were 17.27 and 13.01 seconds. Controls included 4,374 miniature collapse checks, 12 repeated-substring group tests and 12 bilingual planted six-panel packets. The star and chain difference systems agreed on the linear constraints for the plants and rejected an inserted two-merge conflict. The linear stage was unnecessary on the Eyes.

### Follow-up 3 results

Here each entry gives the number of ordered E1/W1 pairs passing the four-card cover and the number of ordered triples after E2. The starting deck is now arbitrary. These are relaxed counts, with no proof of a realizing deck.

| Source | 16 blocks c1 | 16 blocks c3 | 30 blocks c1 | 30 blocks c3 |
|---|---:|---:|---:|---:|
| EN spaced | 204 / 130 | 50 / 34 | 26 / 10 | 38 / 24 |
| EN unspaced | 142 / 76 | 18 / 16 | 28 / 16 | 18 / 14 |
| FI spaced | 564 / 140 | 80 / 4 | 76 / 0 | 50 / 0 |
| FI unspaced | 464 / 170 | 70 / 22 | 40 / 14 | 28 / 8 |

Only the two spaced Finnish triple cells at 30 blocks are excluded by this relaxation. Both implementations agree on the prefix and forced-equality counts and on every recorded pair mask. Maximum prefix pairs 278,792 and at most 2,154 attempted triple extensions. Explicit state unions and recursive clause branching took 6.92 and 4.48 seconds. Controls passed 9,000 tiny comparisons and 64 arbitrary-deck plants. W728's pairwise common-value failure lengths reproduced at 33/29/29 for c1 and 31/27/27 for c3.

### Follow-up 4 results

The two searches verified **zero matches** over 1,461,888 named settings, 12 mechanisms × 47 laws × 81 values × 32 chart and book choices. Available windows numbered 804,297 / 658,304 EN and 539,667 / 468,086 FI with / without spaces. The required rank after projection by the augmented K was 12 in 561 of the 564 mechanical and law combinations and 11 in the other three.

| Laws | Indexed cells before v | Unordered matches modulo K | Passing at any fixed v |
|---|---:|---:|---:|
| Period 1–16 | 6,144 | 68 | 0 |
| Feedback at one delay 1–31 plus period 2 | 11,904 | 288 | 0 |

All relaxed pairs and all exact decisions agree by digest. A projected explicitly onto the nuisance kernel and B compared stacked row spaces. Their largest unordered prefilters were 5,894 and 5,895. CPU times were 341.26 and 1,228.04 seconds. [feedback_checks.json](../../results/work/W751/feedback_checks.json) covers 32,805 small matrix decisions, 188 supplied two-language examples, including deficient cases, and 24 full small-list index checks. The first synthetic generator allowed three spare phases, making the two-vector optimization inapplicable to some examples. The positive index controls were limited to at most two spare phases, as verified for every tested 32-block pair. That change affects index applicability, not the decision or duplicate-value range.

### Follow-up 5 results

The shortest globally empty prefix on the original word-start menu is **15 blocks**, or 45 glyphs against 60 letters in each panel. The same 120-character availability rule applies at each tier. No significance inference attaches to shorter matches.

| Blocks | EN ordered pairs | EN nonempty cells | FI ordered pairs | FI nonempty cells |
|---|---:|---:|---:|---:|
| 13 | 141,360,702 | 6,561 | 34,645,128 | 6,480 |
| 14 | 224 | 111 | 12 | 6 |
| 15 | 0 | 0 | 0 | 0 |

At each tier the 972 choices before the keyword and book reduce to 172 distinct kernels. Y has rank 11 in 162, 81 and 81 of the 972 settings respectively and rank 12 in the rest. The two traversals agree on every per-cell kernel count and exact count by digest. A uses a direct sort and native column rank in bit planes. B uses chained buckets and byte-array elimination from the right. Maximum candidates 206,759, CPU times 387.89 and 107.24 seconds. Each route passed 7,680 small-list ordered comparisons.

### Follow-up 6 results

The 145,980 EN and 71,568 FI starts with 80 letters available yielded **zero matches**. A and B agreed on the aggregate decisions for every window, keyword and book. A used 293.51 CPU seconds and B 547.38. The maximum initial off-diagonal bucket joins per index were 847 and 1,142 before direct checks. They agreed on the outcome even before enforcing the choice of v.

| Window pairs | Directed mechanical combinations | Unordered candidates after the equal-block check A / B | Passing the common indicator projection |
|---|---:|---:|---:|
| Within the opening ranges, 525 | 3,150 | 1,106 / 1,136 | 0 |
| Remaining 1,776 | 10,656 | 3,830 / 3,857 | 0 |

This accounts for 17,892,576 settings after expanding both books, eight orders and 81 duplicate values. The indexes use different pairs of dependencies, so the intermediate candidate counts need not agree. For each implementation, 12 unequal-header plants and 40,824 small comparison and v combinations agreed with direct reduction. The unshared header fields were carried through intact.

### Follow-up 7 results

For each mechanical setting the index has 1,740,256 entries from eight keyword choices applied to 145,972 EN and 71,560 FI word starts. The 12 indexes gave **20,985,772** ordered projected-space matches, of which 20,883,072 were diagonal. Requiring Y to be spanned by the two passages and the constant row eliminated **all** of them. Maximum indexed pairs including the diagonal were 1,748,880. This rejects the specified independent-mixer model, even allowing unmatched editions. It needs no assumption about the treatment of blocks containing 81.

A used the full augmented span in 32-bit ternary bit planes. B evaluated both texts on a kernel basis by bit counts and pivoted in reverse. Exact checks agreed, including rank histograms. CPU times were 52.98 and 35.56 seconds. The 2,304 direct small-list comparisons included independent random mixers, a bilingual pair, repeated starts and zero or deficient outputs.

### Follow-up 8 results

| 30-block source | c1 triples before → after pinning | c3 triples before → after pinning |
|---|---:|---:|
| EN spaced | 10 → 0 | 24 → 22 |
| EN unspaced | 16 → 2 | 14 → 12 |
| FI spaced | 0 → 0 | 0 → 0 |
| FI unspaced | 14 → 14 | 8 → 6 |

The ten spaced English c1 survivors of the weaker test have one pattern. E1 and W1 must have identical text at blocks 8 and 9. Two positions suffice to contradict this for **any** order of the first 74 cards. In the following [witness](../../results/work/W751/witness.json) all four preceding glyphs are in the free head. Removing one leaves 73 head cards.

| Clock | E1 previous → current | W1 previous → current | E1 slot | W1 possible slots |
|---|---|---|---:|---:|
| c25 | 1 → 80 | 1 → 29 | 74 | 0–72 |
| c28 | 40 → 63 | 30 → 52 | 77 | 0–72 |

The first equality needs a merge of slot 74 with a head slot, the second a merge of slot 77 with a head slot. There is only one merged pair. This independently explains the new empty cell, including for changing nonlinear injective block transformations.

The checks agree across all 38 local event types. A intersects predecessor ranges and branches on required merge events. B enumerates up to two representative free predecessors per interval cut out by the two emitted cards, enough for two distinct predecessors, and sweeps all 3,321 possible merges. Both passed 24 pinned-tail physical plants and took 4.72 and 2.44 CPU seconds for the excerpt scans. The positive counts are compatible with local constraints only.

Correction during verification. The first implementation of Follow-ups 3 and 8 counted the two orientations of E1/W1 together when joining E2. E2 can break that symmetry. Both traversals and the two-clock check were repeated with explicit ordered pairs. Counts in the tables were unchanged. In unspaced English c3 the number of distinct pre-pin patterns changed from four to five, still three after pinning. Reported times and receipts use the corrected runs.

### Follow-ups 9 and 10 results

All 972 observed difference matrices had rank 12 at both 20 and 30 blocks. With every block involving code 81 discarded, the minimum additional deletions needed for rank loss in the [input cell order](../../results/work/W751/inputs.json) were **5, 7, 8, 7, 7, 7, 7, 8, 7, 6, 7, 7**. A enumerated 265,720 nonzero coefficient lines per cell and B combined the two halves of all 531,441 row sums, removing zero and dividing the counts by two. They agreed on every weight histogram and checked the rank after deleting a minimum support. CPU times including the nuisance rank audit were 8.00 and 22.78 seconds. Thus the original 20-block negative and four-damaged-block bound also hold for **any common linear mixer**, even without requiring invertibility.

For the periodic mask differences 15,525 exact projections forced rank 12 and 27 had rank 11. For the feedback laws 30,128 forced rank 12 and four had rank 11. The 31 rank-11 exceptions fall into three groups of 27, 3 and 1 values. The rank-one search gave **zero** compatible ordered pairs in all 31 × 32 = 992 exceptional cells. Each route checked 729 two-row direction tests and six singular bilingual plants. The largest initial line indexes returned 2,239 and 2,174 unordered pairs. After requiring 11 differing columns the largest unions across lines contained 23 and 22 respectively. Exact one-way inclusion decisions agree. Times were 19.59 and 51.19 seconds. The feedback and unequal-mask exclusions therefore also hold without invertibility. This last extension is not claimed for arbitrary header lengths or two separate mixers.

## Limits

These are necessary-condition exclusions or exact decisions for the specified alignments, texts and laws. None is a statistical anomaly or a plaintext. The surviving deck conditions may require incompatible local choices. Different follow-ups change different assumptions, so their relaxations cannot all be combined. In particular the five-block bound concerns changes to aligned block differences. An insertion can move many subsequent letters and a glyph edit can change the next deletion rank. No claim concerns arbitrary verse, synonyms, other translations, unknown reset rules, padded tails or the entire puzzle. There was no fitted Eye key, answer access, actual decoding, recovery-gate run or new SIGNAL. The aggregate replacement for the one capped triple traversal is verified separately.

## Next

Test whether the remaining 22 spaced English c3 triple assignments admit a consistent ordering of the head cards under the same merged-slot rule. Check local ordering cycles and adjacency conflicts, with independent certificates and no key extraction. Estimated cost 45–75 minutes.

WORK_SUMMARY id=W751 verdict=NOTHING readable=no gate=none eye_data=yes minutes=59
