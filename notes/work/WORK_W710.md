# W710 — Test a separate stride through D for each repeated letter (Codex worker, GPT-6, 2026-12-14 11:21:13–12:16:20 UTC)

## Result

On D9 and D, neither E1 nor E4 fits 32 characters of either Kalevala edition at reset. The longest reset pair reaches 16 characters, and four Finnish pairs reach that length on any deck order.
All 199 control packets tied the primary score of zero (inclusive p = 1).
Even an arbitrary private permutation for each letter fails to fit both 32-character excerpts together.
On D9 and D, rearranging all the letters and changing the spacing still cannot make both 64-character passages fit.
This closes the specified book sources under these rules. It supplies no reading and leaves other texts open.

## Test as fixed before running

Fixed before the Eye test. Tier 1, W710 and Batch 38. These openings have been seen before. This is a feasibility decision for supplied text only. No table completion, decryption beyond the crib, fitted recovery, reading credit or gate.

- Check all nine numeric message sequences in natural order from `data/derived/messages.json` against indexed `trigrams.csv` in the same directory. Check the W671 deal file independently. From identity, advance s = 16807s mod 2147483647 from 234899046, swap i with floor((i s + 1073741823)/2147483647) for i descending from 82. B is D9 after nine or D after all 82 swaps. Use W692 main and independent implementations. The nine dealt labels stay at slots 74..82, c0 outside. Only test E1 and E4, each reset at c1 with no previous glyph, or both at c3 with previous 5. Earlier fields stay verbatim.
- English PG5186 and Finnish PG7000, whole local Kalevala files under `data/reference_texts`. Uppercase, keep A–Z (also ÅÄÖ in Finnish), collapse other runs to a space following W692/W705 (omit leading separator, keep final space). Include every start with 64 characters available, counting overlapping and duplicate passages. Space is a letter. Same language on both sides. Two decks × two frames × two books = eight cells per packet. Naming order is immaterial.
- Every letter has a different initial slot b, and an independent stride d in 1..82, reusable by other letters. Only that letter moves on its visit. If B[cursor] equals the previous wire value, move by d first. Then emit and move by d, always modulo 83. For each panel test 32 characters by shared prefixes and precomputed stride bitsets. At first use retain b equal to the observed slot x with any stride, and also the previous slot p with stride x−p when there is a predecessor. On a repeat following that letter's last observed slot y allow d = x−y or d = p−y when 2p−y = x, always nonzero. Reject adjacent equal wire values. Intersect, preserving the original b. Require a matching on b. Record the first impossible prefix with offset multiplicities.
- For every pair of local survivors (including equal source offsets) intersect full (b,d) domains on common letters and require a matching across their union. Extend surviving pairs at the same offsets to 48 and 64 characters each. Cap at 2,000,000 distinct ordered offset pairs per cell per packet, following each pair through all tiers. Record incomplete decisions as UNKNOWN. Report counts only.
- Use Python Random(710), one uniformly random priority ordering of indices 0..73 per replicate, restricted to each deck's eligible indices. Reassign their values in this order to eligible slots in ascending order, pinning slots containing 66 and 5 as well as the entire deal. Share that deck across both openings, frames and books. Run 199 control packets. Score the highest joint tier anywhere (0 if none). A source lead needs observed 64 and inclusive (1 + number of control maxima ≥ observed)/200 ≤ .01, conservatively treating incomplete controls as 64. Empty complete joins exclude only these supplied excerpts and rules. Compatibility alone is no reading.
- Require explicit circular tapes, exhaustive tiny keys, bilingual injections with skipped first uses and incompatible shared strides, collision and cap checks. Use a separate Random(710) for synthetic tests. Independently replay the result, including contradictions. A failed validation leaves affected claims UNKNOWN until resolved.
- Prior overlap checked in `notes/IDEAS.md` and `data/research-map.json`. IM28-ROTORCOUNT is a catalogue entry. Step 1915 used strides with a shared swap in practice. Earlier Kalevala wheel and single-character screens do not give each letter its own moving cursor. W692 generated private tapes, W705 used columns of later shuffles and W696 used cuts affecting other letters. Here only the number of visits to this letter and its skips advance it, with no draws after B.

