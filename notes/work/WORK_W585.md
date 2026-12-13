# W585 — Use the printed fraction as a carry schedule (Codex worker, GPT-6, 2026-12-13 00:53:46–2026-12-13 01:26:21 UTC)

## Result
Neither reading of 142857 yielded English or Finnish. Both re-encrypted exactly.
The clocked reading passed both numerical thresholds with a 17-character run on E1, but the run was `I CbBdCYÖUGÖJkkna`.
A known matched passage forces the first 12 characters. Keeping such passages fixed raised the run tail to 0.0588.
Even with arbitrary additions shared across panels, the printed schedule forces at least 25 characters outside the tested 41-character alphabet.
This closes the literal reading and several restricted extensions. It does not settle other uses of the fraction.

## Test as fixed before running
Fixed 2026-12-13 00:55:04 UTC before E.
GATHER_2257 F2257-38 and -55 describe the same 1/7 key interruption example in two editions. Neither specifies a multiplier or carry. CHECK_2257 I2257-17 motivates treating the shared head as indicator. Targeted IDEAS and research-map searches for 142857, repetend, one seventh, multiplication/carry and interruption schedule found I2257-17 and the older synthetic C1 multiplication carry register (927-C1), no exact test. W004 uses the digits as block sizes for keywords. Here they directly multiply the rank.

Batch 28 E via W556 guide.load and W483 screen.inputs/blocks.physical (corpus.triangles, rendered rows, trigrams.csv). Rank ascending over all 83 body values. In E1,W1,E2,W2,E3,W3,E4,W4,E5 keep raw 0 and body clock 0 (66) unchanged. For each of 1,018 payload cells use W060 solver.ALPHABET ranks, resetting t and carry h to zero per panel. For d=142857[t mod 6], b=0 then 1, form z=d*p+h+b*t, output c=z mod 83 and carry floor(z/83). Invert by d inverse times (c-h-b*t) mod 83 and recompute h. No phase search. Verify every reachable (t,h,d,b,c) through t=134 against direct enumeration for all orders. Independently re-encrypt all panels, round-trip every rank and EN/FI K verse (W372 boundaries, NFC uppercase letters joined within runo), check damaged-wire divergence against known text.

L score is longest within-panel uninterrupted letters (including lowercase) or spaces, maximum across the two b arms. Compare printed digits against all 719 other orders as randomization controls, inclusive exact count /720. Also compare printed maximum against 199 N1 maxima, inclusive plus one /200. Recompute the full 720 × 2 table on each N1 and report the 1,440-way maximum as a further diagnostic. N1 shuffles each payload uniformly from scratch until no neighboring equality including head join. Python Random seeded by big-endian SHA256(W585|arm|replicate), zero based in natural panel order, arm E. Ties printed first then lexicographic digit order then b=0 first, earliest replicate. Read both literal outputs and strongest of each control in full. Other orders are score-only nulls, never alternative keys to promote. Require both primary tails passing Holm .05, sustained English or Finnish clauses on two panels continuing coherently on a third, exact replay and no comparably readable null. Otherwise NOTHING for this literal claim, failed validation UNCLEAR. No fitted recovery.

As a power check require ≥18/24 joint numerical hits on supplied-key K packets and ≤2/24 on independent N1 negatives. Cycle EN0, EN1, FI0, FI1 using runo i+1, random start per panel in first half, skip letters that would emit doubles including head. Use plant and negative as arms, plant-i and negative-i for each packet's 199 shuffles. This checks only the two primary tails. No structural discovery or gate credit.

### Follow-up 1 — Can a different schedule rescue ordinary text?
Fixed 2026-12-13 00:57:45 UTC before inspecting Eye output.
If L misses, bound how many cells must leave (a) W060 HEAD ranks 0–29, (b) those plus period, comma, colon, semicolon, exclamation mark, question mark, apostrophe, quotation mark, parentheses and hyphen, (c) all 45 L letters/spaces. First count the exceptions for both printed arms and each digit-order control. Then relax periodicity entirely. At each t allow a fresh common digit from 124578, then from 123456789, with b fixed throughout. Bound the total exceptions for all nine together by exact minimum cost over carry vectors for each triple. Every partition into three triples yields a lower bound by addition. Take the largest such bound, also report least cost for any three panels and the independent single-panel minima. Compare against varying b at every step with all nonzero digits. Zero is compatibility only. No path, schedules, keys or text inferred. Verify with a second implementation, tiny brute force and legal plants. These are deterministic necessary conditions, no statistical lead or universal punctuation claim.

