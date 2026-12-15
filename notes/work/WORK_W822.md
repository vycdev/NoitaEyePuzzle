# W822 — Use a keyword to reverse selected moves from the pre-deal tables (Codex worker, GPT-6, 2026-12-15 04:05:06–05:03:08 UTC)

## Result

None of the 42,752 keyword settings finished even one panel. The longest legal opening was 11 characters.
Even with arbitrary letter slots, all 2,733,456 short-word settings need a 38th slot by the 80th read of E1.
For words of length 1–10 the minimum is 43 slots on E1 and 80 across all nine. The three longer keyword patterns need at least 45 and 81 respectively.
Just 16 opening glyphs rule out the four literal layouts even with either direction freely available at each read.
All 16 shuffled comparisons fail as well. This rules out the specified use of the 167 tables, leaving their origin and other moving-deck rules open.

## Test as fixed before running

[W822 and batch 56](IDEA_QUEUE.md#w822--use-a-keyword-to-reverse-selected-moves-from-the-pre-deal-tables), including batches 46 and 47. Tier 1. The owner’s specific work order covers this one test. All nine panels have been seen. The first deal, the two long starts and the absences of adjacent repeats are known. No holdout. Searches in notes/IDEAS.md and data/research-map.json for pre-deal, 234899046, W714/718/740, deck moves, direction words, reader banks, tail permutations and related terms found no exact test. [W718](WORK_W718.md) supplied feasible table setups, [W740](WORK_W740.md) addressed ranks and [W714](WORK_W714.md) allowed two moves on supplied excerpts. Here a separate row for each slot permutes the **live** cards after every print.

* Only this note and scripts/work/W822/, results/work/W822/, generated/work_W822/ are mine. Inputs are the two derived arrays, W671 receipt, three W718 receipts and two books below, with the named prior scripts and their helper definitions. Use W740/core.py with W718/base.py and precision.py. Check the W740/check.py table counts and the W714/verify.py deal and digit checks locally, with no writes to old jobs. Use W714/deck.hpp's swap then gather convention.
* Reconstruct data/derived/messages.json from trigrams.csv digits in E1 W1 E2 W2 E3 W3 E4 W4 E5 order. Check raw c1,c2 = 66,5, common c1..24 and c1..20 starts of triples 1 and 3. Replay results/work/W671/deck.json from identity with S = 234899046, p = 2147483647, advance x = 16807x mod p before R(n) = floor(((n−1)x+floor(p/2))/p). Exchange i with R(i+1) for i descending from 82 to 1. Check slots 74..82 equal the nine c0 and states 1465118639 after 9, 278659395 after 82 and 1914101305 after R(1). The last two give identical decks with no further draws. Count D only once.
* Rebuild the 166 seed82 paths in results/work/W718/grid_check.json (hold u+tv mod 83 for reverse row t) and the final free chain from simple.json. Use precision.json order and check parameters, starts and lengths. With [d,i,j] consume bins floor(((82d+i)x+jp)/(dp)) after advancing. Skip the held label and repeats, append the last unused eligible label after 81 distinct acceptances without drawing. Check chronological orders by first arrival, endpoint S for every table and ordinal numbering 0..81 among ascending eligible labels.
* For every table take chronological rows and separately reversed row order. Reset to D9 or D at c1 and separately to that deck with the retained c2 card exchanged with the top at c3. Preserve preceding fields including c0. Clock t=0 at the first read. Force the unique slot r of the observed card, reject zero. Print before swapping r with zero. Then new tail[j] = swapped tail[Q[r−1][j]], tail indices from zero. Replace that row by its inverse for bit one of w[(r−1) mod L]. No rotation or other change. One setting across all panels.
* First try all eight uppercase W709 KEYWORDS. Bits are Unicode code points mod 2 including repeated and out-of-alphabet characters. For EN27 and FI30 (A–Z, also ÅÄÖ for FI, then space), first take distinct in-alphabet keyword letters in order, then unused letters in alphabet order. Map zero-based j to 1+j or 1+floor(82j/A). Separate lengths above ten. Record first conflicts, read every complete panel. Require sustained English or Finnish under a common setting with independent exact re-encryption of all nine including frames. Stop widening on credible text.
* Then allow every binary word of lengths 1..10 and arbitrary distinct readers in 1..82. Traverse the common prefix tree in panel insertion order, binding bits on first use and carrying used slots and bindings across panels. Stop at distinct slot 38. Count E1 and joint passes, first contradictions and shorter-period aliases separately (period divides L, same repeated sequence from index zero). Also check longer literal bit strings at width 37 separately. Independently enumerate fixed words, tracking card positions panel by panel. Compare individual outcomes, including partial assignments with unused residues. Verify any anonymous pass by forward replay in memory only. Counts and impossibility proofs only, no fitted recovery, names, selection or gate credit.
* Controls first. Exhaust small decks against forward enumeration, including repeated slots, inconsistent panels, bars and aliases. Plant 48 full nine-panel practice packets split equally EN and FI, literal and arbitrary slots, including palindromes, noncommuting moves, repeated residues and readers first used late. Require true passes and exact physical replay. Use full data/reference_texts/kalevala_english_pg5186.txt and kalevala_finnish_pg7000.txt, NFC uppercase, collapse runs outside the respective letters to one space and trim. For each of literal and arbitrary readers, each language and k=1..4 use 2,000 uniform 64-character windows with 20 shared initial characters, k substitutions to different letters then common continuation, cycling settings. Expect few quick returns because different letters permute almost the entire tail differently. Report median X₄ and fraction ≤4, counting from the first difference to the start of the first four consecutive matches, >40 censored.
* Repeat both decisions on eight common permutations of body labels (c1 onward, c0 intact, c3 uses the changed c2) and eight common permutations of slot indices 0..73 on both decks (last nine intact), tables unchanged. Descriptive comparisons only. Python Random streams labelled by job and arm, draw details in scripts. No statistical lead from compatibility or near misses. Per route allow 1,500 CPU seconds on Eyes and 600 on comparisons. A cap, failed check or incomplete replay leaves that scope UNKNOWN. NOTHING requires literal misses and checked rejection of all short words. Compatibility alone gives UNCLEAR.

Fixed 2026-12-15 04:06:28 UTC.

<details>
<summary>Follow-up rules recorded before each extension</summary>

### Follow-up 1 — How many distinct readers would actually be needed?

All primary settings exceeded 37 even on E1. Remove the width limit for the same words. Find the exact minimum required on E1 and jointly on all nine, including the three long literal words separately. Count each different 82-bit stream once. A barred start has no finite width. In addition to the minima, certify lower bounds for 2, 3 and 4 readers per EN or FI character by comparing the joint minimum with the available total. This is only a capacity bound. Satisfying it does not identify a spelling or imply that a homophone schedule exists. No fitting or statistical claim.

Run the same decision on the 16 comparisons. Tighten an upper bound whenever a smaller complete value occurs. Stop a scan when the current union reaches that bound. Check with differently ordered physical lists and inverse positions, verifying each new bound by forward replay. Exercise the optimization against full scans on small decks and the 48 supplied cases. Keep widths capped or not independently checked UNKNOWN. Same CPU limits per route.
Fixed 2026-12-15 04:14:03 UTC.

### Follow-up 2 — Remove the word and even the repeat constraint for structured readers

Keep the same tables, starting decks, row orders, frames, slot selection and exchange. Allow either direction **at every individual occurrence**, with no consistency required even across identical starts. Keep just a common reader set, enlarged to the preimage of a circular interval under x ↦ a x mod 82, x = r−1. Use every a with gcd(a,82)=1 or 2 and every origin, up to 37 allowed slots. For units take 37 consecutive residues mod 82. For even a use 18 consecutive residues mod 41 under a/2, allowing 36 slots. The only other multipliers have fibers of at least 41. This includes every cyclic shift or invertible dilation of both literal shapes for both languages. In particular A floor(82j/A) mod 82 equals −(82j mod A). Verify containment directly.

Decide if any support permits all nine panels, also count E1 alone. Route A walks deck lists independently per support, branching on direct or inverse after every legal slot. Route B walks positions with simultaneous possible origins, intersecting masks along each path and taking unions at the end of each panel, intersecting again between panels. Restrict later panels to still possible supports. Check E1 and joint support identities, and replay successes in memory. Deduplicate identical supports, count their aliases. Check both procedures on finite decks against exhaustive direction strings and on fresh positive cases. Repeat the decisions on all 16 comparisons. A checked empty joint set excludes even arbitrary choices per print on those shapes. Compatibility in this relaxation gives no reading. Same CPU limits per route.
Fixed 2026-12-15 04:15:55 UTC.

### Follow-up 3 — Are the other keywords failing only because of Unicode parity?

Keep arbitrary readers of width 37. Cover every binary word of lengths 11, 12 and 13, including the intervening length and the next two keyword lengths. For the length-27 keyword allow **every** function from its distinct letters to bits, so that only repeated letters must still agree. Use the same word start, same two row orders, same table and framing assumptions. This also covers any letter-to-bit function at the shorter supplied words by inclusion in the old or extended binary menus. Report shorter-period and other aliases. Check both E1 and joint decisions. Repeat on the same comparisons.

Compile the residues or letter positions to classes of slots. Bind classes on first read, checking by independent direct enumeration of complete expanded 82-bit directions. Verify that every branch represents the right number of assignments, including unseen classes, and compare first failures per assignment. Finite tests and full practice controls must include the tied-letter case. CPU limits per route as before. No word optimization, selection or language scoring. Rejection closes these menus only. Any unfinished case remains UNKNOWN.
Fixed 2026-12-15 04:18:24 UTC.

### Follow-up 4 — Can split alphabets work with completely independent slot directions?

Follow-up 2 lost all survivors on W1 even with new directions on each use. Restore the physical requirement that the same slot always makes the same move. Drop all period and letter-pattern restrictions. Allow each of the 82 slots its own fixed direction. Enlarge the reader layouts to **any** two circular blocks of total length at most 37, or three blocks of total length at most 30, after multiplying r−1 by any unit modulo 82. Merge adjacent blocks, allow holes inside them, count occupied sites against the block lengths, permit arbitrary assignment. Count slopes modulo sign. This includes all four literal layouts. The decision is existence per table, order, deck, frame and unsigned slope, separately for both shapes and E1 versus all nine. Count nominal support sets before overlaps between slopes. No selection.

A set fits m blocks of total length A iff one can omit 82−A sites in at most m empty gaps. One route splits those gaps as new readers appear, keeping the longest lengths. A separate position route will test minimum spans by cutting the circle and covering a sorted linear list. Branch both ways on new slots, follow the bound orientation on repeats. Cross-check pass decisions, replay any complete paths, test the geometry against direct tiny set enumeration and the traversal on finite decks and positive full packets, including split banks. Repeat on the same comparisons. Reject only fully checked negative cells and preserve any capped cells as UNKNOWN. Same CPU limits per route.
Fixed 2026-12-15 04:21:52 UTC.

### Follow-up 5 — Could a different row count or starting row rescue the layouts?

Generalize chronological and reverse order to **all affine row indices** q = (a(r−1)+b) mod 82, a,b each 0..81, including strides that repeat rows. Preserve the actual printed slot for the exchange. Allow either direction independently on every print, even within a repeated slot and across panels. No other movement. Keep the four literal reader shapes with any cyclic translation, enlarged again to all intervals of length 37 after multiplying r−1 by 1 or 27, or 18 residues mod 41 after multiplying by 15. The last of these includes each 30-letter spread layout. A translated literal layout is a subset of a tested bank. This tests a possible row indexing convention without plaintext fitting.

Count nominal affine functions times maximal supports and identify geometric aliases. Decide E1 then all panels for each, allowing a different path in each panel. Use independent list and position implementations with differently built row and interval indices, verify the identities of the remaining supports at each panel and replay passes by direct spelling in memory. Check with small exhaustive schedules, positive cases including nonunit and zero strides, and all 16 comparisons. Empty joint support excludes this extension. No inference about untested row functions or arbitrary free readers. Same CPU limits per route.
Fixed 2026-12-15 04:25:01 UTC.

### Follow-up 6 — Can a one-letter change *ever* give a quick return in the actual practice books?

No practice edit returned four equal glyphs within 40 positions. Test the nearest positive counterexample exhaustively for one changed letter and the batch's X₄ ≤ 4. Take every literal table, row order, keyword and layout, every 64-character start in the two normalized books and every different alphabet character at offset 20. Require four consecutive equal glyphs beginning at offset 1..4 from the edit. Count earliest qualifying offsets, with multiplicity of starts. No further alterations, no alternate directions. Shared burn-in and start deck can be factored out because a common starting permutation only relabels both paths. Check the identity on the practice encodings. This is a deterministic practice-source calculation with no Eye decision or significance claim.

Compute exact equality by carrying the post-edit set of matching slots through the common suffix, or equivalently pulling back the next seven reads and intersecting alternative-letter sets. Check independently by direct paired paths or chronological equality propagation, including all positive positions. Exercise finite and full-size controls. Verify any examples physically with the real starts and preserved fields. Cap each practice route at 600 CPU seconds, report any incomplete count as UNKNOWN. Even a very small rate on these books cannot rule out a deliberate source or a different number of edits.
Fixed 2026-12-15 04:31:48 UTC.

### Follow-up 7 — Could a few rows break the keyword rule?

A short list of individual exceptions need not be periodic. Keep arbitrary reader locations of width 37 and the original table orders. Permit **any** direction pattern on the 82 rows that differs on at most three slots from all-direct or all-inverse, or at most two slots from any of the eight Unicode-parity patterns. Count reversals by distinct slots, never by clock. The same exceptional slot must always act the same way. Include exceptions on unread slots. This covers sparse rules of any length, including a direction word with arbitrary breaks at selected letters. Report the exact size after checking overlap of these Hamming balls and the nominal decisions by center.

Branch on a new reader only, carrying the exception count. Weight each first failure by the number of ways to complete the remaining unused directions under the bound. Verify with a second route using combinations of *discovery ordinals*, independent position tracking, and combinatorial completion. Compare the first-failure distributions and exact total masses. Replay any surviving path, exhaust small systems and check planted full-size cases with repeated and late exceptions. Repeat all decisions on the 16 comparisons. Same per-route CPU limits. A checked negative only rules out this exception budget. No fitted key.
Fixed 2026-12-15 04:36:52 UTC.

### Follow-up 8 — Is one damaged panel enough to account for the rejection?

The primary width proof stops on E1. Remove *all* sharing between panels for the original menu. Even allow each panel its own table, row order, starting deck, frame, direction word of length 1..10 or one of the three long literal patterns, and set of 37 arbitrary readers. For each panel measure the latest necessary read in a prefix proof and the number of survivors for each frame. Identify any panel for which every setting fails even if the remaining suffix is discarded. Each such failure forces at least one changed input within that panel's rejecting prefix if the model and its reset there are kept. This counts panels needing a change. It does not certify the number of edits sufficient or the location of a mistake.

Use primary E1 results and check the other eight through independent scans of physical decks and positions. Compare the first contradiction including its slot for every word. Deduplicate aliases by period, preserving weights. Verify any complete path and check independent positive and boundary cases, including exact-width successes and one new slot too many. Repeat on the same comparisons. Treat any unfinished panel as UNKNOWN. Same CPU limits per route.
Fixed 2026-12-15 04:39:52 UTC.

### Follow-up 9 — A short, directly checkable contradiction for the literal layouts

The first-slot audit already leaves only D9 c1 FI spread across all panels. For a concise proof, keep the four original unshifted letter layouts but forget the keyword entirely. Allow a new independent direction at every occurrence, even on shared prefixes. Keep the two original row orders and all four starts. Find the **smallest total number of raw body cells** in a collection of panel prefixes that rules out every setting. A prefix of length c ends at raw c inclusive and includes the retained 66 and 5 if present. A setting starting at c3 cannot fail on the first two cells. Count duplicated cells separately across panels, with any panels omitted at zero cost. Report the single-panel minimum too. No optimality claim for non-prefix evidence or other model rules.

Compute first impossible reads via branch enumeration of deck lists and by separate tracking of card positions. Decide the prefix budget by joint bit masks and independently check the optimum by a second covering search or exhaustive prefix allocations. Check tiny covers, include controlled full-panel successes and apply the same search to all comparisons. Same CPU limits. This is a certificate for a subcase of Follow-up 2, no additional family credit. Any incomplete minimization yields only verified bounds.
Fixed 2026-12-15 04:41:52 UTC.

### Follow-up 10 — Could a single transcription error per panel hide a literal layout?

The 16-cell contradiction might depend on a small number of incorrectly recorded symbols. Keep Follow-up 9's four layouts and independent choice of direction on every print. Allow each panel its **own** table, row order, frame, deck and layout. Test each complete panel from its frame with zero or one symbol error anywhere. Keep the retained fields unchanged. Allow replacing one glyph, dropping an extra observed glyph, supplying one missing glyph or exchanging one adjacent unequal pair. Test every position, including edits before the first forbidden read. An inserted or substituted glyph must be emitted by an allowed slot and must advance the actual deck. No inferred text or adopted correction.

Decide feasibility independently by branching forward with a one-error budget on physical lists, versus following exact prefixes and trying single alterations with card positions and exact suffix checks. Compare each decision. Exhaust small cases and include full positive controls with each kind of error. Repeat across the 16 comparisons. A checked miss on a panel forces at least two errors there under this cost convention. This is a lower bound, not an estimate of actual recording errors. Same CPU limits per route.
Fixed 2026-12-15 04:47:36 UTC.

### Follow-up 11 — How soon must letters appear if both the layouts and the word are free?

The earlier extensions leave one broad loophole. Drop *both* the geometric reader restrictions and every restriction on the direction word except that a repeated reader must have the same direction. Keep the two original row orders and reset rules. Determine the latest possible appearance of the 1st through 18th distinct readers on E1, in read numbers, over all settings. Count a missing appearance as infinity on a legal full trace, and disregard barred starts. With an arbitrary 82-bit direction table and unconstrained nonzero readers any prefix here extends, because the top is the previous print and adjacent labels differ. These per-rank extrema need not be jointly attainable. A source must introduce at least k letters by the corresponding deadline for every k if each character has just one distinct reader.

Branch only on the first 17 new slots, replay with inverse positions in the opposite order, compare per-start extrema, exhaust small systems and include late-reader supplied controls. Repeat on the same comparisons. Give the deterministic fraction of all E1-length windows in each of the two practice books meeting all the corresponding frame-specific deadlines. Use both frames with their own lengths. Check the window counts by a second distinct-letter calculation. No passage or ordinal path selected, no naming, no statistical or readability claim. This measures a necessary condition under free directions. It does not settle the 37-reader question in that unrestricted case. Same CPU limits per route.
Fixed 2026-12-15 04:50:25 UTC.

### Follow-up 12 — Can one consistent schedule of new and returning letters meet those constraints?

Separate deadlines can hide incompatible timing. Keep the fully unrestricted 82 direction bits of Follow-up 11 and arbitrary distinct letter slots. Compare only an anonymous sequence of four categories over the first 32 reads of E1. Each character or forced slot is new, the immediately previous one, last used two to four reads ago, or last used longer ago. These categories use two bits per position. A fixed distinct reader for every character requires the same categories. Test membership in the set of category sequences for every start with room for a full E1 in each of the two supplied books, including spaces, c1 and c3 separately. Store no text or offsets in the decision structure. No matching of letter names, continuation or selection. A negative concerns those books and this model only. A matching category sequence is insufficient for a decode.

Use a prefix tree of permitted categories and branch on first use of a slot. Check by separate position traversal and a separately generated catalog. Verify first empty depths or final membership, audit finite cases and plant full-size presentations of both languages with independent bits and high slots. Repeat on the same comparisons. Same per-route limits. Return only counts. Keep incomplete coverage UNKNOWN. This is the last planned extension.
Fixed 2026-12-15 04:53:25 UTC.

</details>

## What was run

Run `sh scripts/work/W822/run.sh` from the repository root with Python 3.9.6 and clang++ (C++17, -O3, assertions on). The script runs sequentially and regenerates the JSON files, including machine-dependent timings. For the primary test alone, build only `control` and `screen` with `sh scripts/work/W822/build.sh control screen`, then run `python3 -B scripts/work/W822/prepare.py` and `python3 -B scripts/work/W822/run.py`. For a quick check of just the literal contradiction, run `python3 -B scripts/work/W822/brief.py`. I used at most two CPU processes, running some independent checks concurrently. [Scripts](../../scripts/work/W822/) and [receipts](../../results/work/W822/) are local. The JSON files preserve first-failure distributions, input hashes, settings, counts and timing. Individual decisions were checked in memory. No fitted recovery or gate was attempted.

**Setup.** `prepare.py` checked W671 including the alternative floor convention, all 1,036 glyphs and the three states. Dropping c0 leaves 1,027 reads, or 1,009 when also retaining c1 and c2. All 167 distinct tables reached 234899046 after a combined 4,650,655 draws. Of 13,694 rows, 9,152 different permutations occurred. Each used 203–720 draws. In every row the 81st distinct eligible label arrived on the final consumed draw. I sorted the eligible labels by first arrival again on each recorded forward interval and checked the skipped-label numbering. The two row orders and their all-inverse versions give 668 distinct tables. The primary 1,336 starts are 167 tables × two row orders × two decks × two frames. All data here use raw indices c, or a one-based read number counted from the chosen frame.

**Control streams.** The seed string is `20261203822/W822/` followed by the arm label. Python Random shuffles in increasing replicate order. The `labels` and `heads` streams draw one permutation per packet, shared across every test. Packet 0 is the Eyes, 1–8 relabel the body and 9–16 shuffle the deck head. `plant/A/free` draws a table, then optional palindrome half and injection, then nine source starts. The 48 packets use 24 cases per language, half literal, half arbitrary, cycling settings. The two starting triples share the prescribed initial letters. Z is reserved for the last two reads on E5. Each packet has noncommuting moves, 47 have distinct active slots sharing a residue and 24 have palindromic bits. Ten use slot 82. In checking controls I replaced an overly strict assumption that every word must collide in its used residues. A length-27 word on compact EN27 need not. No test threshold changed.

**Replay.** `control.cpp` used every 3-row table on a four-card deck, both row orders, all pairs of strings of lengths 3 and 2, all bit words through length 3, and widths 1–3. Spelling all 243 slot sequences per table and word gives the exact success set. All 18,579,456 checks agree, including 2,050,272 passes, 12,174,624 barred stops and 616,896 failures where both panels separately pass. All 49,008 planted reads replayed. Each literal packet passed its actual layout. Of 98,208 short-word checks on the plants, 286 completed and were spelled back exactly. All known true words passed, including the longer ones.

**Decision proof.** A permutation deck has exactly one location for a printed label. A legal nonzero read fixes the slot before choosing the direction. Each new residue branches twice, and reuses must take the bound direction. `prefix.hpp` records each shared prefix only once. It restores deck histories, slot use and directions on backtracking. Exceeding the width on a partial assignment rejects every completion. Conversely a legal complete trace with at most A distinct slots could be given A distinct names by extending its used set arbitrarily. This says nothing about readability. In `positions.hpp`, moving from old to new slots composes the exchange with the **inverse** of the gather. This route instead loops through every complete word with separate resets. `screen.cpp` checks each first contradiction and slot, or complete path. The Eye prefix walk took 85,871,574 visits and 2,672,551 splits. In [eyes.json](../../results/work/W822/eyes.json) zero in a failure histogram denotes completion, positive keys give the first bad read. The digest covers all 22,669,248 matched bytes, including long and literal outcomes.

**Timing.** These are measured CPU seconds for the main scans. Pairs give the two routes in recorded order. The comparison column combines 16 packets, with a 600-second limit per route for each test. The Eye limit was 1,500 per route. The two searches in `certificate.py` share a timer. Setup took 11.91 CPU seconds including the sampled edits, and `control.cpp` took 1.55. The practice-only sweep in `returns.cpp` took 33.85 and 38.74 CPU seconds. Compilation, file handling and control work outside the scan timers are separate.

| Test and script stem | Comparisons | Eyes |
|---|---:|---:|
| Main, `run.py` and `screen.cpp` | 49.69 / 43.37 | 3.21 / 2.79 |
| 1 `width` | 341.29 / 192.37 | 21.85 / 12.64 |
| 2 `interval` | 10.39 / 2.57 | 0.68 / 0.17 |
| 3 `extended` | 228.04 / 223.68 | 14.69 / 14.26 |
| 4 `blocks` | 69.38 / 76.52 | 4.46 / 4.91 |
| 5 `affine` | 566.77 / 433.03 | 31.48 / 24.67 |
| 7 `exceptions` | 260.36 / 127.95 | 16.80 / 8.25 |
| 8 `panels` | 281.47 / 202.97 | 18.09 / 13.05 |
| 9 `certificate` | 13.62 | 0.81 |
| 10 `error` | 22.13 / 11.44 | 1.28 / 0.64 |
| 11 `deadline` | 138.53 / 78.51 | 9.05 / 5.13 |
| 12 `schedule` | 88.45 / 82.01 | 5.66 / 5.02 |

The timings include the partial work allowance for 5 and a separate forward check of all matches for 12. The reproduction script integrates that check. [verification.json](../../results/work/W822/verification.json) records the timers and hashes of the local input packets. `check.py` reconciles the results, including the first-failure counts summed by period and independently by starting condition.

## Results

### Literal keywords

There were 26,720 settings of lengths through ten and 16,032 longer settings, or 240,480 and 144,288 individual panel checks. All failed. There was **no complete panel to read**. Here are the longest valid prefixes across all panels, in characters before the first forbidden slot. The keyed order changes the letters. It cannot change which slots are allowed.

| Keyword | Bits, first character first | EN compact | EN spread | FI compact | FI spread |
|---|---|---:|---:|---:|---:|
| NOITA | 01101 | 8 | 9 | 9 | 8 |
| SAMPO | 11101 | 2 | 7 | 8 | 8 |
| LUMIKKI | 0111111 | 5 | 7 | 8 | 9 |
| SALAKIELI | 110111101 | 2 | 8 | 6 | 10 |
| KIRJOKANSI | 1100111011 | 2 | 8 | 7 | 11 |
| TAIVAANNUPPI | 011011001001 | 5 | 9 | 6 | 8 |
| KORTITRIIMUJA | 1100100111101 | 7 | 8 | 10 | 9 |
| EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE | 110000001000001100110001011 | 8 | 7 | 8 | 8 |

Already 288,576 of 384,768 panels fail on the first read. At c1 the 66 is at slot 66 on D9 (FI spread only), 54 on D (none). At c3 E1 and W2 begin with 48 and 49. On D9 they require slots 48 and 49 (48 is unavailable). On D the slots are 49 and 6 (49 requires EN spread which omits 6). Thus only D9 c1 FI spread survives the joint first read.

### Every short direction word with arbitrary readers

| L | Words | Shorter-period aliases | Settings | Latest 38th slot, E1 read | E1 passes | Nine passes |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 2 | 0 | 2,672 | 69 | 0 | 0 |
| 2 | 4 | 2 | 5,344 | 69 | 0 | 0 |
| 3 | 8 | 2 | 10,688 | 70 | 0 | 0 |
| 4 | 16 | 4 | 21,376 | 72 | 0 | 0 |
| 5 | 32 | 2 | 42,752 | 73 | 0 | 0 |
| 6 | 64 | 10 | 85,504 | 75 | 0 | 0 |
| 7 | 128 | 2 | 171,008 | 77 | 0 | 0 |
| 8 | 256 | 16 | 342,016 | 79 | 0 | 0 |
| 9 | 512 | 8 | 684,032 | 79 | 0 | 0 |
| 10 | 1,024 | 34 | 1,368,064 | 80 | 0 | 0 |

All 80 repeated words (106,880 settings) agree with their shorter representatives over the entire 82-slot direction sequence and on every recorded outcome. This leaves 1,966 different short sequences and 2,626,576 distinct sequence/start pairs before other possible coincidences. Widths 27, 30 and 37 first fail on reads 28–57, 31–61 and 38–80 respectively. No Eye start was barred in this free-reader test. The three longer literal words add 4,008 separate checks at width 37. Their latest failures were reads 67, 69 and 75 respectively. All fail on E1 alone.

The result also holds separately in all eight combinations of starting deck, frame and row order. Each entry below gives the **latest** failing read in 341,682 settings. Add two to convert a c3 read number to its raw index.

| Row order | D9 c1 | D9 c3 | D c1 | D c3 |
|---|---:|---:|---:|---:|
| Chronological | 79 | 80 | 77 | 78 |
| Reversed | 78 | 79 | 76 | 78 |

[Comparisons](../../results/work/W822/comparisons.json) also have zero literal completions and zero E1 or joint width passes. With labels shuffled, the longest literal prefixes were 10–12 characters and the latest short-word failures fell on reads 79–84. With deck heads shuffled the corresponding ranges were 10–13 and 79–82. In packets 9 and 11 one of four deck/frame combinations starts barred, accounting for 683,364 short-word failures in each. I kept them in the denominator. This is a feasibility test, with no tail probability.

### Follow-up results

**1. Minimum widths.** [width.json](../../results/work/W822/width.json) covers 2,630,584 settings per packet after aliases. The two routes used opposite setting orders and different panel order after E1, comparing full scans on 2,048 tiny and 48 full controls. Once a scan uses as many distinct slots as the smallest complete union so far, it cannot improve that union. If still on E1, it also cannot improve the E1 minimum, which is at most that union. Every new minimum was checked by direct spelling. The two routes agree on all 17 packets.

| Words | E1 minimum | Joint minimum | Comparison E1 range | Comparison joint range |
|---|---:|---:|---:|---:|
| All lengths 1–10 | 43 | 80 | 41–43 | 80–81 |
| Three longer literal patterns | 45 | 81 | 45–48 | 81 |

Even allowing **two slots per character** gives only 54 or 60 places. Three per character has enough nominal capacity for either language, as does four. That observation supplies no grouping of slots into characters.

**2. Independent directions on every print.** [interval.json](../../results/work/W822/interval.json) checks 2,460 different maximal supports, 1,640 with 37 slots and 820 with 36, after identifying opposite signs. The signed menu has 4,920 starts. One algorithm branches separately per support. The other intersects possible offsets along a path and joins the surviving sets over both directions. Of 3,286,560 settings, **15** can print E1. All 15 fail on W1. The comparisons give 9–21 E1 passes and no pair. The two calculations agree at each panel on the support identities. Full replay passed, including 96 planted cases with direction changes at reused slots and 225,000 tiny decisions.

**3. Extended words.** [extended.json](../../results/work/W822/extended.json) counts 2,048, 4,096 and 8,192 words at lengths 11, 12 and 13, plus 512 assignments to the nine distinct letters of the long keyword. Respectively 2, 76, 2 and 2 are aliases of shorter periods. Including the original short words gives 16,732 distinct sequences. All 19,836,928 nominal additional settings fail on E1 by reads 85, 84, 85 and 81 respectively. Neither comparison type produced a pass. The tied-letter check covers any fixed binary function of a keyword character, including a non-Unicode convention. Controls covered 24,576 tiny cases and 48 new packets.

**4. Split alphabets.** [blocks.json](../../results/work/W822/blocks.json) checks 26,720 start/slope decisions for each shape. With exactly A places in j circular runs, the count is 82/j times the number of ordered positive compositions of A and 82−A into j parts each. Smaller supports can always be extended to full size without adding runs. This gives 65,026 two-or-fewer-block supersets at 37, and 14,209,821 three-or-fewer-block supersets at 30, per unsigned slope, allowing overlap between slopes. Omitting the two or three longest empty gaps gives the exact maximum saving. The independent linear cover cuts at a largest gap, since an optimal cover can always omit one, then extends its last interval or starts a new one. All 40,889 finite geometry checks, 15,552 exhaustive tiny word comparisons and 96 full cases passed. Even with **one independent direction per slot**, every setting failed on E1 by read 53 for the first shape or 42 for the second. Zero E1 passes on comparisons too.

**5. Alternative row indexing.** [affine.json](../../results/work/W822/affine.json) checks 6,724 row functions (including both original orders) × 205 different maximal reader sets (82 + 82 + 41) × 167 tables × four starts. Of **920,784,560 nominal settings**, 4,892 reach the end of E1, six also reach the end of W1 and **none** finish E2. E1 counts by shape were 2,401 compact, 2,381 enlarged EN spread and 110 enlarged FI spread. Different row maps may agree on visited slots. The comparisons give 3,876–5,151 E1 passes, 0–5 passes through W1 and none through E2. These small comparison counts do not test significance.

The positive control with a constant row was slow because paths rejoined. I stopped that control, then cached identical (clock, full deck, allowed origin) states. This is safe because the directions are independent at every read. Both traversals passed 185,220 finite decisions and 96 full positive controls. Every surviving panel was checked by physical spelling. To stay within the comparison budget I kept completed packets while changing the implementation. Packet 1 used full state updates. From packet 2 the scans check the next slot before constructing a full child. One route maintains each original tail position through the scatters after first computing a sequence of reads with exchanges alone. This is valid because exchanging the current top into the printed card's place transports through a common reindexing. From packet 4 the list scan uses vectorized location. Simple and optimized versions agree in the small and planted tests. The released runner uses the final version for all packets. Visit counts and timing can differ. The runtime table includes an extra 25 seconds on each comparison timer for two partially visited packets restarted under the same settings.

**6. Return after an edit.** [inputs.json](../../results/work/W822/inputs.json) records the first sample. All 16 cells (literal or arbitrary readers × EN or FI × 1, 2, 3 or 4 changed letters) have median X₄ >40 and **0/2,000** with X₄ ≤4. The stream `fork/A/free/k` cycles table fastest, then uses the trial index for row order, deck, frame and keyword/layout or free word length. For free readers it draws the bits and injection first. Next come a uniform 64-character start and a uniform nonzero alphabet increment at each edited character. This is consistent with rapid loss of agreement. A sample zero alone would give a misleading impression of impossibility.

[returns.json](../../results/work/W822/returns.json) shows what the exhaustive single-letter test adds. After one substitution, both decks undergo the same subsequent slot permutations. Corresponding cards agree when the original two entries at their common position just after the edit were equal. This property is invariant to the shared burn-in. Pull the next seven reads back to those positions and intersect sets of replacement letters at each group of four. The second calculation scatters identity cards at the edit and follows a physical ordinal list forward. Both compute the **earliest** qualifying return. Every such four-read window contains offset 4, which permits early checks. I used 296,474 distinct English and 280,369 Finnish eight-letter windows and restored multiplicity over 804,361 and 539,739 starts. There are 334 table/order choices × eight keywords per layout.

| Source and layout | First at 1 | At 2 | At 3 | At 4 | Trials | Returns per million |
|---|---:|---:|---:|---:|---:|---:|
| EN compact | 8,043 | 6,194 | 7,604 | 7,433 | 55,880,567,392 | 0.524 |
| EN spread | 9,431 | 6,323 | 8,079 | 8,718 | 55,880,567,392 | 0.583 |
| FI compact | 6,570 | 4,922 | 4,451 | 4,671 | 41,823,295,632 | 0.493 |
| FI spread | 6,012 | 5,664 | 5,353 | 5,307 | 41,823,295,632 | 0.534 |

Total **104,775/195,407,726,048**, or 0.536 per million in this finite menu. They occur in 8,582 of 10,688 table/order/keyword/layout combinations. Replaying all positives on both decks and both frames with their 20 actual preceding letters gave 419,100 agreements. This counts four consecutive matches regardless of subsequent differences or label identities. It does not show that an Eye fork came from one substitution. The initial tiny rotating system supplied no positives. I added identity rows to validate positives and corrected the practice book's alphabet indexing to keyed order before the book sweep. The combined tiny check had 8,352 positives in 786,432 decisions. A further 261,348 full-size physical checks passed.

**7. Sparse exceptions.** [exceptions.json](../../results/work/W822/exceptions.json) covers all 82-slot directions with up to three deviations from either constant or two from any literal. The ten centers are far enough apart for these sets to be disjoint, giving 2 × 91,964 + 8 × 3,404 = 211,160 patterns. The two scans use branching on individual readers and combinations of exceptional first appearances. After binding k readers with d exceptions still allowed, the completion count is the sum of binomial coefficients C(82−k,i) for i=0..d. The offending 38th slot remains unbound. The 200,000 small decisions and 80 practice packets passed. None of the 282,109,760 nominal settings passed E1 on the Eyes or comparisons. The latest Eye failures were read 83 for either constant and reads 84, 79, 81, 80, 81, 78, 80 and 78 for the eight keywords above.

**8. No dependence on E1.** With every setting independent per panel the 21,899,712 further nominal checks in [panels.json](../../results/work/W822/panels.json) give **zero passes**, on both the Eyes and comparisons. The physical and position routes compared individual first stops. The 668 controls paired legal width-37 cases with a forced 38th slot at read 101. The table gives the latest failing read among the short words in each frame and among longer literal patterns in either frame. Raw c includes retained fields. Discarding everything after the last column would still suffice.

| Panel | Short c1 | Short c3 | Long, either | Sufficient raw c through |
|---|---:|---:|---:|---:|
| E1 | 79 | 80 | 75 | 82 |
| W1 | 87 | 82 | 70 | 87 |
| E2 | 82 | 86 | 73 | 88 |
| W2 | 81 | 82 | 70 | 84 |
| E3 | 81 | 82 | 71 | 84 |
| W3 | 80 | 83 | 70 | 85 |
| E4 | 80 | 82 | 69 | 84 |
| W4 | 84 | 80 | 68 | 84 |
| E5 | 80 | 82 | 75 | 84 |

**9. Shortest literal-layout proof.** Run `python3 -B scripts/work/W822/brief.py` from the root for a standalone check without compilation or generated files. It rebuilds the tables and processes only these two prefixes in about 2.4 seconds.

| Prefix | Body glyphs in raw order | Possibilities left |
|---|---|---:|
| Before reads | 167 × 2 × 2 × 2 × 4 | 5,344 |
| E1 c1..5 | 66 5 48 62 13 | 264 |
| Also E4 c1..11 | 66 5 49 75 54 2 60 29 40 2 55 | 0 |

For each currently possible deck, reject if the next card is outside the chosen slot set. Otherwise keep both new decks. Even histories printing the same prefix can choose different directions on different panels. The two sets of surviving settings are disjoint. Thus assigning letter names or insisting on a consistent direction cannot help. This proof targets the four letter layouts, **not** arbitrary reader locations.

[certificate.json](../../results/work/W822/certificate.json) shows that the least **total** opening length is 16. The least single opening length is 20. For each of the 5,344 settings, both implementations found its first impossible read on each panel. One search took an uncovered setting and tried every way to reach one of its deadlines. The second tried all useful prefix thresholds in panel order, checking budgets 15 and 16 separately. The tiny exhaustive checks covered 1,024 small cover problems. All 216 positive practice panels passed. On comparisons the combined minima ranged from 6 to 23, singles 15 to 25.

**10. One alteration.** [error.json](../../results/work/W822/error.json) gives zero successes in 48,096 panel tests, again zero in every comparison packet. The forward spelling and the altered-prefix checks agreed, including all 3,750 tiny decisions and 1,080 full controls covering clean reads and all four error types. Even with each panel's own original layout and independent direction choices, a transcription explanation would need at least two such changes per panel if the retained fields were correct. That gives a lower bound of 18 in total. It neither locates errors nor asserts that any occurred.


**11. First appearances.** [deadline.json](../../results/work/W822/deadline.json) covers 1,336 starts × 131,072 assignments of directions as the first 17 distinct readers occur. The next new slot is forced before its own direction matters. Both routes visited 175,112,192 leaves for the Eyes and agreed at every start. The tiny test exposed a lookup that treated zero padding as part of the five-card deck. Restricting that lookup to the five actual cards gave agreement on all 2,560 finite cases before the full sweep. All 32 full controls with a late or absent 18th slot passed.

The latest possible reads for the 1st through 18th distinct readers are as follows. Different columns can come from different settings.

| Frame | Readers 1–6 | 7–12 | 13–18 | Comparison range for 18th |
|---|---|---|---|---|
| c1 | 1, 3, 5, 7, 8, 10 | 11, 13, 15, 18, 20, 22 | 25, 26, 27, 30, 32, **35** | 34–39 |
| c3 | 1, 3, 6, 7, 8, 10 | 12, 14, 16, 18, 19, 23 | 24, 27, 28, 30, 33, **37** | 35–37 |

With a distinct fixed slot for each character, meeting every deadline is necessary for an E1 source. Two counts, by tracking new letters and by counting distinct letters in sliding windows, agree. The comparison ranges include the Eye count in every case.

| Frame | Book | Length | Eligible starts | Meet deadlines | Fraction | Comparison counts |
|---|---|---:|---:|---:|---:|---:|
| c1 | EN | 98 | 804,327 | 44,085 | 5.481% | 40,807–77,256 |
| c1 | FI | 98 | 539,705 | 3,348 | 0.620% | 3,108–6,390 |
| c3 | EN | 96 | 804,329 | 58,668 | 7.294% | 47,582–64,928 |
| c3 | FI | 96 | 539,707 | 4,689 | 0.869% | 3,667–5,191 |

**12. First appearances and returns together.** [schedule.json](../../results/work/W822/schedule.json) tests every eligible start in the table above. No prior filtering by the deadlines. The first implementation used last occurrence times and a prefix tree. The second scanned back through the letters, sorted the resulting category strings and used the four most recent readers plus the set of all previous readers. Their catalogs agreed on 19,345,068 nodes, including the root. Both searches agreed at every setting and visited 210,931,564 nodes each on the Eyes. The finite check gave 7,168 successes in 31,250 decisions. All 48 full practice cases reached 32.

| Frame | Book | Distinct 32-read patterns | Longest match | Eye settings reaching 32 | Comparison settings reaching 32 |
|---|---|---:|---:|---:|---:|
| c1 | EN | 785,763 | 30 | 0/668 | 4/10,688 |
| c1 | FI | 509,919 | 26 | 0/668 | 0/10,688 |
| c3 | EN | 785,765 | 31 | 0/668 | 6/10,688 |
| c3 | FI | 509,921 | 28 | 0/668 | 0/10,688 |

A separate forward replay checked all 13 successful comparison paths, including their category sequences. Several paths can belong to one setting. The two practice books supply **no exact E1 passage** under the specified normalization and original row orders, even with arbitrary reader locations and one direction per slot. The result has no implication for a passage edited before encoding. A match to these four coarse categories would still leave the letters unidentified.

## Limits

The short-word result is an exhaustive contradiction for 167 given tables, both stated row orders, both resets, the two frame choices, the specified exchange and tail gather, and one shared direction word of length 1–10. No language score enters it. The comparison packets preserve much of the known structure and also fail. There is no new evidence for the origin of the tables. The counts in different extensions overlap and cannot be added.

Each relaxation above has its own scope. In particular, the 16-glyph proof requires the four original layouts. Whether arbitrary sets of 37 slots could work with all 82 directions free and no source supplied remains UNKNOWN. Changing the exchange, starting deck or framing could change the result. No complete literal panel survived, so there was no text to assess for readability or re-encrypt as a solution. No unknown-key recovery or recovery gate was run.

## Next

The specified menus are exhausted. The remaining free-direction question would need a way to rule out many branches together. Even the E1 tree alone can have 2³⁷ leaves per start before the 38th distinct slot, up to 2²⁰ times the leaf count in Follow-up 11. A separate one-hour feasibility study could test whether sharing reader sets across diverging panel prefixes rules out large groups of directions early. Start on small decks where exhaustive search gives the correct counts.

WORK_SUMMARY id=W822 verdict=NOTHING readable=no gate=none eye_data=yes minutes=58
