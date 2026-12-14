# W782 — Can Finnish verse supply the missing shuffled row order? (Codex worker, GPT-6, 2026-12-14 22:28:18–23:14:58 UTC)

## Result

- **NOTHING.** No two Finnish Kalevala excerpts can supply the E1 and E4 openings under the six surviving W756 tables, in either frame or tape arm.
- Even separately, the longest supported openings were 13 characters on E1 and 12 on E4. Together they reached six each with the supplied tape and seven with free digits.
- [Nine positions in E4 alone](../../scripts/work/W782/proof.py) suffice to check the exclusion against all 539,739 eligible offsets in every setting.
- All 384 synthetic controls located the correct pair of 64-character strings in their planting arms. None uniquely determined the entire row order.
- This closes the stated quotation test. W756 with arbitrary plaintext remains unresolved.

## Test as fixed before running

Tier 1 supplied-excerpt decision, W782 and batch 49 in IDEA_QUEUE.md. No blind claim, key recovery, inference of letters outside a supplied passage or gate. Only this note and scripts/work/W782, results/work/W782 and generated/work_W782 are writable for this job. Prior checks covered AGENTS.md, the current brief, data/README.md and the queue conventions. Targeted searches of notes/IDEAS.md and data/research-map.json for shuffled rows, previous letter, row alphabet, Kalevala prefixes, clock digit and the work IDs found no identical test. [W720](WORK_W720.md) has stationary rows, [W754](WORK_W754.md) additive feedback, [W772](WORK_W772.md) an underpowered history count and [W756](WORK_W756.md) capped with independent row order but no supplied excerpts. Here **both** previous-letter images and the shared digit can be unknown, with exact words supplied on two panels.

**Inputs.** Check data/derived/messages.json in E1 W1 E2 W2 E3 W3 E4 W4 E5 order independently against digits of data/derived/trigrams.csv. Check results/work/W671/deck.json by descending rounded swaps from identity, advancing s ← 16807s mod 2147483647 from 234899046 before each R(n) = floor(((n−1)s+1073741823)/2147483647). Check D9 after nine draws at 1465118639, D after 82 at 278659395 and D after the singleton at 1914101305. Check c0 from slots 74..82, 66,5 and the whole opening tree. Keep prior fields, c0 external. Use W756's SD only, reset per panel, y the position in B deleting the prior glyph, initially B[0] for c1 or the panel's c2 for c3. No moving reader in W756. A forbidden initial repeat fails SD.

Use results/work/W756/split.json, scripts/work/W756/{w756lib.py,plants.py}, W720/w720lib.py and W721/w721lib.py. Exactly six tables, each at c1 and c3, W756 IDs 6/7, 12/13, 20/21, 22/23, 38/39, 46/47. Each uses 31 successive fresh 81-draw shuffles of 0..81 from its matched stop. Use the specified orientations and columns. For the Finnish Kalevala data/reference_texts/kalevala_finnish_pg7000.txt, NFC uppercase, collapse non A–ZÅÄÖ runs to spaces, trim, keep all matter. Ordinary zero-based FI30, space last. For each panel take all word starts with 64 characters available, then all such character offsets including spaces. Count ordered offset pairs with multiplicity, overlap and identical offsets allowed.

**Rule.** At t=0 (payload start) require one row 0..30. At t>0 require y=Q[(π(prev)+k[t]) mod 30][C(current)], C(j)=j or floor(82j/30), π any one bijection. S uses the W756 R(30) tape after all rows, consuming k[0]. F allows any common digit per clock. Screen E1 and E4 separately for 24 and 20 payload characters, join those lengths, then 40 and 64 on both. Also check 22/18 for c3 to cover raw boundaries. Repeat through 64 on all offsets. For every packet redo the all-nine split cover at every divergence from identical histories. Report even the two-panel tests without requiring that extra cover, so a failed cover cannot disguise a pair.

