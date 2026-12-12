# W532 — Screen complete verse under vowel-driven alphabet changes (Codex worker, GPT-6, 2026-12-12T09:55:49Z–2026-12-12T10:30:49Z UTC)

## Result

No full panel matched any of the 220,993,896 complete verse placements, including the consonant and every-letter controls.
Even arbitrary switching among nine alphabets fails on E3 alone. Every E3 placement needs at least ten states in English and eleven in Finnish.
Allowing one inserted, deleted or changed letter still gave no full match under the original clocks.
Longer clocks and line resets admit matches readily on shuffled panels too. This excludes the specified short-clock readings of two editions and gives no decipherment.

## Test as fixed before running

Frozen 2026-12-12T09:57:23Z. Batch 26 conditional crib screen. No key completion, alphabet estimation, Eye decoding or gate. All nine panels have been studied previously. This is a finite compatibility question, not held-out validation.

- Reconcile `data/derived/messages.json` with `scripts/corpus.py` triangles, a separate row extraction and `data/derived/trigrams.csv`. In E1 W1 E2 W2 E3 W3 E4 W4 E5 order drop raw index 0, retain body head 66 outside the payload, then compare the remaining 97,101,116,100,135,122,117,118,112 cells. Use ascending body ranks. All placement offsets and contradiction indices are zero-based in the normalized runo and payload respectively. Runos are numbered 1–50.
- Use the two K manifest texts (PG5186 EN, PG7000 FI), verse only, NFC uppercase alphabetic characters, no breaks except between runos. Remove English titles, interposed BOOK II and ending matter. Cross-check via separate line parser. Try **every** start admitting the entire payload, including either edge, without word constraints.
- In each panel start at zero. Compare in the current residue, then advance by one if the current letter belongs to V = AEIOUYÄÖ, C = its complement, or A = all letters. Try m = 2,…,9. A constant phase shift merely renames residues. Require letter equality iff glyph equality for every pair in the same residue. Ignore all cross-state and cross-panel constraints. Scan by streaming pairs, independently replay via prefix counts and canonical first occurrences. Persist the first contradictory (j,i) in increasing later then earlier index per failed placement in ignored bulk with compact hashes. Count all hits, report longest surviving prefix for every cell.
- Score the maximum number of panels with a complete placement under one of 2 × 3 × 8 = 48 common settings. If nine, also check pairwise disjoint source intervals by exhaustive assignment. Zero hits excludes the named menu only. Nine gives compatibility only. Require nine, disjoint and inclusive plus-one upper tail ≤.05 across the whole menu for statistical support (one test, Holm trivial). Prefix lengths descriptive. N1 uses 999 independent packets of uniform within-panel payload multiset permutations, rejecting adjacent doubles including the unchanged head join. Recompute the full maximum. A mandatory same-state letter repeat can index candidate packets by glyph equality without changing the test.
- Seeds are big-endian SHA-256 of W532|arm|case (Batch 26), Python Random, N1 case 1–999 in panel order. Test each trigger/modulus for each book on natural full windows free of consecutive identical letters in the same state. Include starts/ends at runo edges where possible and explicit constructed boundary checks. Use independent random injections per state conditioned on legal joins and no doubles, then force a repeated letter's sign to a fresh legal sign. Require both implementations to accept all positives at the planted coordinate and reject all damaged placements at first violation. Also test false glyph equality. Any failed control or disagreement leaves the inference unresolved.
- Prior overlap checked in `notes/IDEAS.md` (October 12 declined vowel trigger, 1190 VOWEL3 joint feature simulation) and `data/research-map.json` (October 6 repeated reset character 25-cell screen, single-character mapping and vowel harmony). None supplied this full within-state iff scan. G2257 F2257-38 motivates interrupted schedules generally, not this particular vowel rule. I2253-1 cautions against assuming verse boundaries from glyphs. We impose no metrical segmentation.

### Follow-up 1 — How much can changing the trigger help?

