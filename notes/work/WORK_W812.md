# W812 — Can Finnish verse fit two independent letter orders? (Codex worker, GPT-6, 2026-12-15 02:35:00–03:20:18 UTC)

## Result

**NOTHING.** No pair of 64-character Finnish Kalevala passages fits E1 and E4 under the twelve settings, even with separate row and column alphabets and a free common digit at every clock.

**A, E, I, N and space alone rule out every eligible E4 word start.** At least one of those symbols would need two different columns. [The standalone check](../../scripts/work/W812/proof.py) takes about five CPU seconds.

There were 430 short fits across settings at 24/20 characters. One reached 24/24 and none reached 25/25. All sixteen original comparison packets reached at least 24/24.

This excludes the specified quotations. It leaves other source text and W756’s unrestricted free-clock question open. No message was decoded.

## Test as fixed before running

Tier 1 supplied passages only, W812 and batch 54 in IDEA_QUEUE.md. No fitted recovery, reading of unspecified letters, gate or blind claim. All nine panels have been seen. The owner’s active queue directs this job separately from the gathering brief. Searches of notes/IDEAS.md and data/research-map.json for the job IDs, previous letter, row and column alphabets, shuffled rows, clock digit and Kalevala found no identical test. [W756](WORK_W756.md) retained twelve settings after a split test, [W782](WORK_W782.md) used ordinary columns with supplied passages and [W790](WORK_W790.md) required a specific tape with ordinary columns. W812 frees the column permutation as well as the row permutation and the common tape.

**Input checks.** Reuse scripts/work/W756/w756lib.py, scripts/work/W782/{shared,screen,constraints}.py and the W720 and W721 routines they load. Check data/derived/messages.json in E1,W1,E2,W2,E3,W3,E4,W4,E5 order against 25a+5b+c in data/derived/trigrams.csv. Replay results/work/W671/deck.json by descending swaps of identity, advancing s ← 16807s mod 2147483647 from 234899046 before rounding i·s/2147483647 to choose the partner of i. Check slots 74..82, 66,5 and the full split tree including 24/20 body prefixes. Continue with D9 at 1465118639, D at 278659395 and D after one R(1) at 1914101305. Reset per panel at raw c1 or c3, keeping prior fields and external c0. SD rank y is the index in fresh B deleting the previous glyph, initially B[0] or retained c2 respectively. Reject a forbidden first repeat.

**Menu.** Compare all 48 original settings against results/work/W756/split.json, checking rows at first divergences both by rank and physical emission. Equal histories imply equal supplied letters up to that point for any fixed key, by induction using injectivity within each row. Renaming columns preserves each row’s set. Test E1/E4 on FI30 IDs 6,7,12,13,20,21,22,23,38,39,46,47, even on comparison packets failing other splits. Use 31 fresh identity shuffles of 0..81 with 81 draws each, oriented as specified, C(j)=j or floor(82j/30). Normalize the entire data/reference_texts/kalevala_finnish_pg7000.txt to NFC uppercase, collapse runs outside A–ZÅÄÖ to one space, trim, space last. Include all word starts with 64 characters available, counting spaces. Ordered offsets can overlap or coincide. Keep multiplicity and count aliases. Use 24/20 characters from the chosen frame, then 40/40 and 64/64, carrying the same offset pair through all filters.

**Decision.** At t=0 require y=Q[r₀][C(σ(current))] with common r₀ in 0..30. At later clocks require y=Q[(π(previous)+k[t]) mod 30][C(σ(current))] with independent bijections π,σ on FI30 and arbitrary k[t] in 0..29 shared at each clock. Intersect each supplied letter’s column sets over visits. Require distinct representatives. Independently check failures by forward row enumeration and deficient letter subsets, successes by injections. Join by first row and combined domains. Branch on narrow domains, pruning impossible shared clocks. Given columns, use W782 free row differences with a global injection, allowing all unused translations for disconnected parts. Verify independently with forward row choices and explicit common clock digits. Re-emit any witness for both supplied passages including frames, in memory only. Keep counts and proofs.