## Follow-up rules fixed before each extension

### Follow-up 1 — How far do the two openings agree together?

The 32-character test failed locally and all primary scores tied. On the same starts and eight cells, find the largest equal prefix length 1..31 for which any joint pair works, keeping every letter constraint from the primary. Work downwards from a local upper bound or use an intermediate cut and extend surviving pairs. Count all pairs at each cell's maximum on the Eyes. For controls only the packet maximum is needed. Use bitset intersections to discard blocks whose shared letters have disjoint possible initial slots or strides. Allow at most two million individual offset-pair trials per cell per packet in total, mark incomplete decisions UNKNOWN. Check the observed maxima independently by direct tape simulation with a separate candidate filter. Reuse the primary's 199 packets to give the inclusive upper rank of the eight-cell maximum. This and all later checks are descriptive, with no change to the primary rule or promotion.

### Follow-up 2 — Does an unknown order of B help?

The deal itself does not fix the initial 74 cards. Drop the whole deck order and even distinct initial slots. For each letter allow any fixed first proposal g and any different replacement h when g equals the predecessor. Ignore all later visits completely. This includes every legal stride model on any common permutation, since g = B[b] and h = B[b+d]. On the two first visits with emissions x,y and predecessors p,q a common pair (g,h) exists exactly when x=y, x=q or y=p. If both skip, their outputs must agree. A missing visit imposes nothing. This test has two frames × two books, with all original offsets and no choice of deck to count.

Check the full Cartesian products at 32 characters on both sides by intersecting bitsets of possible right offsets for each left first visit. Extend surviving blocks to 48,64 without reading further. Count admissible pairs at each tier, including equal starts, with no stride or reading credit for a survivor. If empty, the result covers every order and arbitrary behavior after the first visit under this first-proposal rule. Verify by a separate implementation and by full tiny enumeration of g,h, synthetic common starts and skipped first cards. Count blocks directly. Keep the two-million cap for any explicit pair joins and leave unresolved cases UNKNOWN. No new significance test.

### Follow-up 3 — Are the surviving first visits compatible with any private permutations?

The first-visit relaxation left pairs at 32. Independently regenerate its survivors by testing all possible first proposals against grouped right-hand predecessors and emissions, with both skip choices. Recheck 48 and 64 on those same offsets. At 32 only, grant each letter its own arbitrary permutation of all 83 glyphs, shared across the two excerpts and rewound at reset, with the original skip rule. This includes all nonzero strides in every common B because 83 is prime. At most 64 tape entries are consumed, so no wrap. A visit must consume either its emitted label alone, or the predecessor then the emitted label. The two lists of consumed labels must be prefixes of one distinct-label list. Check each letter's possible first labels this way, then require a matching across letters. Count survivors both without and with distinct starts. Verify by a separate state-machine intersection and matching, tiny exhaustive permutation tests, and planted skipped first and later uses. Cap at two million individual pairs per cell. An empty result excludes the specified excerpts even with this tape freedom. A survivor in the relaxation need not permit arithmetic strides.

### Follow-up 4 — A lower bound on substitutions to the proposed text

Return to D9/D, the two frames and books. At 32, 48 and 64 supplied positions, give each letter its best possible overlap with the unmodified source positions for that letter. Allow it to take any other positions too, so a substitution can advance a cursor and alter later visits. Enumerate the legal sets of visit times for one letter with arbitrary starting slot and stride and the observed wire predecessors. For source positions S and a legal set V, at least |S minus V| original occurrences of this letter must be lost. Sum the minima over letters, dropping all competition for slots or wire positions. Minimize over starts with 64 available per side. This gives a conservative Hamming lower bound, including if starts and strides could differ across openings. No replacement letters, key or uncribbed characters will be inferred.

Check the legal masks by explicit physical tapes, exhaustive tiny subsequences and supplied-key injections. Independently recompute the minimum across all offsets by indexing subsets or bitset intersections. Report minima and multiplicities, with no inference of feasibility at the bound. A positive minimum certifies that many required substitutions per opening even in this relaxation.

