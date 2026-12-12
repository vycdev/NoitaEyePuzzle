# W523 — Drive a moving alphabet with the Wizard Physics controls (Codex worker, GPT-6, 2026-12-12T08:44:15Z–2026-12-12T09:06:39Z UTC)

## Result

None of the four WASD rules or five controls produced coherent Finnish or English across panels.
The longest run of letters and spaces was 12, matched or exceeded by 75 of 99 shuffled packets.
All nine outputs differed and re-encrypted exactly. All 24 instruction orders require some lowercase under W004 with a common reset, even if the initial card order changes.
The literal trial fails. Mixed-case text under other decks remains open.

## Test as fixed before running

Fixed 2026-12-12T08:45:26Z.
Use [queue](IDEA_QUEUE.md) E/K/N/L. Cross-check messages.json physical rows via corpus.triangles against trigrams.csv digits and values in natural panel order. Preserve raw c0 and body 66, operate only on the remaining payload. Use the ascending body chart and [W004](WORK_W004.md) zero-based ranks A–Z ÅÄÖ space then unused printable ASCII by code point to size 83. Reset deck and phase per panel. Stable unique WIZARDPHYSICS followed by unused ascending ranks gives the card list. W left one, A swap top two, S right one, D reverse, all before emitting the card at plaintext rank. In order, WASD then DSAW, each cyclic one operation per character then full word per character, each with then without moving the emitted card to front. Last control is no operations except move-to-front. Compare all nine for exact output and action aliases.

Before Eye decoding round-trip the first 240 uppercase letters/spaces of verse starting “In primeval times” and “Mieleni minun” in the queue K books (replace nonletters with spaces and collapse), plus all 83 ranks. Check list and inverse-position implementations in both directions. Following [W326](WORK_W326.md), change each Eye payload cell separately by first positive modular increment avoiding adjacent repeats, chart held fixed. Require first difference there and both routes agreeing through the suffix. Independently re-encode every raw stream.

Use 99 N packets. Python Random seeded per packet by SHA256 W523|N|case as big-endian integer, cases 0–98, natural panel order, fresh payload permutation until no doubles including the 66 seam. Compare longest contiguous letters (including lowercase) or spaces within a single panel over all nine settings, inclusive plus-one tail, ties first packet then first menu setting then panel. Read all distinct Eye outputs and the strongest null setting across nine panels. Require coherent EN or FI clauses on two panels plus supporting continuation on a third under one setting, exact replay and no comparably readable null. Score alone cannot qualify. Complete miss is NOTHING, failed checks UNCLEAR. No fitting.

Targeted searches of notes/IDEAS.md and data/research-map.json for WASD, Wizard Physics and move-to-front found no exact schedule trial. The October 11 LUMIKKI direct83 entry and the 56-rank bound concern ordinary move-to-front, A75 uses ciphertext as positions. Here the control without instructions overlaps the ordinary update, while the other eight apply clocked permutations before reading.

### Follow-up 1 — Can a different initial deck rescue the controls?
Fixed 2026-12-12T08:47:17Z.
After the nine literal misses, test the exact capacity obstruction for **every** ordering of the four distinct instructions (24), one per cell or block, with or without feedback, plus bare MTF. No fitted key or further literal decode. For each of 97 schedules use only prefix distinct counts. At each clock mark the initial slots feeding ranks below k in the no-feedback permutation. Even with MTF confined to those k ranks their cumulative union bounds distinct emitted cards. Require enough slots at each prefix separately per panel and cumulatively across reset panels. Report smallest k passing these necessary counts, especially k=30 (uppercase plus space) and k=45. Verify by a separate forward path for every initial slot, compare action equivalence by induced position permutations, and exhaust tiny four-card realizability of the single-panel maximum through length five. Check full-size greedy positive controls. A deficit proves impossibility only for that rank ceiling and reset assumption. Passing leaves feasibility open.