**Method.** Build producing-row bit sets by (letter,y). Intersect offset sets per position. For S subtract tape, intersect predecessor domains and require matching. For F single-panel support is sufficient. Join by common initial row, then intersect allowed differences π(b)−π(a) from the two row sets over shared clocks, reversing signs for reversed pairs. Equal predecessors require row intersection. Unequal ones require nonzero differences. Solve all remaining edges exactly with global injectivity, allowing independent translations of disconnected components subject to unused images. Complete unused letters arbitrarily. Independently enumerate rows forward, scan starts by a different route and solve with explicit clock digits and images. Check any witness by physical forward encryption including frames in memory only. Save counts and proofs only.

**Controls first.** Brute force small alphabets in both arms. At least 48 full-size positives across all settings and arms including duplicate excerpts and row 30, plus jointly impossible pairs feasible separately and disconnected checks. Require both implementations to agree with truth. Use separate labelled Random streams rooted at 782. Run identical decision traversals on eight global body relabellings (c0 fixed) and eight shuffled deck heads (slots 0..73, tail fixed), without replacing the table menu. The decision depends on actual ranks. Descriptive X₄ per batch 47/49 for each setting and arm, 2,000 excerpt edits per k=1..4 and language, 20 shared prefix, substitute a book span differing at both ends, common continuation, first four equal glyphs from the first difference, censor past 40. English data/reference_texts/kalevala_english_pg5186.txt, EN27 counterpart for this synthetic check only.

**Decision.** Two million candidate joins per cell after indexing and 1,500 CPU seconds per traversal. A failed control, unverified negative or cap leaves affected work UNKNOWN. NOTHING only if every target 64 join is proved empty. Any verified pair is UNCLEAR pending independent evidence. No inference beyond the two supplied excerpts at the declared starts under these tables. No p-value or language claim.

### Follow-up 1 — How far does the actual join get?

Fixed after the main run found zero individual opening survivors. Keep the 64-available offset universe, all six tables, both frames and arms, both offset menus and the same null packets. Find the largest common payload length n ≤ 64 for which **both** supplied n-prefixes work under one setting. Ignore other panels for this diagnostic. Descend from the smaller of the two single-panel support maxima. Index distinct prefixes by reset row, verify independently, count surviving occurrences by the product of multiplicities and stop separately on each menu's first nonempty length. At that length count pairs surviving reset alone, with independent digits where applicable, and with the full rule. Two million distinct prefix joins after indexing per arm and cell, 1,500 CPU seconds per traversal. Verify with a second support scan and explicit digits. Check positive duplicate plants and small source pools by direct all-offset enumeration. This is diagnostic only. A shorter fit cannot rescue 64. Null maxima are descriptive, without a new selection rule.

### Follow-up 2 — Could small edits or spacing rescue a quotation?

Fixed before measuring distances. The primary failure happens even at the individual-letter support test. Keep both panels, tables and frames. At lengths 24/20, 40 and 64 compute a lower bound for each panel separately, relaxing the common reset and row order across panels. At each clock use only the set of supplied letters having any producer, including row 30 only at reset. Do not select or infer replacements. Find the fewest (H) aligned unsupported characters over any equal-length book substring, (L) unit substitutions, insertions or deletions against any contiguous substring of any length, and (P) the latter ignoring spacing. For P remove all book spaces, permit a clock to consume no source letter for free if space is supported there. Permit arbitrary insertions of supported letters for one edit. Use all endpoints, no 64-remaining restriction here. Minimize each cost over the two independent source positions, **sum within a cell** before selecting the best cell. A positive bound rules out budgets strictly below it for either tape. It says nothing about feasibility at or above the bound. Predeclare a small-edit challenge of ≤6 charged edits per 64-letter panel. Always report minima. Use identical nulls, verify with an independent cost-layer bit-set algorithm against scalar dynamic programming and check small brute-force alignments and encrypted excerpts first. Same CPU cap per traversal. No edit paths or alternative letters saved.

### Follow-up 3 — Late quotation or a patchwork of short passages

