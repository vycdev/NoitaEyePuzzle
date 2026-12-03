# W117 — Count necessary separators in two exchanging banks (Codex worker, GPT-6.2 Sol, 2026-12-03T15:01:22Z–2026-12-03T15:28:16Z UTC)

## Result

Odd returns require four to seven separators per Eye body. Reading the separator from the off-bank site raises three of the nine minima by one.
Five of the 36 fixed quote placements fail a certified spacing constraint. Every body rules out a fixed separator shuffle that leaves the off-bank card in place.
Both local Kalevala editions retain full-body spacing matches in every panel even under the four fixed incoming/outgoing bank combinations.
The controls matched for word lengths supply no evidence favoring natural word order. The stationary key and plaintext remain unknown.

## Test as fixed before running

Protocol recorded 2026-12-03T15:03:30Z before running controls or opening either derived Eye input for W117.

Use the nine canonical bodies E1,W1,E2,W2,E3,W3,E4,W4,E5. Remove exactly physical trigram zero in each message and index the body from zero. Read `data/derived/messages.json` through the repository's `corpus.triangles` physical reconstruction. Independently parse `data/derived/trigrams.csv`, reconstruct each value from its three digits and cross-check both order and metadata against the JSON. There is no decryption or key fit.

Consider a deck of distinct glyph cards with two fixed banks A and B of 41 sites and one off-bank site J. Emit before updating. An ordinary symbol always reads a site in A and then applies a bijection exchanging A and B. The separator reads J and may apply any permutation. In a consecutive ordinary run, a card emitted at i is in A again after an even number of intervening updates and in B after an odd number. Therefore if y[i] = y[j] and j−i is odd, at least one separator must occur in the closed interval [i,j]. If every position in that interval were ordinary, the later A read would require the card to be in both banks. A separator at either endpoint invalidates that argument as well. Relative to the run's initial deck, its even-indexed emissions come from A and its odd-indexed emissions from B. Each support has at most 41 glyphs and the supports are disjoint. The separator can shuffle across both banks, so no parity relation carries across it.

Collect every odd-return interval in each complete body. Compute its exact minimum hitting-set size by greedily selecting the right endpoint of the earliest-ending interval still unhit. These forcing intervals are pairwise disjoint, giving the matching lower bound. Independently find the minimum by a segment dynamic program. Its nodes are candidate separator positions and two sentinels. An edge is legal when the open intervening run has disjoint parity supports, each of size at most 41. Charge one for a real destination separator. Run the same dynamic program once with the capacity check disabled, compare its optimum to greedy, and independently replay every interval and both types of witness against the CSV and physical cells. Report all nine bounds and partition counts at the minimum. A bound is exact for its declared constraints and is a necessary lower bound for the deck family.

Use four fixed space masks at body start zero. The literal sources are `SANAN VIRKKOI NOIN NIMESI`, `KYLVI MAITA KYLVI SOITA`, `KESKIKESÄN KUIKKA LENTELI SUON YLLÄ`, and `VESILINTU MUNI KOLME MUNAA`. One token per normalized letter or space, with spaces as the only separators. For each of the 36 in-bounds quote-by-body prefixes, assess the fixed mask against both conditions and enumerate every mask with the same separator count over that prefix, including its endpoints. Record exact feasible fractions, one missed odd return per rejected literal mask if present, and all literal-mask misses in the receipt. Replay the equal-count enumeration independently by counting length- and count-constrained paths in the segment graph. A certified missed interval or capacity violation rejects that exact mask in that body. A survivor establishes only compatibility of the spacing.