**Controls first.** Separate deterministic Random streams labelled 812 and arm. Compare tiny cases with exhaustive search over both permutations, first rows and digits. Test at least 48 Finnish practice pairs across the twelve cells including reset 30, identical openings and independently shuffled columns failing ordinary order. Include incompatible joins whose singles pass. Predict that a k-character replacement can change ranks through the first shared letter, then SD deletion alone can delay agreement. Measure batch 47 X₄ with 2,000 edits per k=1..4 and language, cycling corresponding settings (EN27 synthetic only, same normalization on kalevala_english_pg5186.txt). Replace a book span after 20 shared characters with another differing at both ends, common continuation. Count from first glyph difference up to the first run of four equal glyphs, censor at 40. Compare the same decisions on eight common body relabellings keeping c0 and eight random permutations of deck slots 0..73 keeping the deal and generator instructions.

**Outcome.** NOTHING requires checked absence of a 64-character pair in every named Eye cell. A fit alone is UNCLEAR. A failed control, discrepancy or cap leaves affected scope UNKNOWN. No statistical detection or solution claim from these tests. Limit each route to 2,000,000 distinct joins per cell, 25 CPU minutes for eyes and ten for comparison packets. One job, at most two heavy processes. Only this note and scripts/work/W812, results/work/W812 and generated/work_W812 are writable.

**Implementation record.** I stopped the first practice pass for speed before completion. Check already bound clocks during branching as well as at the leaves. After controls, a preliminary comparison pass stopped within R0 ID 6 before completing a cell or reaching the join cap. Its separate pools alone had 2,350 × 10,326 distinct prefix combinations. Index by common opening and column domains before counting distinct joins, as specified in W812. A rejected block must have a checked incompatibility. Charge the preliminary work to the comparison allowance. The test, limits and outcome rule are unchanged.

**Control development.** Generalize W782's two loops for EN27 split checks. Fix the compiled reset mask to permit a 31-bit set. The first compiled R0 comparison pass completed ID 6 but was interrupted within ID 7 for slow search. No target pair was tested in either interrupted pass. Use the most connected previous letter to fix one arbitrary global translation. In partial checks, translate to other origins in turn, discarding the temporary placements after each check. Every real solution translates to a solution of each relaxed check. The actual decision keeps global injectivity. Recheck all controls before proceeding. Allow only 430 CPU seconds in the main comparison process, reserving 170 for interrupted work, probes and margin.

<details>
<summary>Fourteen follow-up tests, each fixed before its own run</summary>

### Follow-up 1 — How far do the short pairs extend?

Fixed after the R0 comparison showed some short fits. For each packet and cell retain precisely the 24/20 successes. Increase E4 by one character at a time through 24, then both lengths by one up to 64. Track physical offset classes, dropping only failed pairs, and count distinct strings and offset pairs. A later fit must explain the entire longer observation from reset. Report the last length reached on this path and multiplicities, without interpreting a short fit as language evidence. Use the two exact searches. Independently enumerate the initial join pool on the target by comparing each supported left prefix with each right prefix, without the bitset index. Check backward from the 64-character endpoints by direct single-panel contradictions separately. The primary verdict stays fixed.

### Follow-up 2 — Any starting character and substitutions

Fixed before the wider book scan. For each of the 24 target traces, minimize the number of substituted source characters in 64 clocks. Check word starts and every offset, including spaces, with the original normalization. Also test reversed excerpts, omitted spaces, and both together, still using the same FI30 tables. For a supplied letter j and a column v, its cost is the number of its visits with no row producing the required rank there. Sum row minima to bound the cost even if letters can share columns, then minimize over distinct representatives by assignment. Check the bound by a second, backward count and assignment optimality by a dual certificate. Check tiny exhaustive and full-size planted controls first. A positive minimum in each setting excludes the exact source even for that panel alone. The sum of the two minima is only a lower bound for shared settings. No changes will be filled in or reported as text. Compare the ordinary forward minima on the original comparison packets. Other source variants are deterministic stress tests only.

### Follow-up 3 — Split selection