Fixed independently of the alignment scores. The common prefix reaches at most seven clocks, but the book could start after an introduction. For every position of the entire E1 and E4 payloads test every continuous book fragment that fits, without an endpoint restriction. Use the same single-panel support relaxation, allowing any ordinary row at internal starts and 0..30 only at payload reset. Test (i) ordinary forward book, (ii) either direction per fragment, (iii) either direction with spacing free as in P. In each mode bound the longest matching stretch anywhere and the minimum number of independent pieces needed to cover the first 64 clocks. Allow jumps, overlap and reuse anywhere in the same source. Count even an all-space piece in (iii) for a nonempty stretch. Compute coverage by reachability over the endpoints. A maximum below 64 rules out any intact 64-clock quotation there. A minimum above four rules out even four independently sourced pieces, subject to that mode. Any local success is only a necessary condition. Same null packets. Validate array recurrences by bit sets of source endpoints for each target start, verify lengths and piece counts independently, check brute tiny cases, encrypted internal fragments and reversals first. Same CPU cap, no paths retained.

### Follow-up 4 — What would two correct supplied passages determine?

Fixed synthetic sensitivity test. No Eye fitting or recovery gate. The original nulls cannot measure the join's discriminating power because they already fail the singles. Draw 16 fresh Finnish word-start pairs per W756 cell and tape arm (384). Sample a first eligible start, then a different excerpt with the same first two characters and a different third for c1, or a different first character for c3. Redraw if the required partner does not exist. Use the same tables, random order, random reset, supplied or independently uniform shared digits. At 24/20, 40 and 64 mark each **observed** predecessor image forced only if forbidding its planted value makes the entire pair impossible. In F translate π to put the first E1 predecessor at zero and compensate the digits. Omit that anchor from the forced fraction. Report cases forcing all observed images, and the number of unobserved images still freely permutable. Do not equate observed-image uniqueness with unique first row, digits or full key. Two independent exact checks, difference graph versus explicit digit binding, and tiny brute force. Verify any alternative by forward replay. Caps leave affected tests UNKNOWN.

For an individually feasible challenge keep the same reset and tape but swap two E4 images. Draw uniformly among transpositions of two letters used as predecessors on **both** panels by 64 that preserve equality versus inequality of images at every shared clock and change at least one E4 rank. Report absent eligible swaps separately. Recheck both singles and measure exact joint rejection at each length, separately identifying trials with changed observations. These disturbances need not be contradictory. Duplicate-source controls in the original suite are separate. No significance or new verdict from this calibration.

### Follow-up 5 — Source location versus order identification

Fixed after the projection check. Reuse those same 384 synthetic pairs as sensitivity controls, with no supplied locations at search time. Test the full offset universe with the main two scans, prefixes and both tape arms, in each pair's own table and frame. Also repeat with the single E4 transposition from Follow-up 4, using the same two solvers, without assuming that no other pair would work. Require every unmodified plant to retain its true occurrence pair through 64 in its own arm and F. Count unique offset pairs separately from unique strings using exact occurrences of the planted strings, counting overlaps. Report whether any genuinely different pair survives at 64. A repeated location or a different compatible pair need not indicate a code failure. Falsely losing an original plant invalidates the control. Same candidate and CPU limits. This is a finite supplied-source check on two synthetic panels with known tables, outside the owner gate.

Also distinguish exact determination of the observed row images from determination of the entire effective setting on these **supplied** prefixes. For a known order, the number of reset/tape choices is the product of the common reset count and, for F, the independent legal digit counts after reset. Check with row intersections and forward enumeration. An effective setting is unique up to translation and unused predecessor labels iff all tested images are forced in Follow-up 4 and this product is one. When the observed order is ambiguous, the product for the planted order alone is a lower bound. No claim of independent replication.

### Follow-up 6 — Small common exclusion certificate