### Follow-up 5 — Could a different convention for spaces rescue the passages?

For each original cell strip all spaces from its book. Keep letters in contiguous order. At 32 allow spaces anywhere, including consecutive ones and at the ends. Include every letter-only start with enough characters for that placement, even near the book end. The possible sets of space positions are exactly the single-letter visit masks of Follow-up 4 (including the empty mask). Apply full local constraints and initial-slot matching to each surviving placement. Join offsets and placements, sharing space and all other letters, then extend the same starts and placements to 48 and 64 (a longer mask must agree on every earlier position). Count by start and mask. Cap at two million individual candidate pairs per cell across stages. An empty complete join closes these space variants, with no change to other characters. Verify all local lists via an independent physical implementation and use bilingual injections with no, boundary and repeated spaces and skips. Validate the joint test on all survivors or mark unresolved joins UNKNOWN.

### Follow-up 6 — How robust is the 64-character contradiction to indels?

Test ordinary unit-cost Levenshtein edits to any contiguous source substring, including both endpoints. Start with radius 3, then radius 5 if practical. No guessed characters. In a gap alignment a book deletion uses one source position, a book insertion uses one wire position, and neither supplies a match. Diagonal positions supply proposed source letters. For g gaps add the Follow-up 4 loss on the proposed positions. It is still a lower bound since an inserted or substituted letter may consume an otherwise free visit.

Split the 64 output positions into consecutive halves of 32, meeting at any book boundary. On each half drop initial-slot distinctness, allow independent resets (including the second half), and use the minimum gap-plus-loss cost. A real alignment would cost at least the sum of these minima. In any solution of cost at most r, one half costs at most floor(r/2). Enumerate these cheap halves first and check the opposite half at the same boundary. Count surviving boundaries, not readings. Empty support proves an edit lower bound. If half bounds alone leave support, additionally require gap-plus-loss over the whole 64 at those alignments, recording the distinction. Cap at 2 million individual alignment joins per cell for any full-span check. Limit the extension to about 15 minutes of computation, with capped scope UNKNOWN. Verify gap logic with exhaustive tiny alignments, misaligned plants and a separately computed necessary-bound replay before credit.

### Follow-up 7 — Unaligned quotations with unknown cursor phases

Inside each same 64-position pair only, move the proposed quotation start independently on each panel. Use equal lengths 24..64 and all book starts with that many letters available, including tail starts. Keep contiguous normalized spaces. Unknown earlier visits are not inferred. Instead give every letter an independent cursor at entry to each quotation and allow collisions. Only its nonzero stride must agree across the two excerpts. This is a relaxation of arbitrary preceding context. A first emission can always start directly on its observed slot. Intersect the stride sets of all consecutive visits, including the original later skip rule. Record the longest joint support (zero below 24), local maxima and the count at each observed joint maximum. Retain the two-million individual pair limit per cell across lengths and UNKNOWN on truncation. An empty 32+ join would exclude such quotations of length at least 32 inside those 64-position windows, with no implication for a passage elsewhere.

Use an alternative coupled null for a descriptive rank. For each of 199 replicates, Random(710), uniformly permute the 72 eligible glyph **labels** (sorted, shuffled, excluding the deal, 66 and 5). Apply that same relabelling to both B values. This preserves the entire D9-to-D slot permutation. Score the highest joint length in all eight cells with the same plus-one convention. Preserve overlapping-frame aliases. Check observed decisions independently via physical tape transitions and injected unequal starts, nonzero phases and incompatible shared strides. No lead credit.

### Follow-up 8 — Could the text splice together three book fragments?

Test each supplied 64-position panel window separately. Permit up to three arbitrary contiguous, nonempty pieces of its normalized book, any order, with reuse and overlap. In a split a+b+c=64, if c≤21 the first 43 positions are at most two pieces. If a≤21 the last 43 are at most two. Otherwise both ends have intact 22-character pieces. Test all 42 positive cuts of both end windows (one piece can always be split) and the two 22-character edges with an arbitrary middle. This is 85 block pairs per panel cell. A segment longer than the verified interior maximum already fails.

