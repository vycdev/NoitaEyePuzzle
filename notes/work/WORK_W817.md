# W817 — Can each verse letter advance the same shuffle by its own count? (Codex worker, GPT-6, 2026-12-15 03:20:31–03:54:31 UTC)

## Result

No pair of 64-character Kalevala openings works with the three generated shuffles. Neither panel fits even by itself, before requiring safe or distinct readers.
Allowing one stretch of up to 16 characters to change length or content still leaves no match.
A separate proof rules out **a whole E4 excerpt** at every word start in the two editions, even with arbitrary deck order and any commuting family of letter moves on 83 slots with distinct readers.
For arbitrary deck orders and commuting moves, the shorter 64-character question stays open. No text was decoded.

## Test as fixed before running

Tier 1, queue batch 55 with batches 46 and 47. All panels and openings have been seen. This is a decision about two supplied excerpts only. Return counts and proofs, check any witnesses in memory, infer no text beyond the excerpts. No fitted Eye recovery, gate, shift or exact-copy assumption. Owned paths are this note, scripts/work/W817/, results/work/W817/ and temporary generated/work_W817/.

Targeted checks of notes/IDEAS.md and data/research-map.json for powers of one permutation, per-letter cuts and strides, shared shuffles, commuting actions, Kalevala and the related W numbers found other tests. The October rotate/pull3 work couples a cut to another action. The common-power contradiction in the ledger needs exact copies. W710 moves private cursors, W714 chooses tail moves, W796 uses printed-card signs and W798 specifies exchange partners. W810 spends counts on successive fresh lists. Here every letter can spend any count on **one repeated permutation**, moving all cycles together, and no held card or exchange intervenes.

* Cross-check all nine panels in data/derived/messages.json against base-five digits in data/derived/trigrams.csv in E1 W1 E2 W2 E3 W3 E4 W4 E5 order. Replay results/work/W671/deck.json, starting at 234899046, p=2147483647. Before each swap advance s to 16807s mod p. Exchange i with floor((i s + floor(p/2))/p), i descending from 82 through 1. Check c0 at slots 74..82, 66,5 and the 24/20 opening tree. Take B at D9 (9 draws), D (82), D1 (83, singleton), states 1465118639, 278659395 and 1914101305. From each state shuffle a fresh identity of 83 slots once to get S, with independent reverse-swap check. Reset unchanged B at raw c1 and separately c3, keeping earlier fields external. Use W714 inputs and prefix indexing ideas, W777 cycles and W798 input checks. Avoid imports that would write outside the owned paths.
* Whole data/reference_texts/kalevala_english_pg5186.txt and kalevala_finnish_pg7000.txt separately. NFC uppercase, replace each run outside A–Z (also ÅÄÖ for FI) by one space and trim. Space last. Count every ordered pair of word starts with 64 characters available, including equal starts, overlaps and duplicate strings at distinct offsets. E1 then E4. Three stops × two frames × two books = 12 cells per packet. Keyed alphabet orders just rename variables. Reversing S negates the unrestricted counts.
* Print at the current letter's distinct fixed reader r(x), then gather new[j]=old[S^d(x)(j)]. Each d ranges over all residues modulo the order of S. Require the destination S^(−d(x))(r(x)) outside **all** readers for every letter, including unused ones. This prevents adjacent equal emissions inside a panel. First locate any observed card on a fixed point, which alone precludes safety. Independently run the source comparison even there, dropping safety, reporting both linear and distinct-reader requirements before safety.
* Number each cycle forward. An occurrence of x must lie on its reader cycle. Its coordinate in B equals the reader coordinate plus the dot product of all earlier letter counts in that panel with d, modulo this cycle length. Subtract occurrences of x, including across resets. Solve jointly by prime powers with the same variables across lengths. Independently check contradictions by modular linear combinations or a separate exact membership calculation. Filter locally at 24/20, 40/40, 64/64 before materializing joint 64 pairs. For those pairs check combined equations and both bank decisions. Local failures reject the full associated rectangles. Index by letter repeats and cycle compatibility. Count ordered offset multiplicity, once per tier regardless of number of keys. Report first conflicts and coverage.
* Branch finitely on feasible coordinate residues as needed, maintaining distinct readers and, in the safe arm, excluding all forced destinations from the bank. For unseen letters each occupied cycle must keep at least one gap, and any unused reader on that cycle can move to a shared gap. Verify a completion by independently powering permutations. Check tiny cases by exhaustive enumeration with repeated single physical shuffles, including zero and negative-equivalent counts. Require 48 fresh legal 64+64 practice pairs (24 per book), noncoprime cycle lengths, unused letters, cross-panel count conflicts and safety-only failures. Check caps, equal starts and multiplicities.
* Controls first. Use deterministic job and arm streams from Python Random(817). Repeat the full decision on eight shared uniform bijections of all body values from c1 on, c0 unchanged, and eight uniform common index permutations of the 74-slot deck heads, preserving the deal and S. Descriptive only. Check invariance under consistent renaming. For each language and k=1..4 use 2,000 80-character windows with a common 20-character start, k replaced by another passage differing at both ends, then shared continuation. Cycle the three stops. Sample legal banks and counts as detailed below. Expect persistent phase differences, hence mostly censored X₄. Report median and share returning by 4, using first run of four equal glyphs starting at offset 1..40 from the edit, counting censored as >40.
* Practice bank law fixed here. Sample a uniform size-A subset conditional on no cycle being full, order uniformly, then sample each d uniformly among residues sending its printed card outside the bank. No assumption of uniformity over keys. No statistical promotion. A verified 64 pair gives compatibility only (UNCLEAR). NOTHING requires checked absence of all joint safe 64 pairs, with controls passing. Count the separate source-only failures. Limit each route to two million explicit offset joins per cell, 25 CPU minutes for Eyes and ten for comparisons. Record any caps, failed checks or incomplete cases as UNKNOWN.