### Follow-up 2 — Is the run robust?
Fixed 2026-12-13 01:01:11 UTC after reading the two arms and controls. Both primary numerical tails pass, but the strings fail L.
Diagnostic only. Keep both arms and both letter definitions (literal L and uppercase HEAD), testing longest and third-longest panel maxima within each arm before taking the better arm. Compare with all other orders and 9,999 fresh draws each of (i) N1, (ii) N preserving [0,24) and both legs of all 18 atlas pairs, (iii) uniform global relabelling of the 82 non-head ranks, fixing head rank 66 everywhere. Use arms extended, masked and chart, ascending free indices and fresh shuffles on rejection, including mask joins. Compute the order rank anew on every draw for the original L maximum, count joint exceedances (at least the original run, inclusive order count no larger), and compare all-order maxima. Apply Holm .05 over 4 × (one order + three wire tails) as a sensitivity summary. Joint counts describe dependence, not another p-value. Read strongest new L nulls. Nothing in this check can rescue unreadable text. Verify scores independently and identify exactly which cells of the winning run are frozen under N. Compare per-panel results with the unmodified EN/FI samples. No search for another phase.

### Follow-up 3 — Carry sensitivity and transcription distance
Fixed 2026-12-13 01:03:35 UTC after locating the mixed-case run in E1 payload [64,81).
For each printed arm test every replacement of one ciphertext cell by another rank, relaxing the no-double constraint. Count changed plaintext spans and maximum post-edit letter/space runs (both definitions). Compute whether any such edit can remove all nontext characters in a panel. Explain the winning E1 run by direct carry trace, all possible entering carries 0–9 at payload 51 (start of matched atlas leg), and two ablations (drop carry or use d=1 everywhere, other parameters unchanged). Ablations are score diagnostics, no new proposed key. Check whether fixed leg alone forces the entire run, and whether it fixes a long run inside the leg.

For a stronger bound on transcription error, use forward and backward carry paths to minimize ciphertext Hamming changes to force each entire payload, or a best 40-cell interval per panel, to lie in each of Follow-up 1's banks. Test printed orders and all other permutations, b held fixed across panels. Permit arbitrary earlier changes but charge them. Outside windows allow every plaintext rank. Report costs for all panels and the best three (one common order and b). No repaired text or wire selected. Check on independent exhaustive short paths, legal K positives and one-cell damage, verify the one-edit implications. These are lower bounds if admissibility also requires no doubles or language. No historical claim about actual transcription errors.

### Follow-up 4 — Could rank naming explain the failure?
Fixed 2026-12-13 01:07:44 UTC.
Bound the unavoidable plaintext exceptions if either the plaintext letters may occupy any k ranks (k=30,41,45) or observed payload labels may be arbitrarily renamed, one global bijection, not both changes together. Keep the two printed arms and all digit-order controls. For free plaintext names use frequency majorization on decoded numeric ranks, never choose names. For free wire labels compute all possible output ranks per clock if just the current cell, or both previous and current plaintext, are in the bank. Include unrestricted reachable earlier carries. Count impossible occurrences per label/rank pair. Lower-bound their total over every permutation using dual prices only. For two-cell tests charge at most twice per exception and separately take disjoint odd/even endpoint sums. Use full bank-only propagation as an additional yes/no obstruction to zero exceptions. Compare all panels and the easiest triple (printed arms only for triples). Validate with independent support derivation, direct dual inequalities, toy brute force and supplied-key relabelled K. No key selection, decryption under an inferred chart, or significance. No transfer of fixed-chart edit costs.

