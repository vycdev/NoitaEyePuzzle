# W469 — Distinguish the two Emerald Tablet phrasings at row joins (Codex worker, GPT-6, 2026-12-11 23:32:11–23:44:22 UTC)

## Result

Neither spelling fits. All 36 prefix placements fail because the two O's in FROM ONE land on different glyphs.
No suffix was eligible for prediction. The full-menu shuffle tail was 1.000 because every shuffle kept that broken prefix.
A shorter proof covers both directions and arbitrary skipped glyphs. Neither spelling's O/E sequence occurs under any fixed letter-to-glyph assignment in any one body.
This rules out a local fixed substitution for these clauses. It leaves changing alphabets, other wording and the actual Eye plaintext open.

## Test as fixed before running

Frozen before screening. [F2265-30 and F2265-47](../gather/GATHER_2265.md) distinguish the Newton wording, confirmed in [the archived wiki](../../data/raw/emerald_tablet_wiki.html), from a player's reading. The latter is a rival hypothesis, without a verified transcription. I2265-4 concerns carried quotations versus hidden writing. Searches for the two phrases, Emerald Tablet, I2265-4 and row-pair joins in notes/IDEAS.md and data/research-map.json found no identical trial. [W347](WORK_W347.md) uses other Celestial Ruby clauses and different placements. Known frame and opening structure inform the cutoff. The unexamined question is whether these exact local charts predict a unique continuation twice. No held-out body or fitted recovery claim.

Use data/derived/trigrams.csv in natural order E1,W1,E2,W2,E3,W3,E4,W4,E5. Use zero-based raw indices including the leading glyph, joining immediately before the first triangle of a new row pair. Take the first two such indices >=24 per body. End FROM ONE BY THE immediately before the join, then supply either MEDIATION OF ONE (A) or MEDITATION OF ONE (B), including a leading suffix space when spaces are retained. The other format deletes all spaces. No padding or crossing a body boundary. This gives 18 joins × 2 formats × 2 variants. Each local prefix must teach a consistent injection both ways. Freeze it, count suffix positions whose symbol is in that prefix, and allow unseen symbols to extend the chart consistently in each branch separately. Require at least five prefix forecasts and full compatibility. Count distinct bodies per format with exactly one passing variant at a join, taking the maximum over formats. Report same-variant replication too. Read and replay any hits. A supplied quote cannot itself establish readable decryption.

Permute each normalized suffix independently 999 times with Python Random(469), in deleted then retained order, A then B within each replicate, reusing each draw over all joins. Keep the teaching prefix fixed. Require score >=2 and (1 + number of null scores >= observed)/1000 <= .05 for a lead. Zero qualifying joins means NOTHING, lesser evidence UNCLEAR. A failed control or replay blocks conclusions. No ranking by partial matches. Tabulate repeated source positions shifted by the inserted T afterward.

For each format plant each variant twice by different local injections, insert or remove just the T under the same chart to reverse the decision, and require rejection at both one-cell shifts. Replay every original placement and null score by equality patterns from messages.json physical rows, checking CSV digits and joins. Record the first contradictory pair and all possible forecast anchors even when teaching fails, giving those diagnostics no credit.

### Follow-up 1 — placement, reversal and order-independent obstruction

The primary result was zero at both joins, with all first conflicts at the second O. Before the completed run a replay assertion caught a witness tie when both directions broke at once. Both routes now take the earliest conflicting earlier position at the first failing cell. No criterion changed.

Check all contiguous in-body starts, including frame and openings, in both directions. Count exact prefixes separately, then test each complete string even at edges where its rival cannot fit. Also check each suffix alone, removing every prefix constraint. Test both forward consistency (allow different symbols to share a glyph) and full injection. Independently recompute from physical digits by pair comparisons. An exact whole-string fit anywhere reopens placement for that format, without promoting it statistically. Zero gives an exhaustive negative for these straight readings. At the two registered joins and across all windows, also compute a necessary histogram condition for **any** within-window transposition followed or preceded by a fixed injection. Sort both multiplicity lists descending and sum paired minima. Subtract from length for the fewest glyph changes even with unrestricted reordering. Independently sum the smaller count of types reaching each positive frequency threshold. A positive minimum excludes even free reordering in that stratum. Check by tiny exhaustive injections and permutations and known positive controls. No selection of charts on Eye data.