### Follow-up 1 — loosen starts and spacing, and locate the first failure

Fixed after the main lists emptied. Check the four ordered 40/40 offset pairs left by the two English D1 frames with both joint implementations, preserving distinct readers and safety on any linear survivor. For all 24 original lists locate the largest attainable prefix under just the cycle and linear equations, plus the number attaining it, by monotone search over length. Certify the boundary on every offset with both routes. A success here need not complete the reader bank.

Repeat the local linear screen at **all** contiguous starts with 64 available, including spaces, and separately with every space deleted. Allow different step counts on each cycle, keep the same forward cycle coordinates, drop safety and distinctness. This is equivalent to independent congruence systems on rows grouped by output cycle, still counting every earlier letter. Only D9 has a shared prime between nontrivial cycles, so the other two stops need no extra variables by the Chinese remainder theorem. Test 24/20, 40/40 and 64/64. Report a bound from the two local lists, with any surviving combination unresolved, and the same comparison on the first 1,000 starts per variant on all 16 packets. Validate separate counts on practice examples, including the 4- and 6-cycle conflict that must now pass, and check both implementations. Descriptive only, same cumulative caps, no change to the primary verdict.

### Follow-up 2 — one changed stretch of verse

Fixed after Follow-up 1. Starting at an original eligible word offset, allow one contiguous source block of 0..12 characters to be replaced by any 0..12 characters anywhere in the 64 printed positions, including either edge. The source must have enough characters for both unchanged ends and the removed block. Restore one d across cycles, drop safety and distinctness. Ignore all emissions inside the replacement and allow any common net rotation across it, even when it is empty. Keep the same letters, readers and count table on both flanks of that panel. A zero local count excludes such changes in both excerpts if at least one panel is empty, even allowing different changes in E1 and E4. A pass of this relaxation is unresolved. Repeat at 16 if the 12 bound closes every cell and its cost permits (at least 600 CPU seconds left on Eyes).