Fixed for reproducibility. Seek a single small, independently checkable obstruction shared by **all** six tables and both frames. For each panel separately use only raw positions common to both opening conventions, c3..24 on E1 and c3..20 on E4. For every eligible 64-available offset in every cell, mark which of these positions have a producing row, translating raw c to the proper payload position. Union the masks across cells and offsets and close downwards under subsets. A missing subset proves exclusion using just those clocks. Find the smallest cardinality, break ties by smallest bit mask (c3 low bit), count ties, and replay directly from source and raw glyphs. Verify minimality independently, including a tiny exhaustive test. Failure to find a certificate would leave the full test untouched. Use all valid null traces for comparison. No statistical selection.

### Follow-up 7 — Condition the controls on passing W756

The original 16 null maxima on unrestricted offsets in F all exceeded the target's seven, but only 71 of 192 null cells passed the all-nine split screen. This post hoc diagnostic asks whether similarly short maxima occur among packets preselected as the target was. Draw new body bijections and deck heads from separate streams until eight packets per type pass SD and **all twelve** split checks (stop after 100,000 draws per type). Select by split checks alone. Keep the table menu fixed, including for packets that would pass additional settings. Verify eligibility physically, run the same main scans, joins and equal-length frontier in both arms. Report range and counts reaching at most seven in F descriptively. This does not turn a low maximum into evidence for a cipher. Keep the original nulls and verdict. Same traversal and join caps, any shortfall UNKNOWN.

### Follow-up 8 — One wrong digit instead of a persistent row-order change

The 64-clock transpositions were all caught, yet many settings were ambiguous. Fix a final synthetic stress test on the same supplied 384 pairs. At each E4 clock t>0 individually, add each of 1..29 modulo 30 to that one panel's digit, leaving the other ranks unchanged. Test exact legality on the original supplied strings in the planting arm for 24/20, 40 and 64. Use SD to regenerate the affected raw panel when checking a compatible rank sequence. Count coincident outputs separately. Group identical new ranks at each clock with multiplicity. For changes, distinguish (i) impossible for E4 alone, (ii) individually legal but jointly impossible, (iii) jointly legal with the same order via a shared alternative digit and (iv) jointly legal only by changing the order. The initial row cannot affect any later rank. The hypothesis under stress is that **every changed rank** should be detected at 64 as in the two-image test. One verified counterexample refutes that sensitivity claim. Use direct digit and image binding against the difference and matching tests, brute force on tiny disturbed plants before running, no uncribbed inference or gate. Same two-million join and 1,500 CPU-second caps per cell and traversal respectively. This tests single-clock errors, not additional Eye settings.

## What was run

Run from the root with Python 3.9.6 and Apple clang++ 21. No installs. The Python on PATH lacked NumPy. A first digit-control launch stopped at an import because W756 had put W721’s directory first. The adapter now restores the original module path before importing this job’s controls. `shared.py` loads W720 and W721 without their unused NumPy imports, redirects W756's staging to this job and uses W756's cell, tape, encoders and W756/plants.py prefix generator. Only the public inputs listed above enter the calculations. The English fork run uses the matching EN27 cell indices four below each listed FI30 index. All commands are single-worker. Independent tasks may overlap up to two CPU workers. Seeds are slash-joined strings beginning with 782, followed by experiment, cell or packet and arm as applicable. Exact seeds and ordering are in the scripts.

```sh
w=scripts/work/W782
g="$PWD/generated/work_W782"
mkdir -p "$g" results/work/W782
for b in align pieces cover; do
  TMPDIR="$g" clang++ -std=c++17 -O3 -Wall -Wextra -pedantic -fno-modules "$w/$b.cpp" -o "$g/$b"
done
for b in forks controls screen frontier align pieces power locate cover proof conditional; do
  python3 -B "$w/$b.py" || exit 1
done
python3 -B "$w/digit.py" F
python3 -B "$w/digit.py" S
python3 -B "$w/check.py"
```

[Compact results](../../results/work/W782/) use script basenames except `align.py` writes `bounds.json`, `digit.py` writes one file per arm, and `proof.py` and `check.py` only verify. [proof.py](../../scripts/work/W782/proof.py) can also be run alone with the checked-in `cover.json`. It reads the trigrams, W756 labels and Finnish book and generates its own physical decks and rows. No solver, compilation, NumPy or staging needed for that check. The full runs use [constraints.py](../../scripts/work/W782/constraints.py) and [screen.py](../../scripts/work/W782/screen.py). In `screen.json` prefix counts and paired counts are in all-offset, word-start order. Prefix lists end at the first zero on all offsets or at 64. Empty later stages follow by monotonicity.