For each edition and body, draw 32 contiguous windows of the body width using independent uniform starts with replacement over all within-runo windows. Normalize NFC and uppercase, use one space between words, remove hyphens and apostrophes inside words, and split at other nonletters. Join verse lines within a runo with one space. Drop the headers, titles and external material. Crawford PG5186 uses the fifty standalone `RUNE [IVXLCDM]+.` blocks from `RUNE I.` to the final `THE END`, skipping the first nonblank line after each heading. Finnish PG7000 uses the fifty standalone capitalized ordinal headings ending in ` runo` from `Ensimmäinen runo` to the Gutenberg end marker. Spaces at window endpoints count. Sample independently for each edition and panel, even if widths repeat. Use a single Python Random stream seeded 2026120311703, with edition order EN, FI and natural body order in each. Record all 576 windows with position and count, the observed ranges and the fraction at or above the two-bank bound. This is coverage under a named text prior, with no significance claim. A bound below typical counts preserves compatibility. A bound above a sample says only that those sampled counts fail.

Before Eye access, run twelve distinct supplied-key 83-card plants, four each with independent positions of separator probability 0, .04 and .16, widths 96, 110, 128, 96 per arm, and independent uniform ordinary letters over 26 mapped readers in A. Use Python Random seed 2026120311701. Draw fresh legal fixed letter permutations, initial deck and one fixed separator permutation per plant. Require the separator to send the card it reads to B, which supplies a legal no-double control without conditioning on the Eye input. Independently invert the known-key readings and replay state changes. Require every true mask to pass both filters and the resulting minima, and require the planted no-separator arm to have minimum zero. Pair each plant with one exact-histogram uniform shuffle conditioned on no adjacent repeats (seed 2026120311702, cap 10,000 proposals per pair). Report minima and true-position-mask hits for these twelve matched controls descriptively. A cap or a failing correctness control stops Eye scoring. Exhaust every binary sequence of lengths 0–7 and ternary sequence of lengths 0–5, each partition and capacities 1 and 2, using direct pair and run checks. Require agreement with both algorithms, covering endpoint-only hits, empty runs and adjacent separators. Add explicit 83-cell distinct, capacity and endpoint cases.

The equal-count menu is a conditional reference for how often a mask fits with the same number of spaces. This is an exact feasibility screen, with a NOTHING outcome if it supplies only eliminations and compatibility. Use UNCLEAR if a required computation is capped, and stop before drawing a conclusion if a required check disagrees. W117 does not attempt to extract readable text or qualify a recovery gate.

Step 735 proves a one-defect rotation law that admits odd returns without spaces. Step 2037 tests a different separator move and stops before its Eye comparison. W095 tests fixed substitutions for the two game clauses, with chart restarts as a sensitivity bound. The research map's `kalevala-single` tests stationary homophonic word-to-glyph constraints. The checker recorded I2133-2 as new. W117 computes exact separator minima and literal space-mask obstructions for strict bank exchange. [CHECK 2133](../check/CHECK_2133.md) · [Gap parity](../GAP_PARITY_SIGNATURE_20261030.md) · [Ideas ledger](../IDEAS.md) · [Research map](../../data/research-map.json) · [F2253-4](../gather/GATHER_2253.md#information) · [F2213-48](../gather/GATHER_2213.md#information) · [W095](WORK_W095.md)

Owned paths are this note, `scripts/work/W117/`, `results/work/W117/`, and `generated/work_W117/` for any ignored bulk. Inputs are the named notes, scripts, two derived corpus files, and two local Gutenberg books.

## What was run

Run entries below use `python3 -B` from the repository root with only the standard library. Seeds, widths and menus are in the protocols above. All 1,036 physical trigrams agreed with the independent CSV reconstruction, with 1,027 retained.