For net length change δ = removed − inserted, test only maximal blocks with max(removed,inserted)=K. A smaller block can be enlarged on either side by deleting constraints and absorbing common letters into its arbitrary net advance without changing δ. Test all 2K+1 shifts and all cuts. At least one unchanged end has length ≥(64−K)/2. Screen both ends, keeping even the short end whenever necessary. Reversing text and glyphs negates all advances in the between-visit equations, since the exchanged endpoints have the same letter. Join the ends within one window by adding a single fresh step variable between them and no constraint on its reader. Check with both modular routes, exhaustive short placements on practice data, changed full-size cases, and all 16 comparisons at the first 1,000 word starts. Count maximal placements and offsets separately. No inferred letters in the gap or beyond either excerpt. Same caps and primary decision.

### Follow-up 3 — remove both deck orders

Fixed after the 12-character change test. The evidence so far could all depend on the exact generated B or S. Test a necessary condition for **every** initial deck and **every** common permutation with arbitrary counts, even without safety. Use only which glyphs are equal. Keep both books and frames. At the original 64 test each panel locally. Separately test whole remaining panels (E1 lengths 98/96 and E4 118/116), retaining all word starts with enough characters. Whole-panel negatives address a stronger source assumption. Use the same tests on 48 new full-size legal practice pairs, also on examples with unrelated permutations. Verify invariance to all 16 comparisons by checking that the equality patterns used as inputs coincide. Count survivors as upper bounds only. If a pair product is small enough within the two-million cap, check the combined relations across both resets. A larger unresolved product stays UNKNOWN. No actual deck, reader, count or missing letter is to be chosen.

Within a connected component of the bipartite graph of observed letters and glyphs, all incident slots must belong to one S cycle. Write one equation per occurrence t of x printing g, with coefficients +1 at reader x, −1 at glyph g, and the preceding count vector at the step variables. A signed integer combination cancelling every step and reader but leaving +1 and −1 on different glyphs forces those two cards onto one slot in every cycle length. The analogous reader collision contradicts distinct readers. Use integer elimination for sufficient certificates and validate each rejection from scratch by summing signed occurrence weights in the original order and checking component membership. Missing proofs, arithmetic limits and caps give no exclusion. Recheck a sample by an independent oracle. Preserve the primary decision.

### Follow-up 4 — test whether the unresolved full panels are an elimination limitation

The first integer procedure left tens of thousands of complete excerpts per panel unclassified. Fixed before extending it. Keep the full-panel inputs and arbitrary permutations of Follow-up 3. Replace the restriction to immediate unit coefficients by reduction of short rows and Euclidean remainders. Accept only the same directly checked signed certificates. For unresolved cases also allow modular certificates. A component containing h different cards needs some common cycle length m between h and 83. For each candidate m a combination reducing to a single collision modulo m rules it out. Different m may have different collisions. Check the original incidence sums modulo each relevant divisor. Treat a remaining possible m as unresolved. Use the same two independent certificate checks (native all, Python sample), comparison invariance, fresh supplied cases and deliberately modular small examples. Test combined full panels if the residual product permits. The two-million limit includes any earlier explicit joins, and a local proof can close a product without materializing pairs. Keep the 64-only result separate. No scope or rule change for generated B and S.

#### Follow-up 4 implementation refinement

The integer attempt frequently reached the absolute coefficient guard of 100,000,000. Its sequential fallback scans m one at a time and has a separate 450 CPU second cutoff. Keep this attempt in the cost record, with any uncompleted cells UNKNOWN for that route. For a faster independent route use the pairwise coprime factors 64449749, 5682231, 5527393, 70925632, 56251525 of lcm(1,…,83). Require the **same** pair of cards or readers to collide modulo all five factors. Each m divides their product. A different signed proof modulo each factor suffices by the Chinese remainder theorem. Directly verify all coefficients against the original observations, with the same connected component and surviving pair checked on every factor. Use the existing per-m test only where needed and affordable. No weakened acceptance rule, no additional source or setting.

### Follow-up 5 — how many different slots are left?