**Measured CPU seconds.** Primary controls 5.25, forks 18.21, main packet screen 60.15 (9.07 bit sets and exact joins, 48.14 serial scan and forward joins, remainder setup/checks), shorter joint prefixes 167.63, edit distances 81.39 scalar and 67.04 replay, fragments 92.30 scalar and 67.43 replay, forced images 10.33, full planted-source search 367.17, common certificates 4.38 C++ and 36.24 Python, split-conditioned packets 247.24. Digit timings appear with that test. These are per-script research timings from the receipts, excluding compilation and closeout. No traversal exceeded 1,500 CPU seconds.

**Why the test is exact.** At t>0 a single F observation with at least one producing row works with any π by choosing its digit. On two panels a row pair r,s is compatible exactly when π(b)−π(a)=s−r modulo 30. One digit r−π(a) then works for both. Reversed occurrences use the opposite difference. With a=b the two row sets must intersect. Intersecting all such restrictions leaves a graph on the previous letters. Fix one vertex at zero by translating the whole order and counter-translating the digits. Every other component may need a different translation to avoid occupied images, so the search tries all available values when it starts a component. An injection on observed constrained letters extends to a bijection by pairing unused letters and images. In S the tape is given, so subtract it and use augmenting paths for an exact matching. The replay starts from legal forward columns, assigns actual digits and binds images directly. A free digit at a clock with just one predecessor can be delayed. The two scans use offset bit sets versus direct character visits. No likelihood, ranking or stopping at a high score.

## Results

All 1,036 glyphs, the dealt tail, the three generator stops and the c1,c2 and split checks agree. The whole tree splits at raw c3, c6, c10, c21 and c25. All twelve target checks reproduced W756's split-row counts. There are six distinct oriented table and column combinations, four distinct deck/frame SD inputs and three digit tapes, crossed only as specified. Two frames of a table reuse its rows and tape. The two D stops share SD ranks. The two arms have the same necessary single-letter support.

**Main screen.** The 539,802-character book has 71,536 eligible word starts and 539,739 eligible offsets. Per cell that is 5,117,399,296 ordered word-start pairs within 291,318,188,121 ordered all-start pairs. The 12 table/frame cells × 2 arms represent 6,991,636,514,904 all-start setting/pairs before indexing. These are counts of the logical search space, not independent trials or loop iterations. **Zero individual survivors at 24/20, zero at the supplementary c3 lengths 22/18 and zero at 40 and 64.** Thus no candidate reached the prescribed join, even without the split requirement. Every 64 exclusion is already witnessed on each panel independently. No literal output, readable text or uncribbed inference.

**Short matches.** Each entry is a length in payload characters. The two-panel matches ignore extra constraints from the other seven panels. The two single columns are the exact F maxima (upper bounds on S). W/A means word starts / all starts. The joint columns require the same length on both panels, including the shared reset.

| W756 ID | Stop, orientation, columns | Frame | E1 W/A | E4 W/A | Joint S W/A | Joint F W/A |
|---:|:---|:---|---:|---:|---:|---:|
| 6 | D9 row spread | c1 | 7/9 | 8/10 | 3/4 | 4/4 |
| 7 | D9 row spread | c3 | 6/9 | 9/11 | 5/5 | 5/5 |
| 12 | D9 inverse id | c1 | 10/13 | 8/9 | 2/3 | 2/3 |
| 13 | D9 inverse id | c3 | 8/11 | 6/7 | 5/5 | 5/5 |
| 20 | D82 row id | c1 | 9/11 | 8/8 | 5/6 | 6/6 |
| 21 | D82 row id | c3 | 7/9 | 5/8 | 4/6 | 5/6 |
| 22 | D82 row spread | c1 | 8/10 | 9/12 | 5/6 | 7/7 |
| 23 | D82 row spread | c3 | 8/8 | 10/10 | 4/5 | 5/7 |
| 38 | singleton row spread | c1 | 10/10 | 7/8 | 5/6 | 5/6 |
| 39 | singleton row spread | c3 | 8/10 | 6/8 | 5/6 | 5/6 |
| 46 | singleton inverse spread | c1 | 9/9 | 8/9 | 3/6 | 3/6 |
| 47 | singleton inverse spread | c3 | 7/10 | 10/10 | 4/6 | 4/6 |

