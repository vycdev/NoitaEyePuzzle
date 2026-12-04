# W297 — Gate a printed clock with four changes in its second half (Codex worker, GPT-6.2 Sol, 2026-12-04T20:36:00Z–2026-12-04T21:17:44Z UTC)

## Result

The frozen printed-clock search recovered all 1,027 characters and the exact clock settings on each of four sealed synthetic plants.
All eight matched shuffles had empty legal candidate lists, and independent re-encryption reproduced every planted body.
The rotation ranking put each planted key first. A top-16 cutoff would have missed some copied-head plants that the full search recovered.
The synthetic gate passed. W004's documented leading rank 66 lies outside the frozen reset palette, and the Eye Messages remain untested.

## Test as fixed before running

Written at 2026-12-04T20:37:15Z before any generation or experiment. The only raw text inputs are the local Gutenberg Kalevala editions pg5186 (English) and pg7000 (Finnish). The fixed shift series comes from the printed transcription at F2257-27. The W004 alphabet and W265 lengths are taken from their notes. W004 tested an interrupted 142857 keyword clock, W273 fitted two plaintext feedback taps, and W276 detected folds under synthetic random baselines with a relaxed Finnish alphabet. Targeted ledger and map searches for the idea and fact IDs, cumulative shift, periods 17/34 and additive clocks found no earlier full recovery test for this printed baseline with four common changes. W276's fold-feasibility intersection and rotation ranking inform the exact search here. [Printed transcription](../gather/GATHER_2257.md) · [W004](WORK_W004.md) · [W265](WORK_W265.md) · [W273](WORK_W273.md) · [W276](WORK_W276.md)