Fixed while the broad check runs. Its first 128 modular fallbacks closed most of the residual English E4 lists. Concentrate on **full E4** in each language and frame. Its failure suffices for that joint product. Rebuild the integer and five-factor screens on E4 and address every residual start, subject to the same cumulative CPU caps. For each possible length m of the largest component, include nonunit pivots by Euclidean reduction and retain their annihilator equations. Test forced collisions at m. Also permit a pigeonhole proof at any divisor k of m. If more than m/k observed different cards (or readers) are forced into the same residue modulo k, they cannot all fit. Verify the signed relations in the original coordinates and the component-size premise. Count any unclosed offset as UNKNOWN. If necessary and affordable, screen combined full panels after applying their common-prefix split and the two-million explicit join cap. Check exact equivalence with small exhaustive modular implications and invisibility to the comparison relabellings. The arbitrary-permutation 64-pair bounds stay separate.

### Follow-up 6 — does the certificate require a single generator?

Fixed after the first complete arbitrary-order E4 cell. Check the algebraic scope of the signed certificates. For any **commuting** family of fixed per-letter permutations, each slot orbit is an abelian translation group after factoring out the stabilizer. Where all contradictions use integer identities or single forced collisions modulo the orbit size (including CRT), test whether the same proof applies to every such family. Require all relevant certificates to be of these types for this transfer. Conservatively leave any cell needing a pigeonhole argument out of this extension. No new Eye search.

Use practice only. Directly generate noncyclic abelian translations on the 81 moving slots of a 9×9 grid and on the 80 moving slots of a 4×20 grid, with remaining slots stationary. Require the letter moves to generate the whole indicated grid, no reader on a stationary slot and no unsafe move. Use 48 practice pairs, balanced across books and grids. Apply physical gathers, compare direct group addition, and require no integer, CRT or full modular rejection. For a limitation control, enumerate small noncommuting moves with the same no-repeat condition and look for a legal printed example rejected by the commuting equations. This is a scope check only. No expansion of the source claim.

### Follow-up 7 — check the cost of the full-panel assumption on practice cases

The order-free proof closed the full E4 panels but left the 64-only pair question out of reach. Test its diagnostic value on supplied practice excerpts. For 2,000 new pairs per language, alternate the two frames, draw word starts with enough text, and use a uniform initial deck and uniform shuffle with legal bank capacity plus the original conditional reader and count law. Encode by physical powering and compare the cycle calculation. Give the checker only the equality pattern and supplied text. For the same emissions try (i) true text, (ii) a consistent permutation of all letter names, (iii) one uniformly changed supplied letter in the first 64 of E4, and (iv) an unrelated E4 word start differing in its first 64. Keep E1 true except for consistent renaming. Compare E4 alone at 64, both panels at 64, and E4 alone at its full length. Apply the same integer, CRT and all-length modular decisions to single panels, integer and CRT to pairs. For runtime, use the per-length step only on wrong single-panel hypotheses, stopping at the first unexcluded length. For true and renamed hypotheses validate that step on the first 100 per language. Require zero false rejections, report counts without significance or extrapolating them to Eyes. No new Eye decisions.

### Follow-up 8 — minimal independent replay of the generated-deck result

Fixed before the replay. Test whether cycle membership plus one prime per stop already suffices for the primary 64 result. Independently reconstruct the moves and word starts without the earlier helpers, using the CSV and fresh deck arithmetic. Discard equations outside cycles divisible by 2 for D9 and D1, or 11 for D. Retain all cycle membership requirements. Use direct reader variables, parity bitsets or elementary elimination on individual observations. A zero count on one side suffices for that product. Any unresolved offsets give no new bound. This is a weaker replay of the same rejection, with matched practice positives first and no new statistical claim. Limit to 70 additional Eye CPU seconds.

## What was run

Run from the repository root with Python 3.9.6, standard library and Apple C++17. Build under generated/work_W817/ with `sh scripts/work/W817/build.sh`, `sh scripts/work/W817/crt.sh` and `sh scripts/work/W817/howell.sh`, in that order. Keep assertions enabled. Prefix the Python entry points below with `python3 -B scripts/work/W817/`. No downloaded inputs. The input hashes and counts are in [inputs.json](../../results/work/W817/inputs.json). The W714 implementation and W709 normalize the books independently. W675 reverses swaps with jumped states to check the generated moves. W798 supplies the input checks and W777 cycle traversal via source sections without their directory setup or library loads. The shared random stream helper uses Python Random on a W817 arm tag and the first 128 bits drawn with seed 817. The standalone replay uses the string W817/simple. The first primary launch stopped before the first comparison cell because the extracted helper omitted its tier constant. The rerun supplies the predeclared tiers directly.

