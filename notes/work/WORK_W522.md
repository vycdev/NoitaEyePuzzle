# W522 — Test a repeated East 1 word with alternating spellings (Codex worker, GPT-6, 2026-12-12 08:30:26–08:43:52 UTC)

## Result

Four Kalevala passages repeat the required whole word. Both cycles fail on all four by the sixth sign.
Even without a book, two different signs from the same private cycle must alternate when all other signs are removed. E1 violates that rule at every one of the six proposed ties.
The sharp minimum is six wrong pairs for period two and seven for period three. No candidate gives a valid forecast.
This rules out a local spelling mechanism. A changing pool order can evade the proof, and the Eye plaintext remains unknown.

## Test as fixed before running

Frozen before executing the screen, using the known leg values and source counts in W495. This is a local compatibility test, with no blind claim. I2291-2 and I2295-2 motivate letters. W495 rejected fixed signs and found four whole-word passages. The October 6 cyclic homophone result in data/research-map.json needs at least 78 pools across eight bodies. Neither tests local cyclic equality on these passages. No fitted key, decoding or gate.

* Use W495's corrected K reader, letters only, in both languages and all 100 runos. Check against its independent line reader. Check derived JSON triangles against the CSV. Use E1 raw [40,77), zero-based, with two identical complete nine-letter words starting at 0 and 28. Count all starts, whole pairs and identical pairs. Enumerate by word boundaries and independently by letter distance.
* For each global k in {2,3}, use (letter, prior count modulo k) continuously. Score all 666 unordered pairs by XOR of glyph equality and tag equality. Replay by counting same letters on the half-open interval between positions, requiring equal letters and count divisible by k. Record minimum, false ties, missed ties and prefix errors. Count final cells with a tag in the first 28, crediting forecasts only from consistent training. Check synthetic repeated words with disjoint endpoint signs, a broken internal alias and a positive with known forecasts.
* Pool languages and k. Score maximum number forecast among exact hits, zero if none. Compare with 999 W495 within-runo word shuffles using W495 seeds and case indices. Require exact fit, at least one forecast and inclusive upper add-one p ≤ .05. If impossible structurally, report compatibility only. No fallback significance test on errors. Report any implementation disagreements before drawing conclusions.

### Follow-up 1 — sharp source-independent bounds

All four passages miss the first internal repeat at 2/5 under both schedules. Before running any structural enumeration, fix the following. Enumerate all partitions of the nine letter positions (no vocabulary restriction), and independently minimize over subsets for one letter at a time by exact-cover dynamic programming. For each letter allow any residue of its bridge count, charging all endpoint pairs and endpoint-to-middle coincidences. Drop middle-internal errors for a lower bound. Certify sharpness only by constructing full synthetic equality patterns meeting the bound. Count first-leg patterns admitting the three internal ties exactly, and check the number of repeated signs forced back into training. Repeat for private periods independently chosen from 2 and 3, and for arbitrary positive fixed periods, including singleton pools. This is a feasibility proof, with no ranking of candidate decodings or key search. Require agreement of the two bounds and explicit upper witnesses. No statistical promotion.

### Follow-up 2 — six ties alone and minimum glyph damage

Fix before running. Drop the three untied letters as equality requirements. For each of the three aligned pairs of doublets, use the fact that retaining a within-leg glyph repetition forces the opposite tied positions to share tags somewhere in that interval. Compute lower bounds via disjoint forced errors, checking the period-three case using the full interval. Check sharpness with the already constructed nine-tie witnesses. Independently test the weaker claim that any single aligned tie could survive, by projected alternating subsequences.

Measure sensitivity to corrupted signs as minimum cells masked for the remaining equivalence relations to agree. For supplied passages compute this by maximum bipartite matching weighted by cell counts and by minimum vertex cover of the disagreement graph. For arbitrary words (both six and nine ties) enumerate small erasure sets. Reject a set if any fully observed forced doublet lacks a necessary intervening alias for any retained opposite tied site, or if both observed signs cannot alternate. Lower bounds from this relaxation count as exact only if met by a full forward constructed pattern. No new lead test.

#### Follow-up 2 refinement

The interval-only erasure filter leaves 13 triples and 253 quadruples. Before computing a stronger certificate, contract aligned cells and retained identical glyphs, then check whether these components admit a partition with the required within-letter tag pattern. Enumerate bridge residues, charging at least one erasure for each intermediate occurrence reusing a retained endpoint tag. Minimize over compatible partitions and endpoint masks. Validate any attained cost on a complete abstract forward pattern and independently check the endpoint lower bound by a direct enumeration of compatible tag recurrences where feasible. Restrict this calculation to uniform 2 and 3. No new ranking or key estimation.

#### Follow-up 2 correction and independent replay