Use Follow-up 4's visit masks V. For each source letter require one V to agree exactly with its occurrences on the union of the two supplied blocks. Ignore all competition for initial slots and uncovered positions, but keep the same stride even across a gap. Join via bitset relations over block projections. Use all starts with the required piece available. Independently validate the adjacent case via stride intersections and the gap case via physical tapes. Check arbitrary splices, mid-gap visits and the split implication on synthetic data. Zero in all 85 checks excludes every such three-piece passage in that cell. A surviving combination is only a necessary condition. The two-million limit applies to individual pair trials per cell, with blockwise decisions uncapped. No reading or new significance test.

### Follow-up 9 — Are the letter counts themselves incompatible?

Keep the eight primary cells and 64 supplied positions, now permitting arbitrary and independent transpositions of each source excerpt. Use only its letter histogram. For each possible initial slot and stride find the maximum number of selected visits of one letter on each side, allowing all other events to be ignored and using the actual preceding wire label at each selection. Stop early at any smaller count by truncating visits. For required counts (r,s) retain a starting slot only if the **same** stride attains at least r and s. Require a matching on the union of letters, dropping all competition for event positions. This is a necessary capacity bound, with no attempt to find a key, fill the positions, read a transposition or claim a solution.

Count local offsets and joint ordered pairs. Group equal frequency vectors and prefilter unsupported letter counts by bitsets, cap individual offset-pair matching at two million per cell. If an entire block passes a matching proof, count the block with its multiplicity. Any cap leaves the affected negative UNKNOWN. Verify capacities by dynamic reachable tape heads and independent physical subsequences, and compare histogram and matching decisions by different algorithms. Use bilingual plants including independent reorderings and first skips. A zero count closes these same book excerpts even with this order freedom. A positive count means only that this necessary condition cannot exclude them.

### Follow-up 10 — Arbitrary order and arbitrary spacing together

The count test excludes the original windows even with free order. Remove spaces entirely from the normalized books, take 64−s consecutive letters and add s spaces anywhere, then allow any permutation. Include every such start for every possible s per panel, including zero. Cases with s above that panel's maximum single-letter capacity fail immediately. A zero-letter passage likewise fails. Apply exactly the preceding local and joint count requirements. Cross-check source histograms by rolling and direct counts, use the already replayed capacity tables, and check joint rejection independently by direct dominance or by forbidden count pairs. Count by ordered (letter-only start, number of spaces) combinations. Use bitsets, with two million as the limit for any individual offset-pair matching per cell. This directly tests whether the previous count result depended on the word-spacing convention. No placement recovery.

### Follow-up 11 — Does the count obstruction rely on distinct initial slots?

Retain the original 64-character histograms and separately the arbitrary-space histograms, but remove distinctness of starting slots entirely. Keep one common (b,d) per letter. For count pair (r,s) take the union of possible visit times on each panel over every tape which can meet both counts. Two letters cannot actually occupy the same event. Reject if a group of letters demands more positions on a panel than the union supplies. This is a necessary Hall bound only. Do not assign events to letters, produce an order or infer a table.

Group offsets by identical counts and apply the forbidden count rectangles before checking any surviving histogram groups. Stop after two million individual offset pairs per cell per variant, report any incomplete negatives as UNKNOWN. Verify the projection by direct tape simulation, independent enumeration and positive controls. If any count pairs pass this relaxation, report counts only. No credit for compatibility or for any post hoc statistic.

### Follow-up 12 — Can a short match work on every deck?

Both shorter diagnostics ranked at the bottom of their controls. Test a sufficient explanation at their observed maxima only. At reset length 16, restrict each letter across both passages to a common prefix of at most two consumed cards, including skips. Require different first cards across letters and allow a new stride for each. A distinct two-card prefix g,h is realizable on **any** order B by starting at the slot of g and using the slot difference to h. At interior length 26, with phases free, allow at most two visits per letter per passage and no skips. Two repeated visits on both sides must use the same ordered pair of different emissions. Single visits are unconstrained. In either check a positive count proves a deck-independent lower bound on that descriptive maximum. Zero gives no such certificate. Use the same books, frames, availability and pair caps as the corresponding shorter tests. Verify the sufficient conditions independently by intersecting the letter requirements on all short joint survivors, without disclosing any offsets, orders or names.