| Entry in `scripts/work/W117/` | Start UTC | Wall seconds | Receipt |
|---|---|---:|---|
| `screen.py --controls` | Before the primary run | 1.536 | Repeated and saved by the primary run |
| `screen.py` | 2026-12-03T15:08:28Z | 3.827 | [Primary bounds, masks and samples](../../results/work/W117/screen.json) |
| `offbank.py` | 2026-12-03T15:11:00Z | 8.716 | [Off-bank results and plant replay](../../results/work/W117/offbank.json) |
| `fixed_j.py` | Completed 2026-12-03T15:15:41Z | <1 | [Nine two-interval certificates](../../results/work/W117/fixed_j.json) |
| `book_masks.py` | 2026-12-03T15:13:13Z | 170.328 | [Exact book totals, strata and witnesses](../../results/work/W117/book_masks.json) |
| `bank_pair.py` | 2026-12-03T15:17:46Z | 17.871 | [All four mode minima and literal checks](../../results/work/W117/bank_pair.json) |
| `layout_control.py` | 2026-12-03T15:20:45Z | 44.439 | [Word-length and target controls](../../results/work/W117/layout_control.json) |
| `book_bank_pairs.py` | 2026-12-03T15:23:21Z | 77.298 | [Fixed-bank book census](../../results/work/W117/book_bank_pairs.json) |

The first scoring invocation stopped before any Eye separator calculation at an erroneous assertion that attached glyph 66 to physical index zero. The CSV confirms that physical index zero varies and that physical index one is 66 throughout. At 2026-12-03T15:08:19Z I removed the assertion. The scored invocation retained the frozen instruction to discard precisely physical index zero.

Final validation parsed eight Python scripts and seven JSON receipts, reran the primary controls, and checked a total of 395,364 result bytes.

## Results

The nine bodies have 332 odd-return intervals. The greedy right endpoints and the parity dynamic program give identical minima. The capacity-41 check changes neither any minimum nor the number of minimum masks. All nine greedy lower bounds are certified by disjoint forcing intervals, and each dynamic program returns a verified partition. [All raw-body interval and partition rows](../../results/work/W117/screen.json)

| Body | Width | Odd intervals | Parity and capacity minimum | Optimal masks | Off-bank minimum | EN sample min–median–max | FI sample min–median–max |
|---|---:|---:|---:|---:|---:|---:|---:|
| E1 | 98 | 28 | 5 | 19,992 | 5 | 16–17–21 | 9–12.5–15 |
| W1 | 102 | 33 | 6 | 4,284 | 7 | 14–18–22 | 11–13–16 |
| E2 | 117 | 44 | 7 | 218,880 | 7 | 17–21–24 | 12–15–18 |
| W2 | 101 | 20 | 5 | 3,024 | 5 | 14–18–21 | 8–13.5–16 |
| E3 | 136 | 60 | 7 | 93,200 | 8 | 19–24–28 | 15–18–22 |
| W3 | 123 | 33 | 5 | 2,240 | 6 | 17–21–26 | 11–16–20 |
| E4 | 118 | 38 | 4 | 4,656 | 4 | 18–21–24 | 12–15–19 |
| W4 | 119 | 41 | 6 | 967,680 | 6 | 15–21–24 | 12–16–19 |
| E5 | 113 | 35 | 6 | 313,344 | 6 | 14–20–23 | 12–14–17 |

All 576 sampled book windows exceed even the arbitrary off-bank minima. The 12 legal supplied-key plants pass exact physical deck replay, all four unspaced plants attain a zero minimum, and the eight spaced plants have parity minima of 2–5 for planted counts of 3–16. The exact-histogram paired shuffles have minima of 4–7 and none pass their plant's mask. The shuffles required 1–9 proposals per pair. The exhaustive partition oracle checks 619 sequences and 31,176 partitions per capacity arm, including unconstrained capacity, with four additional explicit full-size or endpoint cases. The labeled null comparison is descriptive.

The fixed literal menu has 36 placements and 531,279 equal-count comparisons. All placements are at zero-based body start zero. The exact passing ranges by body show that compatibility with the primary rule is common even when a mask is chosen uniformly at the same count. [All 36 literal and equal-count rows](../../results/work/W117/screen.json)

