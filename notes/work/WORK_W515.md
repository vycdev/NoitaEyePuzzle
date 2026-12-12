# W515 — Check all three proposed marker echoes (Codex worker, GPT-6, 2026-12-12 07:27:19–07:35:54 UTC)

## Result

The detailed E2/W2 reading gives the published `001123243`. Neither new boundary repeats it.
E4/E5 gives `001213002`, and none of the 36 E1/W1 order pairs works.
The E2 and E4 orders require different opening cells to produce the same target, yet the panels share those cells.
All matching pairs at clock 5 use the same W2 exit. This rules out the proposed loop and leaves the original observation and the meaning of the markers open.

## Test as fixed before running

Frozen before body inspection, 2026-12-12 07:27:58 UTC. I2297-4 in notes/IDEAS.md is unrun. Targeted searches there and in data/research-map.json for the nine digits, numeric triple, marker echo and marker BWT found no earlier three-boundary test. G2297 (notes/gather/GATHER_2297.md, S2297-1 and F2297-1) reports the retrospective E2/W2 result and a 3×3 comparison. Its summary and detailed account differ. No new discovery credit for that pair. The two other predictions are the test.

Use the nine derived JSON physical row arrays and CSV in Batch 25 order, validating every triangle with scripts/corpus.py and an independent physical traversal. Remove raw 0 only. Read two cells from the first panel and one from the second. Compare nine ordered digits to 001123243 and numeric values to 1,38,73. Cross reversed (1,0) then forward (0,1) with exits 5 then 4 and direct indexing then inverse indexing. Use one convention on both sides and across all roles. Check E2/W2 with 201/021 and verify the detailed source cells 010,231 and 234. Failed reproduction makes this UNCLEAR. Retain every reproducing convention. Require E4/E5 in 021/102 as explicitly specified by W515, and E1/W1 in any of 36 lexicographic S3 pairs, including the table reading. Any impossible boundary closes the literal loop.

Even on failure, report the selection cost as a diagnostic. In role order E2/W2, E4/E5, E1/W1 transport the three recipes to all 9P6 ordered disjoint panel assignments. Maximize the number of exact pairs over assignments, retained conventions and the free order pair. Count all hits and deduplicate by ordered panel/clock/digit predictions, including repeated pair predictions in different assignments. Apply the same baseline filter and maximum in each of 999 N packets (zero if no retained convention), fixing clocks 0,1 in every body and rejecting adjacent equals including joins. Python Random seeded per packet by SHA-256 of W515|N|case as big-endian integer, cases 0 through 998, panels in natural order, uniform shuffles from original suffix on every attempt. One inclusive plus-one tail at .05. Support requires both named predictions jointly AND significant maximum. No inference from partial digit matches.

Plant an exact loop by inverse encoding in synthetic bodies (allow different roots where required), mutate one exit digit and require loss of the named loop. Independently replay values and the matching decision. No key inference, plaintext search or gate.

### Follow-up 1 — separate the known hit from selection

Fixed 2026-12-12 07:30:20 UTC after the primary result. Filtering N by E2/W2 might make a maximum of one look unusual solely because N must rediscover the reported hit. Compute the exact N distribution by counting no-double multiset strings, verifying the counter by exhaustive short examples and comparing to simulated N. Repeat the maximum without requiring rediscovery (freeze the sole actual convention and search all assignments on every N), and condition instead on the documented W2 clock 5 hit. Report exact inclusive tails for the observed maximum and probability of another disjoint hit, as diagnostics only. A result explained by the known hit supplies no support. Use an additional independent 999 packets with W2 clocks 0..5 pinned and other roots fixed, arm pin, otherwise same N. Check the maximum is always at least one. Compare the free-order matching maximum to a direct test of the exit digit multisets under the shared root.

### Follow-up 2 — what if “boundary” means the local split?

Fixed 2026-12-12 07:30:20 UTC. G2297 lists E4 with 012 in its table, while I2297-4 and W515 prescribe 021. Check the table literally, the reported first two rows' 3×3 comparison and all 36 orders independently at every named pair. Try the first different body cell of that pair and each shared trie split (all pairwise longest common prefix lengths), either panel as exit. Also allow any common absolute exit clock from 2 through the end of the shortest relevant panel, or any common signed displacement from each pair's split within all three bodies. Keep the known W2 exit at 5 separately when testing just the two new predictions. For a clock-independent bound remove even the alignment restriction and list all viable exits on the six panels with any digit order. For robustness to a different root operation, also check whether any alternative root placement/order could repair a failed exit (a necessary condition is the exit multiset alone). The role of the two new pairs stays fixed. These are deterministic compatibility bounds, no statistical credit or revision of the main rule. Verify by direct permutation enumeration and inverse target lookup. Stop at the logical bound if even independent choices fail.

### Follow-up 3 — generous interpretations and contradiction certificates

Fixed 2026-12-12 07:32:34 UTC. As a sensitivity check, deduplicate complete three-pair predictions even if roles are unordered. Compare with making all three order pairs free and, separately, attaching G2297 table orders to individual panels. Use the same actual convention on N, with and without requiring rediscovery, and compare the maximum using disjoint edge packing versus direct exit counts. Report descriptive tails only.

