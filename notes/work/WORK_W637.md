# W637 — Link the living eyes and window lines (Codex worker, GPT-6, 2026-12-13T22:36:02Z–2026-12-13T23:36:27Z UTC)

## Result

The Finnish window line is in runo XXVIII, one later than the cited chapter. I tested the quoted words at their actual location.
Neither whole couplet fits anywhere under either spelling rule. All **807,728** linked placements fail.
Three shared letters outside the eye words alone rule out the link. Even the two inflected eye words clash at their fifth letter.
This closes the stated shared-sign reading. It leaves the source of the messages and any changing cipher open.

## Test as fixed before running

Fixed 2026-12-13T22:37:01Z from the queue and Finnish K before Eye access. W637 only. Searches for SILMIN, IKKUNOILTA, I2266-18, linked cribs and paired Kalevala passages in notes/IDEAS.md and data/research-map.json found no identical test. I2253-2 concerns island spacing. W621 tested two lock passages with letters and pairs. Reuse its local and joint machinery, with word-start tags here. CHECK_2266 I2266-18 motivates shared forms only.

Source correction fixed now. W372 headings in data/reference_texts/kalevala_finnish_pg7000.txt put the literal window line in **XXVIII**, after heading 13738, despite G2253 F2253-13 and CHECK_2253 placing it in XXVII. Audit all occurrences across 50 runos by whole word subsequence. Report the literal VI × XXVII menu separately as empty if confirmed, no rejection from that. Follow the exact words in their actual location with the next verse. Use only VI for A (the duplicate in X is outside scope). One-based lines:

- A 2390–91 ENÄMPI ELÄVIN SILMIN / SINÄ ILMOISNA IKÄNÄ
- B 13766–67 SILMÄN ISKU IKKUNOILTA / TUOSSA LIETO LEMMINKÄISEN

Batch 31 E and linked C. Reconstruct physical triangles from messages.json, verify corpus.py and trigrams.csv, rank ascending over bodies after raw zero. Retain body head 66 outside payload. Report zero-based payload offsets (add one for body), natural panel order. NFC uppercase alphabetic words. Two modes, letters alone and letters tagged start vs interior. Flag even copies of consecutive identical tokens across words and lines, resetting only per couplet. Index exact first-occurrence codes at every contained payload start and join on distinct panels in both assignments, one injection. Require ≥4 B positions whose token occurs in A, ≥2 with both endpoints outside SILM words. Report shared types and positions also after removing all SILM words and rebuilding flags. Independently concatenate flagged patterns without a seam test, compare every equality and inequality by pairs up to first conflict, record longest consistent prefixes and coordinates.

Per mode 24 first/interior/end paired injections, 24 forced cross contradictions retaining both local patterns. Seed SHA256(W637|arm|replicate) big-endian, replicas 1..999 or 1..24. Total qualified hits over both modes against 999 N (uniform within-panel payload permutations rejecting doubles including head joins) and 999 consistent within-distinct-word scrambles with retokenization. Inclusive plus-one upper tails, Holm .05 over both, require both and a hit. Zero gives both tails one by definition. Failed checks or missing input UNCLEAR for affected scope. Zero closes the tested printed couplets only. This is a fixed crib feasibility screen, no key recovery or reading.

### Follow-up 1 — can the link itself survive?

Fixed 2026-12-13T22:38:11Z. Replay K via independent heading regex, CSV via raw trigram values, retokenize, check every concatenated prefix in both orders by pair constraints. Keep SILM slots at their positions but ignore all constraints touching them. Discard local constraints and all inequalities too. Ask whether even the remaining cross equalities hold. Find a shortest contradictory subset of up to four edges using distinct letters and distinct source and target words, require the same edges in both modes. Count each shorter candidate, independently replay witnesses, retain a positive control for all edges. This tests necessity only.

### Follow-up 2 — unlimited position tags