* `core.py` and `filter.cpp` implement the primary screen. W714's previous-visit gap idea indexes the book once. For a local window, compare each occurrence with its immediate predecessor, rejecting a cycle change. On each maximal prime power q dividing the order, a row modulo m contributes its reduction modulo gcd(q,m), multiplied by q/gcd(q,m). Clear unit pivots, dividing the remaining block and modulus by p only when every coefficient and right side is divisible. Route B instead traverses inverse cycles from the opposite end and subtracts counts at **first** occurrences. Its leading-column basis keeps the extra equation obtained by multiplying a nonunit pivot row until that pivot vanishes. It checks every negative modular combination against untouched rows. A reversal just negates all advances. The routes must agree on every offset, including whether the cycle test failed. A and B may find different prime obstructions.
* For explicit joins `core.py` works with an affine point and generators for each prime power. A row is possible precisely when its required shift is divisible by the gcd of the projected generators and modulus. Clear one generator attaining that gcd, retaining its multiple for the remaining lifts. Combine projections by the Chinese remainder theorem. Branch over possible values of each reader form and its value minus d(x). A used cycle with forced destinations must avoid all of them. Every other cycle must retain one hole under safety, including singleton cycles. These conditions plus total capacity suffice for unused letters, whose steps are free. Use the resulting point only for a full physical gather check. Route B checks shared linear constraints with the second prefix counter reset but the same anchors. In the actual test all rejections precede reader branching.
* `practice.py` runs tiny exhaustive decks, mixed lengths, bilingual practice and X₄ checks. `screen817.py` runs the 16 comparison packets and then the original inputs. `wider.py` performs Follow-up 1. `block.py 12` and `block.py 16` use `block.cpp` for Follow-up 2. `orbit.py`, `dense.py` and `crt.py` use the corresponding C++ files for the arbitrary-permutation checks. For the completed full E4 proof run `howell.py` directly after building. It uses `howell.cpp` and regenerates the integer and five-factor screens. The two slow exploratory drivers `dense.py` and `crt.py` are optional and have separate cutoffs. `commute.py` and `sensitivity.py` run the additional controls. The latter initially indexed an integer return code twice and stopped on the first practice example. The full rerun fixes just that indexing. The shortest independent primary replay is `python3 -B scripts/work/W817/simple.py` without any build. `check.py` audits the saved totals. All receipts are in [results/work/W817/](../../results/work/W817/).

| CPU seconds | Eye work | Comparisons |
|---|---:|---:|
| Primary (both routes) | 3.84 | 57.81 |
| All starts, independent cycle counts and boundaries | 74.00 | 1.85 |
| Changed stretch, widths 12 and 16 | 64.69 + 112.75 | 6.16 + 8.99 |
| First integer certificates | 54.62 | invariant inputs |
| Two exploratory attempts | 450 and 500 cutoffs | invariant inputs |
| Complete E4 proof, including recomputation | 130.87 | invariant inputs |
| Standalone one-prime replay | 19.18 | practice positives |

The measured Eye work plus both cutoff allowances sums to about 1,410 CPU seconds, including both routes. A cutoff is checked between units of work, so the exact total includes a small unmeasured final batch. The core practice suite took 4.13 CPU seconds, noncyclic controls 2.01 and diagnostic comparisons 16.44, in addition to the 74.81 comparison seconds in the table. Setup and small practice checks are listed separately in the receipts where timed. At most two computational processes ran concurrently.

## Results

### Supplied 64-character openings

The three forward cycle lists have lengths (76,6,1), (77,5,1) and (82,1), so d has 228, 385 and 82 choices **per letter**, respectively. The D9 fixed point prints at raw E1 c15 and c37 and E4 c44. This alone rules out its four safe cells (52,856,871,170 ordered offset pairs with settings). Neither other fixed point appears in the tested windows. In both books, even when ignoring safety entirely, **all 158,570,613,510 ordered pairs with settings fail the equations**, before demanding distinct readers. This is a count of the Cartesian products covered by local proofs, with zero explicit 64 joins. The English book has 145,983 starts and 145,231 distinct 64-strings. Finnish has 71,536 and 70,726 respectively.