The first mask filter wrongly rejected a fully retained doublet on each side even when an intervening erasure could hide the required other sign. A forward witness exposed the error. Discard the provisional 13/253 counts. With only interval coverage, the counts are now 8 pairs, 144 triples and 1,055 quadruples. The independent replay will skip this filter entirely, enumerate all endpoint subsets below the witness sizes and use an exact cover of precomputed cyclic blocks without bridge costs. Also minimize pair errors via the six-tie subset recurrence and check every shuffled whole and identical count against W495's compact two-scanner receipt.

### Follow-up 3 — forecast capacity and conditional controls

Before enumerating, check the tight forecast range for a repeated nine-letter string with an exact prefix. Count only forecasts from the first 28 cells, with phase counts advancing throughout. For each of the 21,147 endpoint partitions passing the first leg, allow occurrences in the bridge only up to the number of unused phases per letter (no endpoint sign appears in the bridge). Enumerate these counts for periods 2 and 3. Check realizability with independent bridge symbols supplying its two ties. Check the first-leg list by constructing each letter's possible cyclic subsequence directly from the required pairs. Verify forecast bounds by the number of first-word letters in exhausted pools. Report the capacity of this rule, with no attempt to select plaintext or fit a cipher.

The unconditional word shuffle leaves empty menus. As a secondary control keep all four repeated words in place, permuting the intervening words exactly within each passage. Count distinct orders, error ranges, trained prefixes, exact hits and maxima. Replay with an independent multiset recursion. No new p-value. Exercise the positive and damaged branches for every forecast count 0 through 9 with distinct endpoint letters, private starting phases and randomized glyph names, and with an internal word repeat for which phases have wrapped. Verify prediction counts by direct forward lookup on synthetic data. No recovery credit.

### Follow-up 4 — what part of cyclic selection matters?

Fix before testing. Keep only the nine aligned equalities and the letter identity implied by equal signs. Contract these edges on the 18 endpoints. Project the glyphs onto each compulsory component. A repeated glyph in the first word requires seeing the entire pool there, even if the second word starts in a new phase or uses a new fixed ordering of the same pool. Check whether each component contains such a missing member. Then weaken selection in two specific ways.

1. With an arbitrary new permutation after *each exhaustion* and arbitrary initial phase, projection onto a subset of a pool gives concatenated permutations of that subset, possibly cut at both ends. Test this necessary condition by enumerating cuts and independently via a finite automaton. If it passes, test sharpness at uniform sizes 2 and 3 using abstract batches with spare slots filled by distinct unused symbols from the middle where possible. Require a synthetic full equality witness to claim compatibility. Also test fresh start of a batch at the first word and whether a boundary can occur only outside the legs.
2. With a fixed periodic wheel allowed to repeat an alias within the wheel, projection gives a periodic sequence of period at most wheel size. Compute the sharp minimum size by comparison of prefixes/suffixes and brute force on the small forced strings. For a common size, check a full abstract equality witness or leave it a lower bound. Keep disjoint pools in both relaxations and check the four K passages for the surviving necessary same-letter condition.

These are structural sensitivity checks, independent of the null decision. Do not recover a key or read out any proposed plaintext. An abstract consistency construction has no forecast or gate credit.

### Follow-up 5 — integrated positive and negative controls

The primary null never reaches the forecast comparison, and the original damaged disjoint control alters a bridge alias. Exercise the entire word-window selector with planted mini-runos. For both periods, include controls with disjoint endpoint sets and an internal second-word alias changed to a known sign, a positive with exactly one forecast there, and an incorrect forecast retaining one known position. Test the same tape with a split word, joined word, cross-runo cut, and a one-cell shift. Require the exact injected word start, both independent span counts, and the pooled maximum over both schedules to match the declared forecasts. Independently validate the damage and pair witnesses using direct interval counts on every pair. No additional Eye selection.

## What was run

From the repository root, Python 3.9.6 standard library only. W495's `common.py` and `replay.py` provide the verse readers, carrier checks and RNG. The only other prior receipt used was `results/work/W495/words.json` for count verification.

```sh
for task in screen bounds damage certify forecast variants controls; do
  python3 -B scripts/work/W522/$task.py
done
```

Receipts in `results/work/W522/` share the script stems. Elapsed seconds in command order were 292.78, 8.04, 0.79, 15.43, 2.96, 0.08 and 0.26, with some overlap. The seven files total 81,947 bytes. Early development stops included a JSON list used as a cache key, a pending shuffle receipt, a W495 module name collision and a list passed to the interval counter. These were fixed before the corresponding checks completed. The mask correction above affects only the follow-up.

## Results

### Primary census and compatibility