### Follow-up 5 — How much surprise remains after conditioning on the matched passage?
Fixed 2026-12-13 01:10:03 UTC after the E1 trace and inspecting the free multiset.
Diagnostic conditional on the selected panel, start, arm and 12 guaranteed letters/spaces. Count exactly the probability of at least five more consecutive L characters under N and under shuffling only the 21 trailing E1 cells. E1 body [24,52) and [77,98) are free under N. Neither bounding value of the first gap is in the free pool. Reject doubles including joins. Enumerate legal five-cell prefixes with the traced entering carry. Weight each by the number of valid multiset completions, checking by count-class recursion and gluing identical neighbors by inclusion-exclusion. Independently enumerate qualifying prefixes by plaintext rather than ciphertext. Check tiny cases exhaustively. Compare to the N full-menu tail as a lower bound in probability, without treating this selected event as a new test or combining probabilities.

### Follow-up 6 — Close gaps in the free wire-chart obstruction
Fixed 2026-12-13 01:12:16 UTC after the price bounds left open several larger banks.
For each order, b and bank, test necessary conditions only for all nine bank-only bodies under one arbitrary static permutation of wire ranks. Share a domain of possible ranks for each label and a domain of carries at each position. Delete unsupported transitions repeatedly. A contradiction at any point proves impossibility. For remaining cases check Hall deficiencies of the label domains as a further necessary condition. Repeat the two printed arms for all triples. Verify impossibility independently by replaying the rank/carry constraints in a second direction or by a separate implementation and checking Hall witnesses. Test relabelled K and reduced examples. No branching, key completion, scoring, candidate chart or inferred text. No conclusion from survivors. Separately test the practical amplitude of this obstruction in each printed arm by counting disjoint groups of panels that contradict the relaxation, hence need at least one exception each.

### Follow-up 7 — Does the same schedule explain the matched passage as a copy?
Fixed 2026-12-13 01:13:47 UTC after the E1 continuation check.
Under the proposed multiplier law, compare decoded numeric ranks across both legs of all 18 atlas pairs (conditional exact-copy hypothesis only). For each pair record equal cells and longest exact common aligned stretch. Repeat allowing any entering carries 0–9 per leg. Include all digit orders, same b on both legs. Independently validate agreement counts by forward transitions and prove any no-copy result via first conflicting positions. Positive controls copy K text at the same two clocks under different carries.

For the two +12 pairs P01 and P07 only, test also a free global wire chart. Exact copies imply that after one step the two carries differ by at most one. Under b=0 they must merge quickly or force a doubled ciphertext. Under b=1 subsequent edges must have rank increments 12 or 13 modulo 83. Test directed cycles, colliding endpoints and the exact discrepancy recurrence on those edges, separately and jointly. Retain only contradictions or UNKNOWN, no chart search. Verify with synthetic legal exact copies, including a free wire permutation. No attribution of actual source identity to isomorphic patterns and no statistical claim.

For b=0 on the +12 pairs also report the implied disjoint-block lower bound on source mismatches (four consecutive unequal outputs cannot all be equal-input events). For b=1 count fixed-point edges, since even the first carry difference cannot cancel 12. This elaborates the recurrence check after viewing the two edge lists.

### Follow-up 8 — Replace the clock addition by any shared integer schedule
Fixed 2026-12-13 01:15:53 UTC.
Keep W060 ranks, carry, zero initial state and common digit order but replace b*t by any shared integer u[t] before reduction. This includes an arbitrary repeating or nonrepeating keyword. Eliminate u exactly by subtracting panel 1 within each pair or triple. With incoming carry difference D, observed wire difference y, the plaintext difference δ must satisfy dδ+D=y+83D'. Use only the cost of the least number of exceptions among compatible local differences for each of the same three banks. Compute minima for all 36 pairs and 84 triples, including ragged tails, and maximize the sum over disjoint groups to lower-bound the nine-panel cost. Also allow different partitions on disjoint time blocks where justified by arbitrary entering differences. Cover printed and all order controls. Validate via brute tiny additive schedules, a second transition calculation, and common-shift legal plants. No shift sequence, key or decoded text selected. Exact impossibility only when a necessary cost is positive. No significance. Stop after this generalization if the remaining questions require a different cipher, fitted recovery or a new interpretation of the glyphs.

Use whole payloads plus partitions at multiples of 6 and 24. A group can reselect its common shift independently of other groups, and in later blocks may start with any differences in −8…8. Use the strongest of the three bounds for each order/bank. Recompute the DP in opposite directions and verify difference costs by exhaustive local enumeration. Time budget for this extension is 35 minutes of elapsed computation, keeping completed scopes explicit and any unfinished orders UNKNOWN.