### Follow-up 2 — test where a chart could reset

Allow independent charts on consecutive nonempty parts of the same complete strings at the registered placements and all starts above. Determine the minimum parts needed for both forward consistency and injection. Greedily take the longest legal prefix repeatedly, and independently solve by interval dynamic programming on physical digits. Verify on exact plants and a single-reset plant. If more than two parts are necessary everywhere, even one freely placed switch cannot rescue the clause. Also report the special cut at the wording boundary. This is a feasibility bound only, with no decoding or null-based ranking.

### Follow-up 3 — isolate the forecasts from the failed teaching step

A generous upper bound lets each suffix position borrow **any** glyph seen under its symbol anywhere in the prefix, independently each time, even when inconsistent with earlier choices. Ignore all suffix-only constraints and injectivity. Count successful positions, distinct source symbols, and positions after the common MEDI. Record the maximum in each registered format/variant and across all in-body forward and reverse placements including edges, with counts reaching five. Verify membership directly against physical digits. This is a necessary bound for a chart using observed bindings, never a new acceptance rule. A maximum below five rules out this particular rescue even ignoring the other constraints. Report a secondary matched control on the registered menu only. Use 999 random suffix pairs as before with seed 46903, conditioning additionally on the common MEDI (and preceding space if present) and fixed remaining character counts. Compare the second-highest distinct-body maximum, maximizing across formats after pooling rival variants within body. Report the inclusive tail descriptively. No new ranking or positive inference.

### Follow-up 4 — could the frozen comparison distinguish genuine plants?

The primary null is constant when teaching fails. Check it on synthetic full menus with zero, one and two planted bodies, in each format and each variant, plus two bodies with opposite variants. Seed Random(46904). Use both physical join offsets and canonical lengths, otherwise fill by cycling through 83 labels without repeats inside a clause. Each planted body receives its own random local injection. Require the exact intended calls only, score equal to number planted, and inclusive tail <=.05 on each two-body plant using the original 999 permutations. Test the decision rule including replication. Independently validate the exact number of suffix permutations compatible with a true chart by enumerating the unbound symbol orders after fixing all forecasts. Test how early the competing spelling can be rejected in each positive case and whether a single glyph substitution at a fixed width can switch the call, by exhausting all one-cell replacements including the extra cell. This tests the distinction between an insertion and a transcription error. No Eye fitting or regrading.

### Follow-up 5 — could omitted padding at the same joins explain failure?

Keep both exact strings and the two registered joins. Allow any skipped ciphertext cells, even immediately at the join. First allow any order and any subset in the row pair immediately before the join for the prefix, likewise the next pair for the suffix. A source symbol needs a glyph with sufficient multiplicity on **both** sides. Count placements with all individual demands possible and with all Hall inequalities satisfied for distinct glyphs. Independently validate the latter feasibility by a subset reachability calculation. Repeat for the entire left and right sides of the body and with reading direction reversed (suffix draws from the left in reverse). Hall failure excludes any such padding and reordering under an injection. No keys extracted.

For straight gapped readings test an even simpler necessary condition under forward consistency alone. For each symbol separately, some one glyph must support every occurrence on its proper side with enough intervening cells for the other letters. Test by earliest feasible occurrence and replay by enumerating occurrence subsets. Report individual symbol failures and simultaneous survival of these separate necessary tests, with no inference of a joint chart. Check exact, padded, reversed and deliberately deficient synthetic controls. Survival is UNKNOWN. This expansion has no statistical promotion rule.

### Follow-up 6 — joint order of the repeated cells

Whole-side checks left three possible registered placements per unspaced spelling passing both Hall and individual spacing. Test whether O and E, then O/E/N, then all repeated symbols including spaces where applicable, can have their occurrences jointly embedded with arbitrary skips. Check every possible split between prefix and suffix in either direction within each body, registered joins separately. Only require equal glyphs for equal tested symbols. All other cells are wildcards consuming one glyph each. Enumerate occurrence index combinations per symbol, intersect by requiring nondecreasing (physical minus source) offsets including two outer sentinels. Independently enumerate feasible prefix/suffix split intervals by greedy matching of the wildcard pattern for every observed repeated-glyph choice for O and E (add N and other repeated characters if needed for survivors). No injection requirement, key selection or extraction. A failure at a weaker stage implies failure at every stronger stage. A survivor would remain UNKNOWN unless it satisfies full exact constraints, and no gapped case changes the registered score. Validate planted exact and gapped strings, reverse readings and randomized tiny cases against direct subsequences.