For example, ID 22 at seven in F has 14,390 reset-compatible offset pairs with individual support, of which 452 pass the join, representing 20 different string pairs. For ID 23 the counts are 112, 110 and 20. These are short supplied prefixes only. Follow-up 1 checked 96 small-pool frontier decisions against every offset pair. Across targets and original controls the two searches checked 879,643 S and 362,424 F indexed prefix pairs, at most 50,812 and 25,991 per cell respectively. Repeated occurrences were weighted back in after solving.

**Original nulls.** All prescribed joins empty. In R6, c1 on D9 starts with the deleted card, an immediate SD impossibility for IDs 6 and 12. The other 190 null cells and 12 target cells give 202 distinct combinations of oriented table, columns and 64-rank pair. The counts below are cells before duplicating arms. Split failures did not censor the pair tests.

| Packet type | Pass | Invalid SD | First fail c3 | c6 | c10 | c21 | c25 | Best joint S, all offsets | Best joint F, all offsets |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 8 body relabellings | 37 | 2 | 4 | 17 | 2 | 16 | 18 | 6–7 | 8–11 |
| 8 random heads | 34 | 0 | 0 | 36 | 0 | 4 | 22 | 6–7 | 8–10 |
| Target | 12 | 0 | 0 | 0 | 0 | 0 | 0 | 6 | 7 |

**Split-conditioned controls, Follow-up 7.** Eight new accepted relabellings took 756 proposals, eight accepted random heads took 514. All 192 cells passed the split checks. No supplied 24/20 pair survived and no single reached the prescribed length. Across the 16 packets the all-offset maxima were 6–7 in S and 7–10 in F. Two F maxima were seven. This diagnostic conditions on the twelve required passes and does not require the other W756 cells to fail. The shorter target maximum in the original comparison supplies no lead.

**Small proof, Follow-up 6.** The E4 subset **c3, 8, 9, 12, 13, 14, 15, 17, 19** suffices across every target cell. For each cell and offset, at least one of the nine supplied letters is absent from every legal row at its clock. E1 separately has **c3, 5, 7, 8, 10, 11, 12, 13, 14, 15**. The first takes nine positions (two minimum sets) and the second ten (228 minimum sets). These minima refer to one common subset per panel in the specified raw range, using only row support. C++ propagated attained masks to their subsets. Python rebuilt the masks by translations of the book bytes and propagated whole bit sets in the opposite dimension order. They agreed on every packet and 40 tiny exhaustive examples. The original null minimum sizes are 9–11 for E4 and 9–10 for E1.

**Robustness, Follow-ups 2 and 3.** Minimum total cost across both passages after minimizing within a common setting. Ranges give per-packet minima on the original 16 nulls.

| Lengths | Substitutions H | Unit edits L | Free spacing P | Null H | Null L | Null P |
|---|---:|---:|---:|---:|---:|---:|
| 24/20 | 7 | 6 | 1 | 7–9 | 6–8 | 0–3 |
| 40/40 | 26 | 19 | 7 | 23–28 | 17–21 | 6–11 |
| 64/64 | 52 | 36 | 18 | 48–53 | 35–39 | 14–21 |

At 64 the six-edit allowance on each panel fails even with free spacing, since 12 < 18. H and L both attain their relaxed minimum at ID 22, with 26 and 18 per panel respectively. None of these minima guarantees a legal key. C++ minimized over source endpoints, with zero initialization for the free source prefix. Python tracked reachable endpoints at increasing edit budgets. All prefix minima agreed, with 40 brute tiny cases and 24 positive or six-change plant checks.