### Follow-up 2 — Shared opening null
Fixed 2026-12-12T08:47:17Z.
Repeat only the primary nine-way maximum as a sensitivity check on 99 N shuffles fixing the first 24 body cells (23 payload), tag prefix24. Independently rescore both sets using a running counter and a third route tracking physical order via circular head and orientation. Check packet maxima, selected text and no-doubles/histograms. Read the new strongest null. This cannot promote a score without L.

The initial tiny check stopped before the capacity script read the Eyes on WADS cyclic with feedback, k=2, four cards. At length four the union is four but the exact maximum is three. Equality was too strong. Keep the predeclared necessary deficit rule, check greedy ≤ exhaustive ≤ bound, and count strict inequalities. This does not turn capacity passes into feasibility.

### Follow-up 3 — How many exceptions, and does alphabet order matter?
Fixed 2026-12-12T08:49:36Z.
For the same 97 declarations relax the initial ordering completely. With feedback, propagate the possible positions of each returning card from its last promotion to the front. Each intervening other promotion moves it by zero or one depending on which side was read. Retain every possible trajectory, with no guesses about keys. Count returns forced outside ranks 0–29 and outside all literal letters plus space (0–29 and 68–82). Also compute a lower bound on the number of ranks required in *any* ordering by greedily packing disjoint return domains in increasing maximum, size, then panel/time order. Without feedback, group clocks by identical cumulative positional permutation. Each distinct label in a group requires its own plaintext rank. Sum the counts left over after granting the 30 or 45 most frequent signs in each group separately. Take the largest group support for an arbitrary alphabet bound. Check common versus independent starting decks. No cross-panel dependencies for feedback. Report exact necessary lower bounds only, without a readability threshold or a fit. Verify by inverse-time reachability for returns, single-slot tracing for groups, actual supplied-key ranks, all four-card starts and short paths, and synthetic K. A lower bound above 30 excludes any 30-rank alphabet in that case. Smaller bounds are inconclusive.

### Follow-up 4 — First appearances across resets
Fixed 2026-12-12T08:52:13Z.
For a common initial deck, each starting slot has to supply one label and vice versa. Before a label first occurs, a different promotion leaves its position unchanged or raises it by one (respect the boundaries). Compute a relaxed cost matrix counting inevitable non-palette first emissions for each starting slot and label, summed across panels. Add the separate forced-return count. Without feedback apply the same matrix to all occurrences. For 0–29 and 0–29 plus 68–82, sum row minima then residual column minima and reverse this order, taking the larger certified lower bound. No matching, key selection or decode. Cross-check all domains by backward preimages and all certificates against K plants and the nine supplied settings. On tiny decks check against direct permutation enumeration. A positive cost rules out strict palette membership only. A zero is unresolved.

### Follow-up 5 — Punctuated verse and reset-independent diversity
Fixed 2026-12-12T08:54:43Z.
For all 97 declarations test whether punctuation can rescue uppercase K. Use the entire first rune of each K book, 1-based inclusive EN lines 1242–1511 and FI 98–443. Collapse whitespace, uppercase, straighten curly quotes and retain all other punctuation. Pool the resulting character sets with the full first 30 ranks. Repeat Follow-up 4 for this palette and separately for every W004 rank below lowercase a. Check forced nonmembers against supplied plants. A positive bound rules out the stated strict alphabet. Separately take every overlapping 118-character window in each normalized rune. Encode from identity, since arbitrary relabeling preserves equality. Count windows with no adjacent repeat, at least W4's 68 distinct cards, both conditions, and exact W4 equality pattern. Verify maxima and any equality witness by a different implementation and independently verify the adjacency tally via the previous emitted card's position. Use a positive synthetic 68-distinct no-double control and verify W4 supplied-key rank round trips. These are exhaustive descriptive counts on two texts, no distributional inference or further Eye reading selection. Failure at the diversity threshold rules out all those windows even with arbitrary initial decks.