| Source mask | Width | Spaces at | Equal-count masks per body | Percent passing by body | Literal passes, parity | Literal passes, off-bank |
|---|---:|---|---:|---:|---:|---:|
| SANAN VIRKKOI NOIN NIMESI | 25 | 5, 13, 18 | 2,300 | 45.26–99.96 | 8/9 | 8/9 |
| KYLVI MAITA KYLVI SOITA | 23 | 5, 11, 17 | 1,771 | 50.20–100 | 9/9 | 8/9 |
| KESKIKESÄN KUIKKA LENTELI SUON YLLÄ | 35 | 10, 17, 25, 30 | 52,360 | 37.05–94.85 | 9/9 | 9/9 |
| VESILINTU MUNI KOLME MUNAA | 26 | 9, 14, 20 | 2,600 | 43.08–99.85 | 9/9 | 6/9 |

The speech mask misses the closed E3 interval [6,11]. Both endpoints emit glyph 60, independently reconstructed as digits 220 at physical indices 7 and 12. The sowing mask covers that interval by placing a separator at 11. Under the off-bank rule this placement fails because glyph 60 was already emitted at ordinary position 6 and cannot enter J during the run. The same obstruction applies to the eggs mask on E4, W4 and E5, where positions 5 and 9 emit glyph 2, reconstructed as digits 002. In each of those three placements the first space is at 9. These are certificates for the exact masks.

### Follow-up 1 — The off-bank card and a fixed destination bank

Protocol recorded 2026-12-03T15:08:56Z after the primary result and before running this refinement. Keep the four fixed body-start masks and all nine complete bodies. An ordinary update fixes J because both ordinary banks are exchanged bijectively. So the card emitted at a separator cannot have appeared anywhere in the ordinary run immediately preceding it. A pair of equal glyphs at i<j is forbidden when j is a separator and [i,j) contains no separator. Add this to parity and capacity and recompute the minima, number of optimal masks and exact equal-count baselines. Independently validate a shortest partition by checking every edge via literal run slices, and verify any rejected literal with a physical-cell witness.

Also test the three possible banks of Q(J), where Q is a single fixed separator update. The preceding separator's emitted glyph enters the current run in A, B or J at a known relative clock. For A or B, an ordinary occurrence can be in only the corresponding parity class, and the next separator must have a different glyph. Count that preceding glyph toward the occupied capacity of its required bank. For J, it cannot occur anywhere ordinary and the next separator must emit that same glyph. At a first run with no preceding separator, this extra constraint is absent. Compute a separate shortest partition for each of the three global modes, plus the minimum common-mode total across the nine bodies. These are necessary projections of a fixed Q.

For the arbitrary-per-occurrence model, the off-bank condition with parity and capacity is also sufficient. At the start of each run, place its parity supports in the indicated banks and place the terminal separator glyph at J if there is one. Fill the unassigned cards to capacity. Arrange the next ordinary output at an A reader after every exchange and use the separator permutation to reset to the next run's arrangement. If a destination bank is specified, place the prior separator glyph in the corresponding bank in that reset. The tests allow a fresh permutation at each occurrence and a common ordinary reader. They cannot establish existence of a stationary letter key. Do not construct keys or fully specified permutations on Eye data.

Validate all four arms with physical reachability on every glyph sequence and separator partition of lengths 0–5 for a 1+1+1 deck and 0–3 for a 2+2+1 deck, explicitly enumerating legal permutations and tracking all reachable states per occurrence. Use the same twelve supplied-key full-size plants and twelve matched no-double controls as the primary run. Require every true mask to pass both the arbitrary arm and mode B, the actual outgoing bank for those plants. Independently replay the literal arms using a direct state-independent check with no dynamic-program graph. A rejection applies only to its named mask and assumption. The null remains descriptive.

Supplemental replay fixed 2026-12-03T15:11:35Z after the mode result and before constructing certificates. In mode J every occurrence of the one card at J must be a separator, and every separator must emit that card. Intersect the distinct glyph sets in odd-return intervals until the intersection is empty. Use the fewest such intervals if two or three suffice and record their endpoint glyphs and full interval label sets. Independently test each possible single separator glyph and the empty mask. Require agreement with the mode J graph on the nine bodies before asserting any exact rejection.