## What was run

I used Python 3.9.6, the standard library and Apple Clang 21 in C++17 mode from the repository root. The driver in `scripts/work/W710/reproduce.py` lists the script order and build flags. It uses `-O3` for the main runs and `-O2` for the additional trap checks. These commands reproduce the research, the additional synthetic checks with undefined-behavior traps, and the receipt audit.

```sh
python3 -B scripts/work/W710/reproduce.py research
python3 -B scripts/work/W710/reproduce.py controls
python3 -B scripts/work/W710/reproduce.py verify
```

The `primary` mode runs just the first row. The `verify` mode needs only the 27 JSON receipts in `results/work/W710/`. Native code uses the corresponding .cpp files and explicit bindings in the Python scripts. Below are successful script wall times, rounded to 0.1 s, including controls in those scripts. They exclude compilation and debugging. Some ran concurrently, at most two heavy processes.

| Check | Python scripts in scripts/work/W710, suffix omitted | Seconds |
|---|---|---:|
| Primary | common, validate, run, replay | 6.1 + 50.4 + 202.5 |
| 1 | short, short_verify | 280.4 + 12.2 |
| 2–3 | free, private | 15.2 + 6.0 |
| 4 | masks, masks_verify | 16.8 + 51.1 |
| 5 | space, space_verify | 69.8 + 2.7 |
| 6 | edit, edit_verify, edit_full | 46.6 + 20.5 + 8.1 |
| 7 | inside, inside_verify | 5.2 + 24.7 |
| 8 | pieces, pieces_verify | 30.3 + 19.9 |
| 9–10 | counts, counts_join, free_spaces, count_audit | 6.1 + 9.9 + 53.0 + 2.5 |
| 11 | events, event_test, event_verify | 2.7 + 1.7 + 43.7 |
| 12 | universal | 15.3 |
| Additional controls | stress | 23.4 |

**Inputs and aliases.** The text lengths were 804,425 EN and 539,803 FI, leaving 804,362 and 539,740 starts. Removing spaces gave 658,431 and 468,256 letters. `primary.json` pins both source files, normalized codes, the two Eye files and the ordered deck packets. Direct powers of 16807 and independent W692 Schrage arithmetic agreed with the 82 draws and swaps in `results/work/W671/deck.json`. D9 and D stopped at 1465118639 and 278659395. Slots of 66 and 5 were (66,5) and (54,68). The nine deals and all 1,036 labels agreed across the data checks. The extra singleton draw gives 1914101305 but changes no slot, so it adds no cell. There are 400 distinct deck arrays across 200 packets. With two fixed adjacent deal positions no nonidentity affine slot renaming can relate them. Space-first vs space-last naming gives the same decision. The first-visit and private-permutation tests collapse B to one case per frame and book. All checks used only the supplied openings for cipher decisions. After the twelve follow-ups and replays I stopped because further book or mechanism changes would need a new source assumption.

## Results

### Primary and shorter windows

**No 32-character local survivor on either panel in any Eye cell.** This rules out the 3,753,269,978,576 ordered offset pairs by projection. Zero individual primary joins were needed. All eight cells had 0/0/0 joint pairs at 32/48/64. None hit a cap. Four control offsets reached 32 locally, all English c3. None shared a cell and packet with a survivor on the opposite panel. All 199 control maxima were zero, giving 200/200 = 1.

Across 10,752,816 local Eye decisions the first contradiction was an empty letter domain 9,189,315 times and a failed matching 1,563,501 times. The earliest empty domain was on character 3 in each case. The first matching contradictions were on characters 12/10 for E1/E4 from c1 and 12/9 from c3, counted from 1. See `primary.json` for all first-failure histograms. The sorted prefix index made 7,939,401 node visits. It shares equal patterns of first appearances, then restores actual names for joins.