Fixed at the same clock check. Allow arbitrarily many tags on any letter, possibly different at every occurrence. Keep only the necessary condition that equal glyphs imply equal bare letters, dropping even the transfer threshold for this first bound. Test both local and joint placements including after masking SILM slots in place and after dropping those words entirely and closing gaps. Count survivors and how many still allow ≥4 transferred B cells (≥2 outside both SILM words, all outside in masked/deleted arms). Check by direct implications and a separate index by repeated glyph, including plants with split letters and a forced collision. No partial score earns credit. Both follow-ups are exact necessary conditions for fixed coordinates within each menu, no new statistical claim.

### Follow-up 3 — break the alignment

Fixed 2026-12-13T22:39:47Z. For each primary alphabet first let the letters fall in any order anywhere within the two panels, jointly testing only whether each token's two occurrence totals fit one rank across the panels. Report both independent capacity checks and existence of a distinct representative for every token (augmenting paths, replay with subset obstruction or explicit injection). Repeat ignoring SILM constraints. This preserves precomputed flags. Next, for original order but arbitrary intervening signs, test equality-only subsequences using W621 skip.options/test versus earliest, additionally remove the SILM words entirely and retokenize. Check 150 tiny instances and 24 positive controls per mode. Count surviving ordered panel pairs, no inference from necessary conditions.

### Follow-up 4 — split letters plus variable word gaps

Fixed 2026-12-13T22:40:54Z. Combine Follow-ups 2 and 3 on the two whole printed texts. Keep letters contiguous inside each word, allow gaps of 0..g unscored signs between words (line break included) in each of two distinct panels. For each primary alphabet permit a fresh variant tag at any occurrence after flagging. Thus identical signs must still mean the same underlying token, but the reverse implication is dropped. A prediction now requires a shared sign and token. Test existence without a quota, with ≥4 shared B cells including ≥2 outside with outside witnesses, and additionally with all four SILM cells aligned to the same four signs respectively. Search g=0,1,2,4,8 and unrestricted, find minimum feasible g over all 72 panel pairs by monotonicity. Use word start domains, pair constraints and exhaustive branching. Independently check rejections and minimum by a second solver or report unverified bounds. Use planted successes, forced contradictions and tiny exhaustive checks. Cap 600 CPU seconds per solver, unfinished questions UNKNOWN. Only impossibility is decisive. No fitted keys, no significance from permissive matches.

### Follow-up 5 — could one glyph cover two letters?

Fixed 2026-12-13T22:43:15Z. Preserve every letter, order and both whole texts but let neighboring letters in a word occupy one cell. Exhaust every tiling by singletons and ordered pairs independently at each occurrence, plain and word-start tagged by first position, flags per couplet, no gap signs. Use W621 tile.solve previous-distance masks adapted for tags, verify by direct scanning with two-way constraints. Report total parses and offset multiplicities, complete local and joint placements, quota hits and how many also spell SILM in the same whole tokens (none crossing the M boundary). Validate tiny exhaustive cases and 24 positive tilings per arm. Any survival is descriptive only. No replacement for primary arms.

### Follow-up 6 — wrong passage or wrong chapter?

Fixed 2026-12-13T22:45:51Z. The chapter mismatch motivates a full K check. In every Finnish runo, take every verse containing SILM anywhere within a word and the next nonempty verse in that runo. Test all ordered pairs of different occurrences, including repeats at distinct locations, as a superset of every alternative B and A. Original two modes and offsets, requiring ≥4 B predictions, ≥2 with both endpoints outside all words containing SILM. Track the prefix-only SILM subset. Separate local counts, full joins, quota hits and those retaining one named anchor. Rebuild source by regex and check counts by explicit pair constraints from CSV. No promotion or p-value from this broader search. Zero qualified hits gives both tails one. For a surviving menu reserve any statistical evaluation for a separately specified test.

### Follow-up 7 — how much of the anchor itself is viable?

Fixed 2026-12-13T22:46:45Z. Keep only the literal SILMIN and SILMÄN, both prefixes of lengths 4–6 independently in the two original modes. Require exact C across clipped words on distinct panels. Report both counts and counts ignoring all inequalities. Independently enumerate by location and join exact stem addresses. If the two complete words cannot meet, the result also covers every simultaneous change of the surrounding spelling and word order leaving those internal constraints intact. To allow unknown boundary flags separately relax the initial S, first requiring S to agree and then allowing either S flag, and allow arbitrary internal variant tags while retaining the four literal SILM sign transfers. Check full injected anchors and a one-cell corruption. No claim from the shared stem alone.