The arbitrary off-bank refinement raises W1 from 6 to 7, E3 from 7 to 8, and W3 from 5 to 6. The joint total is 54 versus 51 under parity and capacity alone. The fixed A mode also has total 54, and B has total 55 because E3 rises to 9. Every one of the 31 surviving literal placements fits mode B, while 22 fit mode A. The 520 tiny glyph sequences produce 10,442 partitions per mode, and every result agrees with complete physical reachability. All 12 supplied-key plant masks pass in their actual mode B, and zero paired null masks pass.

J fails in all nine bodies. In E1, returns [41,44] and [69,72] have disjoint glyph supports, so a single fixed J glyph cannot hit both. The certificate file gives two such intervals in each panel. Independent enumeration checks 567 masks across the nine bodies, including empty masks, and finds no admissible choice for the fixed glyph. [Off-bank results](../../results/work/W117/offbank.json) · [J certificates](../../results/work/W117/fixed_j.json)

### Follow-up 2 — Full-book spacing masks

Protocol recorded 2026-12-03T15:11:35Z before the census. Use the same normalized local editions, widths, no crossing between runos, and one space as one separator. Test every in-runo window for its exact spacing positions under the primary parity and capacity rules and the arbitrary off-bank refinement. Keep all starts, including those with a space as an endpoint. Check the longest ordinary run in each book to certify capacity wherever it cannot bind. The only possible exclusions here are individual windows or a fully enumerated edition-by-body cell with zero surviving masks. A window that survives is a set of allowable boundaries, with no text or key recovered. The fixed-destination modes remain separate.

Use shifted bit sets to enumerate every start that hits the odd intervals and avoids a separator glyph repeating in its prior run. Replay all starts independently by finding the next actual space from each candidate interval's left endpoint, with direct run checks on the 576 frozen samples. Replay at least one explicit pass and rejection where both exist. For both filters, tabulate the total and passing starts by exact count and by whether either endpoint is a space. For each edition-body cell compare the exact observed fraction to the expected fraction under uniform masks matched on all three values, calculated by path counts. This reference preserves counts and clipped boundary status. It makes no significance claim about heavily overlapping windows. A zero over the full menu rejects that edition's normalized width-matched spacing under the stated assumptions. Otherwise report how many starts remain and how the exact-mask filter differs from the count screen.

| Edition | Tested starts | Enough spaces by count | Parity and capacity pass | Off-bank pass | Count-and-endpoint matched expected off-bank pass |
|---|---:|---:|---:|---:|---:|
| Crawford English | 6,327,193 | 6,327,193 | 3,674,546 | 1,528,648 | 696,402 |
| Finnish PG7000 | 4,610,992 | 4,610,990 | 1,809,542 | 630,745 | 212,944 |

The length/count screen rules out only two full-book windows. Exact placement rules remove about 80% of all windows, with survivors in every edition-by-body cell. Longest in-window ordinary runs are 20 in English and 23 in Finnish, so parity capacity cannot bind. The independent all-start replay agrees on 10,938,185 windows. On the original 576 samples, 275 pass parity and 103 pass off-bank. The two exact methods also agree on 28,672 tiny windows and 1,360 endpoint-matched tiny masks. The expected counts above are conditional on density and endpoint status. [Full per-panel census](../../results/work/W117/book_masks.json)

### Follow-up 3 — The preimage bank of the off-bank site

Protocol recorded 2026-12-03T15:15:41Z after the off-bank result, before this search. Test the four declared combinations of the banks containing Q(J) and Q⁻¹(J), in A or B. Under fixed Q both bank choices must be constant. With separators p, s, t in order, the card emitted at t must enter J under Q at s. Immediately before s it must be in the preimage bank. The ordinary run before s has length s−p−1, which determines the required bank at that run's start. Charge the card against that bank's capacity even if no ordinary emission shows it. If s is the last separator, require at least one card eligible both for the preimage bank before s and for J during the final run. At the first separator use the run starting at the body origin. With no separator the extra rule is vacuous.