For the replay, each possible (b,d) gives a physical 83-card tape. An emitted first card leaves at most two initial slots. Model a letter as an edge between its eligible slots, or a loop if it has one. Each edge must take a different endpoint. Each connected component may contain at most one cycle, since a tree has one slot spare, a single cycle can be oriented consistently and another cycle would exceed the available slots. This replay used every offset directly. All 2,150,563,200 local decisions including controls agreed in aggregate by packet, panel, exact first failure and cause (`replay.json`).

In the table, local lengths are E1 / E4. Pairs count offsets at the cell's longest joint length. Interior pairs count wire starts as well. Each length is per passage.

| Cell | Reset local | Joint | Pairs | Interior local | Joint | Pairs |
|---|---:|---:|---:|---:|---:|---:|
| EN-D9-c1 | 25 / 27 | 14 | 80 | 32 / 34 | 26 | 4 |
| EN-D9-c3 | 28 / 31 | 15 | 2 | 32 / 34 | 26 | 5 |
| EN-D-c1 | 27 / 27 | 15 | 1 | 30 / 30 | 26 | 17 |
| EN-D-c3 | 29 / 29 | 15 | 2 | 30 / 30 | 26 | 16 |
| FI-D9-c1 | 27 / 27 | 15 | 22 | 29 / 29 | 26 | 1 |
| FI-D9-c3 | 26 / 27 | 16 | 4 | 29 / 29 | 25 | 102 |
| FI-D-c1 | 27 / 27 | 16 | 2 | 31 / 30 | 25 | 19 |
| FI-D-c3 | 26 / 28 | 16 | 5 | 31 / 30 | 25 | 57 |

**Follow-ups 1, 7 and 12.** At reset, 188 control packets reached 16 and 11 reached 17. The bitset join tried 261,984 individual pairs across Eye cells. Physical queues and full tape-ID intersections agreed at each maximum and found zero at the next length. The 11 cell hits at 16 include the same four FI c3 offset pairs on both decks. For each of those four, every letter needs at most two consumed cards, including skips. Enumerating possible consumed prefixes and separately trying all ordered two-card lists proved the condition in Follow-up 12. Thus 16 is guaranteed even for a newly chosen permutation.

In the interior checks the alternative null gave 130 maxima of 26, 68 of 27 and one of 28. Both shorter ranks are 1. The 26-character pairs supplied no certificate under the sufficient two-visit test. With independent entry phases the c1 and c3 windows overlap by 62 positions. At length k they duplicate max(0,63−k)² wire-start pairs per deck and book. These aliases do not change a maximum. An independent scan with physical queues agreed on the local distributions and the joint maxima and counts. See `short.json`, `short_replay.json`, `inside.json`, `inside_verify.json` and `universal.json`.

### Follow-ups 2–3 — A contradiction independent of B

| Book and frame | First visits only, 32 | 48 | 64 | Full private permutations, 32 |
|---|---:|---:|---:|---:|
| EN c1 | 4,952 | 0 | 0 | 0 |
| EN c3 | 135 | 1 | 0 | 0 |
| FI c1 | 21,750 | 18 | 0 | 0 |
| FI c3 | 1,751 | 1 | 0 | 0 |

All 28,588 pairs surviving the first-visit condition at 32 have a letter whose two required consumption histories cannot be prefixes of the same distinct-card list. Even dropping distinct starts leaves zero. A trie independently reproduced the first-visit counts. Explicit lists and a simultaneous two-stream reader agreed on the per-letter contradictions. This extension covers all deck orders for the stated unedited, reset sources. See `free.json` and `private.json`.

### Follow-ups 4–6 and 8 — Changes to the proposed quotation

The first three columns are lower bounds on substitutions for E1 / E4. The last column counts local 32-position survivors with arbitrary space placement.