- The 17 increments are `(3,2,3,1,2,3,2,4,2,6,1,2,1,3,2,1,5)`. For position `t` in a body, add the sum of increments before index `t mod 17`, modulo 83. If `t mod 34 ≥ 17` and `t mod 17` belongs to the four chosen phases, also add the common nonzero residue `d`. Choose an unordered phase set uniformly from the 2,380 four-subsets and choose `d` independently uniformly from 1–82. One key covers all bodies and the clock resets at every body. Use the complete W265 lengths 98, 102, 117, 101, 136, 123, 118, 119, 113, in E1,W1,E2,W2,E3,W3,E4,W4,E5 order. Maintain numerical ciphertext ranks 0–82 and W004 plaintext ranks A–Z at 0–25, ÅÄÖ at 26–28 and space at 29. Nominate EN with 0–25 and 29, and FI with 0–29. This synthetic framing has no indicator or other omitted cell.
- Use W273's parser and sampling law. Train within runes I–XVI of each text, use XVII–XXV for development, and generate one fresh packet in each of XXVI–XXXVII and XXXVIII–L per language. Draw windows uniformly from eligible starts, with every accepted window in the same language and partition disjoint, at most 10,000 proposals per body. Keep natural ciphertext doubles. For each of four development plants and four fresh plants, make one independently seeded histogram and one fixed-endpoint directed Euler shuffle of each suffix starting at index 24. Preserve the 24-cell head, all body histograms and exact adjacent-repeat totals, and preserve all directed body bigrams on Euler controls. Use the W273 limits of 10,000 proposals per body for histogram shuffles and 256 draws for a nonidentity packet. A sampler cap is incomplete and receives no replacement.
- Form W276 common-rotation gains using the first six bodies, with exact exposure-normalized difference counts relative to rotation zero. Order all 195,160 keys by the sum of positive gains at the nominated four phases, largest first, then by ascending `(d, sorted phases)`. This extends W276's up-to-four positive shortlist to a total order. Record the original selected rotation and up-to-four phases, its held-out last-three score, the exact planted phase overlap, and the 1-based position of the planted key in the full order. Tabulate exact reach at ranks 1, 16, 256 and 2,380, and the lexicographic position as a descriptive comparator. Apply no shortlist cutoff in the solver. For each palette, intersect legal subtractive shifts over every occurrence of each phase, including fixed first-half entries. Reject a key only if a decoded cell is outside that palette. The full accounting is 195,160 keys and 390,320 key/palette cells per packet. Record every legal key and its full text and score.
- Score using W273's add-one conditional trigram log probability, `math.fsum` divided by the 1,009 within-body terms. Per language, put the cutoff one binary64 step above the best complete legal score from that source language's four matched development nulls. Use no cutoff when that pool is empty. Select the highest passing mean across both nominations with ties by ascending `(d, sorted phases, language)`, EN first. The selector has 180 process CPU seconds per packet. All four known development keys must be present in their nominated censuses and independently replay exactly. Incomplete calibration or any independent implementation disagreement blocks freezing.
- Development also includes eight exact baseline folds and eight charts with four pairwise distinct nonzero second-half increments. Use eight matched source windows packets, four per language from XVII–XXV, disjoint from the other development draws. Independently draw uniform phases and sample four nonzero increments without replacement, assigning them in ascending phase order. Decode the paired fold and distinct-increment variants under the same complete menu and cutoffs. Read every offered text and record the complete legal census, abstentions, and exact replay. These are outside-model diagnostics and leave the eight fresh gate nulls and their rule fixed.
- Independently audit exhaustive subset results on toy periods and the four development positives, both palettes, by literal per-phase decode checks and testing every subset at every offset. On other packets check all legal keys and absence of an omitted key by an independent vectorized census. Compute rotation gains again with literal cross-half cell pairs and check the exact order rank by counting better keys. Independently parse runes, rebuild model counts, verify source windows and null invariants, and physically re-encrypt with a forward, running clock that increments through every position. Audit each selected and planted body independently.
- Freeze source and code hashes, cutoff values, the input format, the sample law and caps, gate rule and null definitions before generating fresh cases. Use root seed 20261204297 and separate named streams. An evaluator draws a fresh 256-bit salt after the freeze, shuffles opaque ticket IDs, and holds the salt, source windows, truth and control labels in memory. Publish an answer digest before selection. The solver receives only opaque numeric ciphertext packets and pinned score settings. Seal complete censuses, selections and manual readability decisions before releasing the salt and answers. Publish the salt after reveal and check reconstruction.
- Read every offered text in full before reveal. A readable offer needs sustained coherent Finnish or English in two complete bodies and a coherent continuation of at least one full sentence or multi-clause passage in a third. The owner gate requires at least three of four offers who meet that review rule and recover at least 1,007 of 1,027 characters with independent exact re-encryption of every body. Require exact recovery if the combined legal class has only one distinct plaintext. If it has several, replay both plaintexts under their legal keys and certify any remaining differences by exact equality of all ciphertext cells. The eight matched nulls must all complete, preserve their invariants, and produce no readable selected text. Caps on plants count as failures for those plants. A missing control or a failed independent audit fails the gate. Report exact recovery and original key recovery separately. A pass ends the fitted test at the synthetic gate. No Eye input is opened or transformed in this work item.

## What was run

Two pre-freeze launches stopped during setup or audit. The first resolved the worker's solver name to W214's module. The second stopped in the independent rotation counter, whose inner loop needed to iterate over residues. Both were corrected by 2026-12-04T20:42:50Z. The repeat uses the same fixed development draws and no fresh answers had been generated.

The worker used Python 3.9.6 and the standard library. The printed baseline residues were `(0,3,5,8,9,11,14,16,20,22,28,29,31,32,35,37,38)`. The last printed increment ends the 17-phase list. The reset uses the prefix sum for the new phase, as specified by the queue. [Independent transcription check](../check/CHECK_2257.md)

The two-language menu, training counts, cutoff values, source inputs, solver, evaluator, and independent checker were frozen at 2026-12-04T20:44:50Z. Both binary64 cutoffs were unset because the matched development nulls had no legal census entries. [Frozen protocol](../../results/work/W297/protocol.md) · [Frozen settings and hashes](../../results/work/W297/freeze.json)

The main commands are `python3 -B scripts/work/W297/gate.py calibrate`, `freeze`, `holdout`, `seal`, and `reconstruct`. Use `python3 -B scripts/work/W297/clock_search.py review-fresh` for the opaque selections, and `python3 -B scripts/work/W297/archive_replay.py` to recreate the challenge using only the compact receipts and pinned sources. The follow-up scripts are `ambiguity.py`, `reach.py`, `legal_controls.py`, `repeat_free.py`, `distance.py`, `masked_reach.py`, `euler_exact.py`, `euler_witness.py`, and `scored_controls.py` in the same directory. Bulk artifacts stay in the ignored `generated/work_W297/scratch/` directory.