### Follow-up 8b — Joint necessity when every triple passes
Fixed 2026-12-13 01:19:06 UTC because the printed punctuated-bank lower bound from pairs and triples was zero.
For that bank only, take all nine through their common first 97 payload cells. Track sets of possible carry vectors up to a shared translation. Use a union of Cartesian products, project a common residue at each clock, discard it immediately and deduplicate normalized products. No backpointers or witness recovery. Begin with all zeros. On impossibility charge one exception in the segment just processed and restart at the next clock from an unrestricted valid spread bound. This yields disjoint contradictions. Compare all 720 orders. Verify via a separate fixed-gauge propagation and reduced exhaustive examples with legal K positives. A segment surviving the cap of 50,000 products on a layer is UNKNOWN and gets no exception charged. Keep earlier proofs. If all fail, the conclusion is only about full coverage by these 41 ranks.

### Follow-up 8c — Independent certificate check
Fixed 2026-12-13 01:22:12 UTC after the all-panel result.
Replay every charged interval from 8b directly from the CSV with a separate support calculation. Use unnormalized residue classes, intersect the nine panels' sets of possible additions before advancing any carry, and verify emptiness at the claimed end and survival through every proper prefix. Validate on direct length-two enumeration, legal shifted K and synthetic boundary cases. This checks all 16,758 disjoint-interval certificates without changing the statistic. Non-disjointness within an order, missed starts or an incorrect reset bound void that certificate.

## What was run

Run from the repository root with Apple clang++ (C++17) and Python 3.9.6, standard library only. The scripts use the named derived inputs and books, W060 alphabet, W372 samples.audit_books and the stated atlas. They write compact JSON to [results/work/W585](../../results/work/W585). Source is in [scripts/work/W585](../../scripts/work/W585).

```sh
mkdir -p results/work/W585 generated/work_W585
base=scripts/work/W585
sh "$base/build.sh" projection reverse extended extended_check distance naming domains copies differences boxes interval_check
for job in trial replay projection extended extended_check distance naming continuation domains copies differences boxes interval_check
do
    python3 -B "$base/$job.py" || exit 1
done
```

Elapsed seconds by script, including its controls, rounded to one decimal. Some runs overlapped, with at most two heavy processes. Files use the script stem as their name. Primary permutation tables put 142857 first and then use lexicographic order, b=0 before b=1. The naming, domain and box checks use pure lexicographic order. All indices are zero-based.

| Run | Seconds | Size or independent check |
|---|---:|---|
| trial / replay | 280.1 / 251.3 | 200 × 1,440 scores plus 48 × (1,440 + 398) calibration scores |
| projection | 43.1 | 1,395 costs, 45 tiny exhaustive and 36 supplied-key projections |
| extended / extended_check | 584.8 / 209.6 | 29,997 packets × 1,440 scores, all packet and score hashes agree |
| distance | 45.6 | 166,952 single edits, 12,960 order/arm/panel combinations × 3 banks × 2 scopes |
| naming / domains | 44.2 / 7.3 | 1,440 schedules × 3 banks, 511 nonempty panel subsets per printed arm and bank for domain checks |
| continuation | 20.0 | Two exact counts, 72 tiny enumeration checks |
| copies | 1.7 | 18 × 1,440 comparisons, 100 entering-carry pairs each and actual starts |
| differences | 211.5 | 720 orders × 30 intervals × 120 groups, 3 banks |
| boxes / interval_check | 49.4 / 41.6 | 720 orders, 16,758 contradictions, 618 surviving final suffixes |

The 13 JSON files total 218,013 bytes. Cross-checks against the saved rows and both extended score hashes passed. Temporary executables were removed after use.

The first forward projection implementation reversed the packed panel order on updates. Its control assertion caught that before acceptance. Corrected costs agree with backward enumeration. A damaged-plant control initially chose a rank inside the punctuation bank. Its membership assertion stopped the run. The replacement is the fixed character #, outside all three banks. Neither correction affects L or the frozen menu.

## Results

