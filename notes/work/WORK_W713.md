# W713 — Can earlier letters choose among 82 card spellings? (Codex worker, GPT-6, 2026-12-14 10:39:48–11:37:40 UTC)

## Result

**None of 176 settings** can assign the required tags, even with an arbitrary running key shared across panels. Every full packet forces one tag on all 82 ranks.
No setting stays balanced through 34 payload events. All 99 shuffled deck heads give the same latest failure.
Even eight earlier letters with independent additive effects and a separate offset per panel cannot rescue the seeded paths. Without tail rotation the proof covers every common starting deck.
Ten broader two-table searches reached their cap and remain unresolved. This screen gives no plaintext and no new evidence for the deal. General homophones remain open.

## Test as fixed before running

Fixed 2026-12-14 10:40:41 UTC. [Batch 39 and W713](IDEA_QUEUE.md#batch-39-2026-12-14t100627z-ranking-job-by-worker-4). Tier 1 decision screen on exposed inputs. No plaintext search, fitted Eye key, held-out claim or recovery gate.

* Prior overlap. Targeted searches of `notes/IDEAS.md` and `data/research-map.json` for homophone tags, phases, two-letter tags, 82 ranks, balanced projections and running keys found clock tags (1131-CLOCK_TRIADS etc.) and rank deletion. [W099](WORK_W099.md) used a fixed two-letter tag on synthetic passages and [W235](WORK_W235.md) tried predecessor tags and phases on cribs. [W683](WORK_W683.md) used successor rows. [W701](WORK_W701.md) used the same moving ranks with a narrow alphabet and additive autokey. Here the 82 letter/tag entries can be permuted arbitrarily, with no text supplied. No exact duplicate found.
* Inputs. Compare `data/derived/messages.json` with a separate reconstruction of all base-five triples in `data/derived/trigrams.csv`, natural order E1 W1 E2 W2 E3 W3 E4 W4 E5. Independently reproduce [W671](WORK_W671.md) from identity, s=234899046, p=2147483647, for i=82 down to 1 advance s=16807s mod p then swap i and floor((is+floor(p/2))/p). Check `results/work/W671/deck.json`, D9 after nine swaps and D after 82, states 1465118639 and 278659395 and slots 74..82 against c0. The deal is a control only.
* Use `scripts/work/W701/w701lib.py`, fresh B=D9,D per panel, c0 outside. F2 starts at c3 with 5 swapped to slot zero, F3 at c1 untouched. Retain the earlier fields, check 66,5 and all pairwise opening lengths (including 24 and 20 from c1, shortened by two at c3). At payload clock t starting at zero read slot r, reject r=0, set y=r−1, swap r with zero, then U0 leave or U1 rotate slots 1..82 left by r. Independently track positions and replay the framing forward. A top violation rejects that machine at the first offending clock.
* For q=3 use three spellings of each of 27 letters plus a spare copy of any one letter/tag pair. For q=2 use two of each of 41 characters. Every nonzero pair (a,b) separately in GF(q) imposes T(y[t])=aH(y[t−1])+bH(y[t−2])+k[t], missing history valued zero. k is shared across panels, either arbitrary by clock or a single constant. Relax the per-letter H to a free function on ranks. Menu 2 × 2 × 2 × (8+3) × 2 = 176 cells. Report coefficient aliases but retain every row.
* Subtract the first available panel at each clock, or one global reference for constant k. Eliminate H before T, retain all 82 T columns even when unseen. Record projected dimension and equal-coordinate classes (identical evaluations on a basis). A class above the largest count is fatal. Otherwise seek counts 27,27,28 in any order or 41,41 in the projection. Quotient out translation and nonzero scaling, count at most 2,000,000 projected candidates per cell across prefix probes. Exact bounds or exhaustion can prove failure, one balanced vector proves feasibility of this relaxation only. Check the first **common payload prefix length** losing balance, taking each panel up to that length. Nested projections make adjacent feasible/infeasible lengths sufficient. Any unfinished decision or failed cross-check is UNKNOWN. No balanced projection excludes every corresponding spelling table and key. All cells excluded gives NOTHING. Mere feasibility is inconclusive. No readable output is sought.
* Checks. Independently eliminate the original rows with explicit key columns, compare projected spaces at the full packet and both sides of each decisive boundary, and verify any necessary existence claims without publishing a fitted assignment. Exhaust small decks over both fields by direct T,H enumeration and checking the implied key, including uneven lengths and unseen coordinates. Use Python Random(713) for controls. Plant every machine, coefficient and key mode (nonconstant uniform running keys and constant keys). Normalize local `data/reference_texts/kalevala_english_pg5186.txt` and `data/reference_texts/kalevala_finnish_pg7000.txt` as uppercase NFC, convert runs outside A–Z or A–ZÅÄÖ to a single space. Use EN27 with space last for q=3 and both EN27/FI30 with space last padded to 41 types for q=2. Use full packet lengths, repeated letters, shuffled complete tables, random letter H and exercise both copies of the spare pair. Require exact round trips and retention of every planted tag vector.
* Context only. Draw 99 uniform permutations of slots 0..73 from a fresh Random(713) stream, retaining 74..82. Apply each index permutation to both decks and repeat the entire menu, regenerating all dependent paths. Compare full survival counts, dimensions and menu-maximum first failing prefix (full feasibility ranks above finite failures). Report ties and aliases. No significance decision from these descriptive comparisons.

### Follow-up 1 — independent lags, panel phases and an unconstrained opening

Fixed 2026-12-14 10:46:30 UTC after the primary result. Every full primary projection had dimension one. On the same eight traces, take an independent arbitrary rank function for each lag 1..L, with a shared arbitrary k[t] **and** a free additive panel offset. Drop constraints for the first L events, keeping their ranks as history. Separately discard constraints through c24 even though the path keeps advancing. Test L=1..10 over both fields (320 cells). Measure the last L forcing constant T and the balance boundary. Use the same cap per cell, decision rule and exact projection replay. A collapse to constants excludes **any nonconstant tagging**, even without the stated tag counts. Larger L relaxes smaller L in each arm. The extra freedom also covers a linear feedback register driven by earlier letters when eliminating its state gives an equation of this form.

Control with fresh supplied-table plants from both books (EN at q=3, EN and FI at q=2), both updates and frames and both decks at L=2,6,9, including panel offsets and unconstrained starts. Verify true T membership and full round trips. Cross-check by small exhaustive cases. Add a second descriptive null for the lag boundary, 99 packets from fresh Random(713), independently permuting c25 onward inside each panel conditional on avoiding adjacent equalities, preserving all opening glyphs and panel counts. Keep even repeated permutations. Apply the same 320 cells to each packet, summarizing the depth to which all machines force constant tags. No statistical promotion. Independently audit the unusual primary prefix where no one tie exceeds capacity by checking the forced-class relations.

### Follow-up 2 — is the obstruction a small-field accident?

Fixed 2026-12-14 10:49:38 UTC. For the eight machines take Follow-up 1 at the last universal constant-tag depth in each arm (L=8 from t=8 and L=7 from c25). Now permit any abelian group, with no tag count condition except nonconstancy. Form integer double differences eliminating clocks and panel offsets. Set one value of each independent function to zero by subtracting its constant. Seek square minors whose determinants have gcd one. This suffices over every abelian group by the adjugate identity and Bézout. If a history block is degenerate, allow removal of zero columns and elimination of exact nuisance dependencies by integer combinations retaining the tag columns. Otherwise fall back one lag at a time through L=2. A failed certificate leaves the stronger claim UNKNOWN.

Reconstruct determinants by modular elimination and CRT past twice a rigorous Hadamard bound, stopping when the gcd reaches one. Use Random(713), at most 12 selections per depth and 20 CPU minutes for discovery and verification together. Check the conclusion independently using a second construction of the equations, a second modular implementation and exact re-evaluation of enough minors for gcd one. Check tiny determinants by direct integer arithmetic, include deficient matrices and examples of prime-specific torsion. Existing supplied-table controls must not have a full-rank obstruction at the planted lag over the planted field. Count only reproducible certificates.

### Follow-up 3 — remove the initial order for U0 and vary the cut for U1

Fixed 2026-12-14 10:52:49 UTC. The head null always tied the maximum first-failure length. Under U0 a permutation of the 82 non-held positions conjugates the swaps and simply renames the spellings. Thus one representative per held card covers **every common initial deck**, even without the deal. At F2 the held card is always 5, so use the existing F2 U0 proof. For F3 take all 83 possible tops, other cards in numeric order. Reject a forbidden top, otherwise seek Follow-up 2's integer certificate through L=8 from t=8, falling back through L=2 with the same limits and an aggregate 12 CPU minutes. Check the conjugacy directly using fresh shuffles per top. Recheck that the integer rows vanish on Follow-up 1's planted vectors modulo q.

For rotating tails return to the two specified seeded decks. Replace the amount of left rotation by A r + B mod 82, all A,B=0..81 including both original updates, both frames. Keep the two independent lag functions, offsets, common k[t] and unconstrained tags through c24 from Follow-up 1. Test 26,896 machines × two fields. Record aliases and first forbidden reads, tag dimension and forced classes, with the same balance rule and cap. Compare explicit key elimination with the rectangle constraints for every cell. Independently compare physical slots with the U0 trace minus the cumulative cut, including forward replay. Exercise nontrivial cuts on supplied-table plants and tiny decks. No statistical claim, no new fitting.

### Follow-up 4 — nonlinear choices

Fixed 2026-12-14 10:54:48 UTC. On the original eight paths drop the first two tag equations, retaining their ranks as history. Two questions directly outside the linear obstruction:

1. At q=2, allow **every** Boolean truth table F in T(y[t])=k[t]+F(H(y[t−1]),H(y[t−2])). Keep H arbitrary per rank and shared across the two arguments. Eight affine functions are covered by Follow-up 1. Each of the other eight is an indicator of a single ordered pair or its complement. Absorb output complements into k, simultaneously flip both input labels by renaming H. Test (1,1) and (1,0) per machine. Search H assignments. Every already determined event implies an XOR edge from rank to clock. Discard inconsistent components and those unable to meet 41/41 even with free component flips. Independently validate the negative branches by recomputing the components and capacity bounds. Do not recover any letters.
2. At q=3, allow an arbitrary history rule, even one depending on the entire panel, provided at most **two distinct tags are available across panels at a given clock**. This includes all nonsurjective F with the additive k. Search for a 28/27/27 rank coloring with no three colors at one clock. Propagate color domains from clock and count constraints. Recheck every negative branch independently. A coloring only passes a relaxation. If excluded, determine whether the conclusion needs the known openings by also dropping all equations through c24.

Use all 82 coordinates and same balance decisions. Fix caps of five million branch nodes per machine and law, separate from linear enumeration, and 15 CPU minutes for this extension. Exhaust tiny instances against brute-force and test full-sized legal positive inputs made with fresh Random(713), including both languages for q=2 and English for q=3. Supply the planted assignment only to the checker or to order branches in positive tests. Verify independent rejection reasons and branch exhaustiveness for exclusions. Incomplete searches UNKNOWN. No statistical score or witness publication.

### Follow-up 5 — independent letter features and a binary selector

Fixed 2026-12-14 11:01:35 UTC. The first nonlinear check required the same H in both places. Now give one predecessor an arbitrary binary feature P and the other an independent q-valued H. As before lift both to rank functions. Keep the eight original paths and t≥2, with free k[t]. Test:

* Gate, T=k+P H for q=2 and q=3. The binary gate covers either order, since P and H are both arbitrary bits. Test both orders for q=3.
* Sign, T=k+(−1)^P H at q=3, both orders. A common sign flip is immaterial.
* Two arbitrary tables, T=k+H_P(other rank), for both q and both orders. A successful exclusion subsumes both previous cases with that order. First test the smaller models, then this more expensive one. Branch on P by descending event frequency, break ties by rank, remove interchangeable selector labels when legal. At an incomplete branch impose only assigned events. Prune only on an oversized forced tag class, sufficient without testing all remaining conditions. If a complete branch does not prune, mark it unresolved. At most 5 million nodes per cell per traversal, with 15 CPU minutes for the smaller models and 20 further CPU minutes for the two-table screen. No solution or key output.

Independently replay a negative with explicit key columns and changed elimination order. Compare tiny cases against direct enumeration of selectors and of table effects. Include synthetic full-size bilingual controls (EN only when q=3) with random P, independent tables, running keys, both orders and physical replay. Verify no planted path is pruned. These rules also test arbitrary F of two independent binary features. An affine table is already covered. A nonlinear Boolean table is a gate up to input/output complements. A three-valued 2×2 table must repeat a cell. If the repetition is diagonal, the two other entries sum to twice its value and the table is additive. If a row or column is constant the rest is a gate after absorbing a constant into k. Two-valued outputs at q=3 were tested in Follow-up 4.

### Follow-up 6 — does the first balanced lag depth permit a shared feature?

Fixed 2026-12-14 11:04:44 UTC. Just beyond Follow-up 1's obstruction, take L=9 from t=9 and L=8 from c25 on all eight original traces over both fields. Keep independent rank functions, panel offsets and clocks. Test **every nonzero linear dependence up to scaling** of the L history functions modulo constants. There are (q^L−1)/(q−1) choices per machine, field and arm. Project onto the full kernel of the rectangle constraints after subtracting one value per function. For each coefficient vector require its history sum to vanish on the 81 remaining ranks. If the restriction leaves only zero or forces constant T, exclude that dependence. A nonconstant T is an open case, with no plaintext or key claim.

Independently recover the full kernel from explicit clock and panel columns, transpose the dependence tests and count ranks by a different elimination. Check small random spaces against direct enumeration. Check legal plants sharing one history feature at the boundary, with known dependencies. Full exclusion would imply the need for at least L+1 distinct history profiles in any surviving tag implementation at this depth. This uses dimension modulo the constants on the profile set. No test of the spelling-table sufficiency of independent profiles.

### Follow-up 7 — can the spelling table itself exist at eight lags without opening equations?

Fixed 2026-12-14 11:09:02 UTC. Test the actual **shared history per letter** requirement at the first open depth in the late arm (L=8, c25 onward). This removes the use of tag equations on the familiar openings even at L=8. Work with the two full kernels from Follow-up 6. A letter's spellings must agree in all eight history functions. Impose only necessary linear equalities for partial groups, requiring a nonzero tag difference. Do not select or enumerate tag vectors.

* In GF(2), sum of T over the 82 ranks is 1 and each history sum is zero. Match the first remaining rank to any other. Equate their histories and require tag difference equal to the global T sum. Discard if that sum is now forced zero.
* In GF(3), subtract the sum of each function over all ranks from every value. Each complete triple cancels in that sum, so the spare letter has history zero, with tags 0,0,1,2. Branch over all four-rank spare groups first. Require zero histories and zero tag sum on the quartet, with some nonzero tag. On the remaining ranks each letter needs three equal histories and distinct tags.
* At any stage a linear contradiction on a subset suffices. Every remaining rank needs at least one other available rank with the same history and different tag. Once the residual linear system is small, use this necessary condition on several anchors to avoid branching on entire tables. Use at most 900 CPU seconds per field across the eight traces and both traversals. Caps or surviving partial systems are UNKNOWN. Repeat exclusions using the independently generated basis and a different ordering of ranks. Check synthetic legal systems including the planted full-length history tables and tiny exhaustive cases. This tests feasibility only.

Implementation detail fixed before the ternary grouping run. For speed, cache reductions of short blocks of coordinates. Reuse an exclusion across traces only after checking a single rank bijection on **all c17..end ranks** in panel order, exactly the inputs to the c25-onward eight-lag equations. This is safe because the grouping rule is invariant under the same permutation applied to every function. Use the same two independent bases and rank orders for each distinct pattern. For one-dimensional residual systems a necessary test is that all equal-history classes outside the spare group have sizes divisible by q, since nonzero scaling cannot change the classes. The binary case can include previously matched pairs in this check. A surviving line would be inconclusive.

Additional Follow-up 7 implementation check, fixed before running. For both actual bases per trace choose 64 candidate spare quartets with Random(713). Compare the packed ternary block projection at both grouping stages to scalar elimination on every rank and lag. Check the surviving dimension separately by Python elimination of the original constraints. These are arithmetic checks of the existing rejection code. No new grouping verdict.

### Follow-up 8 — could the two letters be at arbitrary earlier distances?

Fixed 2026-12-14 11:23:03 UTC. Return to two additive history terms but let the two lags be any positive integers, with independent rank functions, a panel offset and a free key at every clock. Missing history contributes zero. Keep only tag equations from c25 onward. A very late first or second tap cannot repair an earlier contradiction. On each original trace and field find a sufficient failing length with no tap, then a sufficient length with each first tap that could have started before that failure. Cover second taps arriving before the respective failures directly. Equal lags combine, a zero function makes a tap optional. This gives a finite decision even without a maximum lag.

Use oversized forced classes alone. For zero and one tap take the first failing length by this criterion, checking the projection there with explicit keys. For pairs try through payload length 72 then the full packet if needed. Verify every rejection independently. A missing contradiction is UNKNOWN. Budget 10 CPU minutes across both fields. Test small instances by brute force and legal asymmetric-delay controls on the same English and Finnish source protocol. This does not allow panel-varying taps or nonzero unknown prehistories.

### Follow-up 9 — how many independent key streams would remove the obstruction?

Fixed 2026-12-14 11:28:14 UTC. Final sensitivity test on the original eight traces over both fields. Keep two independent lag functions at 1 and 2, unrestricted intercept per panel and equations from c25, but give each block of any fixed partition of the nine panels its own arbitrary key at each clock. Determine the minimum number of blocks permitting balanced T in this relaxation. A finer partition relaxes a coarser one. For each machine and field cover every partition below the claimed minimum, directly or by a failed refinement. For the upper bound stop at one compatible partition per machine and field. Try six blocks first (three independent panel comparisons per full clock) then move as the bounds require. Enumerate partitions canonically. Prioritize fewest comparisons for witnesses and prioritize refinements that can reject many coarser partitions at once. Uncovered cases remain UNKNOWN. No statistical selection.

Use paired rectangle rows against the longest panel in each block. Independently compare every used projection with explicit key and offset columns. For singleton blocks, and times with just one panel left in a block, those free keys eliminate the event outright. Keep the primary balance rule and two-million-vector limit per cell. Check the partition counts and refinement relation, tiny brute-force and bilingual plants with distinct block keys. Cap at 10 CPU minutes total. No key, letter or uncribbed text output.

## What was run

From the repository root, using stock Python 3.9.6 and Apple clang++ 21. The available Python lacked NumPy. [frames.py](../../scripts/work/W713/frames.py) loads the standard-library portion of W701 through its rank readers, omitting the unused NumPy import. The only compiled outputs are rebuildable local libraries under `generated/work_W713/`. All 19 durable receipts are in [results/work/W713](../../results/work/W713/), 2,280,780 bytes total, largest 636,429 bytes. The local verifier checks the receipt sizes directly because the worker does not stage files.

```sh
export PYTHONDONTWRITEBYTECODE=1
d=scripts/work/W713
python3 "$d/controls.py"
python3 "$d/run.py"
python3 "$d/run.py" --null
python3 "$d/lags.py" controls
python3 "$d/lags.py" eye
python3 "$d/late_null.py"
sh "$d/build.sh"
python3 "$d/abelian.py"
python3 "$d/tops.py"
python3 "$d/logic.py"
python3 "$d/cuts.py"
python3 "$d/feature.py"
python3 "$d/selector.py" small
python3 "$d/selector.py" tables
python3 "$d/partition.py" 2
python3 "$d/partition.py" 3
python3 "$d/delays.py"
python3 "$d/streams.py"
python3 "$d/stream_replay.py"
python3 "$d/compare.py"
python3 "$d/verify.py"
```

Commands are shown in dependency order. I ran at most two CPU-heavy processes concurrently. Individual runtimes below are elapsed seconds and overlap. The initial test was fixed before rank scoring. Later protocols are grouped above with their original decisions and timestamps.

The main solver in [field.py](../../scripts/work/W713/field.py) pivots history columns before T, using bit planes for +1 and −1. Any T satisfying the surviving T-only rows extends to the nuisance variables by back substitution. Signed rows of the back-substituted coordinate map identify equal ranks. Prefixes need a new test only when the projected dimension changes, since the projections are nested.

For balance, independent singleton coordinates can fill residual counts exactly. Remove them **only** during enumeration. Include the all-constant restriction if it could extend. On the other coordinates set the first free value to zero and the first remaining nonzero free value to one. For d remaining free coordinates this leaves (q^(d−1)−1)/(q−1) nonconstant representatives. This is valid because translation and scaling preserve both the homogeneous conditions with adjustable key and the unordered target counts. Visit by a seed-713 coprime stride. Add singletons back by matching sorted counts to sorted capacities. Each actual witness was checked in 82 dimensions. Before primary scoring, an auxiliary fixed-key contrast on synthetic data was slow with unrestricted singleton enumeration. I stopped that development run, added this exact reduction and reran all controls.

[replay.py](../../scripts/work/W713/replay.py) works in the other direction, expressing the original, undifferenced system by columns in observation space. It finds T dependencies modulo the key and history column span. It uses base-8 lanes and digit carries for ternary arithmetic. Equal dimension plus containment of an independent basis certifies the same projection. It also checks the balanced witnesses there. Rank traces were verified by a position map and forward replay using a circular buffer. No spelling table, text or inferred key is selected from the eyes.

## Results

### Controls and primary screen

All 1,036 values agreed across the JSON, CSV and row-pair reconstruction. All fields of the W671 deal file replayed. Each of the eight traces used all 82 ranks, with 1,009 F2 or 1,027 F3 events. No forbidden reads. Every pair of openings matched up to the expected split, including both long triples. All eight streams differ literally. The two F2 U0 streams are the same up to renaming. In GF(3) multiplying (a,b) by 2 only rescales H. After these two alias reductions there are 7 × (4+3) × 2 = 98 menu representatives.

* `controls.json` (4.518 s). Direct enumeration of 4,101,984 T,H pairs on 1,188 prefixes of 264 tiny packets gave the same projected sets, ties, affine orbits, balance and boundary. Full outcomes included 104 passes and 160 failures. All 224 full-sized supplied-table packets passed and replayed (228,032 characters). Both spare copies were used in each of 128 ternary packets. The 96 binary packets split evenly between English and Finnish. Testing the 112 variable-key plants against a fixed key rejected 64/64 ternary and 29/48 binary packets. The remaining 19 demonstrate how slack in a partially used table can let the relaxation pass.
* [eye.json](../../results/work/W713/eye.json) (1.346 s). **0/176 balanced, zero caps.** Each full projection has dimension 1, with all 3,321 rank pairs tied. Its only vectors are constants. All 528 full and boundary projection checks agreed. Only 462 representatives were needed across all prefix checks, at most 37 for any cell. The receipt gives every coefficient, first failing length, dimensions, forced pairs and rank classes for the full input, last feasible prefix and first failure.

| Key | q | Cells | First failing length | Dimension there | Largest tied group there |
|---|---:|---:|---:|---:|---:|
| Fixed | 2 | 24 | 21–28 | 19–39 | 41–57 |
| Fixed | 3 | 64 | 19–27 | 18–48 | 29–59 |
| By clock | 2 | 24 | 28–33 | 8–19 | 43–75 |
| By clock | 3 | 64 | 28–34 | 7–21 | 29–76 |

First impossible payload lengths by trace. Each entry gives **variable / fixed** k. Column names give q and the coefficient digits ab. In GF(3) the omitted simultaneous negatives have exactly the same results.

| Deck and rule | 2·01 | 2·10 | 2·11 | 3·01 | 3·10 | 3·11 | 3·12 |
|---|---:|---:|---:|---:|---:|---:|---:|
| D9 F2 U0 | 29/21 | 29/23 | 30/23 | 29/21 | 29/19 | 32/23 | 30/23 |
| D9 F2 U1 | 29/25 | 30/24 | 30/25 | 29/24 | 30/23 | 30/25 | 30/25 |
| D9 F3 U0 | 31/23 | 31/25 | 32/25 | 31/23 | 31/21 | 34/25 | 32/25 |
| D9 F3 U1 | 31/28 | 32/26 | 33/27 | 30/26 | 32/24 | 32/27 | 32/27 |
| D F2 U0 | 29/21 | 29/23 | 30/23 | 29/21 | 29/19 | 32/23 | 30/23 |
| D F2 U1 | 28/24 | 29/23 | 29/24 | 28/23 | 30/22 | 29/24 | 30/24 |
| D F3 U0 | 31/23 | 31/25 | 32/24 | 31/22 | 31/21 | 34/25 | 32/25 |
| D F3 U1 | 32/25 | 31/26 | 32/26 | 30/25 | 31/22 | 32/25 | 31/26 |

Lengths count payload events, so the first impossible event is t=length−1. The four latest cells are F3 U0 on both decks with (1,1) or (2,2) in GF(3) and free k[t]. In 175 cells a tied group is already too big at the first failure. The exception is D F3 U0, binary (1,1), fixed key, length 24. Its 41-rank class contains rank 4. Thus ranks 22, 65 and 75 outside the class would all have to take its opposite tag. But **T(4)+T(22)+T(65)+T(75)=0 mod 2** on the entire explicit-key projection. This contradicts three opposites. The 24 original events whose sum proves the parity, and a check of the 40 ties to rank 4, are reproducible with [verify.py](../../scripts/work/W713/verify.py). The enumeration independently exhausted 31 nonconstant core representatives after removing 27 free singletons.

* [heads.json](../../results/work/W713/heads.json) (143.706 s). 99 × 176 nominal comparisons. In five menus a top of 66 rejects both F3 updates of one deck at t=0 (220 cells). Of the 17,204 valid cells, 17,149 had dimension 1 and 55 dimension 2 with 81 forced equal. Two machines missed a rank (44 cells) and one used all ranks but had a free coordinate with a variable key (11 cells). No balanced packet, no cap. **All 99** tied the original menu maximum of 34. This supplies no evidence singling out the published heads.

### Follow-up 1 results

Write the larger additive model as

```
T(y[p,t]) = k[t] + b[p] + sum_j H_j(y[p,t-j]).
```

[The lag solver](../../scripts/work/W713/lags.py) eliminates clocks and offsets by subtracting panel E3, the longest, then subtracting the first tested column. Every observed cell participates in this rectangle construction because E3 lasts to the end and all panels cover the first tested clock. The other route keeps explicit clock and panel columns. Both agree on all projections. 80 tiny systems (40,680 function tuples) and 72 supplied-table packets (73,296 characters, 144 projections) passed in 5.013 s.

[Lag receipt](../../results/work/W713/lags_eye.json), 14.566 s. Among 320 cells, **240** force all tags equal and the other 80 admit a balanced T. No cap. The table shows dimensions including the constant direction. Each entry covers both fields and all eight paths.

| Constraints begin | L=1..7 | L=8 | L=9 | L=10 |
|---|---:|---:|---:|---:|
| t=L | 1 | 1 | 51, 52, 59 or 60 | 77 |
| c25 | 1 | 42 or 43 | 80 | 80 |

These dimensions concern a relaxation. In particular a separate history value at each rank need not agree across all spellings of a letter. The late arm drops equations on c1..24. It still uses their effect on the deck and the history of the first scored positions.

[Suffix null](../../results/work/W713/late_null.json), 1,789.114 s of retained computation. All 99 menus had exactly the same **balance** boundary. There were 23,760 failures by an oversized group and 7,920 feasible projections. In 98 menus even the constant-tag boundary matched both arms. In packet 92 D F3 U1 the late arm left one coordinate free through L=7 in both fields (dimension 2, 81 tied). The switch to feasibility therefore gives no evidence that these exact lags are used.

On packet 76 the randomized c25 extended the known 24-glyph match across all three first panels. The first checker erroneously required a split there. I corrected only that control assertion, resumed from the 75-packet checkpoint using `late_null.py --resume` and retained the entire seeded draw. The script runs from the beginning without that option.

### Follow-up 2 results

[Integer certificates](../../results/work/W713/integer.json), 49.314 s. **16/16 proved at the first depth.** Set all L+1 functions to zero at rank 0 by subtracting their respective constants. The sign of a history function is absorbed in its definition. This leaves 81(L+1) columns. At L=8 from t=8 there are 729 columns and 803 F2 or 819 F3 rows. At L=7 from c25 there are 648 columns and 691 rows. For each matrix the saved two or three square minors have gcd 1. Thus even the history functions must be constant under these gauges.

To see why this works, let x be the vector of group elements after removing constants. Each selected square submatrix A satisfies Ax=0. Multiplication by its integer adjugate gives det(A)x=0. The gcd-one integer combination gives x=0, including in groups with torsion. This proves an obstruction for **any abelian group**, any additive clock stream and any panel intercepts, on those paths and depths. Smaller numbers of lags are covered by zero padding. Arbitrary behavior on the early equations is harmless.

[abelian.py](../../scripts/work/W713/abelian.py) records ordered (panel index,t) pairs, first n−1 rows common then one row per listed determinant. [minors.cpp](../../scripts/work/W713/minors.cpp) uses two independently constructed matrices and two exact modular routines, one transposed. Each reconstruction stops where the squared prime product exceeds four times the product of squared row norms, taking the maximum over alternative last rows. This resolves the signed determinant uniquely by Hadamard. Direct integer Bareiss checks matched 594 determinants including 116 zeros, plus three special matrices (determinants −2, 3 and 0). An early synthetic check caught the need for a column exchange when a common first column vanishes. It was corrected before the Eye determinants. Both engines then agreed. The actual planted functions annihilated all 109,488 gauge-fixed rows in 144 systems over their respective fields.

### Follow-up 3 results

[All tops](../../results/work/W713/tops.json), 331.711 s. At F3 U0, holding 66 rejects all nine first events. **All 82 legal tops** pass the stronger L=8 gcd-one exclusion from t=8. No fallback or cap. If π fixes zero and relabels the other slots, then π conjugates the swap of 0 with r to that of 0 with π(r). Induction gives exactly the same relabelling of all ranks. Fresh tail shuffles verified it for each top. Together with F2 U0 (top 5) this covers every common starting order for the unrotated rule. With rotation the amount depends on position, so this argument does not remove the order.

[Affine cuts](../../results/work/W713/cuts.json), 1,000.127 s. All 26,896 machines had legal reads, giving 26,896 distinct streams and 26,895 distinct equality patterns (the U0 F2 alias). For **each** field 26,792 projections had dimension 1, 103 had dimension 2 and one had dimension 3. They forced respectively 82, 81 and 80 ranks equal. All 53,792 cells failed. The dimension-3 case was D9 F2 with cut 4r+74. A U0 position minus the cumulative cut modulo 82 agrees with physical rotation because the same physical cell is replaced by the old held card. All paths passed this comparison and replay. The 280 tiny and 24 positive controls (24,432 characters) passed. This covers all affine amounts at these two seeded decks only.

### Follow-up 4 results

[Nonlinear checks](../../results/work/W713/logic.json), 0.730 s, [branch and replay code](../../scripts/work/W713/logic.cpp). No survivors or caps. All 180 tiny cases agreed with enumeration, including 37 passes. All 40 positive controls replayed 40,720 characters and their supplied features or tag classes passed. The positive checks are for feasibility of known assignments only.

| Law | Decisions | Search nodes | Negative leaves replayed |
|---|---:|---:|---:|
| Binary pair (1,1) | 8 | 22,780 | 11,394 |
| Binary pair (1,0) | 8 | 5,176 | 2,592 |
| Ternary, ≤2 tags at each clock, both starts | 16 | 102,790 | 68,532 |

Binary search used parity components with explicit clock vertices and a bit set of attainable counts. A separate replay removed clocks and used graph coloring and scalar subset sums. Ternary search represented color domains by rank masks. Its replay recomputed them per vertex from the original events. Every internal branch of each recorded tree was replayed on all two or three choices, including rejected choices. For the ternary test the result means **every balanced assignment needs all three tags at some shared clock from c25 onward**. It does not specify which ranks represent which letters.

### Follow-up 5 results

For a fixed prefix of binary selector values [selector.cpp](../../scripts/work/W713/selector.cpp) uses only events whose selector is known. Every T projection can only shrink as selector values are added. Discarding a branch with too many tied tags therefore excludes every completion. The second traversal reverses the rank column indices and within-group event order, keeps explicit keys and eliminates history before keys. It checks the node count, leaf count, maximum depth and traversal digest. No projected tag candidates are enumerated.

[Gate and sign](../../results/work/W713/selector_small.json), 28.554 s. 40/40 excluded in 3,765,774 nodes, 1,882,899 rejected leaves per traversal. No cap. The two traversals matched direct selector/table enumeration on all 70 small systems (46 rejected). All 48 full-sized positive controls passed, 48,864 characters. Thus even **independent** binary classifications at the two lags with arbitrary Boolean or ternary outputs and an additive clock key fail. At q=3 the sign case additionally allows the selector to exchange the sign of a general three-valued feature.

[Two arbitrary tables](../../results/work/W713/selector_tables.json), 593.110 s. **22 excluded, 10 UNKNOWN.** Completed searches used 64,701,838 nodes and 32,350,919 rejections per traversal. The first traversal reached five million branches in each of the 8 D9 U1 cells and in D F3 U1 when lag 1 selects the table in either field. These cases earn no exclusion. All 56 tiny cases agreed (30 rejected), and all 48 positive packets passed, 48,864 characters.

### Follow-up 6 results

[Dependence tests](../../results/work/W713/feature.json), 31.311 s. At L=9 from t=9 and L=8 from c25, remove constants by subtracting each function's value at rank 0. On the full kernel a proposed dependence c gives the matrix of the map from solution coordinates to `sum_j c[j] H_j` on ranks 1..81. For each of 255 and 511 binary directions and 3,280 and 9,841 ternary directions per machine, that matrix had **full column rank**. Thus imposing even one nontrivial dependence leaves only zero in the normalized system. All 111,096 ranks matched by packed rows versus transposed byte matrices on independently built bases. The tests included 580 small direct image counts, 24 small systems and 48 positive packets (48,864 characters) with the known number of vanishing combinations on the planted line.

Consequently any balanced solution here needs all L history functions independent modulo constants. On h distinct history profiles their span modulo constants has dimension at most h−1. This requires at least **10** profiles at the first depth and **9** in the late arm. It rules out a single shared feature with arbitrary linear coefficients, even though unrestricted rank-wise tables pass balance. The implication applies at those depths, without extrapolating to arbitrary longer filters.

### Follow-up 7 results

The grouping check works directly on the full function kernel. Equations are homogeneous after taking out constants. A necessary nonzero tag difference rules out a zero-dimensional remainder. In a one-dimensional remainder nonzero scaling preserves all history ties. Counting history classes can reject such a line without enumerating tag assignments. In higher dimensions each remaining rank needs at least one same-history partner with a different tag. The partner search conservatively returns open after eight further anchor levels if these necessary checks do not suffice. No full T or letter table is emitted. [Grouping code](../../scripts/work/W713/partition.cpp) · [Packed ternary restrictions](../../scripts/work/W713/partition_fast.cpp)

[Binary](../../results/work/W713/partition2.json), 330.696 s. Both traversals rejected all eight paths, despite balanced projections. Together they made 119,220,051 recursive calls including 99,899,071 one-dimensional history checks. All 62 legal tiny cases were retained. Of 78 illegal cases, 64 gave two rejections. Some illegal inputs can pass these necessary conditions. All 16 planted packets passed in both directions, 16,288 characters.

[Ternary](../../results/work/W713/partition3.json), 706.478 s. All four U0 suffixes differed only by relabelling. The four U1 suffixes were distinct. Both traversals rejected each of the five distinct cases. Each traversal covered all 1,749,060 possible spare quartets. The ten traversals used 549,248,508 recursive calls including 454,758,960 one-dimensional history checks. All 58 legal tiny cases were retained, 81/82 illegal cases were rejected in both orders, and all eight positive packets passed, 8,144 characters. [Additional arithmetic check](../../results/work/W713/compare.json), 8.028 s. All 1,511,424 forms from 1,024 seeded quartet checks matched scalar reduction and all dimensions agreed.

The grouping result brings the two specified letter models through **eight independent additive lags even using only c25 onward for the equations**. It explains precisely why the first balanced projections in the late arm do not rescue either proposed spelling table. The two traversals change the full basis, rank order and upstream elimination. They share the grouping code. The small exhaustive tests supply the independent check of that code.

### Follow-up 8 results

[Arbitrary delays](../../results/work/W713/delays.json), 54.935 s. **All two-lag choices fail.** With no previous contribution the largest tag class exceeds capacity by prefix length 29–32. Across 16 machine/field combinations, this leaves 474 possible first delays to check. A lone first delay reaches the same contradiction by length 45 at the latest. Thus only 10,312 earlier-arriving pairs remain (5,237 binary, 5,075 ternary). Every one ties at least 80 ranks by length 72. Once an inconsistent prefix ends at t=n−1, no new contribution starting at t≥n can alter its equations. This is why the finite calculation covers arbitrarily long delays. The direct-key projection agreed throughout. All 12 tiny systems (62,206 tuples) and 48 positive packets (48,864 characters) passed.

### Follow-up 9 results

[Key streams](../../results/work/W713/streams.json), 148.457 s. For all 16 machine/field combinations, **six blocks** is the exact minimum for a balanced rank-level relaxation. On D9 F2 U0 in GF(2), for example, the blocks {E1}, {W1,E2}, {W2,W3}, {E3}, {E4}, {W4,E5} pass. This does not imply actual independent keys or a legal letter table. Enumeration gave 21,147 partitions, of which 18,002 have at most five blocks. Direct tests and failed refinements together covered all of those in every combination. Across the 16 menus the solver directly tested 19,428 partitions (16,970 oversized ties, 1,135 exhausted, 1,323 passes). Pass counts include refinement probes and are not a census of all six-block passes. IDs in the receipt are zero-based in order of block count, then lexicographic on canonical block tuples. All 30 tiny checks (18,615 tuples) and 24 positive packets (24,432 characters) passed.

[Independent replay](../../results/work/W713/stream_replay.json), 65.024 s. Generated partitions by restricted growth strings, tested all 18,105 recorded failures via explicit keys, exhausted 6,343 representative restrictions in the nontrivial cases, and merged blocks to check the lower bounds. Verified one minimum witness in each of the 16 menus. No cap.

## Limits

These exclusions assume the specified paths, framing, resets, feedback rules and common tables. A pass need not produce consistent letters. The individual extensions each change particular assumptions and cannot automatically be combined. Nonlinear functions of richer histories, other moving decks, other spellings and unrelated ciphers remain open. No selected Eye text to read, no fitted recovery, no owner gate and no significance or authorship claim.

## Next

1. Test whether a selector on the two earlier letters can support the **ten unresolved** two-table cases, using the requirement that the selected bit must be shared by every spelling of a letter to prune impossible branches (about 60–90 minutes).
2. At nine lags from t=9, check whether actual equal-history pairs or triples can exist using the additional count constraints on each tag within each history group (about 90 minutes, likely partial).

WORK_SUMMARY id=W713 verdict=NOTHING readable=no gate=none eye_data=yes minutes=58