### Follow-up 8 — how many other words fit the stem?

Fixed 2026-12-13T22:47:39Z. Keep both six-letter words and all four matching SILM signs. Use all 30 compatible ordered anchors under unrestricted variants of the same bare letter. Allow every other word in full anywhere without overlap on its panel, any order, arbitrary gaps, any variant after tokenization. A shared sign must still denote the same bare letter. Count placements of all twelve words and then all ten other words minus 1, 2, … by increasing number omitted until ≥4 B predictions including ≥2 outside with outside witnesses hold. Track the corresponding minima preserving word order, both alphabet modes, retain precomputed flags. Report an example and verify counts independently by position recursion versus domain intersection. Check 24 planted and corrupted anchors per mode. Stop solver at 600 CPU seconds each, caps UNKNOWN. A shortened placement under occurrence-specific variants is only a permissive bound. No significance claim.

### Follow-up 9 — specificity of the permissive rescues

Fixed 2026-12-13T22:49:23Z. The all-word arbitrary-order result is post hoc. Condition explicitly on its same 30 anchor placements, no selection of new ones. Count qualified all-word placements across both modes with the exact Follow-up 8 rules (arbitrary order, zero omissions). Compare descriptively to (a) 999 within-panel payload shuffles holding body [0,24), both legs of every A passage and all 30 anchor pairs' signs fixed, rejecting doubles including joins, and (b) 999 consistent within-word letter scrambles of the ten **other** words only, with original word tags and even flags rebuilt. Seeds as before, arms condition and scramble, loop A then B in printed order. Record inclusive upper tails, count ties and zeroes, median and range, check the real count and first 24 replicates by direct recursion. No claim beyond specificity regardless of tails. Keep initial anchors and the same texts across modes in a replicate. Time limit 1,800 CPU seconds per arm, any incomplete comparison UNKNOWN.

On the observed packet separately report minima of total inversions within panels, total intervening signs, maximum variants needed per underlying token, total different signs, and counts retaining both line orders (every word from the first line before every word of the second), across all qualified placements. Check by two independent enumerations of coordinate tuples. No independent validation value from choosing a minimum.

### Follow-up 10 — erasure tolerance

Fixed 2026-12-13T22:51:17Z. How many potentially mistranscribed cells would have to be ignored, without shifting everything else? After tokenization erase arbitrary individual positions with alignment fixed. Count remaining transfers from surviving positions only. For each of the two original arms and all placements find exact fewest erasures allowing (i) C, (ii) C plus ≥4 B predictions including ≥2 outside with outside witnesses, and (iii) the latter plus at least one sign transferred between the two SILM words. Adapt W621 masks.cpp. Enumerate sufficient supporting edges, verify residual maximum matching by dual bounds, independently count qualifying windows by direct pairs, replay masks and brute-force 150 tiny instances. Also find the minimum under unlimited refinements of either token alphabet with and without both quotas by independent per-sign upper bounds and explicit enumeration of the needed transfer supports. No chart extraction, key fitting or recovery claim. The masks measure a distance only.

### Follow-up 11 — can the primary controls ever give a positive?

Fixed 2026-12-13T22:54:38Z. The two 999-replicate nulls are tied at zero. Follow-up 3 already answers this for N by per-panel capacity. For the word-scramble null use a second necessary condition independent of spelling. At fixed lengths a letter can generate at most two flagged tokens, or three with position tags because no two starts can be adjacent. Sum these caps clipped by letter counts per text and jointly. Also check frequencies by assigning joint glyph count pairs to letter budgets, at most two or three distinct labels per letter, retaining token totals in each text. Relax all ordering, start and actual run conditions after this cap. Test the same condition on the interior-only subsequences, whose exact start positions are known, bounding each letter's residual counts after distributing one start per word. For tagged letters reject any sign used as both start and interior. Enumerate all windows, report survivors per bound and independently verify any total rejection. Check planted legal word permutations. These are one-sided tests of whole scramble families, no significance from a survivor.