The twelve table settings were selected for passing the known opening splits. Repeat the original short and long tests on eight new global relabellings and eight deck-head shuffles conditional on all twelve passing the same splits. Use W782 conditional.py with streams rooted at 812, at most 100,000 proposals per type. Require independent physical replay of every accepted split. Compare short successes descriptively and check whether any 64-character pairs survive. No significance or holdout claim.

### Follow-up 4 — Same columns despite substitutions

The separate lower bounds can assign different columns to the same letter. Tighten this relaxation for all original word starts. For each of twelve Eye cells form per-letter costs on each fixed excerpt as in Follow-up 2. Visit pairs in increasing sum of independent per-letter minima, adding the unavoidable cost of putting each shared letter in a single column. Require a common injection by a second, joint assignment wherever these lower bounds permit. Seek the minimum up to 24 total substitutions across 128 supplied characters. If none costs at most 24, report only the lower bound 25. Stop a cell as UNKNOWN on CPU or join cap. Count a join after shared per-letter support at the cost threshold, before assignment. Cross-check qualifying pairs with an independent cost construction and dual optima, and compare the entire scan with exhaustive tiny examples and planted pairs. This deliberately relaxes shared clocks and rows. No statistical claim, source repair or key output.

### Follow-up 5 — Erase conflicts without supplying missing letters

Follow-up 4 left some word-start pairs at cost 23 or 24. For all pairs at cost at most 24, enumerate the possible columns on the supplied letters within the same ceiling, using certified remaining assignment bounds. For a fixed column choice, erase every unsupported position. At least 23 such erasures are needed, so try zero or one extra erasure when allowed. Enforce only clocks where both current and, after reset, both previous supplied letters remain. These clocks must permit a common first row or a common digit under one injective row order. Check by row differences and explicit digits. During branching an already fixed subset of these clocks suffices to reject when it cannot be saved by the remaining slack. Use exhaustive small checks and known positive controls. Only checked absence in this relaxation raises the bound to 25 total changes. A survivor is inconclusive. An erased letter is never guessed or propagated.

### Follow-up 6 — Do frequent letters identify their columns on real book excerpts?

Use 96 fresh practice pairs (eight per cell, stream label frequency), with two repeated 64-character strings at different starts, two sharing the first three characters and four independently sampled pairs per cell. At each original length on the supplied pair, count possible columns per observed letter (i) by repeated visits, (ii) by full column matching, (iii) by exact common clock compatibility. For (iii) force each remaining column in turn in both searches, verify all accepted assignments by physical replay. Compare with exhaustive tiny tables. Tabulate by 1, 2–3, ≥4 combined occurrences and keep repeated pairs separate. At 40 and 64 also test all word-start pairs in the book for the corresponding practice traces, using the single-panel filters and direct product. Check inclusion of the exact planted offsets, count string and location ambiguity, and separate common relabellings of both strings. No Eye fitting or gate. A size-one domain identifies only this letter given both excerpts.

### Follow-up 7 — Could a 64-character quotation start later?

Test every length-64 window in E1 and E4 after each retained frame against every 64-character slice of the normally spaced Finnish source, including nonword starts. Relax to all 31 rows at every clock and let different letters share columns. A repeated supplied letter still needs one column across visits. Test this necessary condition forward and backward, cross-checking each rejection. Report aliases between frames, any survivors and the longest supported prefix of these windows. A zero count excludes such an exact quotation at any phase in these two panels within this menu. No projection into skipped text. Include a small self-contained checker for the primary word-start contradiction independent of the compiled searches.

For a compact local certificate at the opening, count visits needed to the first failing letter (up to that conflict) in the same 31-row relaxation. Independently rebuild all decks, tables and the public inputs in the short checker.

### Follow-up 8 — Two edits that can shift the alignment

The substitution bound does not cover insertions or deletions. At both original panel starts and across all twelve settings, check every Finnish word start with at least 62 source characters remaining. Allow up to two unit changes per panel over 64 clocks. A source deletion skips one book character, an insertion skips one clock, a substitution skips one of each. No trailing deletion is necessary. Ignore skipped clocks and allow all rows 0..30 at every matched clock. Count individual alignments whose supplied visits permit one column per letter, then require distinct representatives. Cross-check with two different traversals and small exhaustive and full-size controls. Zero excludes even this relaxation. A survivor merely weakens the bound.