The evaluator generated the 12 anonymous challenge packets at 2026-12-04T21:14:34Z after all development experiments had ended. The solver received the ciphertext ranks, training counts and frozen cutoffs. The evaluator held the fresh salt, source windows, truth and control labels until the opaque selection and reading seal was written at 2026-12-04T21:14:59Z. The evaluator revealed the answers at 2026-12-04T21:15:04Z and the independent grading finished at 2026-12-04T21:15:16Z. The fresh search used 7.870 CPU seconds across 12 packets. The independent census, score and physical replay used another 7.513 CPU seconds. [Pre-answer commitment](../../results/work/W297/answer_commitment.json) · [Selection and review seal](../../results/work/W297/seal.json) · [Evaluation](../../results/work/W297/evaluation.json)

The local reconstruction reproduced all sealed outputs, answers and independent grades. The archive helper initially imported W273's same-named evaluator. It now resolves the pinned W297 file explicitly. A clean reconstruction at 2026-12-04T21:16:54Z reproduced the challenge, candidate lists and grades using only compact receipts and pinned code and sources. The compact receipts total 729,805 bytes, and the largest file is 237,490 bytes. [Archive verification](../../results/work/W297/archive_replay.json) · [Bulk hashes and reproduction commands](../../results/work/W297/bulk_manifest.json)

### Follow-up A — Count ambiguity for every generating key on natural text

Fixed 2026-12-04T20:43:25Z before this follow-up's generation. Draw 16 separate nine-body packets per language from XVII–XXV, using a distinct namespace and disjoint windows within each packet. Keep the text fixed while sweeping all 195,160 generating keys per packet. Count the number of alternate exact-ciphertext keys over the union of the two palettes, which equals the FI palette. For producing offset `d` and decoding offset `e`, count possible decoding phase sets from the shifts that are legal on each source phase. Distinguish aliases with the same four sites from aliases that move a site. Report exact distributions by offset and language, along with the number of distinct generating keys that admit any alternative.

Recover the same count from a separate bitset over the complete subset menu and require agreement for all 6,245,120 generating settings. Directly encrypt and independently decode four uniformly prechosen generating sets at each offset on every source packet. Require those direct witnesses to account for every alternate key and verify the character differences under the legal alternatives. Report separately the number of adjacent ciphertext repeats that are immutable in the entire generating menu because both cells lie in first halves. Zero repeat-free keys when any such transition exists is a conditional source fact. Perform no source rejection on that feature. Scope is finite calibration windows, with no change to the fresh gate.

### Follow-up B — Measure exact search reach across small and large rotations

Fixed 2026-12-04T20:45:10Z before this follow-up's generation. Independently draw 12 natural packets per language from XVII–XXV and one separate disjoint 24-cell head per packet. Pair the original packet with a copy in which all bodies share that head and their tails stay fixed. For one independently drawn uniform four-set per packet, sweep every common increment 1–82 in both arms. Enumerate the same complete 195,160-key order as in the gate to compute the true key's rank, using a count of four-phase sums to avoid materializing each sorted menu. Compare exact quartet and increment calls, phase overlap, and ranks at thresholds 1, 16, 256, and 2,380. Compare with the independent lexicographic position and the reach fraction of an exchangeable uniform key order. All comparisons are descriptive over the paired source layouts.

Check the count algorithm on all short integer gain vectors in the declared toy menu and compare the true rank to a literal full-menu sort of the physical ciphertext on offsets 1, 2, 41 and 82 in all 48 arms. Also run the frozen selector on those 192 physical panels, independently verify every legal candidate and selection, and report how often the full search returned exact plaintext after the shortlist would have missed it. No result from this stress sweep changes the main ranking, the cutoffs, or the gate grade.

### Follow-up C — Preserve a legal key while scrambling matched tails

Fixed 2026-12-04T20:46:54Z before this follow-up's generation. The eight development shuffle and Euler nulls never reached scoring. Draw 24 new development plants per language with independent uniformly sampled keys and source windows as above, disjoint within each packet. Make one deliberately palette-legal histogram control and one deliberately palette-legal Euler control per plant using the known key to check proposals. Both retain W273's matching invariants. This tests the language decision after palette pruning stops being decisive. These finite proposal chains do not model independent uniformly sampled controls and carry no gate credit.