### Follow-up 12 — robustness to the choice of verse

Fixed 2026-12-13T22:56:33Z. Combine Follow-ups 6 and 11. Across the same 123 K contexts, first drop the following verse entirely and test local and joint C, same quotas and modes. This isolates what comes from the eye expressions alone. Separately keep whole couplets, but allow arbitrary anagrams independently per word occurrence, even repeated words. Count local source/offsets that could possibly fit under each of three necessary conditions. First bound distinct symbols per letter. Next enforce word inventories, the impossibility of a double flag unless adjacent identical letters are available, and start/interior roles for tags. Finally for every survivor test exact local existence by spelling recursion. If local matches exist, test joint C with shared binding and original outside-word masks on those surviving position pairs, stopping within each pair at first qualifying spelling. Verify total negatives independently or leave them UNKNOWN. Use 24 positive scrambled injections per mode. 600 CPU seconds per solver, unfinished questions UNKNOWN. The comparison is one of scope, no positive claim from searching variants.

### Follow-up 13 — exact shorter quotations

Fixed 2026-12-13T23:00:42Z. The two full endings already contradict C. To distinguish an ending conflict from an inability to predict any surrounding text, insist on both intact SILM stems but allow (a) every contiguous substring of each printed couplet containing all four stem letters, (b) the same after removing IN and ÄN from those two words, (c) any subsequence of whole words retaining the eye words, independently clipped to 4, 5 or 6 letters. Keep flags and tags from the complete original spellings, require C, distinct panels, ≥2 outside B forecasts with outside A witnesses as before. In (b) also verify that recomputing flags is identical. Count legal source/offset pairs, local joins, exact hits and qualified hits including overlapping menu entries separately. Report maximum retained length of qualifying pairs and coordinates if present. Direct replay independently by growing windows from four-sign anchors or checking first-occurrence codes. Check 24 injections into each mode with an intact stem and two outside predictions. No statistical claim from an abbreviation.

### Follow-up 14 — exact deletion boundary

Fixed 2026-12-13T23:02:04Z. Crops and whole-word omissions gave no linked hits. Final relaxation for abbreviations. Keep each SILM stem intact, but permit deletion of any individual tokens outside the four-letter stems, still requiring two predicted B cells outside the original eye words with matching witnesses outside the other eye word. Do not reflag, keep exact equality and inequality, both modes, contiguous output per panel. Find the maximum number of the 78 positions retained jointly, without counting duplicate paths. Enumerate fixed lengths before and after the stems, prune by sign diversity and cross support, test simultaneous subsequences by first occurrence with a shared partition. Independently replay the upper bound in a different traversal, verify concrete retained coordinates by direct pairs, check short exhaustive cases and injected plants. 600 CPU seconds per solver, any unfinished bound UNKNOWN. No statistical credit from deleted fragments.

### Follow-up 14 verification method

At 2026-12-13T23:08:09Z the backward tagged traversal was still incomplete. Add a separate exact upper-bound test under the same 600 CPU seconds per solver. For every fixed length tuple, start with the repeated wire signs and their possible source tokens, independently of the direct subsequence ordering. Intersect domains of a sign at all its sites and require strict monotone source embeddings. Use earliest and latest positions to rule out unreachable candidates. Branch over sign classes. Check against the same tiny exhaustive tests and positives. A timeout stays UNKNOWN for that implementation. The deletion maxima require one completed independent replay and checked witnesses.

### Follow-up 15 — specificity of the maximum retained length

Fixed 2026-12-13T23:14:58Z. The completed independent traversal makes a reference comparison feasible. On 999 M packets (body [0,24) and the 18 atlas intervals on both sides held, no extra anchor holds) and 999 shuffles of the other ten words within word, keeping SILMIN and SILMÄN fixed, retokenize and rebuild every common distinct four-sign start across panels. Ask whether **any** permitted linked deletion reaches ≥32 retained positions, inclusive over both modes as in Follow-up 14. The sign-domain solver may stop on the first qualifying maximum since only exceedance matters. Arms deletionM and deletionText. Use inclusive plus-one tails for description only. Check both sides of the actual boundary, replay positive coordinates by explicit pair constraints, cross-check the first 24 full packets per arm with the direct solver subject to 600 CPU seconds for that cross-check. Stop at 1,800 CPU seconds per full null arm, report incomplete comparisons as UNKNOWN. These are retrospective diagnostics, no promotion of fragments.