### Follow-up 9 — Optional spaces

At the same 24 panel starts, independently keep or drop each original space while advancing to 64 clocks, with no other changes. Check all original word starts, even if they can supply fewer than 64 characters after removing every space. Use the same generous row relaxation, independent replay and plants. Keep this arm separate from the edit bound. No changes proposed as plaintext.

### Follow-up 10 — Which letters suffice?

At the original 24 panel starts collect for each 64-character word-start excerpt the letters with empty column intersections, allowing all 31 rows and dropping injectivity. Find a smallest common set of letters that always contains a contradiction, per panel and for both panels together. Use inclusion-minimal failure sets and exact hitting sets, independently check the optimum by enumerating letter subsets in increasing size. Count how many distinct letters have to be exempted from the fixed-column rule at a minimum. This measures the strength of the local test only.

### Follow-up 11 — Can the exclusion ignore the column menu?

Use a necessary condition admitting every one of the 82 physical columns, independent of C. Permit all 31 rows and a fixed arbitrary column per letter, even allowing collisions. Keep the same Finnish supply and SD traces. Check both panels at all word starts and then all offsets, counting any local survivors, aliases and first failures. The 20 and 22 tables (also 21 and 23) now coincide. Separately include the one missing FI30 row orientation, D/278659395 inverse at both frames, solely for this bound, since split failures with fixed C need not hold for arbitrary columns. Test all six resulting table types. Use two constructions of the support masks and verify the word-start proof independently. If all settings fail on at least one panel this rules out every fixed column selection under those row tables for the corresponding supply. No wider recovery or statistical claim.

### Follow-up 12 — One contiguous change of unequal lengths

One changed word could shift every later position without costing many changes of spelling. At each original word start with 64 characters available, allow a single block of d source characters to occupy e message clocks, each 0..24, with both unchanged pieces aligned outside that block. Minimize max(d,e) per panel. Use actual row 0..30 at reset, 0..29 afterwards, allowing unrelated row choices. Ignore missing positions completely, but require one injective column assignment across both pieces. Test all possible block boundaries, including endpoints, and require the complete source slice to exist. Report the first attainable bound and number of triples (start, boundary, shift) there. Report >24 only after exhaustive nonexistence to that ceiling. Check by scanning fixed shifts and by searching fixed costs in opposite directions, with small exhaustive and full-size controls. This diagnostic can allow a fit where substitutions alone cannot. A fit gives no passage or letter outside the supplied pieces and makes no claim of joint compatibility.

### Follow-up 13 — Can the two altered blocks share a column order?

Follow-up 12 found separate fits. Check whether each panel may contain one block of up to 24 clock and 24 source characters simultaneously with a common injection for all retained letters across panels. For a fixed shift δ=d−e the most generous allowed lengths are e=24−max(δ,0), d=e+δ. Any smaller feasible gap can grow to these lengths by removing equally many aligned characters at the left and/or right edges of its unchanged pieces. Thus only these maximal gaps need be tested for a negative. Index individual survivors by shared letter domains and require a common matching. Check candidate lists and rejections independently. If one survives, report only compatibility in this relaxation of the shared clock constraints. No letter inside either block is supplied. Include positive practice pairs and small exhaustive checks.

### Follow-up 14 — How much does sharing the clock matter?

Compare four nested requirements on the original Eye settings and word starts with 64 characters available. Find the longest identical tested length on both panels under (i) separate column permutations and independent rows, (ii) a common column permutation but independent rows, (iii) also a common first row, and (iv) the complete original law. Use lengths 20..64, reporting <20 if the boundary falls below that range. Take all offsets anew at each length. Search downwards, stopping an arm at the first positive existence result. Require a verified representative assignment or exact physical replay, and check indexed negatives as before. No inference from counts at an early positive stop. The original 40 and 64 negatives, the 25/25 exclusion from Follow-up 1 and the individual letter failure curves can bound the starting lengths. The comparison is deterministic within settings and supplies no significance test.

</details>

## What was run