Each pair of entries gives E1 and E4 in that order. Columns count offsets satisfying the local equations. The last column gives the maximum local lengths from Follow-up 1. One more glyph eliminates every start on that side. The decisions use supplied text only. There was no literal output to read.

| Stop | Reset | Book | At 24 / 20 | At 40 / 40 | Maximum lengths |
|---|---|---|---:|---:|---:|
| D9 | c1 | EN | 2,368 / 17,850 | 0 / 0 | 39 / 35 |
| D9 | c1 | FI | 257 / 3,902 | 0 / 0 | 33 / 34 |
| D9 | c3 | EN | 2,344 / 17,708 | 0 / 0 | 34 / 36 |
| D9 | c3 | FI | 259 / 3,804 | 0 / 0 | 32 / 33 |
| D | c1 | EN | 5,048 / 17,374 | 0 / 0 | 38 / 37 |
| D | c1 | FI | 647 / 3,953 | 0 / 0 | 38 / 33 |
| D | c3 | EN | 6,483 / 17,686 | 0 / 0 | 38 / 35 |
| D | c3 | FI | 885 / 3,928 | 0 / 0 | 36 / 31 |
| D1 | c1 | EN | 18,161 / 43,139 | 1 / 2 | 40 / 40 |
| D1 | c1 | FI | 2,829 / 10,810 | 0 / 0 | 38 / 38 |
| D1 | c3 | EN | 18,207 / 42,862 | 1 / 2 | 40 / 40 |
| D1 | c3 | FI | 2,845 / 10,766 | 0 / 0 | 38 / 38 |

All four explicit 40/40 English D1 pairs fail when the resets share one step table. The six local 40s each give a parity contradiction by 64. In [screen.json](../../results/work/W817/screen.json), −1 marks cycle mismatch, 0 survives and a positive code gives the rejecting prime power, conditional on reaching that tier. The eight body permutations and eight deck-head permutations leave 42 and 49 local 40s respectively, zero 64s each. Fixed points already reject 84/96 and 76/96 safe cells respectively. Renaming B and emissions consistently preserves the checked decisions. There is no statistical claim about the Eyes.

### Practice and comparisons

[practice.json](../../results/work/W817/practice.json) records 29,094 tiny keys including 3,776 legal ones, repeated physical shuffles, and all 29,768 possible output pairs on eight small decks. Of these, 18,152 fail cycle membership, 8,806 fail linear constraints, 470 fail distinct readers, 1,448 fail only safety and 892 pass. All agree with enumeration. Another 4,000 mixed cases agree with the affine solver. A 4/6-cycle example requires d(x)=1 modulo 4 and d(x)=2 modulo 6. Both panels work separately, the combination fails, and a consistent variant works. All 48 full-size practice pairs passed with unused readers, and changing one step for just the second panel gave 48 jointly inconsistent pairs that worked locally. Equal starts and duplicate offsets give all four ordered pairs, and a three-join cap triggers UNKNOWN in that test.

X₄ was censored at the median for all eight rows. Counts below are out of 2,000 per row. A return can occur without phase agreement on every cycle if the next four readers all lie on cycles whose lengths divide the phase difference.

| Edit length | EN by 4 | FI by 4 | EN censored | FI censored |
|---:|---:|---:|---:|---:|
| 1 | 26 | 28 | 1,973 | 1,972 |
| 2 | 21 | 41 | 1,975 | 1,954 |
| 3 | 27 | 21 | 1,972 | 1,975 |
| 4 | 18 | 30 | 1,981 | 1,968 |

### Follow-up 1 results