## What was run

From the repository root run `bash scripts/work/W637/reproduce.sh` with Python 3.9.6 and clang++ (C++17, -O3). No extra packages. The directory `results/work/W637/` holds 27 JSON receipts totaling 113,055 bytes, largest 29,734. The final verify.py check passed. Times below are elapsed seconds of completed runs rounded to a tenth. C++ helpers run under their Python driver. All positions are zero-based within the payload or the stripped source, unless marked as file lines.

| Work | Files under scripts/work/W637 | Seconds |
|---|---|---:|
| Original linked C and both nulls | screen.py | 14.1 |
| Opposite-order replay, short contradiction and independent recount | replay.py, audit.py | 22.0 + 3.4 |
| Free tags, panel totals and arbitrary subsequence tests | refine.py, spread.py | 1.1 + 22.0 |
| Free tags and word gaps | gap.cpp, gap.py, check_gap.py | 9.4 + 78.5 |
| Flexible tilings | packed.py, packed_check.cpp, packed_check.py | 67.4 + 43.6 |
| K inventory and anchor reductions | book.py, anchor.py | 2.4 + 5.3 |
| Permutations of words | words.cpp, words.py, words.py verify, metrics.py | 3.3 + 2.6 + 2.8 |
| Conditional controls | condition.py condition, condition.py scramble | 920.0 + 996.7 |
| Aligned erasures | erasure.py, check_erase.py | 34.9 + 131.9 |
| Diversity and anagrams | diversity.py, check_diversity.py, contexts.py | 12.5 + 0.5 + 57.7 |
| Crops and deletion bound | quotes.py, omit.cpp, verify_omit.cpp, omit.py | 8.1 + 17.4 |
| Deletion specificity | omit_null.py, both arms with and without verify | 130.5 + 433.8 + 277.0 + 559.1 |

W615 crib.eyes checks both carriers and rebuilds triangles from physical rows alongside corpus.triangles. W621 link supplies local coding, scanning, shuffles and injections. Its random stream is replaced with W637 seeds. The primary arm names are N, text, plant0 and plant1. W621 skip, tile and masks are reused in follow-ups. W536 load independently checks the atlas mask. I stopped a slow unindexed tiling join, switched to bit sets and restarted. I also restarted the context check after moving a repeated tokenization outside its loop. The menus did not change. Only completed reruns supply counts.

## Results

### Source and actual screen

The VI × XXVII instruction literally yields **no source pair**. The first phrase occurs at VI file line 2390 and X line 3712. The second occurs only at 13766, after “Kahdeksaskolmatta runo” (XXVIII). The two independent section parsers agree. Every result below for the named pair uses the two literal quotations at VI and XXVIII. There was no search over nearby alternatives to choose the primary source.

The nine payloads have 1,018 cells. Each alphabet gives 712 starts for A (35 letters), 640 for B (43 letters), and 403,864 ordered pairs after excluding same-panel placements. Neither local list has any complete entries. Direct checks in both concatenation orders found zero joint hits. In the table, the first conflict is a required equality at two local positions with different *raw trigram values*. All tied coordinates are in audit.json.

| Text | Mode | Longest prefix | First example | Ties | First conflict |
|---|---|---:|---|---:|---|
| A | either | 8 | E1 at 25 | 7 | 2,8 → 81,65 |
| B | letters | 7 | W1 at 51 | 7 | 0,7 → 77,1 |
| B | start tags | 11 | W1 at 13 | 11 | 8,11 → 49,11 |

Among distinct-panel pairs these maxima occur 4,009 times with A first in each mode, and 4,423 or 6,919 times with B first. No alleged plaintext was selected. All 48 planted pairs were detected at the designated offsets and all 48 forced cross conflicts were rejected with both local patterns intact. Each of the 999 N and 999 text packets scored zero across both arms. Both inclusive tails and Holm values equal 1.