For the histogram arm, propose 4,096 random transpositions of distinct suffix positions per body. Keep each proposal that preserves legal ranks under the planted key and preserves the exact adjacent-repeat count. For the Euler arm, alternate a uniformly proposed pair of distinct interior suffix positions and a uniformly proposed three-index swap of successive subtrails with equal pivot ranks, with 4,096 total moves per body. Keep the two-cell moves only when both immediate neighbors match and the changed ranks remain legal. Keep subtrail swaps only when the three pivot ranks are equal and the changed interval decodes to the palette. Both kinds of move preserve the directed edge inventory and the suffix endpoints. Retain the terminal packet even if identical and report identities and the number of significant scrambles, defined here as at least 617 changed cells for histogram or 206 for Euler. Record all selections and score separations. Within each language and arm, read all nine bodies of the minimum, median-low and maximum nonzero-distance selected examples, breaking distance ties by ordinal. Judge those examples by the gate's literal reading rule and leave all other human readability labels open. Verify every terminal invariant, independent full candidate census and selected forward witness.

At 2026-12-04T20:50:41Z the invariant audit caught that adjacent unequal positions can share their immediate-neighbor pattern while swapping them changes the edge between them. The implementation now rejects adjacent two-cell Euler proposals. Restart the same development streams under the original edge-preservation requirement. The frozen gate does not use these proposal chains.

### Follow-up D — Count source windows that admit repeat-free ciphertext

Fixed 2026-12-04T20:48:39Z before constructing this follow-up. Every Follow-up A packet completed so far has a repeat forced within a first half. Test whether that is caused by unconditioned source sampling. For four uniformly sampled phase sets per language, enumerate legal windows of all nine lengths in every development rune for all 82 offsets. A transition excludes every offset if its two cells receive the same increment and the baseline ranks repeat. A transition getting unequal increments excludes at most one nonzero offset. Use range unions of forbidden offsets to count all legal starts across the complete source slice. For each of the 656 language/key settings find nine disjoint windows, using an exact earliest-end subset recurrence if a fixed-order greedy selection fails. A zero support claim requires complete enumeration and proof of no packing. Independently count every legal start by literal physical encoding for offsets 1, 2, 41 and 82 in all eight source charts, and replay every packing witness.

For those same 32 independently checked language/key settings, draw one repeat-free packet by uniform sampling over legal, currently disjoint starts, and match the original histogram and Euler controls. Use the already frozen selector and scoring. Verify every candidate census and every source, ciphertext and control invariant independently. Report full-text accuracy and reach numerically for plants, and read every selected control or inexact plant in full. An empty legal start set is recorded without replacement. This development stress tests conditional source support and selects no new gate cutoff.

### Follow-up E — Bound all plaintext differences and stress neighboring clock laws

Fixed 2026-12-04T20:51:12Z before this calculation or counter-hypothesis screen. Count the occurrences of every mutable phase in the fixed nine-body lengths by arithmetic and by a literal running clock. For two common-offset keys with the same offset, each phase in the symmetric difference contributes every one of its occurrences to the plaintext Hamming distance. For differing offsets, every phase in the union contributes. Exhaust all subset pairs to obtain independent exact lower bounds, then construct palette-legal synthetic witnesses that attain both bounds. Compare to the 20 characters allowed by the owner percentage condition. This is a property of the frozen framing and applies to any ciphertext with two legal witnesses.

On the 32 natural source packets from Follow-up A, test the nearest pairwise-distinct increment law. For every `k` in 1–79, assign `(k,k+1,k+2,k+3)` to four phases in all 24 orders. Run it on one seeded uniform phase set per source and on the four phases where direct FI-palette intersection admits the most shifts, ties by ascending phase. Count each of the 121,344 generated settings whose ciphertext has any legal common-offset replay and record the minimum possible edit distance from the generating source. Independently audit four prechosen centers (1, 2, 40 and 79), two endpoint permutations per center, in both arms of every source. For each language and arm, select the closest admitted ciphertext if any, ties by source ordinal, center and assignment. Independently verify the full candidate census, run the frozen selector and read every representative offer. The two phase-set arms test how sensitive the uniform distinct-increment misses are to closeness of the shifts or deliberately permissive phases.