### Follow-up 7 — reduce the obstruction to a checkable certificate

All ordered gapped trials failed on O and E alone. Remove even the wildcard spacing by projecting the source onto just those two symbols. Count all glyph pairs with at least five and four occurrences respectively (allow coincidence), and test both directions for containment as a subsequence. If any survive, seek the fewest additional intervening wildcard cells needed for universal failure, taken from the shortest spelling without spaces (a subsequence of all four). Use all componentwise possible wildcard counts across the ten gaps including ends, minimize total, retain the first lexicographic minimum and count ties. Verify by explicit tuples of ordered physical positions and independently by greedy subsequence containment. Require a witness for every weaker spacing vector before claiming minimality. Report per-body counts and any survivors. This is proof compression on exposed data, with no ranking or significance. Test gapped positive controls and distinguish the effect of deleting the extra T.

### Follow-up 8 — robustness to a missing or wrong cell

Any erroneous source-to-glyph match could be deleted, leaving a subsequence of the rest. The nine-position projection shows that at least one such deletion must remove an O or E. Test every one-cell deletion from the complete sources, and if all fail test two deletions. Permit unlimited skips in a body, both directions, no split restriction. Require only forward consistency, so a failure also covers injections. Keep the tests as pure equality conditions. Use the independent index and greedy routines from Follow-up 6 on the remaining repeated symbols. Prune a deletion if it preserves OOEEEOOOE, or when the remaining O and E alone fail. Replay the pruning by proving every single-O/E deletion must be considered and checking a complete count per source. Record survivors and any overlap with registered splits, without acceptance or ranking. Stop at the first successful deletion depth or two. Validate positives with missing cells and check tiny deletion masks by direct enumeration. This is a robustness bound on the same strings, without proposing new readings.

### Follow-up 9 — resolve relaxed survivors

The first two-omission batch has four forward-consistency survivors. For all survivors of that depth, test injectivity as a necessary clarification, without extending the menu. Enumerate positional embeddings only, enforcing equality and inequality of all previously observed cells, stop at the first successful embedding per mask/body/direction. Replay by independent repetition-index constraints using the sets of prior equal positions. Check the same existence question restricted to registered cuts if the relaxed result included those cuts. Test exact, noninjective and padded controls. Report yes/no and positions for any witnesses, without reading them as recovered text.

## What was run

From the repository root with Python 3.9.6, standard library only, run the following in order. Each script writes its same-stem JSON [receipt](../../results/work/W469/) and prints elapsed seconds. Only the last depends on another receipt (omissions.json). Scripts share the geometry checks in [screen.py](../../scripts/work/W469/screen.py).

```sh
export PYTHONDONTWRITEBYTECODE=1
for script in screen bounds forecasts plants padding order certificate omissions survivors
do
    python3 "scripts/work/W469/$script.py"
done
```

Measured successful runs in that order took 1.16, 6.85, 4.76, 18.60, 4.69, 0.36, 0.05, 68.64 and 0.13 seconds. The nine receipts total 139,557 bytes. The staged budget check saw no staged files. Direct size check puts the largest at 78,845 bytes.

Development controls caught two additional pitfalls before their Eye runs. In padding.py a repeated filler or spaces could accidentally supply O's multiplicities, so the deficient control now has all distinct glyphs per side. In order.py I stopped an expensive repeated-filler plant in the control stage and used distinct gap glyphs. All reported menus completed. The final screen receipt adds both O digits even in a tied collision, with all earlier fields checked unchanged.

## Results

### The teaching conflict decides the test

The first two joins are 26 and 52 in all nine bodies. Each of the first three native pairs has 78 physical eyes. Rebuilding triangles from upper/lower rows and reading their digits as base five agreed with all 1,036 CSV glyphs, their indices and pair boundaries. The map scan and pairwise equality replay agreed on all 72 literal and 71,928 permuted trials.