### What the link requires

These are predictions made by the **Finnish texts**, before any placement. No Eye binding survived. In both modes every shared token has its base flag. A caret below denotes a word start.

| Mode | Shared types | B cells predicted | Matching source-target pairs | After deleting SILM words, types / cells / pairs |
|---|---:|---:|---:|---:|
| Letters | 10 | 34 | 134 | 10 / 28 / 84 |
| Start tags | 11 | 29 | 93 | 10 / 23 / 55 |

The remaining untagged types are A E I K L M N O S Ä. The remaining tagged types are A I I^ K L M N O S Ä. Deletion removes S^ from the originally shared tagged set. Counting witnesses outside both words in place gives the same target totals as deleting and reflagging.

A minimal contradiction for both modes uses just three outside equalities. Require N from ENÄMPI at A[1] to equal the N in IKKUNOILTA at B[14]. This leaves 5,181 placements. Add Ä from ELÄVIN at A[8] to LEMMINKÄISEN at B[38], leaving 57. Add I from ILMOISNA at A[22] to ISKU at B[6], leaving **zero**. Dropping each edge in turn restores 60, 63 and 57. Among 55 possible common edges and 617 pairs under the distinct-letter and distinct-word rule, the minima were 4,929 and 39. The second tested triple sufficed. Direct comparisons, bit intersections and grouped tuple counts agree. Overlapping starts make these counts dependent.

### Why the nulls cannot distinguish the printed proposal

* With letters, I needs 8 and 7 identical signs. The largest single-sign counts by payload are 4,5,4,4,6,6,5,5,5. With tags, interior I needs 6 and 5, and N needs 6 and 4. Neither token has even one common eligible sign in any ordered pair. N preserves this obstruction even if all words are reordered with their token flags intact. Removing the two eye words leaves zero eligible untagged pairs. In tagged mode 9 pairs pass separate capacities, one admits distinct representatives, and none preserves the order even as subsequences with inequalities dropped. This last result was checked by occurrence joins and earliest possible placement, with 150 tiny instances and 24 positive controls for each mode and deletion state.
* Anagrams cannot rescue the letter inventory. A plain letter can give at most two signs. With start tags it can give at most three because all words are longer than one letter. Clip those caps by counts. Plain A, B and their union allow at most 19, 24 and 26 types. Observed minima are 24, 29 and 35. With tags the caps are 25, 34 and 38. Just 57 placements pass the three size checks. Every one needs 15 I positions, but the three most frequent signs in their two windows cover only 13 or 14 positions. Every one also uses at least four signs as both starts and interiors. These are independent obstructions. All 48 scrambled plants pass the bounds.

### Wrong citation and alternate readings

The K scan found 123 SILM lines in 39 runos, all with followers, including 108 with a word beginning SILM. There were 15,006 ordered occurrence pairs. Per mode the whole-couplet menu has 81,051 local and 5,774,026,160 joint opportunities. The prefix subset accounts for 71,100 and 4,438,158,128. No local matches, so no complete or anchored joins. Longest whole-couplet prefixes were 12 and 13. Even the first lines alone yield zero local matches per 103,587 starts per mode (9,442,662,336 joint opportunities each).

Allowing any anagram per word, the type bound leaves 282 plain and 29,984 tagged local windows over the 123 whole contexts. For each sign intersect possible tokens over its positions, allowing even flags only where an equal predecessor is possible. Every remaining window has a set of signs with fewer available tokens than signs. A second construction checked each deficient set from word counts. No exact spelling branch was needed. All 48 scrambled injections passed.

Additional independent relaxations on the named pair gave the following results.