[wide.json](../../results/work/W817/wide.json) gives first-empty lengths and maximum multiplicities. At all contiguous starts with counts free per cycle, 34 of 16,129,200 panel windows reach 40 with spaces and 96 of 13,518,732 without. Zero reach 64. Each comparison arm has zero at 64 as well. Of 120 separate-cycle practice windows, 117 would be rejected by the original shared table and all pass the relaxation.

### Follow-up 2 results

[block12.json](../../results/work/W817/block12.json) and [block16.json](../../results/work/W817/block16.json) count changed stretches. Even allowing **16 characters removed and 16 arbitrary characters inserted**, no local 64 survives in any cell. Width 16 covers 42,997,999,044 choices of panel, setting, word offset, cut and two lengths. Of 4,575,686,868 maximal placements, only 12,374,720 require the common-table check after bounding both unchanged ends. Width 12 covers 26,026,443,372 choices by 3,662,123,628 maximal placements, with 4,241,931 requiring that check. These scopes overlap. The 16 restricted comparison packets give zero survivors at each width. Each width passed 48 fresh changed practice pairs of source and output, plus the same 31,700 tiny placement checks. The code represents the free phase with a new symbol appearing only once. Its artificial observation contributes no repeated-letter equation.

### Follow-ups 3–5 — a complete E4 excerpt with both deck orders free

With B and S both free, the first signed-integer pass at 64 leaves pair upper bounds of 5,593,257,621 and 5,785,352,131 in English and 1,195,922,446 and 1,241,457,645 in Finnish (c1 then c3). Each exceeds the join limit. [orbit.json](../../results/work/W817/orbit.json) records these **UNKNOWN** products. The equality patterns are identical under all 16 comparisons, so exactly the same proofs apply to them. Deck-head changes cannot enter these equations.

Two preliminary full-panel routes remain incomplete. The Euclidean attempt hit its 450 CPU second cutoff on E1 English c1 during the modular fallback. The five-factor attempt completed the two English bounds and hit 500 CPU seconds in the Finnish c1 joins, with a pre-fallback upper bound of 1,326 × 321 = 425,646 explicit pairs there. The exact partial join count was not saved. See [caps.json](../../results/work/W817/caps.json) and [crt.json](../../results/work/W817/crt.json). Originally the cutoff checks stopped via assertions. The drivers now return UNKNOWN explicitly at those same checks. Neither cutoff supplies a negative.

**Full E4 alone closes the full-panel question.** A separate completed run on **every eligible E4 start** gave the following disjoint counts. The last proof column counts offsets needing a separate collision for each possible component size. Each row sums to the number tested.

| Book | Reset | Characters | Starts | Integer | Five factors | Per size | Unresolved |
|---|---|---:|---:|---:|---:|---:|---:|
| EN | c1 | 118 | 145,973 | 101,927 | 43,457 | 589 | 0 |
| EN | c3 | 116 | 145,973 | 101,082 | 44,229 | 662 | 0 |
| FI | c1 | 118 | 71,526 | 46,116 | 25,089 | 321 | 0 |
| FI | c3 | 116 | 71,526 | 44,811 | 26,319 | 396 | 0 |

For a letter x printing g at position t write the equation as

    reader(x) + sum_y earlier_count(t,y) d(y) − slot(g) = 0.

A signed sum that leaves only the difference between two distinct cards or between two distinct readers is impossible. The integer procedure uses unit pivots on repeated-card differences, retaining enough information to expand the consequence back into occurrence weights. In the five-factor procedure each factor has its own weights but the same two unequal endpoints. The verifier checks the original observations, component connectivity and target pair for **each** factor. The product is lcm(1,…,83). Combining the five weight vectors coefficient by coefficient therefore supplies an identity modulo every possible size.

For the last 1,968 offsets the largest component contains 53–61 distinct cards. Each possible size from its card count through 83 is tested. To reduce a column with pivot d dividing m and incoming entry b, replace the pivot by gcd(d,b) using Bézout coefficients. Keep the complementary row with this column zero and the multiple m/gcd(d,b) of the new pivot row. This avoids cancelling noninvertible factors. Equal reduced forms yield explicit signed identities. All **47,646** size checks produced a direct collision, with no pigeonhole step. See [howell.json](../../results/work/W817/howell.json).