| Spaces | Prefix length | O offsets from join | Different glyphs | First failed prefix index | Valid prefixes |
|---|---:|---|---:|---:|---:|
| Deleted | 12 | −10, −8 | 18/18 | 4 | 0 |
| Kept | 15 | −13, −10 | 18/18 | 5 | 0 |

For example, E1 at 26 without spaces puts O at raw indices 16 and 18, digits 311 and 030 (81 and 15). With spaces, indices 13 and 16 give 222 and 311 (62 and 81). On E3 at 26 with spaces, the second O also repeats R's 220 at index 12, while its required first O at 13 is 300. That inverse conflict wins the earlier-index tie. The other 35 witnesses directly compare O with O.

There were **zero qualifying bodies** in either format, including zero same-spelling replications. All 999 permuted scores were zero. There was no selected plaintext to read. In screen.json each witness lists raw indices, both physical digit triples and their equality flag. The 864 possible first-anchor comparisons gave 11 equalities, none credited because teaching failed. This diagnostic uses the first occurrence of each prefix symbol even if later contradictory.

| Arm | Potential forecasts per suffix | First-anchor matches across 18 | Best with any prefix occurrence at joins | Best anywhere, either direction |
|---|---:|---:|---:|---:|
| Deleted A | 10 | 0 | 0 | 4 |
| Deleted B | 11 | 1 | 1 | 2 |
| Kept A | 13 | 3 | 1 | 5 |
| Kept B | 14 | 7 | 2 | 3 |

In Follow-up 3 the two bodies reaching two at registered joins are E1 and W1 at 26, both kept B, repeating the same index comparisons 15→37 and 11→39. The conditional null gave scores 0/1/2 in 1/937/61 draws, inclusive tail .062. The bodies share opening structure. This is neither independent replication nor a valid chart. Across 6,236 oriented whole-string placements only E2 in reverse from 64 to 33 reached five by this generous rule. Its three spaces use 144, 031, 144 and both E's use 224. No single binding for space works.

### Controls and the actual spelling distinction

All eight planted local charts and their eight insertion/deletion counterparts chose the intended spelling only. All 32 shifted tests failed both variants. In Follow-up 4, the unplanted full menu gave zero, all four one-body menus scored one, and all six two-body menus scored two. All 999 null scores were zero in each menu. Only the six replicated plants passed both criteria, including opposite spellings in different bodies. This also shows why the statistic cannot establish a single preferred spelling across bodies by itself.

The first new T already decides the rivalry on a valid plant. At that offset B needs prefix T, while A needs a fresh A distinct from T. All 39,360 single-glyph replacements across 16 planted occurrences either preserved the call or lost it. None switched it. Inserting or removing T shifts the rest and does switch it. Of the distinct suffix rearrangements compatible with each histogram, only two per true chart fit its glyphs. D and A can exchange singleton names, while I must take the repeated unseen pair. Denominators in table order above are 1,816,214,400, 13,621,608,000, 1,235,025,792,000 and 11,115,232,128,000. These are control counts, not significance estimates for the Eyes.

### Follow-ups 1 and 2 — contiguous readings

| Arm | Starts per direction | Minimum glyph changes after free rearrangement, joins / anywhere | Minimum independent parts, joins / forward anywhere / reverse anywhere |
|---|---:|---|---|
| Deleted A | 811 | 8 / 4 | 7 / 6 / 5 |
| Deleted B | 802 | 9 / 5 | 7 / 5 / 5 |
| Kept A | 757 | 10 / 8 | 7 / 6 / 6 |
| Kept B | 748 | 10 / 9 | 7 / 6 / 6 |

Zero exact prefixes in 3,694 oriented windows, zero exact suffixes in 7,208, zero complete strings in 6,236, even requiring only forward consistency. No split at the wording boundary works. Minimum part counts for complete strings agree for injection and forward consistency. Extending a legal first part as far as possible never increases the remaining minimum because trimming a legal part preserves legality. Interval dynamic programming confirmed every count.

For the free reordering bound, at each frequency level the number of matched types cannot exceed the smaller number reaching that level. Pairing sorted multiplicities attains every level bound simultaneously. This gives exact minimum changes under injection with free permutation and spare labels for unmatched source types. Both computations agreed, including 1,296 four-cell exhaustive controls.