Fixed 2026-12-12T10:00:14Z while the primary scan runs (first EN V2 rows seen). Relax the clock completely. Give each position any one of m states. For each of the same full placements build a simple bipartite graph with one edge for each distinct (letter,glyph) pair. Its maximum degree Δ lower-bounds the required state count, since incident distinct edges cannot share a state. Count placements with Δ ≤ m for every m = 2…9 and the minimum Δ per panel, then take the maximum panel minimum per edition. Independently compare bit sets in the two directions with a sorted deduplicated pair list. Check the plant bounds and small graphs against brute force. No state assignments, keys or statistical claims on E. A minimum above nine in even one panel per edition would rule out every nine-state schedule for these texts. Smaller minima leave the trigger question open.

### Follow-up 2 — Robustness to aligned changes and restarts

Fixed 2026-12-12T10:01:59Z after both E3 minima were above nine. Use the same placements. Report deterministic lower bounds, no new significance claims.

1. For arbitrary state order, each letter can keep at most its m most frequent distinct glyph partners. Count the occurrences left out, minimizing over complete windows per panel and summing panel minima. Check by counting partner multiplicities independently. For m ≥ the panel maximum glyph frequency this is also the exact minimum number of **erasures** needed in the arbitrary-state relaxation. For smaller m treat it as a lower bound. Check by small exhaustive deletions.
2. For each of the original 48 clocks a contradictory pair (i,j) needs a change somewhere in the closed interval [i,j] even if a substitution changes all subsequent phases. Likewise an independent restart with fresh alphabets must cut one of the gaps i+1,…,j. Pack disjoint conflict intervals greedily by earliest finishing point, separately for cells and gaps. Count minimum necessary changed cells and minimum cuts allowing exact within-segment compatibility (fresh states and charts each segment). For each setting and panel minimize over windows, also take the minimum over windows of the maximum of the cell and partner bounds. Sum minima at fixed settings before minimizing over settings. Verify with a second method (opposite direction packing, exhaustive tiny cases). Report a required number of changes, never an attained substitution distance. Insertions, deletions and changes in alignment are outside this bound.

### Follow-up 3 — Where does a longer clock become permissive?

Fixed 2026-12-12T10:04:53Z before any m > 9 test. Keep letters, head, counter convention and full placements. Scan all 126 moduli 10…135 per language and trigger, 756 additional settings. This exhausts larger periods because all positive count differences are ≤134. For every disagreeing pair with trigger distance d, forbid all m dividing d (all m if d = 0). Independently replay by comparing equal-letter edges and equal-glyph edges via prefix states. Report counts and the first common m per language and trigger, verify disjoint assignment for joint settings. Record witnesses as coordinates only. These are consistency examples, not decipherments. Verify on controlled equalities and compare to small brute force.

For V only, score smallest m in the expanded menu with nine complete panels under one edition, allowing reuse, infinity if none. Compare to the same 999 N1 packets, inclusive lower tail, repeating edition and period choice. Once a packet has a full hit it cannot improve at any larger m. Once a panel fails for a packet that edition/m cannot cover it. Replay by reversing the order of occurrence tests. Apply Holm over this and the original tail, requiring also disjoint intervals at the first successful m and strictly smaller m than either control trigger on E for vowel-specific support. A weak first hit at high m does not rescue the original menu.

### Follow-up 4 — Are the partial matches unusual?

Fixed 2026-12-12T10:08:50Z after seeing the primary V prefix rows, before any shuffled prefix scoring. This is exploratory. Score each 9-panel packet by the maximum over the **entire original menu** of the minimum across panels of the best prefix per panel. Use only starts accommodating a full payload. Compute the inclusive upper tail at the observed score by asking at every menu entry whether every panel can reach that length. This threshold query is exactly equivalent to recomputing the selection for the tail. Compare with N1 and a second 999-packet N ensemble, fixing body clocks [0,24) and both legs of all 18 atlas pairs (Batch 26), shuffling all other positions within each panel and rejecting all doubles. Use SHA-256 arms N and N1 with cases 1…999. Repeat in reverse occurrence order and independently verify the observed cutoff by failing the next length. Require both tails under Holm over all four tails in the job even for an exploratory excess. No prefix alone earns full coverage or recovery credit.

### Follow-up 5 — Can printed verse breaks repair the clock?