Across the entire two payloads, the longest single supported stretch anywhere was 15 forward, 17 with independent reversals and 36 with reversal and free spacing. Original null maxima were 15–18, 16–19 and 29–37. To cover the first 64 clocks the best same-cell **total** piece counts were 13, 12 and 7 respectively. With ordinary spacing, even allowing reversal, every panel in every cell needs at least six pieces. With spacing free, three or four can sometimes suffice in the relaxation. This last result does not exclude four per panel. The suffix-length recurrence and endpoint bit sets agreed for every start, including 64 brute tiny cases and 36 encrypted fragment checks. The segment counts agree by shortest paths and by expanding the reachable interval.

**Primary controls.** All 4,800 paired tiny decisions matched brute force, including 905 feasible S and 973 feasible F out of 2,400 each. For four letters the seven nonempty sets of nonzero differences on each of six edges give 117,649 graphs. Exactly 22,497 admitted an injection by both enumeration and the component search. For example, two disjoint pairs constrained to differences 2 and 1 cannot be packed in mod 4. Occupying opposite images for the first pair leaves opposite images for the second. Two differences of 1 can be packed.

All 48 full-size positives passed the source-pool and physical checks, including 24 duplicate pairs with reset 30 and at least nine ordered occurrence pairs per duplicate. Another 48 pairs from W756's shared-prefix generator passed. In 48 two-order negatives both singles worked, but the joint check failed on equal predecessors with incompatible rows.

**Synthetic identifiability and searchable passages, Follow-ups 4 and 5.** The extra image tests matched brute force for 543 S and 303 F image queries on 240 tiny pairs per arm. All 384 planted pairs had an eligible E4 transposition and all changed ranks by 64. Every disturbed single was feasible. The denominator for rejection counts only trials where the rank sequence had changed by the tested length. Other columns below refer to the unmodified pairs, 192 per arm. “All images” counts cases forcing every observed predecessor image after removing the F translation. “Effective” additionally requires unique reset and tape under that normalization. The last two columns count plants with a unique location pair and with a unique string pair among **all** book starts in their own arm.

| Arm | Lengths | Forced images / tested | All images | Effective | Swaps rejected / changed | One location | One string pair |
|---|---|---:|---:|---:|---:|---:|---:|
| S | 24/20 | 2,729/2,899 | 84 | 74 | 131/157 | 133 | 192 |
| S | 40 | 3,272/3,366 | 116 | 99 | 184/186 | 171 | 192 |
| S | 64 | 3,565/3,614 | 147 | 121 | 192/192 | 184 | 192 |
| F | 24/20 | 1,238/2,655 | 7 | 2 | 97/160 | 138 | 187 |
| F | 40 | 2,670/3,104 | 63 | 35 | 176/186 | 174 | 192 |
| F | 64 | 3,160/3,369 | 103 | 52 | 192/192 | 189 | 192 |

Unused predecessor counts at 24/20, 40 and 64 were 11–20, 8–17 and 6–15 in S, and 11–19, 7–17 and 5–14 in F. Even at 64 every full order admits at least 5! choices on unused entries. Reset ties occurred in 34 S and 30 F cases. At the planted order in F, 159, 65 and 79 cases respectively allow multiple digit sequences. The count can fall when the shorter E4 passage is extended to cover previously single-panel clocks. These tests distinguish locating supplied strings from determining a key.

The 768 full-book searches (384 plants plus their E4 swaps) also checked the other arm. F always retained the S plants. S admitted none of the F plants at 24/20 or longer. No different string pair rescued any 64 swap in either arm. In their planting arms the 384 unmodified 64 tests each located exactly the planted string pair, with 11 repeated-location cases. These are known-table two-panel controls on the chosen source law. No unknown-text recovery was attempted.

