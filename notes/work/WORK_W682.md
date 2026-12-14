# W682 — Read letters as skips through the Park–Miller stream (Codex worker, GPT-6, 2026-12-14 07:20:28–08:23:35 UTC)

## Result

I tested whether a letter selects how many Park–Miller draws to skip before emitting a glyph.
None of the 192 named settings finished even one panel. Every c1 trial failed on 66, and the longest c3 trial reached five glyphs.
Even with every possible starting phase, E3 needs at least 47 different ranks when counting distinct labels. The other rules fail there even with all 82 ranks.
Using a full 82-character alphabet at the prescribed resets gave 24 reversible packets and no sustained English or Finnish.
Even the relaxed 41-rank rule needs at least 22 internal restarts across all panels. Other uses of the generator remain open.

## Test as fixed before running

Initial protocol written 2026-12-14 07:21:32 UTC. [Batch 34](IDEA_QUEUE.md#batch-34-2026-12-14t071717z-ranking-job-by-worker-3), W682 only. All data exposed. No fitted key, phase selection, statistical test, language scoring, seed provenance or recovery gate. The supplied deal and header are controls. The prediction is **a full path in every panel under one setting**, then sustained Finnish or English with exact re-encryption and independent replay. Stop widening on credible reading. No credit for a prefix, a complete but unreadable path, or a plant with the rule supplied.

* Parse `data/derived/messages.json` in E1 W1 E2 W2 E3 W3 E4 W4 E5 order. Independently reconstruct from `data/derived/trigrams.csv` digits. Index from c0 including the deal. Check c0 from slots 74..82, the two states and both shuffles separately. Start fresh at c1 or c3 in **every** message. Copy all earlier symbols as metadata and exclude the immediately previous glyph (c0 or c2) from the first emission.
* Use the rounded descending identity shuffle from S=234899046, p=2147483647, advance by 16807 mod p before every draw. At i=82 down through 74 or 1 swap with R(i+1). D9 or D is frozen there. Continue at t=10 or 83 respectively, R(n)=floor(((n−1)s+floor(p/2))/p), F(n)=floor(ns/p). Use n=83, output the raw index or its card in the chosen deck.
* For zero-based x in EN27 or FI30 (A–Z, optionally ÅÄÖ, space first or last) take the (x+1)st draw excluding the previous emission, the (x+1)st **different** label excluding that emission, or skip x raw draws then take the first nonexcluded draw. Consume through emission. Reset seen labels on each event. No extra discard between letters. 2 starts × 2 stops × 2 samplers × 2 maps × 3 rules × 2 widths × 2 space positions = 192 named settings. Space position is a numerical alias, leaving 96 reachability settings and 864 panel searches. Count operational coincidences separately.
* Layered graph of all reachable next cursors with one edge per matching rank, keep multiplicities even when cursors coalesce. Verify forward counts with suffix counts back to root from all terminal cursors. Limit each event to 4,096 draws and each panel-setting to 100,000 distinct (depth,cursor) nodes including root. A truncated branch makes the corresponding search UNKNOWN. Never certify emptiness or uniqueness there. Independently run character-by-character scalar stepping over each rank from each reachable cursor, including the first failing layer, compare labeled transitions and path totals. Regenerate frame and emitted labels from scratch on full readings.
* Enumerate full alternatives only in natural message order and lexicographic text order (Unicode, with space sorting first), using suffix counts. Read every unique packet and the first min(32,count) for each ambiguous setting, mark any unread remainder unresolved. Exact empty panel excludes the joint rule. A completed miss closes only the corresponding scope.
* Before target, exhaust ternary tapes through length six (including ties and excluded runs), every previous label and every two-rank word of lengths one through three, comparing the entire outcome distribution and all target inverses to direct encoding under each rule. Include deliberate caps. Plant nine-panel English and Finnish tests under every corresponding setting, exercise all ranks and both frames, compare scalar and graph paths including known-word membership, multiplicity and replay. Force forbidden doubles as negatives. Ambiguity is allowed, losing a planted path is a control failure.

Prior search in `notes/IDEAS.md` and `data/research-map.json` for Park–Miller, 234899046, eligible draws, skips, RNG and letter strides found no exact run. IDEAS A81 rejects repeated labels, IM27-COW skips before deck construction. [W672 E/H](WORK_W672.md) combines text and stream arithmetically and retries, [W673](WORK_W673.md) tests fixed sampling, [W676 H](WORK_W676.md) walks a circular table. Here the rank counts draws on a continuing Park–Miller stream. Reuse W672's generator and shuffle checks where applicable. The owner's current queue instruction authorizes this screen despite the older gathering brief.

### Follow-up A — how large would the skips have to be?

Fixed 07:26:01 UTC after the primary miss. Retain the eight literal tapes, add c16 (W672's metadata boundary) to c1 and c3. For each of 24 tapes/frames × 9 panels × 3 rules, measure **minimum required maximum one-based rank** without naming letters. This asks whether longer skips, digits, or even 82 ranks could suffice. For eligible and raw, binary search to 256, record >256 separately. A failure at k rejects any deterministic or contextual choice of one of ranks 1..k on that panel. Independently index occurrences and count nonexcluded draws or trailing exclusions to verify reachability at each threshold and its predecessor. Cross-check using graph counts and scalar replay for witnesses. For distinct, each glyph forces the first occurrence and one rank independent of alphabet size. Record its maximum and support per panel and packet. Support >k also rejects any fixed set of k ranks, even nonconsecutive. Check with an independent ordering of first occurrences and replay. Report the first c1 requirement separately. Validate threshold logic with exhaustive tiny examples and planted rank sequences. Same caps and UNKNOWN rule. These are structural bounds, no wider alphabet or language claim.

### Follow-up B — a necessary condition at every stream phase

Fixed while A runs. Could an unmodelled setup, a continuous cursor, or a panel-dependent offset rescue these skips? Check structural impossibility only. Do not recover, rank, return or decode phases. For each panel require its entire c16..end as a mandatory suffix of c1, c3 or c16 processing. The first draw of that suffix is completely free. Use either time direction, R or F and one fixed chart from identity, D9, D or their inverses. This gives 9 × 2 × 2 × 5 = 180 necessary conditions before aliases. Use k=41, half the 82 nonexcluded labels, so the test covers both proposed widths plus extra symbols.

For successive emissions at tape positions i<j the **inclusive** interval [i,j] must contain at most k+1 distinct raw labels. The previous output accounts for one. The eligible rule counts at most k other draws, distinct counts at most k new labels, and raw can insert only the previous label after its k−1 skipped draws and before the final draw. A fixed bijection preserves this count. Even allow repeats of the target inside the gap, arbitrary choices in 1..k and arbitrary changes of rule at each step. No maximal jump assumption beyond the distinct-count constraint. If the relaxed sequence cannot occur anywhere, even those freedoms cannot explain that panel. A surviving condition is inconclusive.

Cover the p−1 states by a verified maximal-order orbit, with overlap at the cycle seam. Bound the maximum interval length during the scan (start with 256, double if needed up to the 4,096 event cap, UNKNOWN on truncation). In overlapping blocks, propagate unions of eligible endpoint intervals and intersect with the required label. Keep only the longest compatible prefix length and aggregate coverage. Verify independently by working from the opposite end with a different interval and matching implementation. Keep phase classes compressed, never enumerate plaintext paths. Each block per chart/phase direction and panel must stay below 100,000 reachable layered positions, including roots, or subdivide, leaving any unresolved scope UNKNOWN. Test against exhaustive short words/tapes, wraparound positives, planted bilingual skips and just-outside-bound negatives. No statistical interpretation, and no new literal decoder or gate.

### Follow-up C — read the forced 82-rank packets

Fixed after A requires all 82 distinct ranks in every packet. Use just the 24 distinct-rule settings in A with the repository's existing sorted CANON82 from `scripts/tier1_game_seeded_keyword_autokey.py`, index zero for rank one. No rearrangement, frequency fit or missing-symbol replacements. Check all ranks on supplied English and Finnish controls. Regenerate the forced positions by walking to each actual label, verify support and maxima against A, replay all full messages from the CSV with a separate forward generator and literal framing, then read all 216 panel strings. Same literal decision rule. No claim from the inevitable invertibility of a full 82-symbol alphabet.

### Follow-up D — sparse rank sets and longer skips at arbitrary offsets

Fixed 07:38:42 UTC before running, conditional on C yielding no credible text. A addresses sparse ranks at two exact resets. B only covers short consecutive ranks at free phases. For the original **forward** tapes, use E3, the longest obligatory panel, c16 through end (121 events), F or R, direct or mapped through D9 or D. All six cases must include **every** possible state of the first emitted symbol, without naming or retaining a phase. This gives necessary conditions for any of the three starts. Ignore even the cost of the first match.

* Distinct forces the first occurrence of every later target. Compute the distribution of support sizes of these 120 forced ranks. Minimum >30 rules out even a nonconsecutive set of 30 ranks, independent of phase or naming. Compute by propagating sets back through nearest occurrences, using next occurrence order. Independently drive all roots forward by first hits, counting different intervening labels with last occurrence positions. Compare counts, including the minimum. No spelling or rank choices fitted.
* For eligible and raw, allow all gaps of 1..104 draws. If the maximum multiplicity of a label in any 104-draw window is M, gaps longer than 104 require one-based rank at least 105−M under either rule. If M≤22 and no path exists, even choosing any of 82 ranks at each event fails. Check paths both by nearest reachable suffix and latest reachable prefix. Full compatibility is inconclusive. The two criteria are separate, with no arbitrary switching between distinct and the other rules here.
* Require complete cycle and seam accounting, maximum wait for any raw label ≤4,096 and no individual search reaching the node cap. Check small cyclic tapes against brute force, threshold positives and negatives, and supplied bilingual rank streams. An implementation disagreement suspends that claim.

### Follow-up E — remove the previous glyph before drawing

Fixed after reading C. One alternative avoids excluded runs altogether. Follow W672 E's linear and two cyclic omissions plus W673 follow-up 3's last-card replacement, but **use the letter to count through the stream**, never add it to a sampled index. Freeze one of the five B orders. For each emission omit the previous glyph by closing the gap, filling the gap with the last card then shortening, or traversing the 82 others cyclically from the previous slot in either direction. Reset that order for each emission. R(82) or F(82) now indexes this event's 82-card list. Take the (x+1)st draw or (x+1)st distinct draw. Raw and eligible coincide. Use E3 c16..end with the actual prior glyph for each event including c15 for the first, both stream directions, all phases.

Inverting each observed transition gives a required raw index. Even if that index repeats, B's bound still holds because the mapping is bijective within each event. Use k=41 again. Check all 5 × 4 × 2 × 2 = 80 conditions and report aliases. Apply the same emptiness criterion, truncation policy, short tape checks and independent scans as B. Check indexed inversion against actual lists for every distinct pair, and plant and replay bilingual examples including equal successive raw indices. A complete relaxed path would stay inconclusive.

### Follow-up F — could a single internal restart rescue the stream?

Consequence to check from B, after seeing the two ends are short. Give the left and right pieces of the c16 suffix independent phases, sampler, chart and direction, with B's relaxed rule on each. Even allow an intervening contiguous block of completely exempt glyphs. Use the maximum compatible prefix and suffix lengths over both scans, accounting for target reversal. Lower-bound the number of exempt glyphs as length minus these two maxima, clipped at zero. Independently enumerate every pair of cut boundaries under these necessary conditions and compare, including zero-length pieces. A positive bound rules out a single internal restart. If more than one, a single literal or damaged glyph with fresh starts on each side also fails. This is post hoc reasoning about B, with no new statistical claim or letter search.

### Follow-up G — how many internal restarts are necessary?

Fixed after F. With B's relaxed skip bound the language of admissible strings is closed under contiguous substrings, including prefixes and suffixes. Let P and Q be F's maxima. The central target for **every** panel is exactly the c16 suffix with its first P and last Q events removed. It is forced by the proof, with no choice of windows. Any three-piece explanation must have its middle piece contain this interval. More generally, if the minimum number of pieces covering the mandatory central target is m, then m+2 pieces suffice for the entire c16 suffix in this relaxation (take maximal end pieces). Conversely any cover of the suffix needs at least m+2 pieces because the first and last pieces must miss the central interval entirely. Pieces may reset the sampler, chart, phase and direction independently. None of these permissions is granted in the literal trial.

Run both B scanners with the same controls, bounds and finite menu on these nine central targets. A full path in any setting gives m=1 in the relaxation. With none, m≥2. If the new prefix and suffix maxima sum to at least the central length, m≤2 by trimming any overlap. Otherwise report only bounds. Give restart counts as pieces minus one. Check the reduction against unrestricted minimum-piece dynamic programming on all ternary words of lengths one to seven with two finite tapes 010212 and 212001, allowing at most two distinct labels per inclusive interval. For each panel check the arithmetic independently by enumerating cuts in the central target. This is a lower bound for real encoders, no claim of feasible plaintext or of an actual restart schedule.

## What was run

Run from the root with the installed Python 3.9.6, standard library only. Use `-B` throughout. No network, third-party packages, changes to the ledger, or staging. The cycle drivers build local C++17 binaries under `generated/work_W682/` with clang++ -O3 and keep compiler scratch there. Each scanner is single-threaded. Runtimes below are elapsed seconds per run. At most two CPU-heavy runs overlapped. Reproduction can run serially.

```sh
python3 -B scripts/work/W682/screen.py
python3 -B scripts/work/W682/bounds.py
python3 -B scripts/work/W682/cycle.py orbit
python3 -B scripts/work/W682/cycle.py reverse
python3 -B scripts/work/W682/read82.py
python3 -B scripts/work/W682/longer.py threads
python3 -B scripts/work/W682/longer.py support
python3 -B scripts/work/W682/filtered.py orbit
python3 -B scripts/work/W682/filtered.py reverse
python3 -B scripts/work/W682/review.py --breaks-only
python3 -B scripts/work/W682/middle.py orbit
python3 -B scripts/work/W682/middle.py reverse
python3 -B scripts/work/W682/review.py
```

* `screen.py` imports the existing W672 deck and constants. It runs `paths.py` against `scalar.py`, which uses modular exponentiation at each requested position, floating ratios and tracked card positions. The half-integer and integer cutoffs are at least 1/(2p) or 1/p away, well outside double rounding error. Shuffle check 0.0015 s, short tapes 12.879 s, planted controls 104.735 s, primary screen 2.228 s. See `results/work/W682/{shuffle,tiny,plants,screen,runtime}.json`. A primary case key lists start, shuffle draws, sampler, map through deck (boolean), rule, then width where applicable.
* A took 328.844 s including 13,122 tiny and 112 planted checks. See `bounds.json`. B's forward scan overlapped the tail of A.

## Results

### Primary

The independent checks obtain D9 state **1465118639**, D state **278659395** and both tails **50 80 36 76 63 34 27 77 33**. Both transcriptions agree on all 1,036 labels. Copying c0 leaves 1,027 events. Copying through c2 leaves 1,009.

The 96 numerical settings have just five different vectors of matched prefix lengths across the nine messages. Early failure explains this coincidence. Their rank tables can differ. Space placement doubles the named menu without changing reachability. Below, counts are panel searches, with the original start included in the matched length.

| Start and rule | Length 0 | 1 | 2 | 3 | 4 | 5 | Complete | UNKNOWN |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| c1, all three | 432 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| c3, eligible | 72 | 60 | 0 | 4 | 8 | 0 | 0 | 0 |
| c3, distinct | 66 | 66 | 0 | 3 | 8 | 1 | 0 | 0 |
| c3, raw | 72 | 60 | 0 | 4 | 8 | 0 | 0 | 0 |

All 864 root suffix counts are zero. No unique or ambiguous complete packet exists, so there is no primary text to read. The sole length five is W3, c3 through c7, D9 F through deck, distinct FI30. There were 1,232 reachable nodes including roots, 48 branch points, no merges, at most six nodes in one search and two simultaneous paths. Independent scalar replay of 35,124 individual rank trials agrees through every failed step.

**Controls.** 1,093 finite tapes, 137,718 candidate words, 383,643 inverse checks, no disagreements. Ambiguous inverses numbered 7,866 eligible, zero distinct and 9,288 raw. Twelve cap boundary checks passed. A constructed packet with 900 paths per panel and just one final cursor per panel returned the correct first 32 texts in both space orders.

For all 192 named plants, 1,728 panels and 170,208 characters, every planted text remained reachable, with no truncation. All 1,728 introduced doubles failed. The first panel per setting gave another 677,607 scalar rank trials. All original packets and 448 selected alternatives or singleton replays regenerated exactly. Per panel, eligible admitted 432 to 1,791,590,400 paths and raw 6,912 to 59,454,259,200. Distinct recovered the unique rank word in 576/576. These checks know the rule. They are neither blind recoveries nor a measure of how common ambiguity is on natural books.

### Follow-up A

Rank here means the one-based skip choice x+1. For c1 alone, the smallest possible one-based ranks over all maps, samplers and panels were **50 eligible, 35 distinct and 54 raw**. Thus the failure on 66 needs no downstream evidence. For whole panels the table shows the easiest individual panel, then the best common upper limit that works for all nine. A panel demanding more than 256 is counted separately and cannot lower the reported packet minimum.

| Start | Rule | Lowest panel requirement | Best nine-panel requirement | Panels >256 of 72 |
|---|---|---:|---:|---:|
| c1 | eligible | 154 | 172 | 9 |
| c1 | raw | 156 | 174 | 9 |
| c3 | eligible | 154 | 179 | 0 |
| c3 | raw | 156 | 180 | 0 |
| c16 | eligible | 132 | 178 | 6 |
| c16 | raw | 132 | 181 | 8 |

For an occurrence j after cursor i the minimum eligible rank is j−i minus the number of excluded occurrences in that interval. For raw subtract only the excluded run immediately before j, clipped to leave at least one. Both costs are nondecreasing across successive occurrences of the same target, since that target breaks the excluded run. Indexed tests and explicit graph traversal agree on the thresholds and replayed witnesses. The largest retained threshold or predecessor graph had 8,637 nodes. In the receipt 257 means strictly greater than 256, never an exact inferred rank.

Distinct consumes the first occurrence of the required output. A later one could not be new within the event. Rank is one plus the number of different other nonexcluded labels before it. Every one of the 216 panel trials needs a maximum rank between 77 and 82. The number of different forced ranks per panel ranges from 51 to 71 at c1 and c3, and 49 to 67 at c16. **All 24 packet unions cover 1..82.** Even an arbitrary sparse book of fixed rank choices needs 82 entries across the packet. This does not preclude more than one rank per letter.

### Follow-up B

**Zero of 180** panel conditions passed, including zero of the 54 using the original three forward charts and two samplers across all nine panels. No truncated case. No choice of initial warm-up, phase, panel reset or continuous cursor can repair this for the stated charts and rank bound. Any required c16 suffix would itself be a valid path starting at one of the tested draws.

| Sampler | Core states per scan | Max gap with ≤42 distinct | Forward depths | Reverse depths | Max block nodes | Forward / reverse seconds |
|---|---:|---:|---:|---:|---:|---:|
| F | 2,147,483,646 | 103 | 25–34 | 25–34 | 7,351 | 518.249 / 331.578 |
| R | 2,147,483,646 | 111 | 25–34 | 25–37 | 7,504 | 442.968 / 280.409 |

Depths include the first free draw. They measure opposite ends of each target, so only full-path existence needs to agree. All targets require 83–121 consecutive events. Each sampler has 90 different ordered raw target strings including the reversals. The identity chart after the two shuffle stops becomes a single condition once all phases are allowed.

* Coverage follows from 16807 having order p−1. `cycle.py` factors p−1 and checks modular powers for each distinct prime divisor. Both scans close at their starting state. Both sum the labels and their squares over every state and check the number of roots against the exact bucket sizes. A maximum gap check on the whole orbit proves 256 draws of overlap per remaining step sufficed, including across wraparound. Only block cores contribute roots.
* `orbit.cpp` uses blocks of 262,144 from S, integer draws and an expanding right endpoint with a histogram. Each layer intersects the union of possible intervals with positions of the next label. `reverse.cpp` uses blocks of 196,608 from 1, inverse multiplier 1407677000 and floating draws. It orders first occurrences by recency and intersects bitmaps. It reverses the targets as well, built independently from CSV. No phase is selected for decryption.
* Each implementation passed 13,122 short tapes/targets, 729 cyclic cases, eight exact boundary cases, four wrap positives and 96 planted directions before target use. A C++ library name collision in the replay was fixed before any replay ran. The scans ran concurrently. See `{orbit,reverse}{F,R}.json`.

### Follow-up C

The 48 bilingual alphabet controls passed. All 24 packets are different in full. I read all 216 strings, **23,424 characters**, after exact replay of all panels including metadata. No sustained Finnish or English. For example, E1 starts `i:pgF7cpå=ZKVkH:` at D9 R direct c1 and `QsöxAx,3EHÄW/v0Y` at D F through deck c3. For each sampler the two direct c1 starts have the same decoded suffix from c2 onward in all nine messages. They encounter 66 at the same absolute draw t=136, so changing only the start in this case changes only the first rank.

`read82.py` took 21.015 s. `read82.json` holds the alphabet and hashes. Redirect its standard output to `generated/work_W682/display.txt` to reproduce the 26,129-byte UTF-8 display, SHA-256 `4c72a35e27493cd5948e4b8077e9f9d211d5017cefd625b5a6faef53f6add1d9`. The many overlapping suffixes are dependent readings. Complete inversion is automatic with all 82 ranks when every label recurs.

### Follow-up D

E3 alone asks more than the proposed alphabets can supply, regardless of starting phase. The table counts first draws matching c16, separately for each chart. A state giving that label is necessary but need not itself be reachable from an earlier legal framing. Skipping that restriction only helps the hypothesis.

| Sampler | First endpoints per chart | Minimum support, direct | Through D9 | Through D | Largest wait | Max copies in 104 |
|---|---:|---:|---:|---:|---:|---:|
| F | 25,873,297 | 48 | 47 | 47 | 1,696 | 13 |
| R | 26,188,825 | 48 | 49 | 48 | 2,752 | 13 |

In the F case the minima are attained at 7, 3 and 2 endpoints respectively. For R the counts are 4, 32 and 4. All six minima exceed 30 even when charging nothing for c16. With an arbitrary but fixed rank per plaintext character, no sparse selection of 30 ranks can work under the distinct rule here.

Independently, **zero of six** conditions permitted the entire suffix with every gap free in 1..104. A longer gap leaves 104 draws before the emission, of which at least 91 differ from the excluded label. Eligible therefore needs one-based rank ≥92. Under raw, those nonexcluded draws must all be among the skipped draws, so the same bound holds. Any mixture of those two laws with maximum rank ≤91 is impossible here. Distinct is outside this last argument.

`longer.py` compares `support.cpp` (inverse PM traversal and suffix sets) to `threads.cpp` (forward PM traversal and per-label queues). Both first pass 516 finite periodic tests, the 104/105 boundary pair and 12 bilingual plants against direct enumeration. For each chart the backward pass records the targets in next-occurrence order. It drops the predecessor from the order, then unions the bit for the required next rank with the already computed set at the next hit. The forward pass queues each origin at its next required label. At that first hit the number of different labels from the preceding endpoint inclusive to the hit exclusive is the one-based rank. A bitmap of most recent occurrences counts them. Adjacent output labels always differ. A separate reachability check retains the nearest successful suffix or the latest successful prefix in the 104-draw window. Cycle overlap allows 4,096 draws per event. No paths capped.

The two implementations agree on every histogram bin, both maximum waits, both window multiplicities and all six gap decisions. See `{support,threads}{F,R}.json`. Backward F/R took 294.942/345.250 s, forward 465.128/485.979 s. D began after reading C. The two D programs overlapped each other.

### Follow-up E

**Zero of 80** complete E3 suffixes with the previous glyph removed before drawing. There are 40 different raw strings per sampler, or 30 up to complement. Cyclic directions pair off because replacing state s by p−s at every draw gives index 81−u for both samplers. That state sequence obeys the same recurrence. Neither integer bucket edges nor rounding ties interfere. This alias applies to all-phase reachability and need not hold at fixed resets.

| Sampler | Max gap | Forward depths | Reverse depths | Max block nodes | Forward / reverse seconds |
|---|---:|---:|---:|---:|---:|
| F(82) | 103 | 26–44 | 27–34 | 7,525 | 255.476 / 175.265 |
| R(82) | 102 | 26–32 | 25–35 | 7,643 | 253.535 / 175.221 |

`filtered.py` compiles B's scanners with `-DFILTERED` to change the two bucket counts. All 136,120 map and ordered-pair checks agreed, as did 160 bilingual plants with 72 adjacent raw-index equalities and B's controls. No caps. See `{orbit,reverse}82{F,R}.json`. A first receipt comparison mistakenly expected E to store B's order certificate. E checks it on execution. `review.py` now recomputes it and checks stored copies where present. No scan or verdict changed.

### Follow-up F

A single internal reset cannot cover even one panel's c16 suffix. The longest possible end pieces would require exempting **295 of 892** events over the nine panels if one contiguous block per panel were external. This is a lower bound with freely chosen pieces. One damaged or literal symbol cannot account for it. `breaks.json` includes the maximum lengths at both ends. Enumerating all pairs of cut boundaries agrees with the subtraction for every panel.

### Follow-up G

Even allowing a new stream phase, direction, sampler and chart for every piece, the relaxation needs **22 internal restarts** across the nine c16 suffixes. Five panels need two each. E2, E3, W3 and W4 each need three. The first three numeric columns below come from B and F. The next three refer only to the mandatory middle. A hit is an entire middle match under the relaxed condition, with neither phase nor spelling selected.

| Panel | Events | Best left | Best right | Middle length | Middle hits / 20 | Middle left / right | Minimum restarts |
|---|---:|---:|---:|---:|---:|---:|---:|
| E1 | 83 | 33 | 33 | 17 | 20 | 17 / 17 | 2 |
| W1 | 87 | 34 | 34 | 19 | 20 | 19 / 19 | 2 |
| E2 | 102 | 32 | 31 | 39 | 0 | 34 / 36 | 3 |
| W2 | 86 | 33 | 34 | 19 | 20 | 19 / 19 | 2 |
| E3 | 121 | 33 | 32 | 56 | 0 | 34 / 41 | 3 |
| W3 | 108 | 33 | 33 | 42 | 0 | 30 / 32 | 3 |
| E4 | 103 | 36 | 37 | 30 | 12 | 30 / 30 | 2 |
| W4 | 104 | 32 | 32 | 40 | 0 | 35 / 33 | 3 |
| E5 | 98 | 34 | 31 | 33 | 4 | 33 / 33 | 2 |

`middle.py` obtained 37/90 F and 39/90 R in both directions of verification. D9 and its inverse coincide on the E1 and W3 middle strings in each direction, giving 35/86 and 37/86 after exact deduplication. No further complements. Maximum block cost 7,466 nodes, no cap. Forward F/R took 467.327/512.248 s and reverse 267.683/369.150 s, including full seam coverage and with B's controls repeated before use. `review.py` checked the cut formula on all 3,279 short control words and enumerated the legal cuts for the real middle intervals. See `{orbit,reverse}Middle{F,R}.json` and `restarts.json`.

## Limits

This excludes the literal skip rules with the specified frames and charts. The phase and restart results apply only to their stated relaxations. In particular 22 is a lower bound for implementations with rank ≤41 obeying B within each piece. A relaxed piece can reuse a target inside a gap that a real distinct-rank step would already have consumed. No restart schedule, key, or plaintext follows from these hits. Changing the chart between events, processing words instead of characters, and consuming extra draws outside the skip can break the proof. A's thresholds above 256 remain unresolved beyond their lower bounds.

All reported target decisions completed without truncation. No fitted Eye key, blind recovery test, gate credit, or statistical claim. The shared openings and c0 were exposed. The independent replays check calculations on the same corpus. `review.json` records the inputs and coverage. The 26 results files total 311,964 bytes, largest 110,082. The repository staged check had no staged files. Sizes were checked directly on W682's outputs. No commit or push.

## Next

One changed mechanism worth separating from offsets would swap the emitted card with a slot chosen by one extra generator draw after each distinct-rank step. The raw indices would then change with the text. Allow about 30 minutes for the two fixed resets, bilingual plants and independent physical replay.

WORK_SUMMARY id=W682 verdict=NOTHING readable=no gate=none eye_data=yes minutes=63