W495 and the independent line reader agree on the 100 runos. Both scanners count every eligible start once. Actual inputs are the two `data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt` books, verse only, NFC uppercase alphabetic words joined within runos. English titles, BOOK II and the separate epilogue are excluded. The raw triangles, JSON values and CSV agree. Below, offsets are relative to raw 40 unless marked otherwise.

| Edition | 37-letter starts | Two whole endpoints | Identical words |
|---|---:|---:|---:|
| English | 579,296 | 38 | 3 |
| Finnish | 448,947 | 58 | 1 |

I read the four source spans below. Entries in each numeric column are period 2 / period 3. Potential counts are repeated tags in the last nine from the first 28, before checking sign consistency. **No valid forecast exists** because every prefix fails. Cell minima are a separate distance from Follow-up 2.

| Runo, zero-based letter start and normalized words | Potential | Prefix errors | Pair errors | Minimum cells |
|---|---:|---:|---:|---:|
| EN XIII 677 · THEREFORE PRAY THOU FOR MY MAIDEN THEREFORE | 9 / 6 | 10 / 7 | 30 / 19 | 15 / 9 |
| EN XVIII 1508 · SOMETHING DARKLE IN THE SUNLIGHT SOMETHING | 7 / 5 | 10 / 5 | 22 / 15 | 13 / 10 |
| EN XXIV 2148 · DAUGHTERS OF THE GREAT BEAR OF THE DAUGHTERS | 7 / 5 | 14 / 8 | 27 / 18 | 15 / 12 |
| FI XXVI 13884 · TUUITTELI VE EN HENKI HEILUTTELI TUUITTELI | 9 / 9 | 21 / 12 | 46 / 30 | 21 / 16 |

At i < j, equal tags require the same letter and a multiple of k occurrences of that letter in [i,j). This follows by subtracting the two prior counts. A different initial phase cancels. Direct tags, interval counts and the identity “pairs within tags + pairs within signs − twice pairs within joint classes” agree. Each test misses all ten equal-sign pairs. The remaining errors are false ties. The minimum of 15 includes five false ties. No language interpretation or decryption follows from the minimum.

Word controls used Python Random seeded by the full SHA-256 integer of `W495|words-EN|0` and analogues for FI and cases 0–998, shuffling original words within each runo in order. Across 999 menus, EN gave 23,307 whole starts and 998 repeats, FI 32,912 and 548. All 3,996 whole and repeat counts agree with the historical scanners. Cases 0, 1, 494 and 998 also replayed directly. There were 213 empty menus. None of the 3,092 period tests passed training. The pooled maximum was zero by convention in the original and every permutation (formal inclusive tail 1). The statistic is structurally degenerate, so this is a compatibility result only.

### Why no word can pass

The legs are `47 44 48 42 19 48 13 47 19` and `71 11 74 56 4 74 19 71 4`. Project the full window onto signs 47 and 71. It reads **47 47 71 71**. If the letters at offsets 0 and 28 were identical, those signs would be two phases of one private cycle. Every traversal emits each exactly once, so their projection must alternate even when cut inside a cycle. The same obstruction applies at 7. Signs 48 and 74 give the same pattern for 2 and 5. Signs 19 and 4 give **19 19 4 19 4**, covering 4 and 8. Thus even one of the proposed six aligned equalities fails, for any private fixed cycle of distinct signs. This local proof requires no assumptions about the other bodies, the dictionary or the period.

### Follow-ups 1 and 2 — distances with no dictionary

| Allowed periods | First-word partitions fitting its internal signs | Minimum pair errors over 37 cells |
|---|---:|---:|
| 2 | 9 | 6 |
| 3 | 0 | 7 |
| Independent 2 or 3 | 13 | 6 |
| Any positive per letter | 52 | 6 |

The enumeration covers 21,147 partitions. Begin with eight missed endpoint ties. For each block of m occurrences, compare the phases of occurrence numbers 0 through m−1 and m+b through 2m+b−1 for b intervening uses. Each induced endpoint tie removes one error if observed and adds one otherwise. Every matching endpoint-to-middle pair costs one, since their sign inventories are disjoint. Dropping all middle-only errors gives a lower bound. Removing a full period from b preserves the endpoint phases and cannot increase that bound. It suffices to try b from 0 to min(19,k−1). Periods above 37 have the same no-repeat behavior as 37. Minimizing each block independently relaxes the joint bridge budget. A separate subset recurrence taking one block containing the first remaining position gives the same minima. The full constructions in `bounds.json` need no bridge use of a word letter and realize both bridge ties with separate letters. Thus the bounds are attained even within 83 signs.