### Follow-up 6 — Resolve loose bounds using no doubles and slot counts
Fixed 2026-12-12T08:56:31Z.
Three feedback orders survived the punctuated palette bound and three more nonfeedback orders survived ranks 0–67. For the feedback survivors propagate a returning card as before, now allowing only the declared palette for intervening emissions and deleting the known rank that repeats the previous card after each pre-operation. Count disjoint intervals with impossible returns by earliest end within each panel, charging at least one exception per interval. Verify every rejection by explicit forward choices and independent backward preimages, check real supplied-deck ranks only on synthetic texts, and check short tiny decks exhaustively. For nonfeedback survivors use only Hall deficiencies on rank 0–67 support, testing sets of labels whose allowed starting slots are contained in a single observed domain or pairwise union, plus transposed sets. Verify any deficiency by replay of cumulative paths. No matching or key recovery. A violation closes that exact palette, absence stays UNKNOWN.

For schedule aliases compare all 97 by full step maps over four clocks plus the feedback flag. Verify each distinct pair admits at least one distinguishing ciphertext up through four cells, no adjacent doubles and first card different from 66. Disagreement proves nonidentity. Equal maps and update prove equality for any deck. Check witnesses with both original routes.

### Follow-up 7 — Joint returns for the last order
Fixed 2026-12-12T08:58:26Z.
WADS block with feedback alone survives both relaxed upper-case palettes. Check joint returns within every payload. Monitor the positions of previously emitted cards until their next use. Unmonitored cards may occupy any remaining rank, even if inconsistent with earlier history. Start empty. At each step transform known positions, require a known return at its own allowed rank or allow any unoccupied permitted rank for another card. Delete rank one after the first cell to forbid a double. Promote the read card, merge identical projected states. Scan fixed windows length 12, 20, 32, 48, 64 and full panel with unit stride (shorter lengths first), dropping cards without future uses in the window. Stop per palette at first contradiction, shorten to an inclusion-minimal interval by end trims and test every independent contiguous subwindow of that interval. Cap 20,000 distinct states per layer and 120 seconds per palette, UNKNOWN on exhaustion. No starting key variables, selection or reconstruction. Verify contradictions by an independent wildcard list, and test the relaxation with tiny complete starts and synthetic no-double controls. A contradiction excludes all start decks for that palette. A pass has no recovery interpretation.

The first joint run failed a minimality assertion. Truncating at the first empty layer lost later returns that determined which cards were monitored. The corrected version checks every trim before accepting it, including earlier empty layers with the full lookahead. Both routes must agree on every subwindow.

### Follow-up 8 — Required ranks and repeatability of local contradictions
Fixed 2026-12-12T08:59:36Z.
Use the demonstrated joint projection on all 49 feedback declarations, generalized to clock phase. Monitor every repeated label within each 12-cell window, including its initial occurrence. Allow an arbitrary deck at each window, require no adjacent doubles internally. Test the first 68 ranks, all 45 literal letters/spaces, and omission of each single rank from the full alphabet. For each panel and palette greedily pack disjoint rejected windows in order. Count distinct indispensable ranks and whether any violations persist on panels 4–9. Verify all reported rejected windows with a second implementation, all palettes with legal synthetic supplied-key inputs and tiny controls. For no feedback use shared-reset label domains under each single omission. Check empty supports, repeated identical domains, and Hall subsets contained in each single observed domain in both directions. Count proved indispensable ranks only. No assignment or new plaintext trial. These are deterministic necessary conditions, not significance tests. A zero is inconclusive.

### Follow-up 9 — Is the short mixed-case test informative?
Fixed 2026-12-12T09:02:08Z.
For each feedback declaration and all phases, find the longest horizon up to 45 where every returning card under arbitrary legal intervening promotions must still be in the 45 letters/space ranks. Verify by independent cumulative list transitions. Through this horizon every string has a possible fresh ordering by assigning first reads to unused allowed slots. Check whether 12 lies within it. Then test the full panel signals without fitting, retaining only projected returns. First seek an uninformative-test certificate by the following stronger constructive bound on domains. Try restricting first reads to the first 30 ranks in the abstract model, allowing all 45 on returns. Otherwise run the generalized projection for 24, 36 and 48 cells (nonoverlapping tiles plus final anchored tile) on the nine panels. For each schedule use at most 10,000 states per layer and 5 seconds for the projected scan, first contradiction suffices, verify with an independent route. Test only the 45-rank alphabet. A relaxed survival or cap stays UNKNOWN. No witness deck, fitted parameter or plaintext is sought.