Fixed 2026-12-12T10:10:35Z before testing line boundaries. Return to m = 2…9 on the same full windows. Allow completely independent charts at every printed nonempty verse line of K, retaining the clock within each line. This necessary condition covers arbitrary restarts at a subset of those boundaries, even changes of starting phase each line. No new starts or letter normalization. Restrict conflict interval cuts in Follow-up 2 to the printed breaks. For compatible spans count the minimum permitted cuts needed if the clock and charts continue unchanged until a selected restart. Check by independent per-line partition tests and a shortest-path segmentation of each successful span. Record full placements, common settings and disjointness. Use frequency in 999 N1 packets of equal or better maximum coverage across the same 48 settings as a **descriptive** check for permissiveness only. No new inferential claim. Test controlled line spans including interior clipping and forbidden within-line repeats.

### Follow-up 6 — Would a skipped or extra letter suffice?

Fixed 2026-12-12T10:14:53Z before testing gapped placements. The aligned-change bound does not cover synchronization errors. For the main V hypothesis alone, all eight small moduli, both books and every panel, allow any within-runo substring (free ends). Charge one per consumed letter only, glyph only, or arbitrary replacement of one by one. Give the candidate fresh alphabets and phase after every charged step. Between charges require all original within-state iff constraints. Compute the minimum relaxed edit cost per panel over all endpoints and sum panel minima at each common setting. This is a lower bound for actual edit distance to an encodable source, not a reconstruction. If the bound exceeds one, a single local insertion, deletion or substitution cannot rescue that panel. Check a shortest-path recurrence against tiny exhaustive alignments and full-size reverse-direction replay. No statistical attribution.

### Follow-up 7 — Must every printed line get fresh charts?

Fixed 2026-12-12T10:18:20Z after all 999 N1 packets reached nine in Follow-up 5. Keep the original three counters continuously across verse. Reuse the same chart whenever both the original residue and the printed nonempty line ordinal modulo r agree. Start offsets in either counter just rename states. Use r = 1…R where R is the maximum printed lines touched by any within-runo eligible window in either book. Larger r give the same partition as R. Thus r=1 must reproduce the primary hits and r=R the line-relaxed hits. Check every placement by grouping consecutive occurrences and by direct equality tests on line survivors. For joint settings check disjoint intervals. As a calibration of the additional chart count, compare the smallest nominal m×r covering all nine under V, either book, to 999 N1 minima by a lower-tail threshold query with the same menu, replay in reverse. Compare to C/A on E descriptively. This is exploratory. Apply Holm over all five inferential tails before interpreting any excess. No support for the original one-counter hypothesis from a two-counter survivor.

### Follow-up 8 — Do the long-clock matches predict repeated signs?

Fixed 2026-12-12T10:20:50Z after observing one repeated state-letter position in the first disjoint English V32 witness. For every compatible full window from Follow-up 3 count the positions with an earlier occurrence of the same (state,letter). Their signs are forced by that earlier occurrence. This is a structural count, not held-out validation. Maximize that count per panel, take the minimum over nine and maximize over V periods 10…135 and both books. Report C and A descriptively. Check disjointness at the attained bottleneck for each full setting. Independently recount by glyph versus letter recurrences and verify best placements. Compare the V maximum to 999 N1 packets, inclusive upper tail at the observed score, replaying the complete threshold selection in reverse too. Adjust the six inferential tails by Holm. Require a disjoint maximizing V setting and adjusted excess for any exploratory lead.

### Follow-up 9 — Resolve the single-edit exception

Fixed 2026-12-12T10:22:12Z. Follow-up 6 left EN V9 W1 at one relaxed edit. Test exact one-letter changes for **all** original clocks without granting a restart. For each n-cell payload consider within-runo n−1, n and n+1 windows, inserting, substituting or deleting respectively. The inserted or replacement character may be any book letter or an otherwise unseen vowel or consonant (a generous superset). Exclude unchanged replacements. Enumerate all split points at which both undamaged sides are separately compatible, using forward and reverse bounds, then verify every surviving variant across the join with the actual updated clock. Verify bounds by an independent pair implementation, compare V feasibility to the gap table and use controlled first/interior/last edits. Zero complete variants excludes a single transcription edit for the tested panel and model. This is a finite falsification test with no language ranking or inference.

## What was run