G2297 I2297-4 also says “four cells”. Bound possible rescues using the first two cells of each panel, the last shared and first divergent cells on both panels, or the universal root plus both panels' exits at each trie split or clock 4. Allow any ordered three distinct cells of the four and independent digit orders, then even arbitrary selection and permutation of nine distinct physical digits from the twelve. Count minimum substitutions for the latter and for the actual three-cell extraction under arbitrary nine-digit rearrangement. Check via digit deficits and exhaustive subset sorting. Also test whether a common bijection on 0..4 and any within-cell permutations could work on the original three cells at clock 5, allowing either root order. Report deterministic feasibility only. These relaxations do not redefine an echo.

### Follow-up 4 — condition on the complete equality pattern

Fixed 2026-12-12 07:33:47 UTC. The supplied-order E4 root fails even before reading E5. Test the scope of that obstruction across all packets with a shared two-cell root, by inverse construction and enumeration of the 125² possible roots under all eight conventions. Check that the bound is sharp by planting successes under free orders on shared-root bodies. Then globally permute the actual body alphabet, fixing both root labels and the known W2 exit label. This preserves body equality, including every trie split, and preserves the baseline. Enumerate preimages of every other legal rotation of the exit digits without replacement and compare disjoint match maxima (specified roles and all orders free) and named hits. Cross-check using independent edge packing. These are exact conditional diagnostics only.

## What was run

Run from the repository root with Python 3.9.6, standard library only. Each command writes the correspondingly named JSON in `results/work/W515/`.

```
python3 -B scripts/work/W515/echo.py
python3 -B scripts/work/W515/exact.py
python3 -B scripts/work/W515/splits.py
python3 -B scripts/work/W515/bounds.py
python3 -B scripts/work/W515/shared.py
```

Final sequential replay times in command order were 14.72, 11.29, 3.08, 6.51 and 2.69 seconds. All five JSON files reproduced exactly apart from timing fields. They total 37,817 bytes. A Python 3.9 tuple-index syntax fix in shared.py preceded its first execution.

## Results

### Baseline and two predictions

All 1,036 physical triangles (3,108 digits) agree across the independent row-parity/column-residue grouping, corpus.triangles, stored JSON and CSV. This leaves 1,027 body cells. Reading by coordinates and distributing numeric base-five remainders to output positions agree. The G2297 first-row by second-row table gives exactly one hit among nine, E2/W2.

| Root clocks | Exit | Direction | E2/W2 | E4/E5 | E1/W1 table 012/120 |
|---|---:|---|---|---|---|
| 1,0 | 5 | direct | **001123243** | 001213002 | 010231003 |
| 1,0 | 5 | inverse | 100312243 | 001213002 | 010231030 |
| 1,0 | 4 | direct | 001123240 | 001213024 | 010231230 |
| 1,0 | 4 | inverse | 100312240 | 001213024 | 010231302 |
| 0,1 | 5 | direct | 123001243 | 213001002 | 231010003 |
| 0,1 | 5 | inverse | 312100243 | 213001002 | 231010030 |
| 0,1 | 4 | direct | 123001240 | 213001024 | 231010230 |
| 0,1 | 4 | inverse | 312100240 | 213001024 | 231010302 |

The sole baseline takes `010 → 001` and `231 → 123` using indices 2,0,1, then `234 → 243` using 0,2,1. These are 1, 38 and 73. The literal forward/fifth summary fails. Inverting 021 has no effect. Every panel has root `231,010` in body order. Since 231 contains three different digits, only 201 yields 123. E4's prescribed 021 gives 213 instead. The table's alternate E4 order 012 gives `010231002` for the whole extraction. Independently, E5's 002 and W1's 300 cannot permute to 243. E1/W1 has 0/36 hits in **each** row of the audit.

All 288 positive controls (8 conventions × 36 free orders) give the named loop and all 288 one-digit E5 breaks lose it. These are extraction fixtures with independently set roots. The shared-root obstruction below explains why a valid three-hit fixture cannot also preserve the actual common opening under the specified orders.

### Disjoint matchings and N

Each retained convention has 60,480 ordered six-panel assignments × 36 free order pairs. Of 2,177,280 settings, 1,928,640 score zero and 248,640 score one. None scores two or three. There are 2,592 distinct ordered pair coordinate predictions (72 × 36). Exactly eight hit, every one using 201/021 and W2 as exit, with any of the other eight panels supplying the same root. The first and free roles each include those same eight hits. The second includes none. Deduplicating complete triples even across role swaps leaves 1,878,240 zero and 238,560 one. A separate bitmask packing of compatible panel sets gives the same maximum.

The primary N drew 34,718 suffix permutations including rejections for 8,991 accepted panel suffixes. The primary inclusive tail is 20/1,000. It measures the cost of rediscovering the known baseline. The maximum is just one, neither new prediction holds, and no null packet gives the named loop. This fails the conjunctive rule.

### Follow-up 1 — exact selection check