### Follow-up 10 — Check capped projections without enumerating states
Fixed 2026-12-12T09:03:16Z.
For every tiled interval of Follow-up 9, including caps, run a deterministic sufficient check for survival of the relaxation. Maintain only positions with future returns in the interval. Use the shallowest free letter/space position for an untracked emission, excluding the previous card, and require a tracked emission at its own position. Independently replay this abstract policy with a wildcard list. No key, initial slot assignment, decoded text, settings selection or witness search. A pass proves the relaxed automaton nonempty even for a capped interval. Failure has no exclusion meaning. Preserve prior caps. No widening beyond these intervals.

## What was run

Run from the root with Python 3.9.6 and the installed Clang compiler. The experiment used at most two heavy processes. Each successful script writes the corresponding JSON in [results/work/W523](../../results/work/W523/). [Generated file sizes and hashes](../../results/work/W523/generated.json) cover the reading transcript and local executable. Executable bytes can vary by build. The compiler launcher reported a blocked external xcrun cache write but built and ran the local binary successfully.

```sh
export TMPDIR="$PWD/generated/work_W523" CLANG_MODULE_CACHE_PATH="$PWD/generated/work_W523/cache"
mkdir -p "$TMPDIR" results/work/W523
clang++ -O3 -std=c++17 scripts/work/W523/windows.cpp -o generated/work_W523/windows
for task in trial review capacity returns first windows refine joint required horizon policy
do
  python3 -B "scripts/work/W523/$task.py" || break
done
```

All paths below refer to [scripts/work/W523](../../scripts/work/W523/). The initial successful trial and circular review took 29.08 and 23.90 seconds. Capacity, returns, first, windows, refine, joint, required and policy took 14.18, 73.41, 79.75, 37.10, 52.16, 1.07, 34.03 and 2.79 seconds respectively. These are elapsed script times, excluding compilation, earlier failed checks and write-up.

## Results

### Fixed literal trial

The carrier check found the ascending body chart equal to 0–82. The nine c0 values were 50, 80, 36, 76, 63, 34, 27, 77, 33. All were followed by 66. The 1,018 payload cells had panel lengths 97, 101, 116, 100, 135, 122, 117, 118, 112. The deck starts WIZARDPHYSC. List operations and simultaneous inverse-position translations agreed on 27 positive round trips, all 81 Eye streams and 8,019 primary null streams. Every one of 9,162 legal single-cell mutations changed the character at that position with no earlier change. The following table uses zero-based trial IDs. “Later” counts mutations affecting at least one later output. The last three columns are lower bounds on exceptions for **any common starting deck**, described below.

| ID | Before read | Move to front | Longest run | Later | Outside first 30 | Outside verse alphabet | Lowercase |
|---:|---|---|---:|---:|---:|---:|---:|
|0|WASD cyclic|yes|10|924|38|38|38|
|1|WASD cyclic|no|12|0|397|28|3|
|2|WASD block|yes|10|933|249|161|122|
|3|WASD block|no|8|0|412|56|15|
|4|DSAW cyclic|yes|10|923|18|18|18|
|5|DSAW cyclic|no|8|0|229|57|14|
|6|DSAW block|yes|10|931|269|184|138|
|7|DSAW block|no|8|0|77|57|16|
|8|none|yes|10|923|106|44|30|