### Follow-up F — Remove the shared head from ranking without changing decoding

Fixed 2026-12-04T20:53:33Z after Follow-up B, before new generation. Draw 24 new independent/shared-head pairs per language as in B, using a distinct namespace and fixed 24-cell head. For all 82 offsets on both arms, compare the frozen ordering with the same ranking after masking indices 0–23. Keep the original phase origin, exact positive-gain order and tie rule. The follow-up qualifies the masked ranking on these source arms if top-16 reach increases by at least 10 percentage points on shared-head packets and falls by at most 2 percentage points on independent packets, pooled over the fixed bilingual sample. Report the other B reach cutoffs descriptively, and language-specific reach separately. The complete decoder and fresh gate retain the frozen ordering and all their cells.

Independently verify both exact menu ranks on offsets 1 and 41 in both arms for every layout by sorting the full 195,160 settings from physical ciphertext. On the same panels, compare a direct enumeration of the palette-compatible mandatory and optional phases with the independent literal phase census, with one timing for each approach. This checks whether the ranking has a computational role after applying the hard palette constraints. Any disagreement blocks qualification. No fit on the actual Eyes.

### Follow-up G — Exhaust the legal Euler distance on a fixed sample

Fixed 2026-12-04T20:57:52Z after the English chain arm had completed, before any exact trail search. The key-conditioned Euler chain produced little movement in that arm. Use the first four C source packets in each language, regardless of chain outcome. For each of their 72 bodies, preserve the first 24 ranks, both suffix endpoints and the exact directed suffix edge multiset. With the generating clock supplied, count every distinct palette-legal suffix trail and certify the maximum Hamming distance from the original body. Count rank strings, collapsing repeated occurrences of the same directed edge in the state. Search with forward mixed-radix memoization and independently with backward layered dynamic programming using explicit edge tuples. Each direction has 10 process CPU seconds and 250,000 states per body. Exhaust all length-six words on three ranks with the fixed endpoint and palette controls in the script and compare both counts and maxima with literal permutations.

If every body completes and the two methods agree, add the body maxima to obtain the exact packet maximum under the known key. Verify each maximizing trail by literal invariants and exact forward re-encryption. A cap leaves its exact maximum UNKNOWN. Report whether any complete packet can reach the same 206-cell distance declared in C. Run the unchanged selector on the eight maximizers for complete packets and read the selected maximizer in full for the largest complete maximum in each language. The counts apply to fixed sources and exact supplied keys. Neither the finite chains nor these optimized stress nulls alter the owner gate.

### Follow-up G companion — Offer far Euler witnesses without claiming a maximum

Fixed 2026-12-04T21:04:47Z after the 402- and 369-cell feasible lower bounds on the first two G packets, before searching any companion packet. The caps leave exact maxima unknown. For the same eight source packets, seek one replayable large-edit Euler trail per body without requiring an exact count. Use a forward agenda that prefers a different next rank, breaks ties by ascending rank, and prunes a branch only if even changing every remaining mutable position would fail to improve the incumbent. Keep the original legal trail as the fallback. Allow 4 process CPU seconds and 100,000 visits per body. First require a whole-packet edit of at least 206 cells. Independently recount the original directed edge inventory, suffix endpoints and fixed head, and re-encrypt all candidate bodies under the supplied key. Apply the unchanged selector and read every offer from all eight packets in full. A passing witness certifies existence under the fixed key. A missed threshold or a cap gives only a measured lower bound.

### Follow-up H — Test whether legal far nulls can calibrate abstention

Fixed 2026-12-04T21:06:51Z before this diagnostic calibration or holdout. Use the six preselected C histogram representatives and every G companion control at or above 206 edits as calibration. Within each nominated language set a separate diagnostic cutoff one binary64 step above the highest complete legal candidate score in those inputs. An empty candidate pool for either nomination leaves the diagnostic calibration incomplete. Keep the frozen gate cutoffs unchanged.