Run from the repository root with the installed Python 3.9.6 and Apple Clang 21. No packages, downloads or external services. [Scripts](../../scripts/work/W812/) and [compact results](../../results/work/W812/) are confined to W812. The standalone proof needs only the public data and the Python standard library.

```sh
python3 -B scripts/work/W812/proof.py
python3 -B scripts/work/W812/proof.py --wide
sh scripts/work/W812/build.sh
for test in practice run frontier distance matched joint erase frequency windows alignment letters block shared_block ladder audit
do
    python3 -B "scripts/work/W812/$test.py" || exit 1
done
```

The two proof commands are independent checks of the primary and wider column menus. The experiment ran practice controls first. `common.py` redirects W782's public input copies and outputs to W812, seeds the streams with slash-separated labels beginning with 812, and handles both original alphabet sizes in the split check. The C++ helpers are built under generated/work_W812. Temporary copies, logs and compiled files were removed after verification. `run.py` writes inputs.json, eyes.json and comparisons.json. Follow-ups 1–14 use frontier, distance, matched, joint, erase, frequency, windows, alignment (8–9), letters (10–11), block, shared_block and ladder in that order. Frontier writes extension.json and erase writes erasures.json. The remaining result names follow the script names, with an additional distance_comparison.json. Replays ran in memory. Counts can reproduce across runs even when CPU times differ.

**Costs.** Main practice 19.02 CPU seconds. Main target 2.24, main comparisons 59.75. Target checks and follow-ups recorded 190.49 seconds together, including the main target and input checks. Standalone checks took another 4.77 and 52.86. The check after rebuilding took 47.42 including controls. Target work remained well below 1,500 seconds. Main, extension, conditional and distance comparisons together took at most 451.60 seconds including 170 reserved for preliminary work. The maximum counts of indexed joins in any original cell were 35,960 on target and 684,750 on comparisons. A join counts a distinct supplied string pair after the opening and shared-domain index. Raw position combinations and repeated occurrences are counted separately.

**Interruptions and checks.** The extra conditional run reached its initial 115-second allowance after 183 complete cells. The remaining nine, including the unfinished cell, ran from scratch under the same settings. The continuation reused only complete counters, rechecked all split events and took 7.35 seconds. The command above generates all 192 from scratch with the same combined allocation. No final cell is missing. During development, checks caught a missing forced-column restriction in the practice replay, a byte-array conversion in a gap control and a short input to the follow-up 14 scan. Fixed each and reran the affected tests with their controls. The original scan always supplied 64 ranks. The final rebuild reproduced the original practice suite, splits, target rows, audit, frequency, shared-block and length comparisons apart from timing. All 18 JSON files together occupy 487,205 bytes, largest 258,754.

## Results

### The shortest check

For each rank at clock t list the columns that could print it in **any** of the 31 rows. For each supplied letter, intersect these lists where that letter occurs. An empty intersection suffices, even if different letters may share columns, the extra row can be used again and the row choices have no clock restrictions.

For E4, run that check for only A, E, I, N and space. Every one of the 71,536 starts fails in all twelve settings. This five-symbol set is the unique minimum common set for E4 under this test. E1 needs six, with 17 ties including A, I, L, N, S and space. Across both panels six suffice, with three ties including A, E, I, N, T and space. Every individual word-start excerpt has conflicts on at least two distinct letters when all letters are checked. Checking all letters, the first failure always arrives by the ninth visit to its letter. The letter sets were checked by branching on uncovered conflicts and by enumerating subsets in increasing size. The [certificate](../../results/work/W812/letters.json) includes the minimal conflict masks, with bit 29 for space. The proof script prints the longest prefix before failure and the largest number of visits to a failing letter for the smaller per-panel certificates.

**Even all 82 columns fail.** Follow-up 11 admits every fixed column selection from each full row. This removes the distinction between IDs 20/22 and 21/23 and admits the remaining inverse D table for a separate check. For the six table types, two frames and two panels, none of 539,739 offsets per trace survives. The longest locally supported prefix is 62. At word starts the minimum certificates are A,E,I,L,N,T,Ä and space for E1, and A,E,I,K,L,N,T and space for E4. These use only the table entries and supplied letters. No assumption on how earlier letters choose the rows is needed.