* Even if a letter can be split into unlimited variants, each sign must still denote one letter. A/B local counts were 0/0, 4/0 ignoring the eye words in place and 5/0 after closing those gaps. The last menu had 471,352 joint placements. The sign implication and group-by-sign checks agreed on every local window and on 24 split-letter controls and 24 collision controls.
* With variants and intact words in printed order, none of 72 panel assignments works even with unrestricted interword gaps and no quota. Thus no finite minimum gap exists in either mode. A backward placement search dropping even flag distinctions also rejects all 72. Its positive and corrupted checks, 48 paired gap plants, 48 contradictions and 48 tiny exhaustive comparisons passed.
* Packing one or two letters per sign gives 2,987,920 parses of A and 140,182,120 of B. Counting offsets gives 2,368,173,340 and 103,797,086,770 respectively, or 218,001,033,477,967,563,200 ordered distinct-panel combinations per mode. Previous-occurrence masks and a separate direct traversal agree. The untagged lists of 2,284 and 39,467 local matches left 71,907,295 distinct-panel pairs. Tagged lists of 11,008 and 272,831 left 2,283,090,486 pairs. **No pair** shared an exact partition, even before the prediction and SILM conditions. All 48 planted tilings and the exhaustive five-letter binary checks passed.

### What remains of the stem when the context is shortened?

Exact linked prefix counts are identical for the two alphabets. Each cell below shows exact pairs / pairs retaining required equalities only, with lengths measured from each word's start.

| A length against B | 4 | 5 | 6 |
|---|---:|---:|---:|
| 4 | 284 / 286 | 269 / 286 | 254 / 286 |
| 5 | 2 / 2 | 0 / 2 | 0 / 2 |
| 6 | 2 / 2 | 0 / 2 | 0 / 2 |

At length 6 against 6 there were 840,352 placements. Only E1 and W1 in either order at payload [39,45) keep all equalities. Both read 44 48 42 19 48 13. The fifth sign would have to represent I in SILMIN and Ä in SILMÄN. Relaxing the initial S flag alone still gives zero. This also covers arbitrary outside changes that preserve these internal constraints. All 24 injected anchors and 24 changed final letters passed the checks.

With both stems intact these are the results for shorter quotations. Each menu counts offsets, ordered panels and retained position choices per mode. Local pairs were joined on four equal signs first, then checked for all equality and inequality constraints. The direct replay started at the stems.

| Retention rule | Menu per mode | Local stem joins, plain / tagged | Exact joint, plain / tagged | Qualified in either |
|---|---:|---:|---:|---:|
| Contiguous crops | 6,407,003,200 | 1,494 / 3,036 | 1,281 / 2,125 | 0 |
| Crops after trimming both inflections | 5,597,211,672 | 560 / 2,391 | 560 / 2,391 | 0 |
| Omit whole words and vary both endings | 5,677,590,528 | 817 / 1,947 | 817 / 1,947 | 0 |

All 48 short positive controls worked. When individual tokens can disappear, the maximum retained length is **27/78 plain, 32/78 tagged**. The first plain witness uses W1 [38,48) and E1 [41,58). The tagged witness uses W1 [12,24) and E2 [15,35). The retained source indices are in omit.json. These severely shortened fragments are compatible by construction and provide no independent reading.

The search split each text at the two fixed stems. Across 284 four-sign anchors, it grew the A prefix backward and both suffixes forward. For a fixed sign and chosen token the earliest remaining source occurrence dominates a later one with the same outside status. Every later choice leaves a subset of usable positions. A reverse traversal agreed on plain and stopped partway through tagged under its 600 CPU-second limit (empty output at the driver, precise exit cause unrecorded). That attempt is UNKNOWN and has no exclusion credit. The separate verify_omit.cpp search completed both modes with different witnesses. It intersects possible tokens per sign over monotone occurrence ranges, removes occupied tokens and branches on the fewest options. Once tokens are fixed, the latest embedding simultaneously maximizes which sites fall outside the inflections. Both complete solvers passed 150 small exhaustive examples and 48 injected deletions each. All four maximizing witnesses pass direct pair replay.

At the observed maximum of 32 cells, 998/999 M controls reached or exceeded it (inclusive tail .999). M left 264–268 usable stem placements per packet. Word scrambles preserving the eye words reached 32 in 691/999 (tail .692) over the same 284 usable stems. The comparison recomputed the two-mode maximum threshold event for every packet. Direct recursion matched the first 24 packets of each arm, including 23 and 14 exceedances respectively. The shortened matches have no evident specificity.