From the repository root, `sh scripts/work/W532/run.sh` regenerates the outputs sequentially. I ran the stages individually, overlapping at most two single-thread jobs. Python 3.9.6 standard library and Apple clang 21.0.0, C++17 -O3 with assertions. No network, software installation, answer files or key search. All results cited below live in `results/work/W532/`. Files name panels 0…8 in the order above. Native elapsed times below exclude compilation and initial input loading.

| Script in `scripts/work/W532/` | Run | Seconds |
|---|---|---:|
| prepare.py | two verse parses, E reconciliation, plants and N1 | 6.4 |
| main.cpp | 48 settings, 432 panel cells, exact replay and 999 whole-menu shuffles | 721.2 |
| degree.cpp | 9,208,079 placements without a clock | 46.5 |
| robust.cpp | all 220,993,896 original placements in both directions | 539.1 |
| period.cpp and longnull.cpp | 3,480,653,862 placements, then N1 first V period | 189.2 + 11.1 |
| conditional.py and prefix.cpp | prepare N, then both prefix tails | 20.6 native |
| lines.py and line.cpp | printed breaks, all original placements, N1 | 147.1 native |
| gap.cpp | 7,200 runo × panel × V setting minima in each direction | 209.0 |
| reuse.cpp | 480 settings and V threshold comparison | 59.3 |
| predict.cpp | all expanded periods, N1 forced-repeat threshold | 216.7 |
| one.cpp | single-letter edits, both directions, 432 planted edit checks | 151.7 |
| interval.py and audit.py | independent disjointness and receipt checks | 47.2 + 28.7 |

### Reproducibility and controls

The book hashes match `data/reference_texts/kalevala_manifest.json`. Both parsers got 583,584 English and 450,747 Finnish letters in 50 runos each, including English È and É as separate non-V letters. The triangles and CSV agree on 1,036 raw cells. The shared heads are outside the 1,018 scored cells. `prepare.py` adapts W501's input reconciliation. `conditional.py` uses W459's atlas convention and `results/eye_passage_context_atlas_20261029/ATLAS.json`. The two shufflers use fresh RNGs per packet, then panel order, reshuffling in place until accepted. N additionally fixes the 18 atlas pairs and the opening through clock 23. N1 took 35,389 proposals for 8,991 accepted panel draws.

Plant cases 0–47 use arm `plant`, EN then FI, V/C/A, ascending m and lengths cycling in panel order. Shuffle the 100 runo-edge placements first, fall back to the earliest legal interior start, then draw the charts in residue order. All 48 positives passed (22 starts, 22 ends and four interior). Both methods caught 48 broken letter ties and 48 spurious glyph ties at the correct first pair, including 79 final-cell violations. Independent line checks passed 48 positives and 48 corruptions. These conditional controls supply no blind recovery credit.

The actual scan compared each visit to all earlier visits in that state. Its replay used whole-runo prefix counts modulo m and first-occurrence indices. At the first disagreement, the smaller canonical index gives the earliest conflicting partner. N1 used the first mandatory equal-letter pair to index packets by equal glyphs, then checked the full remaining rule. Reverse indexing from the last pair with canonical replay agreed on all hits. No pair means no pruning. Thus the original 220,772,902,104 null placements were covered without a cap. Later null threshold queries intersected packet sets on consecutive visits of each state-letter class, checking the converse by glyph pairs or by direct same-state comparisons. A missed panel suffices to reject a joint setting.

`scan.csv` gives counts, longest length, tie count and first maximizing witness for all 432 cells. `generated/work_W532/first.bin` contains 441,987,792 bytes, two unsigned bytes (later, earlier) for each original placement in CSV row order, then runo and start order. `summary.json` pins the inputs and bulk hashes. To retrieve a specific failure after regeneration, run `python3 -B scripts/work/W532/audit.py EN V 9 W3 48 3162`. An interval replay skipping edges longer than any placement reproduced the original 232.7-second interval receipt byte for byte. Python reread all lengths and checked 43,200 boundary witnesses plus all 432 selected witnesses. No plaintext was selected or decoded. Printed verse coordinates identify possible sources for the relaxed tests only.

## Results

**No complete original placement.** There were 73,664,632 trials per trigger. In 189,015,602 first conflicts an equal letter had unequal signs. In 31,978,294 an equal sign had unequal letters. `hits.csv` is header-only. No joint assignment was possible even allowing overlap. Every shuffled placement also failed, so primary coverage is tied at zero throughout `coverage.csv`.