Compute each mode's exact projected minimum, number of optimum masks, and a witness using a shortest-path search on pairs of consecutive separator nodes. Certify the result against a separate dynamic program using literal runs and raw label sets. The four modes compare nine body-wide runs and the same 36 literal placements. A literal rejected in all four modes is incompatible with the joint bank constraints. A surviving partition meets the bank conditions for some occurrence-dependent shuffles with the declared incoming and outgoing banks. A fixed Q and ordinary key remain unverified.

Qualify the new constraint by independently enumerating physical deck paths for the same tiny sequence and mask menu as Follow-up 1, this time preserving both banks of the special site on each legal separator move. Use the same twelve fixed-key full-size plants and paired no-double controls. Replay the plant seed to get the true two banks and require every true mask to pass its declared mode. Test the common pair of banks across all nine bodies and report the minimum total in each mode. Report a constraint that does not change the result as such, with no new score.

For each fixed pair the before/after cards at an occurrence determine a valid bank assignment independently for the next run. Given those assignments, a separator permutation can send the previous J card into its specified bank and take the next J card from its specified preimage bank. The remaining card moves fill out that occurrence's permutation. This gives exact minima for the projected bank conditions. Requiring the same physical move at every occurrence is a further constraint.

| Preimage bank | Destination bank | Minimum total across bodies | Literal placements passing |
|---|---|---:|---:|
| A | A | 54 | 18/36 |
| A | B | 55 | 27/36 |
| B | A | 54 | 20/36 |
| B | B | 55 | 28/36 |

The preimage rule removes some individual mode fits without increasing any of the mode-specific minima. The union still has all 31 off-bank literal survivors. For example, the sowing mask on E1, W1 and E2 requires a B preimage for the card read at separator 11 after separator 5. All 12 plants pass their actual bank pair, five AB and seven BB, and none of the matched null masks survive in any pair. All four modes agree with the physical oracle on 10,442 partitions each and with an independent reverse dynamic program on the full bodies. [Per-mode witnesses](../../results/work/W117/bank_pair.json)

### Follow-up 4 — Match word lengths as well as separator counts

Protocol recorded 2026-12-03T15:19:18Z after the full-book census found more exact fits than uniform masks matched only on count and endpoint status. Use fresh windows to ask whether that difference persists once controls preserve the exact word lengths. With seed 2026120311720, draw 64 windows per edition and panel, with no overlaps anywhere in the same edition. Use the same population and natural body order, rejecting any overlap with an earlier selected window. Cap proposals at 10,000 for each cell. Draw 199 null layouts per window with seed 2026120311721, keeping the first and last ordinary-run lengths fixed and uniformly permuting interior run lengths. This preserves the complete set of observed lengths, including multiplicity, exact count, and endpoint spacing. Use the off-bank filter and one joint statistic across all 1,152 windows. Report the inclusive rank of the natural passing count among the 199 matched scores.

Use a second comparison to see whether a layout-order advantage is specific to the Eye return constraints. With seed 2026120311722 generate 199 nine-body packets, preserving each first 24 tokens, full histogram and no adjacent repeats. Shuffle each tail independently, accepting only if it preserves no-double across the cut and inside the tail, with 10,000 proposals per body. Score all packets and the Eyes against the same natural windows and the same first 16 word-length permutations. The statistic is sixteen times the natural passing count minus the sum of those sixteen null counts. This joint statistic has one inclusive upper tail. Report per-edition and panel results descriptively only. Require agreement with an independent pair-by-pair count and direct replay of all natural masks on every packet. A word-order advantage requires both joint tails ≤.05 and at least a .02 absolute natural advantage over the mean word-length control. The comparison measures a conditional spacing advantage. Shared prefix and histogram controls leave other return structure unmodeled, so an association still needs independent structural replication before it is a cipher lead.