I read all 81 Eye lines in generated/work_W523/read.txt. All nine packets differ. None contains the required clauses. E3 in arm 1 gave the longest run, `ÅSNnlGWWSdPJ`. In the first null, 75/99 maxima reached 12 (inclusive plus-one .76, range 10–21, median 13). Its strongest packet, case 5 arm 5, reached `jibUlMiÅSfkdmXbeAOCIo` on E3. Fixing the first 24 body cells gave 77/99 (.78, range 10–19, median 13), strongest case 15 arm 6 with `QB PRBDKLYZRTÅOHJ H` on E3. I read all nine lines of each winner. Neither was coherent. The circular replay reproduced each Eye character and all primary null arm maxima. The two tails are descriptive checks of one literal decision, with no significance claim.

### Aliases and capacity

None of the nine schedules are aliases. In the expanded menu, 97 declarations give 73 distinct actions. The only equalities are between block words within the following sets at the same feedback choice.

- WSAD, AWSD, ASWD, ADWS, ADSW, SWAD
- WSDA, SWDA, DWSA, DAWS, DASW, DSWA
- WDSA, AWDS
- SAWD, DSAW

Equal position maps at every phase plus the same promotion rule give identical runs by induction. All 2,628 pairs of representatives had distinguishing inputs checked both ways, 2,352 at length one, 252 at length two and 24 at length three. Arms 3 and 7 share a run-length profile but differ in text.

For a rank ceiling k, express every step in the coordinates of the initial deck by undoing just the scheduled operations. Each promotion below k then permutes only the slots currently feeding the top k. Nothing outside their cumulative union can enter the observed set. This holds for every panel sharing the reset and separately for each arbitrary start. With k=30, cyclic WASD can reach only 62 slots by prefix length 26 across panels, which already require 66. Block WASD can reach 60 by length 25, which requires 61. W4 alone uses 68 signs. Across the 96 moving schedules the smallest k clearing all shared-prefix counts ranges from 41 to 83, or 33 to 35 if each panel gets its own order. Bare promotion needs 83 or 68. All 1,940 tiny prefix checks satisfied the inequalities. There were 27 strict upper bounds and 33 greedy shortfalls. The full-size greedy checks cover 97 × 83 combinations.

### Independent bounds on arbitrary starting orders

After promotion a card sits at zero. Each intervening other read either leaves its transformed position alone or increases it by one, without crossing the deck boundary. Propagating both choices gives a superset of possible return ranks. A wholly forbidden domain forces an exception. With no promotion, clocks with identical cumulative permutations must assign different labels different plaintext ranks. This alone needs 44–83 distinct ranks across the 48 no-feedback declarations under common reset, regardless of plaintext alphabet order. The feedback disjoint-domain bound was only 1–5. The return checks covered 301,056 tiny cases.

For each possible initial slot and label, count first appearances necessarily outside the palette by forward and backward propagation. Without feedback count every appearance. Any reset deck would pay the sum on one entry per row and column. Subtract each row minimum then each remaining column minimum. Their sum lower-bounds that payment since the residuals are nonnegative. Also do columns first and keep the larger bound. Add forced returns for feedback since they concern disjoint events. This gives the last three columns above, with 47,142 tiny checks. Bounds for different palettes need not be tight or ordered. Even allowing all 45 letter/space ranks, every no-feedback declaration forces at least 45 nonmembers by this method.

The verse alphabet adds exclamation, double and single quotes, comma, hyphen, period, colon, semicolon and question mark to the first 30. The two normalized runes have 8,653 and 8,025 characters, giving 8,536 and 7,908 windows per declaration, 1,595,068 trials including aliases. There were 494,469 EN and 528,192 FI windows without adjacent doubles. None reached W4's 68 signs. Maxima were 62 and 63 respectively, also attainable without doubles. All 97 synthetic 68-sign controls and nine fixed W4 positive replays passed. The adjacency check propagated only the previous card and the peak checks used inverse positions.

### Closing the remaining upper-case cases

The first-appearance and return bounds alone eliminated 94/97 for the verse alphabet and 91/97 even allowing every rank below lowercase a. The three extra no-feedback survivors for the latter failed Hall's necessary condition. ASWD, SWAD and SAWD cyclic had deficits 27, 25 and 26 respectively. More labels require slots in a set than there are slots, or equivalently on the transposed relation. No assignment was chosen.