### Longest prefixes and minimum state requirements

Entries in the first six rows maximize over m separately per panel. The last two rows remove the clock and minimize the necessary state count.

| Book and rule | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| EN vowels |60|62|60|63|59|65|63|65|63|
| EN consonants |60|59|57|58|54|56|58|61|60|
| EN every letter |51|48|48|59|46|52|59|59|57|
| FI vowels |54|50|51|54|50|54|54|54|54|
| FI consonants |52|52|51|52|52|51|53|53|51|
| FI every letter |51|48|50|57|45|48|57|57|52|
| EN minimum states |7|7|8|7|10|9|8|8|8|
| FI minimum states |7|8|9|8|11|9|9|9|8|

Both 65s use the **same** EN XLVIII start 3162 with V9. The O at 36 returns in the same state at 65, but W3 has ranks 76 and 39 there, and W4 has 74 and 21. These are overlapping examples. At one common setting the best minimum length is 57 (EN V9). The reverse threshold check reproduced 57 and found no common 58.

**Follow-up 1.** At E3, all 576,884 EN and 444,047 FI windows need more than nine states. The minima occur 90 and 135 times respectively (`degree.csv`). No glyph occurs more than six times per payload, so the decisive excess is always on the letter side. Every distinct partner needs a different state. In fact Δ is sufficient when states are unrestricted. Pad the two graph sides to equal size, then add edges, allowing parallel copies, to fill the equal total degree deficits on both sides. A Δ-regular bipartite graph has a perfect matching because the Δ edges per left vertex require at least as many right neighbors as left vertices in any subset. Remove a matching and repeat. Assign one state per matching and discard added edges. Repeated copies of an original pair can share a state. All 512 simple 3×3 graphs agreed with brute force for 0…3 colors. No coloring of E was sought.

### Edits and restarts

**Follow-ups 2, 6 and 9.** The following totals minimize over starts independently and then sum across panels at a common setting. Each row gives the best such total over m, attained at m=9. The aligned bound combines the two necessary tests per placement before minimizing. The cut count assumes completely fresh alphabets after a cut.

| Book and rule | Aligned changes, at least | Fresh restarts, minimum | Relaxed gapped minimum |
|---|---:|---:|---:|
| EN V |20|19|18|
| EN C |21|19|—|
| EN A |26|25|—|
| FI V |28|25|23|
| FI C |27|20|—|
| FI A |31|26|—|

Without a clock, just one EN or three FI erasures across all panels can suffice at nine states. But under a fixed counter, a conflicting pair survives changes wholly outside its span. Choose the end of the earliest-ending conflict, discard intervals hit by it and repeat. Every selected interval is disjoint from the others, proving the bound. Gap cuts follow the same argument. The algorithm only needs the most recent equal letter and equal glyph within a state because an earlier conflict in the current segment would already have forced a cut. Reverse packing agreed on every placement. Tiny checks covered 36,864 binary interval cases and 729 deletion cases (`robust.csv`).

For variable alignment, the grid vertex (i,j) represents ending at runo offset i having consumed j glyphs. A paid step consumes either or both sides. The rest of the path to a vertex after its last paid step is a clean diagonal suffix. Every shorter suffix stays clean, so the legal starts form an interval. Minimize the paid-entry costs over it, with zero cost at j=0 for free starts. A sliding minimum and a reverse pass with checked monotonicity agreed for every runo. Reverse states used inclusive suffix counts to preserve original state equivalence. Direct enumeration of clean suffixes agreed on 47,628 tiny cases (`gap.csv`).

Only EN V9 W1 in runo XLI admitted a single relaxed edit. The exact test considered 75,203,036,472 split positions over 662,981,688 starts across all three triggers. Just 32 splits passed both flank checks (5 for EN V9 W1 and 27 for EN C9 W2). All 658 completions failed across the join (`one.csv`). This raises the V lower bound with arbitrary single-letter edits and **no free restart** to at least 19 EN and 23 FI across the nine panels. No single panel can be rescued with just one letter edit in this menu.

### What the relaxed matches mean