| Cell | 32 | 48 | 64 | Respaced E1 / E4 |
|---|---:|---:|---:|---:|
| EN-D9-c1 | 1 / 1 | 9 / 9 | 19 / 19 | 544 / 1,606 |
| EN-D9-c3 | 1 / 1 | 8 / 9 | 19 / 19 | 1,469 / 1,162 |
| EN-D-c1 | 1 / 1 | 9 / 9 | 19 / 18 | 379 / 1,407 |
| EN-D-c3 | 1 / 1 | 8 / 9 | 19 / 19 | 1,014 / 1,005 |
| FI-D9-c1 | 1 / 2 | 10 / 10 | 22 / 21 | 10 / 14 |
| FI-D9-c3 | 2 / 2 | 10 / 10 | 21 / 21 | 51 / 16 |
| FI-D-c1 | 1 / 2 | 11 / 10 | 21 / 21 | 3 / 37 |
| FI-D-c3 | 1 / 2 | 10 / 10 | 21 / 21 | 11 / 70 |

- Physical tape enumeration and inverted lists reproduced every mask and all 32,258,448 losses. The best 64-position bounds are 18 EN and 21 FI. Multiplicities and distributions are in `masks.json`.
- Of 5,386,414,027 legal-space-mask and start combinations, 8,798 survived locally. None omitted all spaces. All 4,134,802 candidate pairs failed, at most 1,706,978 in one cell. The independent physical checks agree on every local list and joint decision (`space*.json`).
- At 10,753,840 book boundaries across the 16 panel cells, only 1,384 opposite halves needed a higher-cost check. The radius-five search subsumed radius three. Three boundaries survived the half test, all at cost five. These were one EN-D9-c3 E1 and two EN-D-c1 E4. All 109 pairs of gap projections failed the full-span bound. An independent enumeration of 4,755 edit scripts per half at cost ≤2, then explicit edits on the other half, gave the same three boundaries and rejected all 685 pairs of retained-match sets. Thus **each 64-character excerpt needs at least six edits** even with insertions and deletions. The counts differ because a gap projection can permit multiple choices of which diagonal positions to abandon (`edit*.json`).
- All 1,360 fragment checks closed. The interior maximum covered 728, leaving 632 direct checks. After local elimination their Cartesian products totalled 778,354,146 combinations, all rejected in blocks. A trie joining stride constraints for adjacent spans and physical projections across the 20-character gap gave the same counts. Each 64-character passage would need **at least four** unmodified book fragments (`pieces*.json`).

### Follow-ups 9–11 — Why rearranging a passage fails

A single letter can occur at most 6 / 7 times on E1 / E4 for D9, or 5 / 6 for D, over these 64 positions. The dynamic program keeps the most visits at each consumed-card count. At each wire position a physical replay independently tries both possibilities. Either another letter was used, or this letter was used and consumed one or two cards. All 6,806 tapes per panel and setting agree. Any smaller count is allowed by truncating the visits.

The second column counts locally eligible offsets with the book's space count kept. The last two columns allow arbitrary spacing. They count candidate pairs **after** the respective local bounds and the common-stride count test, **before** the indicated joint Hall check. Those columns use separate relaxations and are not successive filters. Every final count is zero.

| Cell | Original counts E1 / E4 | Before slot check | Before event check |
|---|---:|---:|---:|
| EN-D9-c1 | 0 / 46 | 22,482 | 7,571 |
| EN-D9-c3 | 0 / 9 | 2,836 | 1,019 |
| EN-D-c1 | 0 / 0 | 8,394 | 1,216 |
| EN-D-c3 | 0 / 0 | 95 | 3 |
| FI-D9-c1 | 22 / 640 | 271 | 90 |
| FI-D9-c3 | 22 / 109 | 42 | 0 |
| FI-D-c1 | 0 / 0 | 3 | 0 |
| FI-D-c3 | 0 / 0 | 0 | 0 |

With the book's space count kept, the 16,478 locally eligible pairs each have **at least three letters** whose count demands cannot be met by any common tape. With arbitrary spacing the local slot test leaves a product of 46,281,808,201 possibilities. Bitsets reduce that to 34,123 where each letter separately has a viable tape. All fail injectivity. In the independent replay, 33,427 fail because multiple letters require the same single slot, 490 first fail on a two-slot union, and 206 on three. This replay used sorted local capacities, a trie of permitted counts and Hall's condition. It suffices to check sets of demand categories closed upwards in both counts. Increasing either count can only remove eligible slots, so adding every more demanding category to a deficient set preserves the deficiency.