### Literal decision

The two scores were **9 and 17**. Across orders there were eight strictly better and nine tied including the printed cycle. The exact inclusive upper tail was **17/720**. Only one of the 199 N1 maxima matched or beat 17, giving **2/200**. Holm-adjusted tails were 0.02361 and 0.02000. Numerical controls passed with 24/24 positives (all reached 135, 1/720 and 1/200) and 1/24 negatives (replicate 4 reached 17). These positives test the ability to detect long, clean verse. They do not measure performance on arbitrary prose.

| Arm | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Multiply and carry | 5 | 6 | 5 | 9 | 7 | 6 | 8 | 7 | 6 |
| Also add t | 17 | 4 | 5 | 7 | 5 | 7 | 7 | 5 | 5 |

I read every panel of both printed outputs in full, plus the strongest other order (524178, b=0, 24), N1 winner (replicate 153, b=0, 21), and all-order N1 winner (replicate 11, 412587, b=0, 28). None sustains even the required pair of clauses. Full texts are in `trial.json` under `eye.printed`, `digit_null`, `N1_null` and `global_null` within `eye`. The all-order Eye maximum of 24 has tail 47/200 against full-menu maxima. The other orders serve only as controls.

W483 and W556 reconciled 1,036 physical triangles, rendered rows, stored values and CSV, and the 83-rank chart. The inverse was checked against direct emission for 40,069,080 and 43,988,506 order-specific transitions. There are 863 distinct (digit, h+b*t) tables of 83 entries. From a fixed h, successive ranks advance z by less than 83, so enumerating every quotient from the minimum through the maximum gives exactly the next reachable set. Carry stays within 0–9 since 8×82 + 9 + 134 = 799. Both arms passed the 83-rank and two 135-character verse tests. All 706 one-step rank corruptions first changed text at the corrupted cell.

An independent forward check expands the integer sum of (d*p + b*t) × 83^t in base 83. A second script reads the CSV digit strings, finds the unique q in 0–9 for which (83q + c − h − b*t)/d is an allowed integer, and replays the ordinary recurrence. All 2,072 framed cells agree. Exact replay is expected for any packet under these reversible rules.

### Follow-ups 2 and 5 — Why 17 is weak evidence

| Score over both arms | Observed | Exact order tail | Fresh N1 | N preserving passages | Chart permutation |
|---|---:|---:|---:|---:|---:|
| All letters and spaces, best panel | 17 | .02361 | .0216 | .0588 | .0228 |
| Same, third panel | 7 | .98472 | .9928 | 1 | .9890 |
| Uppercase and spaces, best panel | 7 | .58889 | .6413 | .6027 | .6020 |
| Same, third panel | 5 | .84583 | .9023 | 1 | .8703 |

The smallest adjusted tail among these 16 diagnostics is .3456. This separate correction leaves the original two numerical passes on record. Counts meeting both the observed run length and order-rank cut were 159, 486 and 163 of 9,999, respectively. All-order maxima reached 24 in 1,981, 973 and 1,999 draws. I read the strongest new printed-cycle controls in full (N1 3840 b=0, N 1032 b=1, chart 9617 b=1, runs 26, 31 and 26). All were unreadable. The texts are in `extended.json` under each arm's `strongest`. Unmodified K samples span each full panel for both definitions.

E1 payload [64,81) starts inside atlas P01. All ten possible carries at payload 51 yield the same 12 characters `I CbBdCYÖUGÖ` at [64,76) and leave carry 3. Body clocks 65–76 are therefore fixed by N. The final five letters are free. Dropping carry reduced the clocked maximum to 9, and setting every multiplier to 1 gave 11.

Under N, E1 has two free stretches of 28 and 21 cells. The 28-cell stretch has neither of its bounding labels in the pool. Start with the trailing stretch, respect its fixed left neighbor and reset adjacency at the other stretch. For each of 1,647,902 qualifying five-cell prefixes, count completions by remaining multiplicities and the multiplicity of the forbidden previous symbol. For each m, count the labels with m copies left, exclude the previous label, and decrement the selected count. Independent enumeration by plaintext and inclusion-exclusion over glued adjacent repeats after splitting the multiset give identical integers (`continuation.json`). With trailing cells alone there are 116,226 prefixes.