For every proof the native checker uses a reverse pass over the original occurrences. The coefficient on the step for a letter occurrence is the sum of all later weights in its panel. A graph flood checks which slots are linked. The separate Python sample recomputes prefix counts forward using unbounded integers (256 starts per original list, up to 128 per five-factor list in the preliminary run, 64 per completed list and 16 per remaining list at all sizes). The modular reducer agrees with exhaustive implications on 10,560 tiny tests. The first integer pass accepted 96 legal practice pairs. The exploratory and final modular routes each checked 48 more per route.

### Follow-up 6 — why commuting moves suffice for the contradiction

Let G be the group generated by the letter gathers. If they commute, the stabilizer H of any slot is the same at every slot in its orbit. Choosing an origin identifies the orbit with the additive group G/H. Every letter acts there by adding a fixed element. All vertices in an incidence component lie in one orbit, so the equation above holds with group elements in place of integers. If the orbit has m slots, multiplying any element by m gives zero. The checked integer identities and modular collisions therefore hold unchanged, including when the orbit is noncyclic. Distinct readers remain necessary for reader-collision proofs. Safety is unnecessary.

[commute.json](../../results/work/W817/commute.json) records 48/48 accepted grid practice pairs. A three-slot counterexample marks the boundary. From identity, readers 0 and 1 and gathers (1,2,0) and (0,2,1) safely print 01021 from 00100. The gathers do not commute. With commuting increments a and b, the equal prints at positions 1 and 4 (zero-based) would give 2a+b=0. Then positions 0 and 3 would also agree, contrary to 0 and 2. The broader exclusion cannot simply drop commutation.

### Follow-up 7 — diagnostic value on practice pairs

[sensitivity.json](../../results/work/W817/sensitivity.json) records zero false rejections of 4,000 true pairs or their consistent renamings. Counts below are contradictions out of 2,000 per book and condition. No proof on a wrong excerpt is inconclusive.

| Wrong supplied E4 | Book | E4 first 64 | Both first 64 | Whole E4 |
|---|---|---:|---:|---:|
| One changed letter | EN | 112 | 1,060 | 1,365 |
| One changed letter | FI | 138 | 851 | 1,335 |
| Unrelated passage | EN | 1,137 | 1,997 | 2,000 |
| Unrelated passage | FI | 1,287 | 1,993 | 2,000 |

The joint equations often expose unrelated practice excerpts that survive a single short panel. Testing that many actual ordered pairs with free permutations exceeds this item's join budget.

### Follow-up 8 — standalone replay

[simple.json](../../results/work/W817/simple.json) records 96 physical positives and 2,610,228 local decisions. Cycle membership alone rules out 870,067 of 870,076 D9 starts with panel, book and frame, and 840,780 of 870,076 for D. Parity eliminates the last nine for D9 and modulus 11 eliminates the last 29,296 for D. For D1, parity alone rejects 870,075 of 870,076. The sole survivor is English E1 c1, eliminated by the full prime-power checks. **E4 alone fails everywhere** even in this weaker replay.

## Limits

The generated settings exclude these two supplied sources at the specified resets under the fixed-reader, repeated-shuffle rule. The changed-stretch result permits one contiguous edit in each excerpt. Multiple separated edits, other normalizations and different source works remain open. The arbitrary commuting result needs a full, unchanged E4 excerpt with distinct fixed readers on 83 slots. It does not settle the 64-only question for arbitrary permutations or any rule with noncommuting moves. No unprovided text, key, gate result or new statistical signal is claimed.

Including the two capped attempts and both implementations, the screens use about 23½ of the 25 CPU minutes allowed on Eyes. The remaining free-order products exceed the explicit join limit by hundreds of times. Further full-menu runs or redoing the capped preliminary joins cannot improve the full E4 decision within this budget. The work stops here.

## Next

* For the free-order 64-only question, test a filter that eliminates blocks of offset pairs by cross-panel glyph equalities before individual joins. Budget one hour for a practice-only feasibility study.

WORK_SUMMARY id=W817 verdict=NOTHING readable=no gate=none eye_data=yes minutes=34