Dropping distinct starts entirely, the event test instead asks if a set of letters needs more visits than the number of wire positions any of them could possibly use. For each union of possible positions, sum the demands of every letter whose positions lie inside that union. No original-count pair reaches the joint check. All 9,899 arbitrary-spacing candidates fail it. A separate calculation maximized total demand for each union by adding letters one at a time. It rejected 9,897 pairs on E1 first and the other two on E4. These tests avoid assigning any event to a letter. See `counts.json`, `counts_join.json`, `free_spaces.json`, `count_audit.json`, `event_bounds.json`, `event_test.json` and `event_verify.json`.

### Controls and corrections

- The primary test exhaustively compared 3,379,232 two-excerpt decisions to forward images from 688 tiny key/frame combinations. The binary texts had length four with three cards and length two with five cards. The W692 indexed and physical encoders agreed. All 48 full-book injections reached 64, including eight equal offsets, with 70 first-use and 44 later skips across the panels. All 48 shared-stride conflicts failed as intended. Forty cap checks exercised duplicate offsets (`checks.json`).
- The first-visit replay checked 625 tiny truth-table entries, 258,425 explicit pairs and 32 plants. The private-tape test checked 240,000 tiny permutations, 500 matchings, 64 first skips and 64 later skips. Mask controls included 30,720 subsets, 4,620 tiny losses, 32 clean and 128 perturbed passages. All 12 spacing plants reached 64. The edit test included 1,820 tiny paths, 52,296 explicit alignments and 24 injected cases. The interior scan passed 96 injections and four stride conflicts. The fragment proof covered all 1,953 positive splits and 340 injections. Count controls included four reordered pairs and four with shared starts.
- A separate build with undefined-behavior traps and warnings as errors passed 16 synthetic packets. Checks included 2,080 local decisions, 897,478 spacing placements, 3,104 edit boundaries and all 16 count controls. One synthetic tape bank had capacity above the native audit grid of seven. Its planted demands were at most three. I checked the full domains against the clipped ones at every demand before the final native test. The actual grid never needed clipping (`stress.json`).
- During development the W671 loop descriptor needed a string check, and the tiny three-card control needed length four to exercise a local matching failure. A first replay failed to recheck a new letter taking an earlier fallback slot. Another assertion incorrectly assumed zero one-sided null survivors. Both were fixed before the complete replay. Two synthetic harnesses needed a corrected tail offset and an interior cut when a fragment alone covered 43 positions. A slow Python bitmap build was stopped during indexing and replaced by native blocks. No test threshold, input, primary outcome or scoring rule changed. All reported decisions finished without caps.
- Pre-existing files in `generated/work_W710/` were left alone. I removed only the 38 compiled libraries from this run’s separate `run5/` directory. The receipt audit passed again without the libraries. All 28 numerical result rows matched the receipts. They occupy 261,039 bytes in total, largest file 111,548 bytes. The staged budget check had no staged files to inspect, so `audit.py` checked these sizes directly. No software was installed. No external data, private inputs, historical answers, commits or pushes were used.

## Limits

These are exposed openings and two particular public texts. The arbitrary-permutation argument applies to ordered excerpts with a common reset. Each broader test changes only the assumptions specified in its own rule. They do not exclude other plaintexts, initializations, moving cursors affected by other letters or nonpermutation tapes with repeated cards. The shorter matches are supplied-text compatibility only. No plaintext was selected or read out, no Eye key was completed or fitted, and no recovery gate was attempted.

## Next

- If an independent clue identifies a specific different book, reuse the first-visit and private-tape tests before doing deck-specific work. Estimated 5–15 minutes for a similar-sized normalized book pair.

WORK_SUMMARY id=W710 verdict=NOTHING readable=no gate=none eye_data=yes minutes=55