**Follow-ups 3 and 8.** For two indices the count difference d is the number of triggers from the earlier letter through the letter before the later one. A disagreement forbids every m dividing d. A bit mask accumulated forbidden moduli. A second calculation counted equal-letter pairs plus equal-sign pairs minus twice the jointly equal pairs at each lag, then summed over multiples of m. Both agreed for every window. The same two tests and literal pair comparisons agreed on all 144 controlled inputs across 126 periods.

| Book and trigger | First full m | Full settings | Disjoint settings | Best forced count on weakest panel |
|---|---:|---:|---:|---:|
| EN V |32|104|103|1|
| EN C |37|99|99|1|
| EN A |45|85|85|0|
| FI V |46|90|90|1|
| FI C |42|94|94|1|
| FI A |46|82|82|0|

Every first full m in this table permits disjoint windows. The 554 full settings include 553 with disjoint witnesses. The EN V32 assignment saved in `period.csv` forces just **one** repeat over 1,018 positions, on E3. Even choosing the most predictive windows at every expanded period, no setting forces two positions on every panel. EN V34 and FI V50 each allow disjoint examples with at least one per panel. `predict.csv` records −1 when some panel has no match. Counting earlier state-sign visits and later state-letter visits agreed for each complete placement. Equality alone leaves the long-clock matches almost unconstrained.

**Follow-ups 5 and 7.** K has 22,352 EN and 22,795 FI nonempty printed verse lines. Placing cuts at the last available line boundary inside each earliest-ending conflict, checked by shortest paths over clean line spans, gives 19 joint settings and 18 disjoint. With fresh charts every line, all triggers in both books cover nine disjointly at each of m=7,8,9. All 999 N1 packets also reach nine. The only other full setting, EN C5, forces overlapping windows in XXIV. If charts instead recur every r lines, the maximum window touches ten lines. For all 432 panel cells, r=1 reproduced the original hits and r=10 reproduced the fresh-line hits. The minimum nominal V budgets for nine panels are EN 35 (m=7, r=5) and FI 45 (m=9, r=5), both with disjoint witnesses. `line.csv`, `line-joint.csv` and `reuse.csv` give the details.

For disjointness the search retains all placements until nine different runos have been reached per panel. At most eight runos can be occupied by other panels, so later placements cannot be necessary. Search tries the scarcest panels first. Python independently verified the selected assignments and checked negative cases by the earliest possible finishing point for every panel subset. For instance, all four EN V33 E3 choices and all three W3 choices overlap each other across panels in XLV, at starts 1141–1145 and 1134–1153 respectively. This is the only full long-period setting with no disjoint assignment before imposing the forced-count criterion. At the best per-setting forced counts, EN C70 and C71 also fail on the E1/W1/E2 triple. All four failed disjoint cyclic-line settings inherit the EN C5 line obstruction. See `interval.json`.

### Null comparisons including Follow-up 4

| Selection repeated on each packet | Eye | Null at least as favorable / 999 | Inclusive p |
|---|---:|---:|---:|
| Original 48, maximum panels |0|999|1.000|
| Expanded V, minimum common m, 252 settings |32|388|.389|
| Original 48, best minimum prefix vs N1 |57|842|.843|
| Same prefix vs N |57|806|.807|
| Line reuse V, minimum m×r, 160 settings |35|497|.498|
| Expanded V, best minimum forced count, 252 settings |1|991|.992|

All six Holm adjustments give 1. The main null distribution has no spread. Its tie says nothing about statistical power. The deterministic conflicts settle the literal test. The additional tests respond to observed weaknesses and are exploratory.

## Limits

These exclusions require the named editions, frame, forward order, one normalized letter per payload sign and an injective deterministic alphabet within each state. They leave different editions, other sources, variable-length encodings, homophones and larger or evolving alphabets open. The stronger nine-state obstruction still assumes the same letter and sign partition within each state. Independent chart checks place no conditions between panels. This was an equality test, with no cipher key, recovered message or owner-gate claim.

## Next

I stopped before the hour because the remaining period choices are provably redundant. All distinct clock partitions for the three triggers were exhausted, the arbitrary-state relaxation already rules out every smaller schedule through nine, and the longer-period and printed-line matches fail the shuffle comparisons. More variants would change the source or the within-state rule and need separate motivation.

WORK_SUMMARY id=W532 verdict=NOTHING readable=no gate=none eye_data=yes minutes=35