Draw eight new packets per language from XVII–XXV with independent key and source streams. Keep windows disjoint across these draws and from every C/G calibration window in that language. On each make a C histogram control and a G companion Euler witness. Require the exact W273 matching invariants and count a control toward the main comparison only if it reaches at least 617 or 206 edits respectively. Apply both the frozen selector and the diagnostic cutoffs to the same full candidate censuses. A score-separation qualification needs at least 14/16 exact plant offers, at least 14/16 completed controls reaching the intended edit distance in each arm, and at least 90% abstention in each qualifying control arm. Independently verify the full candidate lists, recompute both decisions and replay every selected body. Read all selected controls and any inexact plant offers under the diagnostic cutoffs. This is a separate holdout for language-score separation. The four sealed owner-gate plants and their matched controls still use the original model and cutoffs.

## Results

### Fresh synthetic gate

| Opaque ticket | Source and held-out runes | Recovered offset and phases | Correct ranks | Distinct legal keys | Rotation rank |
|---|---|---|---:|---:|---:|
| P08 | English, XXVI–XXXVII | 60 at 4, 6, 8, 16 | 1,027/1,027 | 1 | 1 |
| P07 | English, XXXVIII–L | 1 at 2, 8, 10, 14 | 1,027/1,027 | 1 | 1 |
| P03 | Finnish, XXVI–XXXVII | 34 at 2, 7, 13, 15 | 1,027/1,027 | 1 | 1 |
| P11 | Finnish, XXXVIII–L | 42 at 7, 8, 10, 11 | 1,027/1,027 | 1 | 1 |

I read all 36 offered bodies before reveal. All four offers contained sustained coherent verse in two full bodies and a coherent continuation in a third. The frozen search selected all four original keys. The English keys were legal in both nominations and yielded the same text under both. The independent physical clocks reproduced 36/36 complete ciphertext bodies and 4,108/4,108 ranks. Each candidate class had one distinct plaintext, and no residual equivalence was needed.

All four histogram nulls and all four Euler nulls completed with zero legal candidates and zero offers. Histogram nulls changed 782–794 ranks and Euler nulls changed 731–752 ranks. Each retained its exact prefix and matched invariants. The planted key ranked first in all four full menus, and the W276 rotation shortlist recovered all four modified phases and the exact offset on each. Lexicographic key positions were 1,306, 79,831, 99,758 and 142,157. All settings were accounted for on every packet. The result meets the owner gate with 4/4 qualifying plants and 8/8 complete, unreadable matched nulls. [Full gate and rotation receipts](../../results/work/W297/evaluation.json)

### Development and outside-model controls

The four calibration plants recovered the complete 1,027-rank text and exact generating key. Each true key was first in the rotation order and unique across the two language nominations. All eight calibration nulls had empty complete candidate lists, so both language cutoffs are unset. The independent enumeration checked all four development positives, 13,634 toy censuses, and the full candidate lists and exact replay on all 28 development tickets. The completed calibration used 36.728 CPU seconds.

All eight uniform distinct-increment controls had empty legal censuses. Six of eight exact folds had an empty census. The other two, both English sources, each admitted one FI-palette sparse-clock replay at offset 1. Their displayed texts retained 915 and 913 of 1,027 characters. Both retained recognizable English fragments and repeatedly broke words or spaces across all nine bodies. I read all 54 offered bodies from the four plants and two fold alternatives. Only the four plants met the two-complete-bodies and third-continuation rule. [Development candidates](../../results/work/W297/development.json) · [Reading decisions](../../results/work/W297/development_review.json)

### A — Exact ambiguity across the generating menu

Across 6,245,120 generating settings, 6,221,585 had a unique plaintext. The other 23,535 included 4,198 with alternatives at the same four phases only and 19,337 with at least one alternative moving a phase. The most ambiguous setting admitted 21 keys. Ambiguity occurred on 7,441 settings from English sources and 16,094 from Finnish sources. The independent subset bitsets reproduced the count for every setting. Direct witnesses checked 10,496 encrypted packets and 38 alternate plaintexts, with a largest observed difference of 115 characters.

Every unconditioned packet had an adjacent repeat forced in a first half. The counts ranged from 4 to 18 per packet, totaling 363 immutable repeats across 32 packets. The sweep used 148.208 CPU seconds. [Exact count and witness receipt](../../results/work/W297/ambiguity.json)

### B — Exact-stage reach under copied heads

