# W740 — Combine the pre-deal tables with a keyword and feedback (Codex worker 4, GPT-6, 2026-12-14 13:07:12–14:03:22 UTC)

## Result
None of the 427,520 keyword settings decoded a complete panel. The longest legal prefix on any panel was 13 characters.
Even with a free shift at each clock, every starting row failed by glyph c12 in all four column layouts.
From c82 onward, the glyphs also rule out **every fixed alphabet of up to 30 columns** for those 167 tables with synchronized shifts.
Forty settings preserve both proposed E1/W1 copies if we ignore the alphabet. None passes the alphabet test.
This rules out these uses of the recorded tables. It leaves the origin of the deal and other setups open.

## Test as fixed before running

[Batch 43 and W740](IDEA_QUEUE.md#w740--combine-the-pre-deal-tables-with-a-keyword-and-feedback) govern this Tier 1 screen. I checked AGENTS.md, the current brief, data conventions and targeted matches in notes/IDEAS.md and data/research-map.json for held labels, pre-deal, 234899046, Park–Miller, feedback, keyword and the referenced jobs. Earlier removal-sampled XGAK (IDEAS, October 10), [W681](WORK_W681.md) setup sampling and [W718](WORK_W718.md) feasibility do not check the body this way. [W720](WORK_W720.md) and the W731 queue entry use post-deal rows and previous letters. Here the row bank comes from known chronological **pre-deal** draws and the addressing inputs are indices. All nine panels and known repetitions have been studied. No held-out or statistical claim.

* Use only data/derived/{messages.json,trigrams.csv}, results/work/W671/deck.json, results/work/W718/{grid_check,simple,precision}.json, the two Batch 43 Kalevala texts, and helpers under scripts/work/W{671,709,718,721,722} as needed. Own only this note, scripts/work/W740/, results/work/W740/ and generated/work_W740/. Check engine order E1,W1,E2,W2,E3,W3,E4,W4,E5 and every base-5 CSV reconstruction. Check c1,c2 = 66,5 and the two 24/20 body triple prefixes. Rebuild W671 from S=234899046, p=2147483647, advance x=16807x mod p before R(n)=floor(((n−1)x+floor(p/2))/p). Exchange i with R(i+1) descending from 82. Check D9 after nine draws and D after 82, c0 in slots 74..82, states 1465118639, 278659395 and 1914101305 (D after R(1)). Treat this only as a control.
* Use exactly grid_check's 166 seed82 values with reverse hold h=(u+jv) mod 83 for reverse row j, and simple's final free chain. Match precision's settings and lengths. Advance the same generator, bin by floor(((82d+i)x+j'p)/(dp)) for grid [d,i,j']. Skip the row's hold and repeats, append the last unused eligible label after 81 distinct acceptances without advancing. Compare forward orders, lengths, endpoint S and deal to reverse-stream reconstruction with W718/precision.py and independently sorted first-arrival times. Replace each label by its ordinal among eligible labels sorted low to high. Take construction or reverse row order and rows all direct or all inverted.
* Reset each panel. Preserve fields before c1 or c3 verbatim. At payload clock t obtain y from fresh B=D9 or D by deleting the previous glyph (initially B[0] or 5 respectively), indexing from 0. Check by physical deletion and inverse positions. Set y=Q[r][z], z=C(x)+k[t] modulo 82, r=previous y or previous z. Literal r starts at 0. Use EN27/FI30 with space last, distinct in-alphabet keyword characters first then remaining characters in order, keyed rank j mapped to j or floor(82j/A). Use each of W709's eight uppercase KEYWORDS cyclically by Unicode code point mod 82, alone or plus one R(82) per event from each matching continuation, streams reset per panel. Count bare keyword once per deck. Read every complete literal panel. Only sustained English or Finnish under one shared setting with independent exact re-encryption of all nine including frames counts as a solution. Stop widening on credible text.
* Then allow **every** common starting row and arbitrary common k per clock. Invert row permutations recursively, cache shared paths and intersect z−C over active panels. Independently enumerate forward column images to check first failures. Separately test equality throughout E1/W1 c29..32 and c37..49 inclusive, even when alphabet feasibility fails earlier. Report unconditional feasibility, copy alone and conjunction. No fitted key, inferred plaintext, gate or signal from compatibility. A checked empty search excludes just these settings. A cap (25 CPU minutes per traversal) or failed check leaves affected claims UNKNOWN.
* Exhaust tiny programs by comparison to physical forward enumeration, including copy demands. Test supplied-key bilingual plants with literal and nonperiodic shifts, different holds, and a cross-panel-only clash. Use Python Random(740), NFC uppercase, replace outside A–Z (also ÅÄÖ in Finnish) by one space per run, trim. Require exact agreement. NOTHING for completed negative, UNCLEAR for unresolved or mixed outcomes. Give controls no gate credit.
Fixed before running at 2026-12-14 13:08:29 UTC.

<details>
<summary>Follow-up rules, each recorded before its test</summary>

### Follow-up 1 — Can a different alphabet rescue both copies?

Fixed after the first traversal counted 40 starting configurations with both runs equal before applying the alphabet condition. For these configurations only, allow **every** fixed subset of at most 30 columns in Z/82, arbitrary injective letter assignment to it and a different common rotation at each payload clock. This includes all EN27 and FI30 column layouts. For each clock form the set Z of distinct recovered z indices over active panels. Decide if translations of these sets can have a union of size at most 30. Fix one translate by global symmetry. Branch over translated sets, prune unions over the limit or with no remaining possible translate. Test by a second, differently ordered search, brute-force tiny universes and random planted sets including outside the standard columns. Record only counts and proofs, no fitted assignment. A verified empty search excludes all such fixed column alphabets conditional on both runs, for the same 167 witnesses only. Compatibility remains inconclusive. Apply 25 CPU minutes per traversal and keep every unfinished path UNKNOWN.
Fixed at 2026-12-14 13:14:26 UTC.

### Follow-up 2 — Remove the copy assumption and the named column layouts

Both searches excluded all 40 copy-compatible resets even with arbitrary fixed columns. Repeat this stronger decision for **all** 438,208 table, SD, feedback and initial-row configurations, with no copy assumption and arbitrary fixed code subset of size at most 30. Use the same exact translation-union proof, under 25 CPU minutes separately per algorithm. To avoid solving identical problems, start with late clocks c82..end when many initial histories have merged. Share conclusions only for identical required sets or a common obstructing subcollection. If any late set collection passes, restore all clocks for those cases before classifying. Check the two problem generators by direct row scanning versus inverse lookup. Check independent searches with finite exhaustive and full-size controls, including satisfiable cases requiring branching. No inferred text, alphabet or shifts reported. Keep any capped or unverified case UNKNOWN. Also tally distinct suffixes for planning the traversal, without treating this as evidence.
Fixed at 2026-12-14 13:16:10 UTC.

### Follow-up 3 — Can c0 select a different row, alphabet offset or keyword phase per panel?

Fixed while the unrestricted-column searches run. Keep each of the 668 banks, B, SD, and the original column shapes. Relax the reset to any row **independently** per panel. Also allow each panel its own choice of y or z feedback, a constant unknown offset to all its z codes and an integer delay on the common unrestricted shift sequence. This covers phase differences within the keyword or stream when the whole k sequence is shifted. Use c3 as the local origin, which also relaxes c1 by forgetting its first two events and allowing arbitrary rows at c3. Delay span is unchanged for a common frame. No copy demands.

For each ordered pair i then j and integer separation d ≥ 0, the aligned differences z_i[t+d]−z_j[t] must all fit one translate of C−C. Find the **least** such d with the independent reset and feedback options, allowing disjoint intervals. Compact FI30 contains compact EN27. Test FI30 compact and both spread sets. Independently check the same minima by circular gaps after transforming the difference sets to intervals, changing grouping and order. The sum of adjacent minima in any launch order bounds its span below. Minimize this sum over every order by subset DP versus direct permutations or a separate route. Also check the weaker bound taking each pair's best bank first. Test tiny brute force and planted shifts with different delays, offsets and starts. A verified lower bound exceeding 136 rules out all these phase choices within the longest payload, including every period up to 137. A smaller bound or a feasible pair is inconclusive. Record only counts and bounds. Same 25 CPU minutes per traversal, any mismatch or cap UNKNOWN.
Fixed at 2026-12-14 13:21:13 UTC.

### Follow-up 4 — Can the same keyword also turn the feedback row?

The original independent clock shifts change the input column only. Keep the 167 banks and test their nearest position-dependent feedback variants. In addition to z=C(j)+k[t], choose the row after the initial event by **previous y or z plus or minus k[t] or k[t−1]** throughout, eight laws. Also try the previous keyed rank j directly. The minus-previous-shift z rule is the previous unshifted code column. The rank rule aliases it for compact columns. Use the three maximal column shapes from Follow-up 3 and the two additional spread rank cases, 26 laws with shapes per bank and deck. A common unrestricted initial row at c3 independent of k[0] includes c1 (all histories still agree after c2). No per-panel offsets or copy conditions here.

Decide existence of *any* shared k path by propagating reachable tuples of row indices or feedback bases across active panels and merging identical ones. Independently enumerate forward images of every column and shift and replay the retained transitions in a different traversal. Use tiny exhaustive, feedback-specific bilingual plants and cross-panel failures. Compare first empty layers. A verified empty layer rules out the entire shift sequence family for that case. No fitted keys, solutions or text drawn from compatibility. Cut off at 2 million distinct states in a layer per setting or 25 CPU minutes per implementation. Keep unfinished cases UNKNOWN.
Fixed at 2026-12-14 13:25:52 UTC.

### Follow-up 5 — How tight is the phase obstruction?

Follow-up 3 minimized sums of separately attainable pair gaps. The same panel must participate consistently in two neighboring overlaps, and a periodic key also wraps around. Stay with its c3 independent-reset and offset relaxation. Compute the best circular lower bound by adding the last-to-first gap and minimizing over all orders in each bank/deck. For linear launches seek the **exact smallest feasible span** over all banks and decks in each of the three shapes. Use each directed gap as a lower bound. Refine in increasing candidate span, enforcing a common trace per panel. If only consecutive intervals overlap, compose the allowed binary relations along that path. The existence of suitable offset differences then suffices since the path has no cycle. If non-neighbors can overlap, use the path as a necessary condition only, and require an independent full feasibility check or a matching upper bound avoiding these overlaps. Do not equate compatible pairs with a feasible cycle.

Check lower bounds by independent order optimization. Check positive decisions by direct column-set intersection using counts only. Exhaust small cases and compare independently computed endpoint minima or brackets. Use no key or text output. Same 25 CPU minutes per traversal, leave any gap between proved bounds unresolved. This refines an alphabet-feasibility bound under desynchronization only.
Fixed at 2026-12-14 13:43:21 UTC.

### Follow-up 6 — Does the offset close around a periodic key?

After the linear endpoints met, the circular bounds still ignored consistency of the entering and leaving trace, as well as closure of the additive offsets. In the same c3 relaxation, minimize the period of one repeating shift stream, with arbitrary phase per panel. Use a simple cycle on panels with one consistent outgoing trace class per panel. Impose that all nine adjacent offset differences sum to zero modulo 82. First minimize total gap ignoring offset closure. Test actual closure at the optimum and, if necessary, in increasing length up to ten more ticks. Track sets of possible sums only. For lower bounds permit non-neighbor overlaps without checking them. For upper bounds require no such overlaps and verify pair shifts by forward column trials, including the wrap. All candidate periods exceed the maximum panel length by Follow-up 5. Compare different orders of traversal and direct modular sums versus bit rotations. Check small cycles. Report the exact threshold only when bounds meet. Otherwise keep a bracket or UNKNOWN. Same per-traversal caps and decision-only outputs.
Fixed at 2026-12-14 13:45:56 UTC.

### Follow-up 7 — Do the rows belong to the skipped labels?

The pre-deal witnesses also suggest a different indexing convention. All 164 nonconstant arithmetic schedules hold 82 different labels. In addition to construction order for all 167, sort those 164 banks by held label, skipping the one absent label. Number the entries of each row either by the original sorted eligible set or cyclically starting just after its hold. Apply the numbering before optionally inverting every row. Use c3 with every initial physical row allowed, subsuming c1 as in Follow-up 4. After the first event let the previous y or z select physical row (a × previous + b) mod 82, **all** a,b ∈ 0..81 including degenerate strides. Reverse order is already included by negating a and replacing b by 81−b. Keep arbitrary common column shifts and the three maximal column shapes. No copy condition, panel phases or other variations in this test.

Use exactly the same 167 chronological witnesses. Independently reconstruct the address and column maps, invert the traces, check the per-clock alphabet constraint by shift intersection versus transformed circular span, and compare first failures. Check tiny and full-size examples, including arbitrary nonunit strides. Count aliases separately from nominal settings. A verified empty result applies only to these addressings of these witnesses. Same decision-only outputs and 25 CPU minutes per implementation. Unfinished rows stay UNKNOWN.
Fixed at 2026-12-14 13:48:04 UTC.

### Follow-up 8 — Shift the keyword and generator separately

The length bounds move the **whole** common digit stream in each panel. That leaves open a header picking separate phases of its two parts. Keep the 668 original oriented banks, both decks, the three maximal column shapes and the c3 relaxation. Use the same arbitrary panel-specific initial row, feedback choice and additive offset as in Follow-up 3. First test just E3, the longest panel, for every cyclic start of each of the eight keywords crossed with no generator or each matching continuation after 0..82 skipped events for c3, extended to 84 skips to include the first two discarded events of c1. A panel must admit one constant offset after subtracting the specified streams.

Second, test E3/W3 at their aligned clocks for one arbitrary common shift sequence plus **one** independently phased component. Either take every pair of phases of the same keyword or every pair of skips 0..84 of a shared matching continuation. This absorbs any other synchronized component. Allow separate panel offsets. After subtracting the specified difference require the residuals to fit one translate of C−C. For tractability, group the trace options by their last common section and restore earlier events on any survivor. Check by a second suffix partition and independent circular-interval calculations. Test planted passes and conflicts, including unequal skips. These are decision-only necessary tests. A verified zero suffices to rule out the corresponding nine-panel program. A pair pass does not imply packet feasibility. Same per-traversal caps and reporting rules.
Fixed at 2026-12-14 13:52:08 UTC.

### Follow-up 9 — Could the table directions change during a panel?

Follow-up 7 kept the row indexing convention fixed. For the last test use the 331 witness/order pairs from that test and its two numberings, with fixed B. At **every** clock independently allow both row orders (forward or reverse of the chosen list), direct or inverse entries, either previous y or previous z, any common k, and any of the three maximal column shapes. These switches are common across active panels. Take a free common physical initial row at c3 as before. No arbitrary affine stride, phase offsets or copy requirements. This covers keyword-directed switching and alternating feedback under these choices.

Propagate all previous-z tuples. At each nonempty layer the observed previous-y tuple supplies one extra possible incoming tuple regardless of the previous z history. Require agreement of the first empty clock and reachable state counts by a separate forward-column replay. Test exhaustive tiny switch sequences and unequal-length bilingual plants with actual switches. A verified empty layer rules out all switching schedules in scope. Cap at 2 million distinct states per layer per cell or 25 CPU minutes per implementation. Leave incomplete cases UNKNOWN. No fit or plaintext output.
Fixed at 2026-12-14 13:55:40 UTC.

### Independent check of the primary answer

For a compact end-to-end replay, read only the CSV, the W718 precision rows and the free hold list for inputs. Use neither the packed tables nor the SD helper. Rebuild the generator and normalize the rows. Check the same primary decision and copies by circular spans and compare the individual and joint copy and alphabet first-failure histograms with the existing result. This checks the same fixed rule without relying on the larger suite.
Check specified at 2026-12-14 13:59:22 UTC.

</details>

## What was run

Run from the repository root with Python 3.9.6, the standard library, assertions enabled, and Apple clang++ 21.0.0 (C++17, -O3, 128-bit unsigned integers). [Scripts](../../scripts/work/W740/) and [compact receipts](../../results/work/W740/) are local. The Python helpers use W718's deal, physical sampler and precision.build, W709's keyword tuple and only the SD helper from W721. Run `sh scripts/work/W740/run.sh` to regenerate the tests. The native tests need the local, regenerated binary packet of lengths, four SD index arrays and 167 row banks. The packet carries no language guesses. Two heavy processes maximum. CPU figures below exclude compilation and waiting.

| Check | CPU seconds |
|---|---:|
| One complete construction and audit of the witnesses | 6.04 |
| Tiny two- and three-panel tests | 1.10 + 6.54 |
| Physical known-key controls | 16.30 |
| Literal settings with forward check | 18.42 |
| All resets, then replay including a repeated first traversal | 14.90 + 69.96 |
| Copy-only extraction including reconstruction | 12.68 |
| Follow-up 1, two union searches | 0.78 + 0.61 |

For the short check, run `python3 -B scripts/work/W740/replay.py`. The [standalone replay](../../scripts/work/W740/replay.py) independently performed swap-pop, SD deletion, chronological bin selection and a largest-gap test on the projected circle. It matched all 56 histograms (four alphabets and three copy checks in eight cells) in 27.35 CPU seconds. The CSV and two W718 receipts supply its inputs. It uses the saved decision only for comparison.

The Python drivers rebuild the tables when needed. The standalone audit time is representative of each rebuild. The two union algorithms were first tried on the 40 cases in 1.48 and 1.17 CPU seconds. The table gives their final versions after changing search order and pruning for the larger test. Both versions agreed. Later runtimes are with the results below. [Verification](../../results/work/W740/verification.json) gives regeneration instructions and byte lengths and SHA-256 digests of the local inputs and comparison files. A clean rebuild of all 12 generated data and control inputs matched those hashes. The two pairs of independent comparison files also matched byte for byte. Checks passed on all 39 JSON files, 212,921 bytes total, largest 161,519 bytes.

## Results

### Reconstruction

All 1,036 reconstructed glyphs agree. After c0 the shared body prefixes have lengths 24 glyphs for E1/W1/E2 and 20 for E4/W4/E5. All c1,c2 are 66,5. The nine dealt labels in order are 50,80,36,76,63,34,27,77,33. All 82 draws and the full W671 receipt agree. The singleton leaves D unchanged. All 167 predecessors give the required S and subsequent deal. These are input checks.

There were **4,650,655** setup draws across the 167 witnesses with multiplicities. Row lengths ranged from 203 to 720. Working back from S, the state at lag k is S × 16807^(−k) mod p. Build that stream backwards but consume each witness from its earliest draw. In a separate check, sort eligible labels by decreasing largest lag before the next row boundary, looking at most 4,096 draws ahead in chronological order. The 81st first arrival determines the cutoff. The one remaining eligible label goes last even if it never appears in the lookahead. Both the exact lengths and orders agree with forward simulation, including all free-chain predecessor boundaries. The [audit](../../results/work/W740/audit.json) records every row length and table digest. Of 13,694 normalized rows, 9,152 are distinct. All 167 whole banks and all 668 oriented banks are distinct. Removing h sends label a to a−1 if a>h, otherwise a. Likewise SD subtracts one from a glyph's original deck position exactly when the deleted position is lower.

### Literal menu

There are five deck/shift choices. D9 has bare keyword or its continued stream added. D has bare keyword or either continued stream added. The bare D case is counted once. Thus 668 banks × 2 feedback choices × 2 frames × 5 × 8 keywords × 4 alphabets/layouts = **427,520 settings**, 3,847,680 panel trials. Within each deck and frame the keyed column schedules were distinct. The keyword code points stay intact even when English omits a character from the keyed alphabet.

| First invalid payload clock t across the nine | 0 | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|---:|
| Settings | 323,106 | 74,100 | 26,242 | 3,548 | 490 | 34 |

No complete panel, hence no complete text to read. Four individual trials reached 13 legal characters, the longest. Every admitted prefix was forwarded through the physical deck and every first impossible event checked against all keyed letters. [Literal counts](../../results/work/W740/literal.json) are by deck, frame, continuation and column rule. The input fields remain verbatim throughout.

### Unrestricted shared key

For fixed Q, start and feedback, each z is unique by inversion of the selected row. The next row follows from the observed y or that z alone. At a clock with active set I, the allowed shifts are exactly

    K = intersection over i in I of { (z_i − c) mod 82 : c in C }.

Necessity follows by subtraction. For sufficiency choose any member of each nonempty K. Each z minus this shift indexes one letter, since the column map is injective. Feeding the letter back through Q restores y and SD restores the wire. The choices at other clocks cannot alter these rows. This proves alphabet feasibility only. Keyword ordering just renames the letters. Aligned copy additionally requires identical z on the requested clocks and that is sufficient for letter equality under any common legal shift.

The [decision](../../results/work/W740/decision.json) counted 668 × 2 decks × 2 frames × 2 feedback choices × 82 initial rows = 438,208 configurations. Each row below has 54,776 configurations. Four column shapes give 1,752,832 tests. The latest failures are **absolute c indices**, each the first clock with an empty shift intersection. The final three columns omit alphabet feasibility.

| B | Start | Previous | EN | EN spread | FI | FI spread | c29..32 equal | c37..49 equal | Both |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| D9 | c1 | y | 8 | 9 | 8 | 8 | 492 | 82 | 0 |
| D9 | c1 | z | 10 | 10 | 11 | 10 | 1,146 | 1,368 | 11 |
| D9 | c3 | y | 9 | 9 | 9 | 8 | 492 | 82 | 0 |
| D9 | c3 | z | 11 | 10 | 11 | 11 | 1,140 | 1,383 | 9 |
| D | c1 | y | 8 | 8 | 9 | 9 | 246 | 492 | 0 |
| D | c1 | z | 11 | 10 | 11 | 10 | 1,524 | 1,105 | 12 |
| D | c3 | y | 8 | 8 | 9 | 9 | 246 | 492 | 0 |
| D | c3 | z | 11 | 10 | 11 | 12 | 1,627 | 1,152 | 8 |

**Zero** unrestricted survivors, with or without the copies. All first failures lie between c3 and c12. Just one shape/configuration reaches c12. Over the configurations, 6,913 pass the first copy and 6,156 the second. With the alphabet requirement removed, 431,295 miss at c29 and another 6,873 at c37, leaving 40. SD y agrees in each return from its first symbol in both decks. Once z agrees there, either feedback stays synchronized for the rest of that run. Thus the 17 equalities here act like two return checks. They do not provide 17 independent observations.

The merged traversal used 5,650,602 row-tuple visits. For y feedback the initial row matters only at t=0. At c1 even this event is shared, so the unrestricted test has 82 reset aliases per bank. For z feedback histories merge when their current z tuples match. Counting distinct first-failure vectors within each bank, deck, frame and mode gives 131,801. Equal failure vectors need not indicate identical paths. [Independent replay](../../results/work/W740/independent.json) used no tuple merging. It enumerated each forward shift and column, permuted the possible outputs by the actual row, and stepped each reset by linear row search. Every first failure and copy outcome agreed.

### Controls

The [finite checks](../../results/work/W740/controls.json) include 21,824 words on four bins with all holds, embedding the small sampler by 79 fixed leading arrivals. Exactly 1,368 finish on the last supplied draw. For all 216 three-row permutation tables, both feedback rules, three resets and columns {0,1} or {0,2}, compare every two-clock input against every forward reachable wire. All 209,952 two-panel cases fit, as two size-two subsets of three always intersect. With three panels, 1,143,072 of 1,889,568 fit. Requiring the first two panels to copy throughout leaves 23,328 and 209,952 respectively. No discrepancies.

The bilingual controls used the constant holds 22 and 82, the arithmetic (21,1) and the free chain. They exercised all four row variants, both decks, all shift sources, both starts, both feedback choices, all four column rules, unequal lengths and both copied runs. All 1,280 literal and 1,280 nonperiodic supplied-key packets inverted and re-encrypted exactly over 2,606,080 events. In each of 128 additional controls the two panels separately admitted shifts, but their required z difference lay outside C−C, so no shared shift existed.

### Follow-up 1 — The 40 copy cases

The 40 resets give 33 distinct sequences of clock sets, 14 distinct from c82 onward. **None** fits any fixed set of 30 columns over all nine panels, even with arbitrary shared shifts. This includes smaller alphabets by extension.

To see why the search is exact, call the set of occupied z at clock t by the name Z(t). A fixed alphabet C works iff for every t there is a translate of Z(t) contained in C. Equivalently, some choice of one translate per t has union size at most 30. A simultaneous translation can place the first chosen set at offset zero. Once a set is covered, requiring extra columns for it would never help. The search must only reject a branch when it exhausts all translations, exceeds capacity, or proves that a remaining constraint cannot fit.

* [Direct unions](../../results/work/W740/join_data.json) visited 15,437,586 nodes. Enumerate distinct rotations of each 82-bit set and OR each into the current union. With up to two free slots, binary counters in parallel over all 82 starts test whether every rotation has too many missing elements.
* [Possible starts](../../results/work/W740/origins_data.json) visited 13,831,223 nodes. Reverse the input order before sorting by cardinality and choose a constrained uncovered set dynamically. Bit d in R(m) means that translating by d leaves at most m holes so far. For each new element compute H, the starts that put it inside the current union. Replace R(m) by (R(m) AND H) OR R(m−1), updating downward with R(−1) empty. Start each nonnegative layer full. A nonempty R(0) means the set can be skipped. Otherwise branch on the layer for the remaining capacity.

Both searches first try large sets and break some ties by small pairwise overlaps. This ordering never discards a rotation. Both agreed with explicit subset enumeration on all 292,332 triples with repetition of nonempty subsets of cycles of size 3..6 across all positive capacities, 134,066 feasible. Each accepted 32 full-size positives with the entire code shape supplied as one set, then 32 more with only sampled subsets and branching required. The latter used 55 clocks of at most nine positions.

### Follow-up 2 — Any fixed set of up to 30 columns

**All 438,208 configurations fail on c82 through the end alone.** There were 51,678 distinct sequences of late clock sets. The grouping key includes all 55 sets in order, shrinking to one active panel. No prefix inference is needed. The two path calculations checked every event by inverse lookup and by scanning each forward row. They shared suffix decisions only where all the sets agreed.

| Enumeration | Distinct suffixes checked | Feasible | Nodes | CPU s |
|---|---:|---:|---:|---:|
| [Direct unions](../../results/work/W740/join_full.json) | 51,678 | 0 | 21,448,371,897 | 1,170.79 |
| [Possible starts](../../results/work/W740/origins_full.json) | 51,678 | 0 | 19,628,929,078 | 1,223.84 |

There is a separate contradiction well beyond the openings. The hypothesis cannot be rescued by choosing a different fixed alphabet of 27 or 30 positions, arbitrary letter names, an unknown keyword or an aperiodic common shift. This does not require the two copies. It still assumes the original row indexing and feedback, in particular one common start.

### A two-panel obstruction

For the three standard shapes, **any two panels suffice if their clocks are aligned**. Even letting each panel choose its initial row, feedback source and constant offset separately, the smallest feasible separation over all ordered pairs, banks and decks was 36 clocks for compact FI30, 52 for spread EN27 and 39 for spread FI30. Compact EN27 is a subset of compact FI30. These minima come from the [directed gap counts](../../results/work/W740/delay_gap.json) below. This two-panel conclusion uses the named shapes. The arbitrary-alphabet result above uses all nine panels.

<details>
<summary>Further results for phases, coupled feedback, held-label addressing and switching (Follow-ups 3–9)</summary>

### Follow-ups 3, 5 and 6 — Different phases per panel

Allow a different initial row, feedback source, constant offset and time origin per panel. Let i start d clocks before j. On their overlap, every z_i(t+d)−z_j(t) must be in **one** translate of C−C. Conversely, for a pair that offset is sufficient. Each clock then has a nonempty intersection of the two allowed shift sets. In the compact case it suffices to test FI30, which contains EN27. For spread EN27, multiplying by 55 modulo 82 turns 3j into j. For spread FI30, multiplying by 15 modulo 41 turns floor(41j/15) into −(41j mod 15). Both lifts of every residue occur, since adding 15 to j adds 41 to the code. So the three projected difference sets are intervals of 59/82, 53/82 and 29/41 positions. The replay verifies these identities on every residue.

For each of 1,336 bank/deck pairs there are 72 directed panel pairs. Each panel has 164 nominal reset/feedback options. [Reachable rows](../../results/work/W740/delay_graph.json) form a graph merging equal states, traversed backward while intersecting offset masks. The [second check](../../results/work/W740/delay_gap.json) simulates all options, sorts whole traces by reversed digits and tests for a long enough empty gap on the projected circle. Both tried 8,849,778 directed lags with shapes tested together, allowing nonoverlap. The 288,576 minima agreed. CPU times were 16.50 and 37.43 seconds. Three tiny shapes × 442,368 pair/lag checks over 576 four-row tables agreed with literal forward trials. All 256 full-size offset and delay plants passed.

For any launch order, add its eight consecutive lower bounds. Minimize over all orders, using subset DP and direct permutation enumeration. A periodic key also has to pay the wrap gap from last to first. This gives bounds before requiring a single panel to use the same trace on both of its edges.

| Shape | Linear bound picking each edge's best bank | Linear bound with bank shared | Exact span | Wrap bound | Consistent traces before offset closure | Exact period |
|---|---:|---:|---:|---:|---:|---:|
| Compact FI30 | 399 | 544 | **573** | 631 | 678 | **680** |
| Spread EN27 | 530 | 632 | **653** | 739 | 756 | **758** |
| Spread FI30 | 429 | 567 | **586** | 663 | 702 | **702** |

These exact minima are over the relaxed c3 model for each listed shape, including bank/deck selection. The compact FI30 entries give **lower bounds** for compact EN27. They apply as lower bounds to c1 because the first two events can be forgotten and their resulting rows admitted freely at c3. Even the shortest linear minimum is over four times the longest payload. The shortest feasible period requires a freely chosen repeating shift stream. Nothing establishes that any keyword, generator or readable text realizes it.

For the refinement, group a panel's traces by their suffix starting at its smallest outgoing pair gap. Every member behaves identically on every possible outgoing overlap. For an incoming edge retain the entire set of traces in the receiving class. Thus the incoming edge can select a member without invalidating the outgoing edge. Optimize by visited panel subset, current panel and class. Independently enumerate orders and propagate costs from the other end with a finer partition starting seven events earlier. Skip a bank only when its proved lower bound cannot improve a verified upper bound. Only 50, 52 and 10 bank/deck pairs needed refinement for the linear calculation. All 8,192 small order optimizations agreed with brute force.

For lower bounds it is safe to ignore non-neighbor overlaps. For upper bounds require each i→j gap plus **every** possible next j→k minimum (k distinct from i,j) to reach the length of i. This prevents triple and longer overlaps. Only two bank/deck cells even allowed a violation, both compact, each by two clocks. On a path, any chosen neighboring offset differences extend by addition to panel offsets. On a cycle they must sum to zero. Track possible sums modulo 82 over all admissible gap choices at a candidate period. Recheck using direct sums and forward shifted columns. Of 29,791 small modular triangles, 20,488 close by both computations and brute force. The sufficient and necessary bounds met in all six cases. The optimum period exceeded the trace-only bound by two clocks for compact FI and spread EN. No letter or offset assignments were saved.

[Linear DP](../../results/work/W740/span_subset.json) and [permutation check](../../results/work/W740/span_orders.json) took 0.40 and 1.63 CPU seconds. [Periodic masks](../../results/work/W740/period_masks.json) and [direct sums](../../results/work/W740/period_direct.json) took 2.31 and 8.08 CPU seconds. These follow-ups reuse the directed minima, so they are consequences of the same observations.

### Follow-up 4 — Feedback turned by the key

All 34,736 settings failed. For the previous digit store the actual next row for each active panel. For the current digit store the previous index before adding the next signed digit. For rank feedback store j. Every step intersects the allowed digit sets. Each surviving digit determines the next tuple. Deleting ended panels and merging identical tuples loses no continuation because these variables are the entire memory.

| Row selection after reset | Latest first empty c, compact | EN spread | FI spread |
|---|---:|---:|---:|
| Previous y + previous k | 21 | 17 | 21 |
| Previous z + previous k | 24 | 21 | 24 |
| Previous y − previous k | 21 | 16 | 21 |
| Previous z − previous k | 23 | 19 | 23 |
| Previous y + current k | 15 | 15 | 16 |
| Previous z + current k | 24 | 21 | 23 |
| Previous y − current k | 18 | 15 | 16 |
| Previous z − current k | 23 | 21 | 25 |
| Previous j | same as z − previous k | 19 | 25 |

The [sorted frontiers](../../results/work/W740/coupled_reach.json) and [forward-table depth-first replay](../../results/work/W740/coupled_walk.json) both visited 286,102,469 states with peak layer 23,732. The first failures, visits and peak sizes matched per setting, in 52.86 and 54.70 CPU seconds. All 157,464 tiny decisions agreed with exhaustive encryption (150,408 feasible). All 144 full bilingual control packets passed.

### Follow-up 7 — Affine addressing

[All 8,760,134,784 decisions failed](../../results/work/W740/address_run.json). The menu was (167 chronological + 164 held-label orders) × 2 label numberings × 2 inversion choices × 2 decks × 6,724 stride/origin pairs × 82 initial rows × 2 feedback rules × 3 shapes. For held label h, the cyclic number of an entry with sorted ordinal v is (v−h) mod 82. The second construction checked this against unskipping h and counting from h+1 on 83 labels.

| Previous index | Latest first empty c, compact | EN spread | FI spread |
|---|---:|---:|---:|
| y | 14 | 13 | 14 |
| z | 15 | 13 | 15 |

The [alias calculation](../../results/work/W740/address_input.json) found 1,322 distinct ordered banks among 1,324. A stride hits 82, 41, 2 or 1 rows. For image sizes 82 and 41, canonicalize the whole bank or each parity subsequence under all invertible affine reorderings. For size 2 use unordered pairs at distance 41, for size 1 individual rows. Each bank has distinct rows, giving respectively 3,280, 1,640, 2 and 1 functions per class. This yields 8,710,744 different lists of rows indexed by the feedback value. Taking the union of possible reset rows for each list gives 715,753,872 list/reset combinations. Counting the two feedback sources once for constant lists, then the two decks and three shapes, gives 8,562,352,872 settings after these aliases. More can agree on one wire.

One traversal intersected shifts over distinct histories and cached the y continuation. The other scanned the forward rows for every panel. In the projected coordinates of Follow-up 3 the alphabet itself is a short arc of 30, 27 or 15 points. Take signed distances from one observed point. The points fit iff the range is smaller than the arc size, since that size is at most half the circle. First failures agreed individually, 52.11 and 266.32 CPU seconds, plus 7.37 for inputs. Exhaustive tiny checks agreed in 196,608 decisions, 57,344 feasible. All 312 full-size plants passed, spanning all four image sizes. In the receipt, group coordinates are held-order flag, cyclic flag, z-feedback flag, stride image index (82,41,2,1) and shape (compact, EN spread, FI spread).

### Follow-up 8 — Separate phases

There are 88 keyword phases, 1,322 same-key ordered phase pairs, 85 skip choices per stream, and 7,225 ordered skip pairs. The D singleton shifts the same generator by one event. Counted separately, those streams therefore overlap heavily. The [first pass](../../results/work/W740/split_offsets.json) and [second pass](../../results/work/W740/split_intervals.json) subtracted the component schedules and tested constant offsets by direct intersection versus circular gaps. Both failed on the suffix alone, from c41 and c50 respectively. These starts deliberately group different numbers of histories. No full restoration was needed.

| Necessary test | Distinct component sequences D9 / D | Nominal configurations before the three shapes | Possible |
|---|---:|---:|---:|
| E3, both components separately phased | 7,568 / 7,656 | 2,477,628,032 | 0 |
| E3/W3, phased keyword plus arbitrary synchronized part | 1,235 / 1,235 | 47,503,500,032 | 0 |
| E3/W3, phased generator plus arbitrary synchronized part | 7,141 / 7,309 | 389,424,494,400 | 0 |

Counts include 164 trace options per participating panel. The paired sequence is the component **difference**. All 768 planted residual tests and 768 full-residue contradictions agreed. Times were 19.57 and 28.96 CPU seconds. The paired tests shift one component only, with the other common and arbitrary. They do not address two unrelated unknown streams.

### Follow-up 9 — Switching rules

[All 1,324 cells failed](../../results/work/W740/switch_run.json). First empty c23, c24, c25, c26 and c27 occurred 95, 681, 506, 40 and 2 times. The maximum frontier contained 9,395 states. Starting from all 82 common rows, every reachable z tuple can supply the next row tuple directly. Whenever a path exists, y feedback also makes the observed y tuple available. For each of these inputs test all four table directions and retain a successor if any shape has a legal common shift.

Signed diameters with sorted tuples and forward columns with hashed tuples gave identical layer sizes and failures in 29.65 CPU seconds together. The former tried 265,491,700 transitions, the latter 265,490,788 because it deduplicates y against z before the step. Both passed 157,464 exhaustive small cases (116,952 feasible) and accepted all 128 bilingual supplied-program plants.

</details>

## Limits

These are deterministic tests of the 167 recorded constructions under SD, with frames left intact. No generator provenance follows from the deal. The later tests relax different assumptions separately. Their negatives cannot be combined into a claim about simultaneously changing all assumptions. For example, the arbitrary-column proof holds the original addressing fixed, while the switching and affine extensions use specified column shapes. Other predecessors or samplers, unrelated row assignments, different deck mechanics and homophonic encoders remain open. No search hit its cap. No fitted Eye key, plaintext inference, recovery gate, statistical claim or cipher signal.

One implementation correction affected the phase-control setup. A helper path left on Python's import list initially selected W709's public synthetic controls instead of the local module. That driver read its public W672 homophone-book receipt in addition to the stated controls. I stopped my own run before the driver's write, removed the extra import paths after loading the helpers, checked W709 was unchanged and reran the W740 controls. No result from the interrupted run was used.

## Next

The arbitrary-shift test already covers every synchronous keyword period. Both phase optimizations reached matching lower and upper bounds, so there is no remaining search within those tests. If an independent source identifies a different mapping of these tables to rows, the unrestricted shift and copy checks could screen that mapping in about 2–5 minutes.

WORK_SUMMARY id=W740 verdict=NOTHING readable=no gate=none eye_data=yes minutes=56