**Fork calibration.** Each entry is the number with X₄ ≤ 4 out of 24,000, pooling twelve cells with 2,000 edits apiece. All 192 individual cell/arm/language/edit-size medians were k+1, and no fork was censored. Each edited span was another book span with first and last characters different from the original. The continuation was shared through payload index 63. EN27 used the corresponding table descriptors only on synthetic data.

| Language, arm | k=1 | k=2 | k=3 | k=4 |
|---|---:|---:|---:|---:|
| EN27 S | 23,999 | 23,903 | 15,835 | 267 |
| EN27 F | 24,000 | 23,901 | 15,984 | 261 |
| FI30 S | 23,997 | 23,878 | 15,937 | 289 |
| FI30 F | 23,999 | 23,890 | 15,902 | 307 |

The row can still differ on the first shared letter after a change. Once predecessor letters agree, ranks agree under a common clock, while glyphs can still differ because the two deletions differ. These counts are descriptive only.

**One-clock errors, Follow-up 8.** Of 968 tiny perturbations, 242 left the output unchanged. The other 726 matched brute-force decisions. Full-size tests covered 1,347,456 digit changes across the three overlapping lengths. At each clock we solved once per distinct changed rank, weighting by its number of producing alternatives. S used 558,169 such joins in 519.74 CPU seconds and F used 557,346 in 377.59. No cell exceeded 47,916. Each accepted pair was replayed on the physical deletion lists with the changed E4 panel regenerated from its ranks.

| Arm | Lengths | No rank change | E4 alone fails | Only join fails | Same order can fit | Requires other order |
|---|---|---:|---:|---:|---:|---:|
| S | 24/20 | 1,386 | 80,602 | 16,144 | 0 | 7,660 |
| S | 40 | 2,816 | 198,438 | 11,578 | 0 | 4,320 |
| S | 64 | 4,506 | 335,255 | 8,293 | 0 | 2,730 |
| F | 24/20 | 1,373 | 0 | 73,228 | 1,634 | 29,557 |
| F | 40 | 2,845 | 0 | 199,136 | 3,478 | 11,693 |
| F | 64 | 4,570 | 0 | 333,628 | 5,764 | 6,822 |

The sensitivity claim fails. Of changes that alter a rank at 64, 2,730/346,278 (0.79%) in S and 12,586/346,214 (3.64%) in F still fit. In F a shared alternative digit can keep E1 unchanged when multiple rows give its observed value at that column. The row-order transposition and the single-clock test disturb the pair differently. Neither gives a false-positive probability for an unrelated passage.

**Verification.** Replaying the 384 seeded image tests after factoring out the plant generator reproduced every case. The primary control set, tiny alignment and fragment checks, and 20 fork cells also replayed. The standalone proof and receipt checks pass. The twelve JSON results total 987,896 bytes. Temporary input copies and binaries were removed.

## Limits

The target rejection is exact for these supplied strings, SD frames, generator rows and columns. It does not depend on estimating a key. The nine-position certificate needs only local support, so even dropping the permutation and shared-digit restrictions cannot rescue these exact E4 excerpts. This does not exclude other Finnish sources, arbitrary plaintext, different columns, different rank readers or W756's unknown-text cells. The 64-character threshold is the queue's exclusion rule. No shorter match is a decoding. The expanded source tests are lower bounds under explicit relaxations. All menus were exposed, the conditional controls are post hoc and the synthetic tests reuse their declared cohorts. No new cipher signal, recovery gate or authorization for a fitted Eye run follows.

The work stops before an hour because all eligible offsets and settings have exact negative certificates, including at the earlier openings. Eight follow-ups addressed short fits, edits, other window positions, fragmented quotations, ambiguity, source recovery on plants, split selection and error sensitivity. More searches under the same rules cannot turn an absent producing row into a match. Changing the source or columns requires a different question.

## Next

No further search on these excerpts under these tables. If a distinct Finnish source is independently motivated, screening its normalized text with the same support and replay checks should take under five minutes for a book of similar length, before any surviving joins.

WORK_SUMMARY id=W782 verdict=NOTHING readable=no gate=none eye_data=yes minutes=47