| Source arm | Keys | Exact offset | Rank 1 | Top 16 | Top 256 | Top 2,380 | Worst rank |
|---|---:|---:|---:|---:|---:|---:|---:|
| Independent | 1,968 | 1,968 | 1,918 | 1,966 | 1,968 | 1,968 | 95 |
| Shared 24-cell head | 1,968 | 1,621 | 1,379 | 1,660 | 1,862 | 1,963 | 4,323 |

The fixed lexicographic order reached 0, 0, 2 and 24 at the same cutoffs in each arm. The exchangeable uniform baseline reaches each fraction `k/195160` at rank limit `k`. All 192 independently checked packets recovered the exact full text. In 26 shared-head cases the full search recovered it after a top-16 cutoff would have missed the planted key. The 192 physical checks and 4,425 small count comparisons agreed. This sweep used 235.058 CPU seconds. [Rotation reach and independent replays](../../results/work/W297/reach.json)

### C — Key-conditioned matched shuffles

| Arm and source | Changed ranks | Median | Large scrambles | Offers | Readable reviewed examples |
|---|---:|---:|---:|---:|---:|
| Histogram, English | 728–756 | 744 | 24/24 | 24/24 | 0/3 |
| Histogram, Finnish | 743–767 | 757 | 24/24 | 24/24 | 0/3 |
| Euler, English | 0–12 | 6 | 0/24 | 24/24 | 3/3 |
| Euler, Finnish | 0–78 | 6 | 0/24 | 24/24 | 3/3 |

Both conditioned laws brought all 96 packets through the palette filter and the selector always chose the generating key. The histogram edits reduced the generating-language trigram score by 1.349–1.857 nats per trigram. Three nonidentity Euler edits increased that score. The six reviewed histogram offers carried fragments of their protected heads followed by incoherent tails. The six reviewed Euler offers retained coherent verse across multiple bodies. One Euler terminal packet in each language was identical to its parent, and neither identity was included in the manual sample. Accepted Euler moves included 228 two-cell swaps and one subtrail swap. The independently audited run used 144.875 CPU seconds. [Matched shuffle receipt](../../results/work/W297/legal_controls.json) · [Reading decisions](../../results/work/W297/legal_control_reading.json)

### D — Repeat-free source support

All 656 tested language/key settings admitted nine disjoint repeat-free windows. The number of individual legal starts ranged from 4,288 to 29,311 per English key and body length, and 8,450 to 32,790 in Finnish. The independent physical scan reproduced the entire per-rune start lists at all 32 predeclared settings. All packing witnesses replayed without adjacent repeats.

The frozen selector recovered 32/32 exact texts in the new repeat-free samples. All 64 matched nulls had empty complete candidate lists. The worst true key was 197th in the rotation order. Every offer was an exact plant, so the prescribed review of controls and inexact offers had an empty list. The total script cost was 389.707 CPU seconds. [Support counts, packings and replay](../../results/work/W297/repeat_free.json)

### E — Plaintext separation and close distinct increments

The 17 mutable phases occur 26–29 times each. Different keys with the same offset differ in at least two phase memberships and therefore at least 53 characters. Keys using different offsets differ throughout their active phase union and therefore at least 107 characters. Both lower bounds were attained with palette-legal exact witnesses. Exhaustive comparison covered 2,831,010 same-offset pairs of subsets and 2,833,390 subset pairs allowing identical sets for different offsets. With only 20 permitted errors at 98%, the owner's rule requires exact text for every W297 case, even if several keys are legal.

| Source | Four-phase rule | Settings with a common-offset replay |
|---|---|---:|
| English | Uniform sites | 158/30,336 |
| English | Permissive sites | 7,821/30,336 |
| Finnish | Uniform sites | 0/30,336 |
| Finnish | Permissive sites | 790/30,336 |

The three representative common-offset offers re-encrypted exactly and differed from the generators' text in 82, 86 and 83 characters. I read all 27 bodies. Recurring broken words kept all three offers below the full-text rule. The 512 direct census checks agreed with the phase counts, and the complete follow-up used 28.963 CPU seconds. [Distance certificate and distinct-shift replay](../../results/work/W297/distance.json) · [Reading decisions](../../results/work/W297/distinct_close_reading.json)

### F — Masked ranking and direct enumeration