For six ties only, `certify.py` instead uses 12 mandatory classes on 18 sites, with untied positions separate. It independently counts pairs by taking every kth occurrence, allowing dummy middle visits. Minima remain 6 and 7, attained by the nine-tie constructions. One simple lower bound works for either period. Of six internal doublets, let r be correctly reproduced. Each such pair spans a full cycle, forcing both opposite tied positions to match somewhere inside the interval including endpoints. Neither opposite sign occurs there. These 2r false cross-pair incidences count any one edge at most twice, giving at least r distinct errors plus 6−r missed doublets. The period-three enumeration strengthens six to seven.

Erasing a glyph retains its place in the count. Minimum erasures for consistency equal minimum changed signs when fresh names are available. For a fixed passage keep a maximum-weight one-to-one matching of tags to signs, weighted by shared cells. Independently, every conflicting pair must lose at least one endpoint, so a minimum vertex cover gives the same answer. Both calculations agree on all eight rows of the two-period menu.

For arbitrary strings the sharp minima are **three cells at period two and four at period three**, for six or nine ties. For example, nine-tie witnesses mask {2,6,30} and {0,5,28,33} respectively. These optimize a different loss than the pair witnesses. Independent replay considers all 172 endpoint masks below three and all 988 below four, for each tie count. It discards middle costs entirely, checks cyclic occurrence subsequences for every candidate letter block, and rejects every smaller mask even under that relaxation. Full forward witnesses in `damage.json` attain the bounds. Direct interval replay verifies all four mask witnesses and four pair witnesses.

### Follow-up 3 — forecast capacity and controls

In an exact prefix the three repeated first-word signs already force all phases of their letters to have been seen. Those six positions alone force at least six forecasts on repetition. Only final offset 6 (sign 19) occurs in training. In fact the nine feasible period-two first-word partitions force seven exhausted-pool cells in four cases and nine in five. The middle cannot reuse any seen phase. Enumerating its possible counts for word letters gives 4, 8 and 9 configurations forecasting 7, 8 and 9 cells respectively. Each can realize the middle's internal ties. Period three fails before this step. Direct construction from legal subsequences agrees with partition enumeration.

Conditioning on the repeated words gives 120, 24, 180 and 24 distinct middle orders in table order. Both enumerators agree. No order trains under either period. The first two passages have invariant scores. DAUGHTERS ranges over 25–27 and 16–18, TUUITTELI over 46 and 26–30. The minimum stays 15. The synthetic checks with seed 522 passed 704 exact cases, 640 wrong known signs and 640 collisions on new tags, including all forecast counts and a word with an internal wrap.

### Follow-up 4 — limits of the contradiction

A phase reset or a new fixed ordering between legs cannot help. Each completed first-word repetition would have shown every private sign, yet each affected group is missing a sign used by the second word. The same argument rules out changing order only outside the legs. Starting with fresh permutation batches also fails because the projection 47 47 71 71 starts with two copies of the same sign.

Allowing a **partially consumed** batch at entry and arbitrary reshuffling whenever exhausted changes the result. In local names the group at 4,6,8,32,34,36 reads ABACAC. It needs three distinct signs. Batches of three permit A | BAC | AC. Each AABB group can use one distinct intervening middle sign to give A | ACB | B. The remaining groups can be completed independently. A synthetic equality construction needs 60 available signs, reproduces all ten ties and uses no shared signs across groups. Cut enumeration agrees with the remaining-set automaton on 1,224 small strings.

A fixed wheel allowing repeated entries instead needs length at least six. Projecting one wheel traversal to the compulsory group gives a period no longer than the wheel, and ABACAC has no period below six. Brute force confirms the prefix/suffix check. Length six suffices locally by completing each compulsory string to six entries, since none is longer. These two compatibility examples supply no prediction. Even arbitrary disjoint homophones require equal signs to come from equal letters. The four passages violate 8, 10, 10 and 10 such pairs respectively.

### Follow-up 5 — integrated checks

The word selector and its independent replay agree on 80 clean and 80 internally damaged controls, plus 320 boundary traps. The pooled maximum and exact-hit list were checked separately, including the distinction between an exact zero-forecast fit and an empty list. All checks passed.

## Limits

Only the specified E1 coordinates, continuous letter counts and two source editions were screened. The structural proof extends beyond those editions under private fixed cycles. It does not show that the words repeat, exclude overlapping pools or arbitrary state changes, or identify any plaintext. No unknown-key recovery, gate or selected decryption was attempted.

I stopped before the hour because the entire requested menu and both controls are complete, even a single prescribed tie is impossible, and matching lower and upper certificates settle the pair and cell minima. Further shuffles cannot change the maximum. The nearby relaxations that bypass the proof already fail on the four words for a separate reason. Changing coordinates, texts or units would answer a different question.

## Next

No further test under this rule. A new source would first need to pass the ten same-letter conditions before considering a different spelling mechanism (under a minute per supplied span).

WORK_SUMMARY id=W522 verdict=NOTHING readable=no gate=none eye_data=yes minutes=13