After a promotion the next read cannot be the transformed slot zero, since there are no adjacent doubles. With this restriction, WDSA and AWDS block each force 54 disjoint violations in either palette. The restricted tests passed 15,552 tiny checks. For WADS block, the W1 payload interval [38,49) is enough under either palette, even with a free deck at its start.

```
47 44 48 42 19 48 13 47 19 49 44
```

Keep a card's position only between observed uses. For an untracked read, any unoccupied permitted position may be used. This gives the relaxation extra freedom. The number of projected states including the initial layer was 1, 1, 2, 3, 4, 4, 1, 1, 0. The final three cells determine which earlier cards must be retained. The wildcard list also found no path and agreed on every subwindow. Every proper contiguous subwindow passed this relaxation. Both searches reached the witness at window 124, peak nine states, with 6,289 controls. Thus **every one of the 97 declarations requires at least one lowercase rank under a common reset**. This follows from W004's specific ordering.

### What the short windows can and cannot force

The single-rank omission tests certified 0–7 individually indispensable ranks with feedback and 1–83 without. In cyclic WASD with promotion, ranks 0 and 79–82 are necessary. In full WASD with promotion, ranks 0 and 80 are necessary. Every one of the 48 moving feedback declarations had at least one 12-cell local obstruction to using only ranks below 68. For 47 of them there is such an obstruction within panels 4–9 as well. This is a repeatability check on exposed data. The cyclic and block WASD scans packed 47 and 36 disjoint rejecting intervals respectively. Bare promotion had none. The 45-letter/space test had no local rejection. The omission and window checks used 48,412 tiny and synthetic comparisons. All expanded aliases had identical numerical certificates in the returns, first, windows and required receipts.

The absence of short mixed-case rejections is explained mechanically. A promoted card starts at zero. Track all ranks it can reach when each intervening promotion is of another card. Until even one possible return reaches a nonletter/nonspace rank, all repeats are admissible. For a first use there is still an unassigned card at some allowed position whenever fewer than 45 cards have been used. Assigning its identity at that point is consistent with the earlier reads because earlier operations moved that card without reading it. This proves existence for a *single* short string with its own arbitrary initial order. The guaranteed lengths across all phases ranged from 25 to 33, including 27 for cyclic WASD and 29 for block WASD. Restricting fresh reads to the first 30 gives the same guarantee truncated at 30. The rank displacement bound still permits both directions at interior ranks because a returning read could use either extreme.

The longer enumerator (174.35 seconds) finished 4,384 intervals, covering all tiles for 17 declarations and hitting time or state caps on 32. The capped computations remain UNKNOWN. The independent sufficient check finished all 5,243 tiles in 2.79 seconds, with matching sparse and wildcard traces of success on every tile. Thus the relaxation admits a path on every tested tile even where enumeration capped. The policy forgets cards after their last monitored use and can reuse such slots as wildcards. It cannot certify a real deck, let alone one common to different tiles.

After moving the transcript to generated storage I reran trial and review in 28.40 and 29.22 seconds. All numerical fields except runtime reproduced exactly, as did the transcript digest. Compact results total 160,250 bytes.

## Limits

The negative reading applies to the nine literal settings only. The wider bounds depend on reset phase, the exact four operations, the stated rank sets and, where specified, a common starting order. Lowercase being necessary does not rule out mixed-case language. Verse counts concern two fixed runes. Common-deck mixed-case feasibility with feedback remains UNKNOWN. No unknown Eye key was fitted and there is no gate credit.

I stopped short of the hour because the specified literal menu, all permutations of its four distinct operations, their aliases and the two independent null checks are complete. The last sufficient check settled every capped tile's relaxed survival. More enumeration of those states cannot reject a tile. A different rank chart, extra controls or inferring an initial deck would change the question.

## Next

No further literal trial proposed without new evidence for a different control rule.

WORK_SUMMARY id=W523 verdict=NOTHING readable=no gate=none eye_data=yes minutes=22