| Comparison | Simulated counts for 0 / 1 / 2 | Exact P(≥1) | Exact P(2) |
|---|---|---:|---:|
| N with rediscovery | 980 / 15 / 4 | .020205 | .002909 |
| Same N, fixed detailed convention, no rediscovery filter | 845 / 147 / 7 | .152641 | .007827 |
| Known W2 hit fixed | 0 / 850 / 149 | 1 | .143994 |

For the last row the simulation fixes W2 through clock 5. The exact calculation conditions only on W2 at 5 beyond its root. The score law is identical because only the other eight exits can add a second hit. Thus even a perfect replication of the reported observation alone supplies no excess when held fixed.

For each symbol of multiplicity m, glue adjacent equal occurrences into b blocks with signed weight (−1)^(m−b) times C(m−1,b−1). Interleave them among i prior blocks in C(i+b,b) ways. Inclusion-exclusion counts legal multiset sequences exactly. Subtract legal suffixes starting with the preceding label for the seam, then recurse over the first few draws to get the marginal probability of each relevant exit. Exhaustive checks cover 164 ternary multisets of lengths 1–8, all positions, four requested symbols including an absent one, and a fixed preceding symbol. Exact packet probabilities use independence across panels. A free hit needs any permutation of 243, a second disjoint hit needs a literal 234 plus another eligible exit. W2 cannot equal 234 at both 4 and 5, so the two rediscovery events add without overlap. Direct exit-set counts replay every primary N maximum.

### Follow-up 2 — split positions and all possible exit clocks

| Pair | First difference | Left / right there | All usable right clocks | All usable left clocks if reversed |
|---|---:|---|---|---|
| E2/W2 | 2 | 143 / 144 | 5 | 24 |
| E4/E5 | 20 | 302 / 113 | 43, 90, 94 | 54, 59, 95 |
| E1/W1 | 24 | 310 / 104 | 61, 87 | none |

These lists allow independent orders and exhaust clocks ≥2. For each of 637 candidate exits across six panels, all 36 order pairs and the inverse lookup agree. The known clock 5 is a split elsewhere in the trie. Neither new pair can use any of 2, 5, 9, 20, 24 on either side. Even if both new pairs choose sides freely, their sets of clocks are disjoint, as are their sets of offsets from the respective first differences. Positive plants at common clock 40 and common displacement +40 pass and their one-digit breaks fail at the planted alignment. Unrelated off-boundary exits can be made to work by choosing positions separately.

### Follow-up 3 — wider orders and four-cell checks

Attaching each panel's own header or allowing all orders independently still gives maximum one. On unfiltered N their respective inclusive tails are 25/1,000 and 155/1,000. With rediscovery both are 20/1,000. Packing and exit counts agree. These sensitivity checks do not replace the primary contrast.

Among 120 digit bijections × two root directions with independent within-cell orders, only identity and swapping 2 with 3 admit the baseline, both reversed. Neither admits either new hit. Even arbitrary rearrangement of the original nine physical digits needs two substitutions per new boundary. The root leaves exactly one each of 2, 4 and 3 to supply. Neither 002 nor 300 provides more than one.

Each of eight four-cell frames per pair permits 24 ordered cell selections × 216 independent order triples. Neither new pair has a hit. Even arbitrary nine-of-twelve digit selection and rearrangement leaves at least one missing digit in every new frame. This includes the two local windows `142,302,142,113` and `001,310,001,104`. The two baseline whole-cell hits at clock 5 differ only by exchanging zeros in 010.

### Follow-up 4 — exact structural ceiling

The reversed direct reading would require E2 to start `231,010` and E4 to start `132,010`. Inverse construction and all 15,625 possible common roots in each convention confirm that **no shared root can satisfy both recipes**. The test thus has zero chance of a named success subject to that shared-root constraint. A synthetic shared-root control replacing both new exits with 243 reaches two disjoint hits under the role menu and three with all orders free. A one-digit change defeats the free named triple.

Among 83 body labels only 234 and 243 have the required exit multiset. Fixing 231, 010 and 234 under global relabelling leaves 80 equally likely preimages for 243, each representing 79! permutations. Only 002, 043 or 300 as preimage adds any disjoint hit. Specified-role maxima are one in 77/80 and two in 3/80. All-free maxima are one, two, three in 77, 1, 2 cases respectively. Even then the named new exits belong to different equality classes (002 versus 300) and cannot both take the sole remaining legal label. This last impossibility depends on preserving the observed equality pattern.

## Limits

This closes the stated three-boundary echo. It does not explain the original retrospective pair, test a decoder or establish what the markers mean. The digits and printed values are structural checks. There was no plaintext selection, key fit or gate. Relaxations were diagnostic and earn no discovery credit.

## Next

None within W515. A contradiction at the shared root already covers every possible continuation, and even arbitrary digit rearrangement fails at both proposed exits. Searching unrelated positions independently would discard the boundary prediction. This is why the work ended before the hour.

WORK_SUMMARY id=W515 verdict=NOTHING readable=no gate=none eye_data=yes minutes=9