### Original menu and exact joins

The glyph, deal, frame and opening checks passed. Of W756's 48 settings, first failures at raw c3, c6, c10, c21 and c25 numbered 2, 14, 4, 14 and 2. All twelve remaining settings passed. There were no forbidden target starts or duplicate combinations of table, column rule and rank traces. The normalized Finnish book contains 539,802 characters. There are 5,117,399,296 ordered pairs of eligible positions per setting, counting the diagonal. The 20, 24, 40 and 64 character windows comprise 62,236, 64,828, 68,852 and 70,726 different strings. At length 64, 620 strings repeat, with 810 extra occurrences and a maximum multiplicity of five.

The initial prefix of equal ranks forces equal letters, then distinct letters at the first differing rank. Index each possible right excerpt by letter and admissible column. Intersect these sets for the left excerpt, including all columns for absent letters. Swap sides and rebuild by forward row enumeration. On the target, a direct product of separate survivors checked **298,378,287** possible short string pairs across settings, agreeing on 58,537 indexed joins and the exact winner sets when bypassing the intermediate pair filters. Empty single-letter sets were verified by forward enumeration. Failed matchings exhibited more letters than available columns.

After indexing, 41,345 pairs lacked compatible first-row bindings, 9,707 failed matching with those restrictions, 4,856 failed further shared-clock or distinctness checks and 2,199 failed the full search. For unequal previous letters a,b and candidate rows r,s, require π(b)−π(a) = s−r modulo 30. Equal letters require equal rows. Intersect differences for repeated edges. Only one global translation may be fixed. The second search keeps the allowed digits directly, intersecting r−π(a) with s−π(b) at each clock. Both maintain global injectivity. Both witnesses re-emitted the supplied parts including frames. [The additional audit](../../scripts/work/W812/audit.py) passed the first witness’s renamed letters through both original W782 free-clock routines and checked physical emission for all 609 successes across the extension path.

The paired IDs below use c1 then c3. IDs 6/7 use D9 forward spread, 12/13 D9 inverse identity, 20/21 D forward identity, 22/23 D forward spread, 38/39 singleton forward spread, 46/47 singleton inverse spread. **Singles** count physical E1/E4 positions. **Fits** count string pairs then offset pairs. **Longest** gives equal lengths for separate column orders, common columns, also a common first row, then the full rule (Follow-up 14).

| ID | Singles at 24/20 | Joins | Fits at 24/20 | Singles at 40/40 | Longest under four requirements |
|---:|---:|---:|---:|---:|---:|
| 6 | 3,565 / 8,778 | 279 | 2 / 2 | 1 / 1 | 40 / 28 / 25 / 21 |
| 7 | 2,577 / 9,136 | 3,659 | 19 / 20 | 3 / 1 | 41 / 27 / 26 / 23 |
| 12 | 5,117 / 11,978 | 839 | 9 / 9 | 3 / 1 | 41 / 28 / 26 / 22 |
| 13 | 6,149 / 10,929 | 35,960 | 227 / 276 | 3 / 0 | 38 / 26 / 26 / 24 |
| 20 | 3,054 / 6,481 | 63 | 0 / 0 | 2 / 1 | 41 / 25 / 25 / 21 |
| 21 | 2,135 / 5,875 | 1,767 | 24 / 34 | 1 / 0 | 38 / 26 / 26 / 23 |
| 22 | 4,094 / 13,250 | 311 | 5 / 7 | 2 / 5 | 40 / 29 / 26 / 22 |
| 23 | 3,323 / 9,633 | 6,197 | 36 / 43 | 1 / 3 | 42 / 29 / 27 / 23 |
| 38 | 3,797 / 6,276 | 152 | 2 / 2 | 1 / 0 | 38 / 27 / 26 / 22 |
| 39 | 3,964 / 7,422 | 5,695 | 84 / 95 | 2 / 0 | 37 / 26 / 26 / 23 |
| 46 | 621 / 18,319 | 182 | 0 / 0 | 1 / 1 | 41 / 26 / 25 / 22 |
| 47 | 480 / 13,922 | 3,433 | 22 / 27 | 0 / 1 | 36 / 26 / 26 / 22 |