The 1,152 natural windows produce 191 off-bank passes, 118 in English and 73 in Finnish. The 199 word-length permutation packets average 212.45 passes each and range from 182 to 240. The natural upper tail is 194/200 and the difference is −1.86 percentage points. The target statistic is −338, versus −711 to 546 in the 199 matched target shuffles, for an upper tail of 189/200. At most 21 proposals were necessary for a target body. Both implementations agree on all scores. The apparent advantage over uniform placement disappears when exact word lengths are matched. [Layout and target control draws](../../results/work/W117/layout_control.json)

### Follow-up 5 — Full-book census with both fixed banks

Protocol recorded 2026-12-03T15:21:57Z before this refinement. Revisit precisely the full census from Follow-up 2, using its same normalized windows, and add the four declared incoming/outgoing pairs from Follow-up 3. Report the exact survivor count per cell and mode, the union over modes, and which single pair of banks still permits at least one window in each panel. Do not rank individual excerpts. A cell with zero fully replayed survivors rules out that edition and body under its named mode. Passing leaves both source and stationary key unknown.

Use shifted bit sets for regions with no space or a unique space at each parity. For an equal pair i<j where i is a separator and there is no intervening space, apply the outgoing-bank rule. For an equal pair with j a separator and exactly one intervening separator s, ordinary i forces the preimage bank at s to be A after an even s−i ordinary exchanges and B after an odd count. Separator i forces the outgoing bank followed by s−i−1 ordinary exchanges. The long-run capacity and final-card ambiguity cannot bind in these books because the longest eligible run is 23, so the two adjacent runs plus separators still leave at least one wholly unobserved card and spare room in both banks. Independently replay each arbitrary-filter survivor with literal runs and a precomputed table of legal triples, and recheck that the starting arbitrary-filter population matches Follow-up 2 in every cell. Validate against direct mask tests on exhaustive tiny layout screens with enough spare bank capacity and read first witnesses per surviving mode. Keep an independently verified count rather than a probabilistic sample.

| Edition | At least one fixed pair | AA | AB | BA | BB |
|---|---:|---:|---:|---:|---:|
| Crawford English | 763,300 | 252,506 | 377,855 | 289,130 | 446,615 |
| Finnish PG7000 | 375,369 | 128,370 | 199,523 | 137,798 | 223,935 |

Each mode has witnesses in every panel of both editions. The union contains 1,138,669 placements across 18 cells, with 4,870 to 195,934 per cell. All 2,159,393 arbitrary-filter survivors were replayed in all four modes using the independent triples table. A further 30,464 tiny windows agreed with direct run checks. Modes overlap, so the union counts distinct starts once. The result still permits each edition under a single common bank pair, allowing the choice of window to vary by panel. [Census counts and physical-mask witnesses](../../results/work/W117/book_bank_pairs.json)

## Limits

The minimums apply to one body token per position, fixed banks, pre-update emission, and A-only ordinary reads under a compulsory exchange. The four quote failures from the off-bank check additionally require the separator to read J. The fixed-J rejection requires Q to keep J fixed whenever a separator occurs. Different framing, output banks or non-exchanging steps change these constraints.

The book trials use two specific normalizations and allow windows in different runos for different panels. Compatible word boundaries carry no letter-to-glyph predictions. The modified constraints classify bank membership and leave the existence of stationary letter and separator permutations unknown. The layout shuffles preserve masked word lengths, and the target shuffles preserve concrete prefixes, histograms and no-double. Longer shared return structures remain outside those controls. No readable text emerged.

The named quote, book and bank-placement menus are exhausted. The task ended before the hour after a complete census, two forms of matched null and independent replay of the exact results. Further discrimination among the survivors would require constraints on a stationary action or an independently anchored source passage.

## Next

On supplied-key plants, test whether the same bank-to-bank transport counts at every separator can eliminate masks that pass both fixed-bank projections. Estimated cost 45 minutes.

WORK_SUMMARY id=W117 verdict=NOTHING readable=no gate=none eye_data=yes minutes=27