### Follow-ups 5–7 — a nine-cell proof

Even allowing arbitrary selection and reordering within each adjacent native pair, none of 144 directed join/format/spelling placements meets the separate multiplicity needs. Using entire body sides, the Hall test leaves 3 forward and 4 reverse for deleted A, 3 and 3 for deleted B, none with spaces. Requiring individual spacing as well leaves E3 at 26 and W3 at 52 forward, E3 at 52 reverse, for each unspaced spelling. None survives joint O/E order.

**Keep only O and E.** FROM ONE BY THE contributes OOEE. Both suffixes contribute EOOOE. So a fixed substitution must contain `OOEEEOOOE` as a subsequence after relabelling, even if every other cell is ignored. For each body choose any glyph occurring at least five times for O and any occurring at least four times for E, even allowing the same choice. Scan for the next required glyph from left to right, then try the opposite direction. Taking the earliest available copy leaves the largest possible remainder.

| Body | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Eligible ordered pairs | 0 | 4 | 0 | 0 | 18 | 6 | 6 | 8 | 3 |

Zero of 90 directed choices pass. Enumerating all physical occurrence tuples also gives zero. Thus no intervening wildcard lengths are needed. The inserted T changes only the gap after the third E in this projection and cannot fix the order. The longer joint-order audit independently tested every split and checked 500 tiny cases against direct subsequences.

### Follow-ups 8 and 9 — boundary of the proof

No single omission works anywhere. Of 118 one-cell masks, 82 leave the proof intact. The other 36 give 648 directed body trials, 78 surviving O/E spacing and zero surviving all repeats. For two omissions, 818 masks leave the proof intact and 882 require 15,876 directed trials. Of these, 2,956 pass O/E spacing and **five** meet all repeat constraints. Independent positional checks confirm injections in all five, none at either registered join. The deletion tests also passed 1,400 tiny mask comparisons.

I inspected all five gapped witnesses. Zero-based omitted indices in the normalized whole clause were E3 A (6,15), (6,18), (6,19), W4 A (13,19) and W4 B (13,20), all forward without spaces. The saved E3 witnesses span 0–89 and W4 spans 0–113. These are heavily skipped supplied strings. W4 even allows both spellings. They are outside the test and supply no readable decryption.

### Repeated source cells affected by T

Offsets are relative to the join, with zero the first suffix cell. Negative offsets are teaching occurrences. I is learned within the suffix. D and A each occur once, so they are absent from this repetition table. No score uses the table.

| Symbol | Deleted prefix | Deleted A → B | Kept prefix | Kept A → B |
|---|---|---|---|---|
| Space | — | — | −11,−7,−4 | 0,10,13 → 0,11,14 |
| M | −9 | 0 → 0 | −12 | 1 → 1 |
| E | −6,−1 | 1,13 → 1,14 | −8,−1 | 2,16 → 2,17 |
| I | — | 3,6 → 3,7 | — | 4,7 → 4,8 |
| T | −3 | 5 → 4,6 | −3 | 6 → 5,7 |
| O | −10,−8 | 7,9,11 → 8,10,12 | −13,−10 | 8,11,14 → 9,12,15 |
| N | −7 | 8,12 → 9,13 | −9 | 9,15 → 10,16 |
| F | −12 | 10 → 11 | −15 | 12 → 13 |

## Limits

The negative covers these literal clauses in one body with a fixed letter-to-glyph substitution. The arbitrary-skip proof assumes preserved order in one direction. Arbitrary joint reordering and skips across entire body sides have only the stated multiplicity checks. Changing outputs for the same letter, other quotations, alternate physical alphabets or cross-body routes remain open. No fitted recovery, gate run, transcription choice or puzzle solution follows.

## Next

None within W469. The nine-position obstruction exhausts ordered placements even with unlimited skips, and the omission controls locate where that stronger exclusion stops. Further suffix permutations cannot change teaching. A new cipher law or quotation would change the question, so the work ended before the hour.

WORK_SUMMARY id=W469 verdict=NOTHING readable=no gate=none eye_data=yes minutes=12