**No 40 or 64 pair.** At the short lengths, 42,167 E1 and 128,033 E4 positions had nonempty sets for every letter. Matching retained 38,876 and 121,999 positions respectively. At 40 there were 20 and 14 across settings. Checking all 17 distinct same-setting string pairs directly at 40 also gave zero. At 64 both single counts were zero before matching. In Follow-up 1 the survivor counts started at 430/515 and fell to 133/154, 37/44, 8/9 and 1/1 as E4 reached 21, 22, 23 and 24. The last pair was in ID 13 and failed at 25/25. No later comparison substituted another position for a failed one.

### Comparison packets

Totals sum within settings, counting a string pair once in each setting where it fits. The ranges are totals per packet over twelve settings. The split check uses all nine panels, while the excerpt check uses E1 and E4 even when another split fails. R2 IDs 6 and 12 start with the deleted card. The 190 remaining original comparison cells have distinct table, column and rank combinations. No comparison pair reached 40 or 64.

| Packets | Pass splits | Forbidden | First fail c6 / c21 / c25 | Short string pairs per packet | Longest equal length |
|---|---:|---:|---:|---:|---:|
| Target | 12 | 0 | 0 / 0 / 0 | 430 | 24 |
| 8 relabellings | 47 | 2 | 23 / 20 / 4 | 739–1,819 | 24–25 |
| 8 deck heads | 52 | 0 | 22 / 6 / 16 | 379–3,390 | 24–25 |
| 8 split-matched relabellings | 96 | 0 | 0 / 0 / 0 | 445–2,976 | not measured |
| 8 split-matched heads | 96 | 0 | 0 / 0 / 0 | 545–1,753 | not measured |

The original relabellings supplied 8,112 short string pairs, the heads 8,951. The conditioned samples took 1,933 and 540 proposals and supplied 8,962 and 7,909 fits respectively. Conditioning requires all twelve passes, without requiring the original 36 failures. Compatibility at short lengths is common in these controls. No tail probability is inferred.

### How tightly does the book constrain the columns?

The small tests agreed on 57,139 decisions for two to four letters, including 3,489 feasible cases. They enumerate both permutations, first rows and digits for each small table and supplied pair. The two-letter tests cover every possible pair of rank sequences for the chosen lengths. The larger tests sample observations including planted ones. Disconnected mod-4 checks accepted two disjoint opposite pairs, and rejected an opposite pair alongside an adjacent pair. The latter cannot fill the two remaining opposite sites.

All 48 practice pairs passed at all three lengths in both the Python and compiled implementations. Ordinary columns failed in 36 at reset and 12 at later visits. Twenty-four had three or more identical opening characters, including twelve repeated 64-character strings at different offsets. Fourteen used reset row 30. All 48 separately feasible conflicts failed jointly, half at reset and half at the next clock. The scan checked 19,296 practice offsets and the index checked 4,800 direct pair decisions.

In Follow-up 6, 671 tiny image queries agreed with exhaustive results. For 72 fresh pairs of **different** passages, the table counts observed letter identities per pair with exactly one possible column. Counts in the middle three columns are successive tests for letters occurring at least four times across the two excerpts. The last two columns report full-rule results for rarer letters.

| Lengths | Repeated visits | Also matching | Also clocks | 2–3 visits | One visit |
|---|---:|---:|---:|---:|---:|
| 24/20 | 291/366 | 304/366 | 343/366 | 275/404 | 97/303 |
| 40/40 | 610/687 | 636/687 | 685/687 | 363/375 | 160/190 |
| 64/64 | 857/932 | 891/932 | **932/932** | 276/280 | 142/148 |

The 24 repeated-string pairs forced only 206/316 frequent columns at 64. In the full book, 6,046 candidate string pairs at 40 and 96 at 64 were checked. All 72 different-passage cases located just their planted strings at 40 and 64, with unique physical positions in 66 and 72 cases. Repeated-string cases all had more than one repetition pattern at 40 and exactly the planted string pair at 64, always with multiple locations. These are supplied-source practice results. Unused letters can still permute.