### What if some glyphs are wrong?

At fixed full alignment, these are the minimum erased cells out of 78. Parentheses give the number of placements admitting at least the required transfers after some erasures.

| Token rule | No quota | 4 B cells, 2 outside | Also transfer between SILM words |
|---|---:|---:|---:|
| Plain | 52 | 52 (12,506) | 52 (2,076) |
| Tagged | 47 | 47 (4,466) | 47 (1,015) |
| Plain with unlimited variants | 12 | 12 (26,908) | 13 (4,487) |
| Tagged with unlimited variants | 13 | 14 (8,279) | 14 (1,809) |

For a fixed token and sign, every occurrence of that pair can be kept together. Without extra variants, kept pairs form a matching. After reserving enough pairs for transfers, maximum weight matching counts the other cells, with equal primal and dual weights checked. With variants, each sign contributes its largest token count unless forced by a transfer. Direct enumeration of target subsets recovered the feasible counts and the entire variant score distributions. Sums of individual token maxima gave upper bounds of 27 and 32 retained cells without variants. Testing the remaining conflicts reduced those to 26 and 31, agreeing with the masks. There were 150 tiny cases per variant rule, checked over all erasure subsets and both panel orders.

### How permissive does a positive placement have to be?

Thirty ordered anchor placements retain identical SILM signs under extra variants. All share their payload offset across panels. Requiring entire words keeps two letters outside the eye words as the only additional transfer quota because the shared stem already supplies four predictions.

| Mode | Order | Fewest omitted words | Arrangements there | Meeting quota |
|---|---|---:|---:|---:|
| Plain with variants | Printed | 2 | 315,650 | 52,061 |
| Tagged with variants | Printed | 2 | 120,814 | 14,279 |
| Plain with variants | Any | 0 | 3,039 | 2,679 |
| Tagged with variants | Any | 0 | 148 | 61 |

Example with all words, plain variants, E3/W3. Starts in source order are [20,65,0,75,79,95] and [0,7,27,56,64,93]. Moving SILMIN before the preceding two words costs two inversions. The arrangement skips 127 signs and needs nine variants of one token. Independent placement and compatibility searches agreed per anchor and on all qualifying full-word coordinate tuples. The 24 successes and 24 corrupted anchors per mode passed under both orders.

Separate minima across all qualifying full placements are 2/7 inversions, 40/51 intervening signs, 8/7 maximum signs needed by one token and 59/62 total signs used (plain/tagged). Just 99/0 keep both lines in sequence on both panels. W4 and E5 together account for 2,350 of the 2,679 plain and 60 of 61 tagged placements. These counts reuse the same anchors and are strongly dependent.

Conditional controls kept the 30 anchor placements. Shuffling freed 35,23,31,77,84,99,43,19,21 payload cells in natural order. The observed combined count of 2,740 was ordinary in the panel controls, median 2,864, range 375–52,912, no ties or zeroes, 524/999 greater and inclusive tail .525. Scrambling the other words gave a median of 1,493 and range 36–23,348 with no ties or zeroes. Here 225/999 exceeded the result, inclusive tail .226. Direct recursion agreed on the observation and the first 24 replicates of each arm.

## Limits

This tests the quoted passages in a specific Finnish edition and the stated token-to-sign equivalence. The exact negative needs no probability model. The primary controls cannot give a positive in this menu, so their ties say nothing about the general prevalence of Finnish. Follow-up controls are descriptive, with many choices suggested by the observed conflicts. A cap on one auxiliary traversal is recorded above. The alternate verse and anagram screens do not cover paraphrase, arbitrary symbol groups, or a changing cipher. No fitted Eye key, plaintext recovery, owner gate or independent holdout was attempted.

## Next

No further W637 screen recommended. The intact words and the three cross-word equalities each suffice to reject the proposed pairing. Removing enough constraints to produce partial matches also admits comparable controls. A different encoding would need its own prediction.

WORK_SUMMARY id=W637 verdict=NOTHING readable=no gate=none eye_data=yes minutes=60