The exact continuation probabilities are **.05006409696 under N** and .05776890627 under trailing-only shuffling. The former is a lower bound on the two-arm N probability of reaching 17 anywhere, because this one event suffices. The exact count concerns an already selected location. It gives no independent discovery.

### Follow-ups 1 and 3 — Schedule and damage bounds

An exception is one plaintext character outside the specified bank. H denotes 30 uppercase letters/space ranks, P adds the eleven listed punctuation marks, and L counts all 45 letters/space ranks. P and L are different sets. In paired columns the plain arm comes first.

| Bank | Printed exceptions | Minimum over orders | Free printed digits | Free digits 1–9 | Free 1–9 and b |
|---|---:|---:|---:|---:|---:|
| H | 661 / 624 | 594 / 594 | 203 / 208 | 135 / 139 | 64 |
| P | 528 / 479 | 465 / 468 | 88 / 77 | 36 / 33 | 0 |
| L | 480 / 440 | 417 / 402 | 45 / 36 | 4 / 4 | 0 |

Free columns are lower bounds. For each triple, a shortest path charges the number of exceptions at each clock, retaining only the costs for each carry vector. Finished panels leave the state. Every partition of nine into three triples yields a lower bound because the groups may choose digits independently. Take the largest of 280 sums. The two implementations search divisible numerators forward and enumerate plaintext ranks backward. Zero gives no exclusion.

Every one of 82 substitutions at each of 1,018 positions was tested per arm. At most 13 consecutive plaintext ranks changed. The best L run after one substitution reached 14 or 22, H reached 9 or 12. No full panel entered any bank. The shortest-path calculation charges a changed wire symbol once per step and allows all ranks outside any requested interval. Reverse interval arithmetic independently checks the costs. All 24 two-cell exhaustive tests, 36 positive panels and 36 damaged panels passed.

| Bank | Printed all nine, full | Any order all nine, full | Printed best three × 40 | Any order best three × 40 |
|---|---:|---:|---:|---:|
| H | 532 / 497 | 462 / 453 | 47 / 42 | 38 / 35 |
| P | 378 / 332 | 320 / 297 | 33 / 25 | 22 / 21 |
| L | 320 / 294 | 288 / 262 | 26 / 23 | 18 / 18 |

These are minimum counts of changed ciphertext cells for the relaxed task. Each interval may start independently. A real language requirement could only raise these costs.

### Follow-ups 4 and 6 — Changing one chart at a time

| Bank | Free plaintext names, printed exact minimum | Free wire chart, printed lower bound | Free wire chart, all-order contradictions by b |
|---|---:|---:|---:|
| H | 531 / 530 | 142 / 43 | 720 / 720 |
| P | 394 / 383 | 9 / 0 | 720 / 720 |
| L | 346 / 334 | 21 / 5 | 720 / 720 |

For free plaintext naming the k most frequent ranks bound coverage. Even over all orders at least 299 characters fall outside any 45 ranks. For free wire naming, count incompatible occurrences for each observed label i and proposed rank j in a cost matrix M. Any row and column prices with u[i]+v[j] ≤ M[i,j] give a lower bound by summing prices. Use row order statistics and residual column minima in both orientations. Charge impossible two-cell windows only in disjoint groups (odd or even endpoints) and compare with singletons. Independent residue and direct-emission support sets, 60 small brute-force matrices and 48 K bank checks passed.

The zero for printed P with b=1 motivated propagation. Share possible ranks across all occurrences of each wire label. Repeatedly remove ranks and carries unsupported by a legal transition. Rebuilding viable whole-panel paths from the other end agreed with local revision. In all 2,160 b=1 cases a domain empties. In all 2,160 b=0 cases there is a subset of labels with fewer neighboring ranks than labels, checked directly on the surviving domains. No bijection can work. All 512 tiny Hall graphs and 72 relabelled K checks passed. For the printed cycle alone, packing disjoint failed panel subsets forces at least 4/8 H, 2/2 P and 2/3 L exceptions. Many triples passed the relaxation for P and L. The all-panel finding does not extend to every triple.

### Follow-up 7 — Consequences for copies