| Source arm | Rank 1, full → masked | Top 16 | Top 256 | Top 2,380 |
|---|---:|---:|---:|---:|
| Independent | 3,810 → 3,587 | 3,929 → 3,884 | 3,935 → 3,931 | 3,936 → 3,935 |
| Shared head | 2,749 → 3,587 | 3,337 → 3,884 | 3,743 → 3,931 | 3,926 → 3,935 |

Each arm had 3,936 trials. Masking improved shared-head top-16 reach by 13.90 percentage points and reduced independent top-16 reach by 1.14 points, meeting both rules. The two masked results agree because their paired input tails are identical. The full-menu sorts on 192 physical panels reproduced both ranks. Across those panels, direct enumeration from mandatory and optional phase constraints took 0.643 CPU seconds versus 118.618 for the full rotation sort and palette scan, with identical legal key sets in both nominations. The direct calculation already locates all complete candidates under this narrow printed baseline. The entire F comparison used 291.440 CPU seconds. [Masked reach and candidate-census timing](../../results/work/W297/masked_reach.json)

### G — Exact Euler distance and feasible far witnesses

| Packet | Exact search lower–upper bound | Bodies certified / 9 | Companion witness edits | Companion readable |
|---|---:|---:|---:|---|
| EN-01 | 402–603 | 7 | 361 | Yes |
| EN-02 | 369–479 | 8 | 466 | No |
| EN-03 | 211–511 | 6 | 99 | Yes |
| EN-04 | 187–666 | 4 | 187 | Yes |
| FI-01 | 127–697 | 3 | 213 | Yes |
| FI-02 | 114–760 | 2 | 237 | Yes |
| FI-03 | 122–779 | 1 | 0 | Yes, identity |
| FI-04 | 327–718 | 5 | 327 | Yes |

Forward and backward counts agreed on the 36 bodies certified by both methods and all 1,458 exhaustive tiny controls. State caps left all eight whole-packet maxima unknown. The exact route still proved feasibility above 206 edits in four packets. The companion route found five witnesses above that threshold, with exact matching invariants and calls in both languages. Four of those five retained enough coherent complete bodies to pass the reading rule. The 466-edit English offer retained a coherent first body and partial passages elsewhere. The exact search used 195.941 CPU seconds and the companion used 45.199 CPU seconds. [Exact bounds](../../results/work/W297/euler_exact.json) · [Feasible witnesses](../../results/work/W297/euler_witness.json) · [Reading decisions](../../results/work/W297/euler_witness_reading.json)

### H — Score cutoffs on legal controls

The separate cutoffs retained 16/16 exact plants and abstained on 16/16 legal histogram controls. All 16 Euler controls still received offers. Twelve met the 206-cell distance rule and all twelve passed the score cutoff. I read all 144 offered control bodies. Eight offers met the full-text rule, including four of the twelve far controls. Some other offers retained only a coherent body or brief passages. The diagnostic failed its predeclared Euler coverage and abstention requirements. The holdout used 111.382 CPU seconds. [Diagnostic cutoffs](../../results/work/W297/scored_controls_cutoff.json) · [Holdout receipt](../../results/work/W297/scored_controls.json) · [Reading decisions](../../results/work/W297/scored_controls_reading.json)

## Limits

The calibration and holdout use normalized verse from two editions of the Kalevala, a supplied ordered mod-83 rank chart, a known baseline, a common zero reset, the two fixed palettes and a single shared nonzero offset. The lower-bound stress controls measure the declared sampling or search budget. A capped maximum remains unknown. The results leave wider clock laws, other alphabets, other source and null laws, and the Eye plaintext open.

At body cell zero the frozen shift is zero for every menu key, so the first ciphertext rank must lie in the nominated palette. W004 reports rank 66 at the canonical Eye body head. That published value is outside both frozen palettes. A framing that treats 66 as a separate clear indicator would change the arithmetic body lengths and needs its own synthetic qualification. Neither Eye corpus file was opened. The synthetic pass ended the fixed-menu work. [Documented frame and rank convention](WORK_W004.md)

## Next

Test a separately frozen indicator-external framing, with 1,018 arithmetic positions and the short-period clock reset after the indicator. Match both the repeat-free source and the protected-head null controls in the new synthetic gate. Estimated cost 60–80 minutes.

WORK_SUMMARY id=W297 verdict=TOOL readable=no gate=passed eye_data=no minutes=42