**Forks.** The median X₄ was 2, 3, 4 and 5 for edits of lengths 1 through 4 in each language. Of 2,000 trials per length, the counts with X₄ ≤ 4 were 2,000, 1,994, 1,355 and 27 for Finnish, and 2,000, 1,996, 1,317 and 25 for English. No trial reached the 40-character limit. Even after the first unchanged letter, deleting different previous glyphs can delay the return to equal glyphs. This is a practice calibration only.

### How far can a quotation move or change?

- **Later start (7).** Across 1,056 framed windows, 540 distinct table and rank windows remained after aliases. All 291,459,060 comparisons against the Finnish book failed even with all 31 rows available and different letters allowed to share columns. The longest supported prefix and suffix of these 64-character windows were both 54.
- **Substitutions separately (2).** With independent column orders, the best same-setting sum of the two minima at 64 was 11 at word starts and 9 at all offsets. The corresponding original comparison ranges were 11–12 and 9–11. The minima over all offsets were 10 for reversal, 10 for deleting spaces and 9 with both changes. These deterministic alternatives each still require at least four changes on each panel. The assignment routine checked distinct columns and equal primal and dual costs. A backward calculation checked bounds. Controls covered 192 small decisions and 24 planted passages with and without six substitutions.
- **Substitutions together (4–5).** For every letter and column count unsupported visits on each panel. Add costs before minimizing to enforce the same column. The scan sorted the two single costs separately and advanced monotonically within each left start. Among 61,408,791,552 ordered position pairs across settings, 1,409,791,844 had separate per-letter bounds at most 24. Only 780 still did when requiring each letter to keep its column. Distinct representatives left 30 pairs at cost 23 or 24, including six at 23. Reversing the loops and accumulating costs in the opposite order agreed. All 30 failed a necessary clock test after erasing forced mismatches and allowing any remaining single erasure. In particular a dropped position removes both its clock and the next from paired requirements. The checks certified 226 conflicting subsets by explicit digits. Thus **at least 25 substitutions in total** are necessary across the original 128 supplied characters. Attainment at 25 is unknown. The two stages checked 1,200 tiny pair costs and 24 plants, then 90 small erasure decisions and 12 full-size pairs before and after a change.
- **Two edits or optional spaces (8–9).** No individual alignment survived, even before matching. The 62-character availability rule gave the same 71,536 starts. The edit traversal agrees with splitting into two halves and enumerating edit placements, and the spacing traversal agrees with word-by-word branching. There were 96 small and 60 full-size controls.
- **One changed block (12–13).** Separately, the smallest maximum of deleted and inserted lengths was 9 on E1 (ID 12) and 14 on E4 (ID 22), with one and two placements. Per-setting triples of minimum, count and equal-length count are in [block.json](../../results/work/W812/block.json). Even expanding a block on **each** panel to the 24-character allowance left no shared-column fit. Across 19,071,143 combinations of individually supported maximal gaps, every pair had an empty shared-letter domain. Opposite traversals checked the individual limits and a direct product and bitset index checked the joint result. These tests used 120 small and 48 full-size controls for the individual case, then twelve of each for the joint case.

## Limits

The exclusions concern this edition, normalization, SD reading and the stated rank tables. Short fits are decisions about already supplied strings. No unknown passage, key or literal panel was selected for reading. No fitted recovery, new signal, gate credit or permission for an Eye run follows. No conclusion extends the separate relaxations to arbitrary combinations of edits, changing columns during a message, or different source material.

I stopped before the hour because the entire requested menu has checked contradictions, including an independent five-symbol proof. Fourteen follow-ups covered the short boundary, selection of controls, changes to the text and alignment, arbitrary physical columns, interior windows and the ability to identify columns on practice passages. Additional searches for permutations cannot remove an empty intersection.

## Next

No further search on these excerpts under these tables. If a separate clue identifies a different Finnish edition, the same independent column check would cost roughly one CPU minute for a text of comparable length, before any surviving joins.

WORK_SUMMARY id=W812 verdict=NOTHING readable=no gate=none eye_data=yes minutes=45