The 18 atlas pairs span 515 aligned positions counting overlaps. Printed rank agreements totaled 2 / 10. The longest aligned run of equal ranks was one in each arm, two across orders, and three even allowing any entering carries. In all 25,920 pair/order/arm comparisons the first four positions already rule out an exact copy, even with those free starts. Direct enumeration and modular inversion agreed. All 72 bilingual copied controls worked.

P01 and P07 have offset +12, so their multipliers coincide at every compared step under every order. On exact copies the later-minus-earlier wire difference is 12b + D − 83D′ for incoming and outgoing carry differences. When b=0, after one step |D′| ≤ 1. A nonzero difference persists only across a wrap. Two consecutive such wraps would repeat an adjacent wire symbol. Thus four consecutive unequal wire pairs force at least one source mismatch. Disjoint blocks require at least five and seven mismatches on P01 and P07 respectively, even under a free wire bijection. When b=1, 12+D cannot be zero modulo 83 for |D| ≤ 9. P01 has the same label 30 at offset 11 on both legs, ruling out an exact copy. P07 passes this second necessary check and remains UNKNOWN under a free chart. After the first step D is 0 or 1. Projection of the 12/13 steps, short cycles and endpoint collisions found no further contradiction for P07. All copy statements are conditional on equality of the underlying text.

### Follow-up 8 — Arbitrary shared additions

Let D be the incoming carry difference relative to a reference panel, y the signed wire difference and δ the plaintext rank difference. Subtraction gives

```
d δ + D = y + 83 D′
```

All reachable differences have magnitude at most 8, since floor((8×82 + 8 + 82)/83) = 8. For each pair or triple precompute the minimum exceptions for each local difference tuple by enumerating all ranks, then check by intersecting translated banks. Any compatible tuple permits a common addition modulo 83 by the reference equation. This yields exact group costs from reset. Forward and backward calculations agree. Maximize sums over the 1,540 partitions into pairs and triples. Allow independent groups again after each time cut, relaxing the entering differences. Twelve two-cell cases exhausted 83² additions each and eight legal full packets gave zero.

| Bank | Printed, uncut | Printed, 24-cell blocks | Printed, 6-cell blocks | Minimum strongest bound over 720 orders |
|---|---:|---:|---:|---:|
| H | 167 | 183 | 198 | 154 |
| P | 0 | 0 | 0 | 0 |
| L | 13 | 17 | 22 | 11 |

For P, enforce joint necessity on all nine over the first 97 clocks. Given one Cartesian product of possible carry values, project each possible shared residue through all nine transitions, retaining only nonempty products. A common translation of all carries can be absorbed in the next addition. Two implementations with and without normalization agree. When no product remains, at least one character in the segment must lie outside P. Restart with every carry in [0, floor((82d+8+82)/83)] after removing a common translation. The spread inequality holds even if the previous source characters were unrestricted. Thus each charged segment needs its own exception.

**At least 25 exceptions in 873 cells for 142857, at least 18 for every order.** The 720 counts range from 18 to 29. Peak 7,235 products, no caps. Sixty two-clock cases and eight K controls passed. The independent CSV checker intersects allowed residue sets for each panel before generating successors. It checked the first empty step of all 16,758 charged segments and all 618 leftover suffixes, plus 72 two-clock cases and 12 shifted K controls. These bounds do not assume any particular keyword or period for the additive part. They still require the digit multiplier, fixed ranks and common additive sequence.

## Limits

The original test fails its language criterion, regardless of the two small numerical tails. The follow-ups diagnose the score and test necessary conditions. An exception can be a legitimate character outside the specified bank. The different relaxations are separate, and their bounds cannot be added. In particular, chart changes and arbitrary clock additions were not jointly allowed. A surviving relaxation supplies no key or readable text. No fitted Eye recovery, owner gate or independent structural discovery is claimed.

## Next

No further W585 run proposed. Both literal readings, all order controls, the passage-specific explanation and the shared-addition generalization are complete. More shuffles cannot restore the failed language condition or lower the exact passage-preserving bound. Changing the phase, fitting charts jointly with shifts or changing the carry law would require a different item.

WORK_SUMMARY id=W585 verdict=NOTHING readable=no gate=none eye_data=yes minutes=33
