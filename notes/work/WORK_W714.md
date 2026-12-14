# W714 — Can two shuffled moves carry both verse openings? (Codex worker, GPT-6, 2026-12-14 10:43:23–11:41:40 UTC)

## Result

Neither Kalevala book supplied two excerpts that fit both openings with the two shuffled moves and one shared letter table.
E1 stops at 21 of 24 characters. E4 reaches 20 in 38 setting/offset combinations, a count often reached by shuffled decks.
One shared table can carry at most 13 characters on both sides in English and 12 in Finnish.
At the original word starts, matching both openings would require at least five character edits in total, including at least three on one side.
This rules out these excerpts under these settings. It supplies no reading or general exclusion of moving decks.

## Test as fixed before running

Tier 1, W714 only. This is a feasibility test on supplied source passages in known openings. It returns counts, never an Eye key or an extrapolation. No fitted recovery or gate. W714 uses only this note, `scripts/work/W714/`, `results/work/W714/` and temporary `generated/work_W714/`. The data allowlist is the two derived inputs, W671 receipt and two local books named below.

The targeted IDEAS and research-map searches (two-class deck, held card, two movers, Kalevala cribs, W675/W696 and the singleton state) turned up the synthetic two-region study in [Two Class Deck](../TWO_CLASS_DECK_20261029.md), Separator practice and other crib tests. [W675](WORK_W675.md) tested assigned actions/readers and relaxed walks. [W696](WORK_W696.md) used supplied readers and seeded cuts. [W679](WORK_W679.md) motivates common resets. No exact duplicate found. Here **both** the injective nonzero reader and one of two shared tail permutations are arbitrary per supplied letter and must persist across resets.

- Batch 39 takes precedence over queue defaults. Check all nine raw arrays in data/derived/messages.json in natural E1 W1 E2 W2 E3 W3 E4 W4 E5 order against independently reconstructed base-five digits in data/derived/trigrams.csv. Check the known c0 deal, common c1,c2 = 66,5, and the 24/20 body prefixes of the two triples. This uses already exposed information. Preserve all pre-frame fields literally. Test E1 and E4 only.
- Rebuild results/work/W671/deck.json from identity, advance s = 16807s mod 2147483647 from 234899046 before each R(n) = floor(((n−1)s + 1073741823)/2147483647). Swap i with R(i+1) descending from 82. B is D9 (9 draws, 1465118639) or D (82 draws, 278659395), also D after a singleton draw (1914101305). From each stop shuffle two **fresh** ordered lists 1..82 successively with 81 draws each. Supply both as gathers or both as scatters, with zero fixed. Follow W675 hold/legal and screen conventions. At each panel reset to B at c1 or B with card 5 swapped to slot zero at c3. Emission at r>0 precedes the swap of r with zero, then the letter's chosen tail move. Gather means new[j] = swapped[q[j]]. Zero is never a reader. Check duplicate settings modulo exchanging the two moves.
- Normalize data/reference_texts/kalevala_english_pg5186.txt and kalevala_finnish_pg7000.txt in that directory by NFC uppercase, A–Z (also ÅÄÖ for FI), collapse each other run to one space and trim. Space is a letter. Every first letter or letter following a space with 64 available characters is eligible. Screen lengths 24 at E1 and 20 at E4 within each book, permitting equal offsets, then 40 and 64 on **both** at the same offsets. Do not concatenate panels. This gives 3 stops × 2 orientations × 2 frames × 2 books = 24 cells. Count starts including duplicated passages. Report full-book support separately as exploratory.
- At each symbol force the observed card's slot. Reject zero, repeated letters at a different slot or distinct letters at the same slot. Branch only on unbound binary actions. Share local prefixes by equality pattern, restoring actual names before joining the two lists. A join requires matching readers and action choices for common letters and injectivity across both. Bind even the terminal action if new (both branches are legal) for later extension. Count distinct offset pairs separately from branch multiplicity. Unseen letters can always be assigned unused slots. Cap each setting per packet at 50,000,000 branch visits (including continued paths) and 2,000,000 join trials (including extensions). Any incomplete negative, failed check or unresolved cap is UNKNOWN.
- Specificity is a separate test. Repeat all 24 cells using the first 512 eligible offsets on each side on the Eyes and 199 comparison packets. Python Random(714), one fresh random order of indices 0..73 per packet, filtering to each B's free indices and assigning those cards to the free slots in increasing order. Pin 66 and 5 in place and preserve slots 74..82. Share the packet across both panels, frames, orientations, languages and D cursors, regenerating tables. Score the highest tier anywhere (0, base 24/20, 40, 64). Inclusive upper p = (1 + number of comparison maxima ≥ observed)/200. Require a verified restricted 64 pair and p ≤ .01 for a source lead. No joint support closes only the corresponding excerpt hypothesis. Mere feasibility is no reading.
- Controls before interpreting the screen include separate physical and inverse-position implementations, exhaustive tiny injections × action bits, EN and FI plants using slots above 37 with shared moves, conflicting readers and moves across resets, and same-offset and cap checks. Verify inputs, generator and framing independently and replay the decision. No selection by near misses.

## What was run

The [reproduction table](#reproduction-and-checks) lists the drivers, and the [results](#results) start with the requested test. Each extension below was specified separately. The primary thresholds and the two source books stayed fixed.

### Follow-up 1 — where does simultaneous support fail?

Fixed after the primary counts, before measuring joint prefixes. All full cells have zero E1 hits at 24, but some E4 starts reach 20. Use the same word starts and settings. Count E4 continuations at 21..64 and measure the largest t ≤ 20 with both prefixes of length t and a common legal table. Also maximize E1 length up to 24 while retaining the whole E4 prefix of 20 where locally possible. Use the same 50 million visits and two million joins per setting across lengths, stop at the first witness on descending t, and report any cap as UNKNOWN. For efficiency prefilter on the forced equality of the first two letters and inequality of the third at c1, or inequality of the first at c3. Verify that pruning independently by an actual binding check. Use independently encoded plants with known common-prefix lengths. This diagnostic cannot change the primary rule or earn a source lead.

Implementation detail fixed before completing Follow-up 1. Indexing the right records by letter, reader and identical (letter, reader, move) triples gives the exact intersection by bit operations. For each binding on the left retain only right records containing that triple or neither endpoint. A probe of a posting list is a set operation. Count individual right-left comparisons after filtering as join trials, record set probes separately, and count all physical branches. An initial inefficient implementation was interrupted after the first cell (joint 12, E1 with E4 fixed 2). The replacement buckets by the mandatory common names and bits first at c1 and checks the split on returned joins. Same caps and rule throughout.

### Follow-up 2 — full-book sensitivity and localization

Fixed after learning that all restricted local lists are empty. The first 512 starts include Gutenberg front matter. The restricted p stays primary. To see whether the local matches merit attention, on all eligible word starts measure (a) maximum single-panel length up to 64 over the entire 24-cell menu and both panels, (b) number of distinct cell, panel and offset hits at the panel's original length, summed over that menu. Repeat on the same 199 pinned-head packets. For a second, more conditional null, use those priorities but additionally pin each of E1 and E4's first c3 cards in B. This keeps both initial c3 readers fixed too. Regenerate resets, keep the same permutation per deck across panels and both D stops. Report descriptive inclusive ranks only. No lead from either local statistic, which was chosen after seeing the primary outcome.

Separate starts of fully covered base windows in the verse body (EN from the standalone PROEM up to THE END before the glossary, FI first “Mieleni minun tekevi,” line up to the Gutenberg end marker) from other content. Count distinct offsets, name equality patterns, number of distinct letters, and extension lengths without emitting texts or assignments. Use the same visit cap per cell and packet. Replay observed hit counts and lengths by a second route, check packet construction and require planted 64 support. Earlier base lengths still decide primary compatibility.

### Follow-up 3 — remove alignment, spacing and permanent-action assumptions

Fixed before testing wider offsets. Scan every contiguous start with enough characters for the **base** window (24 or 20 only, including inside words, at a separator or near the end). Test both the original normalization and the same book with spaces removed. For each, also relax the action choice to either supplied move at every event independently, retaining the permanent injection and shared cross-panel readers. This is a superset of every way of choosing between those two moves, including dependence on time or state. Keep every other convention fixed. Count local support and join on real names, also checking pairs that use different space conventions on the two sides. No need for extension to reject a base miss. Where a base hit exists, check whether both offsets permit 40 and 64 and require the same rule to those lengths. Apply the original caps per setting and packet, separating normalizations and permanent versus changing choices. Verify by physical/inverse implementations, tiny exhaustive varying-action controls, repeated-letter plants requiring a changed bit, and containment of the original word-start results. Exploratory negatives only. No new significance test or lead.

### Follow-up 4 — arbitrary spaces anywhere

Fixed after the physical all-offset results. That screen still fixes the placement of spaces globally. Now delete all spaces from the source, take any contiguous substring and insert any number of spaces at any positions (including both ends and adjacent spaces). A space still uses a single real reader shared between panels. Permit empty stripped strings as the all-space corner, counted once. Test both 24/20 lengths for all settings in the stronger changing-move relaxation, also recording permanent choices separately. Each panel starts from its original B/reset state. Count (stripped offset, space mask) support separately from action paths. If both sides have local support test joint existence across these records. A verified failure even allowing variable moves excludes fixed moves under every such spacing. A pass establishes only compatibility at the tested lengths. No expanded source claim or inference about noncontiguous letter sequences.

Use the fact that every emitted space, if any, must occupy exactly the times of one distinct reader. Remove zero or one whole reader class and look up the residual equality pattern in the stripped book. Verify independently with a different signature and deck representation, compare to all spacing masks on small instances, include both endpoint and doubled spaces, and check containment of Follow-up 3. Count each physical history transition once when carrying the possible masks in parallel. Keep the 50 million visit and two million individual join caps per cell.

The direct nested-loop audit of Follow-up 4 stopped at the two-million pair cap on the first English cell. No rejection relies on that run. A separate complete audit uses first-occurrence codes and inverse positions, then recursively partitions both lists by named bindings and checks remaining small blocks by bit-sliced equality. This retains the same caps and compares both local counts and joint decisions. The main posting-list calculation was already complete.

### Follow-up 5 — one character of latitude on each side

Fixed before any edit trials. Return to the primary word starts, 64 available, actual spacing, permanent actions and original 24/20 lengths. Permit **at most one** ordinary character insertion, deletion or substitution independently in each passage, including spaces, at any position. Equivalently, take n+1 source characters and skip one (including the no-edit case at the end), or take n or n−1 characters with one arbitrary output letter replacing or inserted before a source character or appended. Keep all starts, the same language, and the same two moves and reset. This is a feasibility question about exact edited windows. No estimates of omitted letters, no plaintext output, and no new lead from edited matches.

For a wildcard, require the remaining equality pattern to match exactly. The wildcard reader still carries its action. A binding for that reader anywhere determines its name, otherwise any unused name is possible, with a different unused name for each different unbound reader. Require shared-action consistency and union width at most the alphabet size on top of the original shared binding test. Count alignments with multiplicity rather than distinct edited strings. Use the same visit and individual join caps per cell. Verify both local and joint decisions with a separate representation and an exhaustive tiny oracle using actual edit distance. Test bilingual edited pairs with endpoint edits and cross conflicts. A complete miss requires at least one side to be more than one edit from those starts. A survivor establishes only edited local compatibility.

### Follow-up 6 — could reader generation have consumed the draws?

Fixed before expanding the cursor menu. One fresh reader shuffle would advance the generator by 81 or 82 calls. One unrecorded singleton would also shift a subsequent row. Allow **every** number 0..82 of extra calls before each of the two tail lists independently, covering a full 83-card shuffle at either position, and give each row its own direction. Keep 81 actual draws per tail list, the original resets, word starts with 64 available, original alphabets, named-reader and fixed-action requirements. Use absolute draw numbers to deduplicate D and D singleton overlaps (the former starts after 82..164 calls, the latter 83..165). D9 remains a different reset even where row generation coincides. Check for additional row and unordered-pair aliases.

Use E1 as the necessary first screen at 24, only checking E4 at 20 if E1 has support. Join real named records and, on any base pair, require 40 then 64 with the same offsets and bindings. No inference from cursor selection, no new p-value or source credit. A negative closes only this enlarged two-shuffle excerpt menu. Retain the original visit/join caps per setting. Verify both orderings of the updates independently by physical gathers and inverse slots, including the input draw numbers, same-cursor subset results, endpoint/mixed-direction plants, positive and negative joins. Compare each cell's prefix counts and all survivors. Log hashes of temporary bulk. Limit this extension to 1,800 seconds per implementation. Report any unfinished cells as UNKNOWN.

### Follow-up 7 — is it the shared readers or the shared names?

Fixed after the arbitrary-spacing negative. Keep its two local pattern lists and the **permanent** move requirement. Permit an arbitrary permutation of the whole alphabet on E1, including space, with E4 names unchanged. This tests whether the same bank of occupied readers and their actions is possible after disregarding the cross-panel names. Compare the minimum union width among pairs agreeing on the action at every shared reader to 27 or 30. Among pairs within that width, measure the fewest distinct observed E1 names that a permutation would have to change. Count absent names at zero cost. Report minima and feasibility only. The altered text is never constructed.

Proof rule. A slot in both lists requires the same move. Shared slots force their E4 names. An E1-only slot can keep its name exactly when it is unused on E4. These kept names are all distinct. All remaining E1-only slots can be assigned distinct residual names iff the union fits in the alphabet. A partial injection of E1 names extends to a permutation. Consequently each E1 binding must change iff its name or slot is used by E4 without the identical binding. Compute these two counts over sets of records by bit operations, retaining the original individual join and branch caps. Check minima against direct tiny permutations, planted bilingual panels and a second independent count. No significance or reading credit even if anonymous sharing is possible.

### Follow-up 8 — exact two-edit tolerance at both starts

Fixed after the one-edit result. Use the same word starts and fixed actions. Increase the independent Levenshtein radius to two per excerpt at the original 24/20 lengths. This includes adjacent substitutions, two gaps of either sign and mixtures. Check joint feasibility only, with at most 50 million visited physical branches and two million individual joins per cell as before. Stop an extension implementation at 1,200 seconds and leave any incomplete cell UNKNOWN. No new lead from edited passages.

To avoid indexing every edit script, take n+2 book characters, remove two and use a prefix of the remainder. Mark h ≤ 2 wildcard positions of the n output symbols and look up the pattern of the remaining n−h readers in this index. The skipped source positions before the last known character are real deletions. The remaining skips pad the end. In the gaps between consecutive retained symbols (and before the first), one skipped character and one wildcard in the same gap can pay for one substitution. Thus the exact alignment cost is the sum, over gaps, of the larger of the two gap counts. Ignore trailing source extras and charge terminal wildcards. This represents every alignment costing ≤2. Keep the slots and actions of both holes in the union check, allowing repeated holes to be the same reader. Never infer their names.

Independently verify using the opposite deck convention and a different pattern signature. Check the deletion construction against direct enumeration of edit scripts, exhaustive short candidate strings with ordinary edit-distance dynamic programming, and bilingual controls with two edits including adjacent, endpoint and mixed operations. Ensure coverage of the original and one-edit cases. Only a completed contradiction implies that at least one of the openings would need three or more edits at these starts.

### Follow-up 9 — what if a letter can skip the tail shuffle?

Fixed before testing an extra action. Keep the primary stops, orientations, framing, word starts and permanent table. First allow a letter to do just the required swap, i.e. supply identity alongside the two moves. Separately use the next fresh tail shuffle (also 81 draws, same orientation) as a third option in place of identity. This is the next family member, with the original two-move law as a subset. Same 24/20 gates then 40 and 64 at identical offsets. Same cap of 50 million visited branches and two million individual joins per cell. A cap cannot exclude a cell.

Use the next observed reader to constrain the action domain before branching. The prior top moves to the reader, and every candidate gather's inverse transports the next card from its post-swap slot. Precompute masks for the moves that send this slot to an already used reader or to an unused reader. Intersect with the equality edges of the source trie and with previously bound actions. Count each visited compatible nonempty prefix with its earlier actions once. Delay terminal choices with no successor. Require E1 first and carry its constraints to E4, using only the supplied excerpts. Verify with a second implementation transporting inverse positions, three-action exhaustive small controls and planted pairs needing the extra action in both languages. Account for all aliases and confirm the two-action subset. No new source or significance credit.

### Follow-up 10 — could one splice rescue the passages?

Fixed after the all-offset results. Keep permanent moves, normal spaces, every contiguous offset in one normalized book, and the 24/20 lengths. Permit **one splice total** without any restrictions on the two nonempty fragments' lengths, word boundaries, order, reuse or overlap. Add no separator and keep the deck and table through the cut. Follow-up 3 excludes E1 as one fragment, so the only case to test is two fragments on E1, one contiguous E4. Before checking E1 fragments, test the necessary condition that the bank occupied by E4 and both E1 fragments together has at most 27 or 30 readers, with the same action at each shared reader. Project E1 only to this constraint within the original 24 positions, never infer any unprovided letter name. If the projection is empty, the impossibility is independent of which E1 fragments are supplied.

For each projected survivor, check all 23 splits. First require each fragment to occur with the E4 bindings respected, including equalities and inequalities on all other letters within that fragment. If needed, join the two contiguous-fragment lists on the remaining names and ranks. Use independent encoders, brute-force tiny cuts, and bilingual splices with repeated letters straddling a split. The same 50 million visited branches and two million individual joins per cell apply. A miss implies at least four total contiguous fragments under these conventions. No source credit for a positive.

### Follow-up 11 — how much latitude is needed with E4 intact?

Fixed after the one-splice test. Only 394 English and 5,894 Finnish E1 histories survive its width test, counting each E4 path separately. Keep every E4 matching 20-character offset, every compatible E1 history of 24 and the corresponding occupied E4 readers. Compute two **necessary** bounds on E1. Count no inferred text or key. Use all normalized substrings including starts inside words, same language, and the same branch and join caps on projection.

1. For a lower bound on how many fragments E1 needs, allow a separate naming of the readers outside E4 in each fragment. Respect E4 bindings, injectivity and repeated names inside each fragment. Compare the minimum fragment count by greedy longest matches with the shortest-path count over all cuts. Valid substrings are closed under taking subintervals, so clipping an optimal segmentation after a longest match cannot increase the number of remaining pieces. Check interval signatures in both directions. Failure at a given count also excludes common names at that count.
2. For a lower bound on single-character Levenshtein distance to **one** substring, keep E4 names and require every reader outside E4 to use an absent name. Permit this latter choice to vary on every occurrence, even within a reader. Use minimum cost over all substrings, unit insertion/deletion/substitution cost, free end clipping of the book only. Independently compare bit-vector edit distance and ordinary dynamic programming, test tiny exhaustive fragmentations and planted boundaries. These minima cannot certify a compatible passage at the bound. E4 must stay unedited and contiguous for both statements. No new lead from either.

### Follow-up 12 — can four total edits suffice?

Fixed after the two-edit and E4-intact bounds. Return to the primary word starts. The only possible distributions through **four total** edits not yet covered are 1+3 and 3+1 (E1+E4). E1 exact is impossible and E4 exact requires at least seven E1 edits. Use the complete one-edit paths as constraints on the other opening, retaining the actual action even at a hole with no named binding. Enumerate the opposite window's reader-width projection, always respecting every occupied reader's move. Count equivalent constraints only once. First test the necessary three-edit condition with non-pinned names relaxed as in Follow-up 11. Where necessary check exact three-edit alignments against the other book starts, requiring the same name every time a slot is read and vice versa. Verify via a second implementation and exhaustive small alignments and bilateral synthetic controls.

Count actual physical branches including the one-edit screen, and individual joins up to the same 50 million / two million per cell. Compress parallel constraints with identical occupied slots and actions. Cap this extension at 900 seconds per implementation. Only complete negatives on both distributions justify a five-edit total lower bound, with no claim of attainability. Count no key, language score or lead.

### Follow-up 13 — independent joint certificate for the two-edit screen

Fixed before the last audit. Follow-up 8 used two generators of local paths but the same cross-panel posting filter. Independently test its rejection under a **weaker** condition. Permit each letter to choose a different permanent move after the panel reset. Test only whether the specified, non-hole letters agree on readers and remain injective. This also ignores the width contributed by unbound holes. If even that condition fails, no assignment of the unknown positions and no choice of panel-specific actions can rescue those windows. A pass of the weaker condition would require a separate check of the tight rule. Compare two set-intersection implementations, including tiny independent-pair enumeration, a forced change of move and original-menu containment. Same alignments, starts and caps. Do not extend this relaxation to the uneven or other tests.

### Follow-up 14 — sensitivity of the restricted comparison

Fixed before drawing these controls. All 200 restricted maxima tied at zero. Verify that the exact restricted menu can distinguish a true source when the known frame and both pinned cards are present. Plant four supplied-key pairs in the first 512 starts (EN D9 gather c1, FI D scatter c1, EN D1 scatter c3, FI D9 gather c3). Sample in that order using fresh Random(714), with equal two-letter prefixes, distinct first two letters and a third-letter split at c1, or distinct initial letters at c3. For c1 force the two opening readers by forward simulation to emit 66 and 5. At c3 preserve those raw fields before encoding. Sample other readers without replacement and fixed action bits. Preserve each c0. Supply 66 source characters at c1 and 64 at c3 to cover both alternate frames. Require the true cell to reach 64, then use the identical full 24-cell comparison on all 199 pinned permutations and report the primary rule's decision for each. Check the planted table by inverse transport.

As a coverage check also plant one English and one Finnish pair in the interior verse intervals from Follow-up 2 outside the first 512, using the corresponding c1 keys' construction. Check full-book detection against the restricted observed menu. No lead, recovery-gate credit or population sensitivity estimate from any controls.

### Follow-up 15 — why did one plant give two 64s?

The FI D9 gather c3 plant also passed the EN cell with the same deck. Before examining the generating offsets, check whether the two supplied 64-character windows recur together in the English source with the same names or at least the same joint equality pattern. Regenerate the plant, compare the two source books directly at the restricted starts, and require physical replay with the planted table after any consistent relabeling. Report only offsets and counts. This check is confined to the synthetic ambiguity. It has no bearing on the Eye cutoff.

### Reproduction and checks

From the repository root run `python3 -B scripts/work/W714/<name>.py` in the order below. Use Python 3.9.6 and Apple clang++ 21, C++17 with `-O3`, no installs. The drivers build into `generated/work_W714/`. Each fresh Python control stream starts at Random(714). Book order is EN then FI, then D9, D, D1 (D plus the singleton), gathers before scatters, c1 before c3 unless the driver explicitly loops in another order. The 199 head shuffles use a separate stream. No control generation consumes its draws. The compact receipts in `results/work/W714/` record measured seconds, counts and input checks. Timings below omit compilation.

| Driver | Work | Seconds |
|---|---|---:|
| checks | Exhaustive tiny and supplied bilingual controls | 1.32 |
| run | Index, all word starts, restricted Eyes plus 199 comparisons | 0.54 + 1.79 + 30.34 |
| verify | Independent inputs and physical replay of both screens | 2.03 |
| frontier, certify | Joint lengths and independent boundary tests | 202.32 + 4.88 |
| local | Both full-menu head controls, E4 continuation and location checks | 47.79 |
| expanded | Every offset, spacing conventions, fixed or variable moves | 162.18 |
| spacing | Arbitrary spaces, both move rules and replays | 15.25 |
| edits | One edit per excerpt, physical and inverse routes | 10.38 |
| cursor | Extra draws and separate orientations, including two concurrent replays | 518.81 |
| rename | Width and naming cost with arbitrary spaces | 13.15 |
| two | Two-edit local projections and joins | 290.66 |
| third | Swap alone or third tail row | 52.50 |
| splice | Two-piece screen with all E4 offsets | 4.74 |
| bounds | Conditional fragment and edit minima | 71.14 |
| uneven | One edit on one side and three on the other | 33.95 |
| cross | Independent two-edit certificate after dropping action equality | 161.51 |
| power | Four matched restricted positives and two coverage controls | 138.27 |
| alias | Cross-language synthetic replay | 0.20 |

`inputs.py` reuses W675's legal.Draws, screen and replay routines. For each of the 82 deal draws it checks the advance and the rounded swap against W671. `verify.py` checks the alternative inclusive draws and mismatches too, reconstructs glyphs from three digits, normalizes by a separate tokenizer, regenerates the tails by jump-ahead states, and checks all framed decks. The source and prefix-count digests, including temporary file sizes and hashes for the main comparisons, are in `inputs.json`, `audit.json`, `full.json` and `restricted.json`. All 12 combinations of deck, frame and move pair are distinct even allowing an exchange of the moves. The deal is a control only.

**Why the decision works**

At the start of any step, each card has a unique position. In the inverse implementation the current label goes to zero, the old top goes to the chosen tail permutation's destination for the reader, and every other label follows the same destination map. Since readers are injective, the pattern of repeated reader positions along a path must equal the pattern of repeated letters, including space. Conversely a matching pattern identifies every used letter's required reader. The two possible actions at a new reader exhaust its choices, and repeats use that reader's remembered action. This proves completeness by induction. A terminal choice without an observed successor has no evidential weight. Counting both such choices accounts for some of the path multiplicity.

`search.py` uses intervals of sorted first-use codes. `audit.cpp` uses physical decks and a trie indexed by the distance to the previous use. All 2,208 full and 441,600 restricted depth counts (paths and offset-weighted paths) agree. The 108 small packets compare 77,760 complete injection/bit tables with all three tiers, 167 of 324 tiers nonempty. They check multiplicities after dividing out unused entries. All 48 planted pairs pass 64/64 (24 per language, 24 at identical offsets, 6,144 emitted symbols), with readers 38–82 and shared moves. The checks reject 12 reader changes, 12 action changes and 12 zero reads, and detect 24 forced caps. These unsealed supplied-text checks exercise the algorithm only.

**Implementation checks and corrections**

The first two-edit synthetic replay found a positive witness on different join numbers because the two signature indexes broke ties in different orders. Sorting compatible alignments by source offset and skips made those counts reproducible. Three other controls exposed bookkeeping errors before the corresponding Eye conclusions. The three-move test needed 16 bits for a packed reader and action. The segment test's tiny input needed hex to preserve its high byte. The uneven edit test needed an initial width check when a tiny anchor alone overfilled its alphabet. The original Eye alphabets have more names than anchor positions. All were corrected and retested. The earlier interrupted and capped checks are identified in Follow-ups 1 and 4.

The final Python run reproduced the primary inputs, full and restricted counts and file digests. After the drivers above, `python3 -B scripts/work/W714/check_native.py` compiles the native sources under Clang's undefined-behavior checks, repeats the entire primary count audit and reruns the cursor, spacing, permutation, edit, three-action, splice and conditional-bound controls. The compact-only check is `python3 -B scripts/work/W714/check_results.py`. The W714 temporary directory is visible to Git in this checkout, so its regenerated files were removed after the size and digest checks. No change was made to ignore rules or staging.

## Results

### Primary decision

The normalized EN and FI lengths are 804,424 and 539,802, respectively. Their 145,983 and 71,536 starts reduce to 138,582 and 64,673 distinct 24-character patterns, and 133,698 and 61,898 at 20. This represents 5,220,456 single-side offset trials and 317,141,227,020 nominal within-book offset pairs across the 24 settings, including equal offsets. There were **zero E1 starts at 24**. The first E1 contradiction across the entire menu occurs at character 22. Three settings reach 21 and none reaches 22. E4 has 36 English and two Finnish setting/offset matches (330 and four paths) at 20. Hence no individual pair checks, 40 extensions or 64 extensions were required in the primary search. All 2,577,013 visits completed, at most 185,330 per cell.

The restricted comparison has 6,291,456 nominal pairs per packet. Neither side reaches its own base threshold on any of 4,800 cells. Eye visits 223,623, comparison visits 43,144,118, maximum 13,128 per cell, zero caps. The Eye maximum and all 199 comparison maxima are zero, so the inclusive upper tail is **200/200 = 1**. This statistic has a floor here. It cannot rank short failures. No source lead. There is no selected plaintext, inferred Eye key or uncribbed extension to read.

### Follow-up 1 results

Each language column gives **E1 local maximum / E4 local maximum through 20 / E4 matching starts at 20 / longest equal-length pair / maximum E1 with E4 held at 20**. A dash means E4 has no such start. The next length after each maximum is the first contradiction unless that maximum is a screening boundary. The last two columns within each group use real letter names across the reset.

| Reset and direction | Frame | English | Finnish |
|---|---|---|---|
| D9 gather | c1 | 21 / 20 / 1 / 12 / 2 | 19 / 19 / 0 / 11 / – |
| D9 gather | c3 | 20 / 20 / 3 / 12 / 5 | 19 / 19 / 0 / 12 / – |
| D9 scatter | c1 | 20 / 20 / 4 / 12 / 4 | 19 / 20 / 1 / 11 / 2 |
| D9 scatter | c3 | 20 / 20 / 3 / 12 / 5 | 18 / 19 / 0 / 12 / – |
| D gather | c1 | 20 / 20 / 2 / 12 / 2 | 19 / 18 / 0 / 11 / – |
| D gather | c3 | 21 / 20 / 1 / 12 / 3 | 19 / 18 / 0 / 12 / – |
| D scatter | c1 | 20 / 20 / 3 / 12 / 4 | 18 / 20 / 1 / 11 / 4 |
| D scatter | c3 | 20 / 20 / 4 / 12 / 5 | 19 / 19 / 0 / 12 / – |
| D1 gather | c1 | 20 / 20 / 2 / 12 / 3 | 19 / 19 / 0 / 11 / – |
| D1 gather | c3 | 20 / 20 / 6 / 12 / 4 | 18 / 19 / 0 / 12 / – |
| D1 scatter | c1 | 20 / 20 / 4 / 12 / 4 | 19 / 19 / 0 / 11 / – |
| D1 scatter | c3 | 21 / 20 / 3 / **13** / 4 | 20 / 18 / 0 / 12 / – |

At c1 the initial position of 66 fixes one reader. Its two moves give at most two next readers for 5. All six c1 move pairs admit both first actions. The table then has to work again on **both** panels. Only 14 E4 paths survive 21 and none survives 22. The independent inverse search checks each joint boundary and its successor by dividing both lists according to the reader/action used for a shared letter, then testing conflicts in blocks. It does not impose the split prefilter. The searches used 19,774,414 and 11,370,240 visits respectively and at most two individual witness checks per cell. The former also queried sets 288,001,100 times (peak 50,486,111 queries). The latter used 905,221 blocks (peak 121,478). These are set operations, separate from branch visits and individual pair checks. All 24 additional common-prefix plants passed.

### Follow-up 2 results

Of the 38 E4 matches, 36 are within the verse intervals [59,789, 778,682) EN and [2,393, 522,256) FI. They use 16, 17 or 18 distinct characters in just 20 places (2, 12 and 24 cases). This leaves few repeated-letter constraints. None of the 398 comparison packets even has both local thresholds attained in one cell. In both sets every packet reaches at least 21 on some panel. The observed 38 setting/offset hits lie inside both control ranges.

| Pinned head cards besides deal | Comparison maxima at 21 / 22 / 23 / 24 | Hit range | Inclusive rank of 38 |
|---|---|---|---|
| 66 and 5 | 125 / 60 / 13 / 1 | 25–57 | 140/200 |
| Also first c3 cards of E1 and E4 | 125 / 62 / 12 / 0 | 28–56 | 144/200 |

### Follow-up 3 results

E1 support at 24 stays zero even if each letter can change moves at every step and the start can be any character. All 192 within-language combinations including opposite spacing conventions therefore fail. The table reports local results across 12 deck settings per row. Fixed and variable columns use the same offsets.

| Book | Spaces | E1 / E4 eligible starts | E1 longest fixed / variable | E4 matching starts fixed / variable |
|---|---|---:|---:|---:|
| EN | retained | 804,401 / 804,405 | 22 / 23 | 90 / 274 |
| EN | removed | 658,408 / 658,412 | 22 / 23 | 355 / 798 |
| FI | retained | 539,779 / 539,783 | 20 / 21 | 5 / 23 |
| FI | removed | 468,233 / 468,237 | 22 / 23 | 60 / 92 |

The physical and inverse offset results agree. Controls include 11,328 tiny wire checks, 24 forced changes and 24 bilingual interior plants. `expanded.py` now caches the space code, which the timed run redundantly computed per hit.

### Follow-up 4 results

Permitting arbitrary spaces rescues both local lists in **every** setting, but no common injection survives. Counts below include offset and spacing mask, summed over settings. They are distinct from the generally larger number of action paths. Both implementations agree on the window and path counts, including the no-space subset. All 48 small mask enumerations and 24 bilingual planted pairs pass. The largest cell uses 2,691,538 visits.

| Book | Move choice | E1 windows | E4 windows | Joint cells |
|---|---|---:|---:|---:|
| EN | permanent | 223 | 324,005 | 0/12 |
| FI | permanent | 46 | 22,355 | 0/12 |
| EN | per visit | 2,998 | 928,718 | 0/12 |
| FI | per visit | 488 | 62,955 | 0/12 |

### Follow-up 5 results

The 73 E1 alignments and 61 E4 alignments per start include an unchanged alignment on each side. E1 allows just one alignment, an insertion with four paths in English on D9 scatter at c1. None agrees with the E4 list. E4 has 11,203 English and 999 Finnish setting/offset/edit alignments. These are counts with multiplicity. Therefore at least one side requires **two or more** edits if this model and these word starts are retained. The physical and inverse runs agree on 9,542,155 visits and all decisions. A separate edit-distance oracle gives the same 27 positives and 45 negatives on small cases. All 24 bilingual edited plants pass.

### Follow-up 6 results

The expanded menu has 330,672 nominal settings (3 × 83² × 4 direction choices × 2 frames × 2 books). D and D1 overlap at 82 first-row cursors for each gap. This removes 108,896 aliases. All 640 oriented rows from the 320 absolute cursors are distinct. The first cursor always precedes the second, so no additional pairs coincide under exchange. Of 221,776 distinct cells including the original 24, **11 pass both local lengths but zero join**. All 11 are English, five on D9 and six on D. Seven use one direction throughout, four mix them. Each permits one E1 offset.

Both implementations counted 11,532,200,622 E1-first visits, 20 E1 paths, 421 conditional E4 paths and 735 attempted pairs. The maxima are 177,982 visits and 252 joins per cell. All cells completed in 513.26 and 452.75 seconds respectively. The two 12,457,484-byte per-cell logs have identical SHA-256 digests in `cursor.json`. Python rechecked all E1 hits and the 24 original cells. The 64 complete positive pairs and 64 conflict controls passed.

### Follow-up 7 results

With arbitrary spaces and a permanent move per letter, 21 of 24 settings can share a bank if a separate alphabet permutation is allowed for E1. The minimum width across the menu is 25 in English and 27 in Finnish. Of 121,658,151 English and 4,087,876 Finnish local path pairs (including repeated paths), 6,865,325 and 180,028 agree on shared-slot actions. Only 807 and 1,501 also fit the respective widths. The minimum number of distinct E1 names that must change is **11 in each language**. Each name counts once regardless of how many characters it affects.

English D scatter c3 needs 28 readers. Finnish D9 and D1 scatter c3 need 31. The population-count and independent set-partition computations agree, including 60 tiny permutation cases (48 feasible, nine with a positive minimum) and 24 bilingual plants. In `rename.json`, −1 denotes an infeasible naming cost.

### Follow-up 8 results

Both radius-two checks found **zero common bindings**. The E1 side has 5,507 English and 25 Finnish paths at alignment cost two. E4 has 63,164,297 and 2,555,882 respectively. An alignment path is one pattern, offset, edit alignment and sequence of used actions, with no factor for filling an unknown letter. Several paths can describe the same string. All cells finished within 2,204,225 physical visits apiece. No pair passed the named filter to require a hole-completion test.

The two implementations index by previous and first appearance respectively. Both cover all 2,465 distinct retained-position templates at length 24 and 1,695 at 20, checked against explicit edit-script enumeration. Their local counts and decisions match. The small oracle gives 25 positives and 23 negatives. All 24 edited bilingual plants pass. In `two.json`, each local array gives costs 0, 1, 2, then the subset of cost 1 with a terminal wildcard. A final replacement and an insertion after n−1 source characters have identical pinned positions. The first containment check counted them twice in the one-edit screen and once in the two-edit index. Adding back this fourth count reproduces the one-edit path count exactly. The correction affects multiplicity only. The first run with the mismatched accounting receives no credit.

### Follow-up 9 results

With an optional swap-only action E1 reaches 23 in English and 22 in Finnish. With a third fresh move, only D gather c3 in English reaches 24, at one offset. E4 then stops at **two characters**. Finnish reaches 22 on E1. Thus both 24-cell extensions fail. There are 469,076,985 compatible-prefix visits across the 48 cells, at most 23,248,091 in one. Each checks against inverse positions. All 24 two-action subset cells agree at their endpoints. Additional controls cover 1,434,672 tiny injection/action assignments, 48 bilingual plants needing the extra action and their 48 two-action negatives.

### Follow-ups 10 and 11 results

All 90 English and five Finnish E4 offsets of Follow-up 3 were used, including interior and near-end starts. Of their 633 and eight paths, 133 and eight allow the 24 E1 readers to fit in the common alphabet at all. These leave 394 and 5,894 combined histories respectively, without branching on a terminal E1 action. No history supports even the longer of two E1 fragments (at least 12 characters). The physical and position implementations agree. Controls cover every cut on 72 small cases (36 positives and 36 negatives) and 24 planted bilingual pairs. As E1 cannot itself be one fragment, at least four total pieces would be required if either side could be spliced.

With E4 held to one unchanged contiguous passage, the stronger bounds are as follows. The minima in different columns need not belong to one candidate.

| Language | Longest possible E1 piece | Minimum E1 pieces | Minimum E1 character edits to one substring |
|---|---:|---:|---:|
| EN | 7 | 5 | 8 |
| FI | 9 | 6 | 7 |

Even the relaxed E1 pieces retain every reader already named by E4. For edit distance the other readers need only avoid those names. Forward greedy and reverse dynamic segmentation, and bit-vector versus scalar edit distance, agree across all 6,288 histories. The 180 small controls enumerate cuts and compute ordinary edit distance on the projected alphabet. In `bounds.json`, 99 indicates no finite minimum in that cell. These are separate necessary bounds. Neither permits a reading at the reported minimum.

### Follow-up 12 results

No four-edit distribution remains. E1 at cost one has just four paths and none leaves enough readers for 20 E4 events. With E4 at cost at most one, the width filter leaves 96,495 English and 1,283,724 Finnish E1 histories with named constraints. After relaxing all as-yet unnamed positions, none is within three edits of the supplied starts.

At least one of four disjoint pieces survives three edits unchanged, with displacement at most three. The first filter indexed these pieces in forward order. The second used different boundaries and indexed them backwards. They tested 17,265,842 and 46,764,903 candidate start incidences respectively with bit-vector and diagonal edit checks. There were 48 small cases (24 positive) and 48 bilingual plants. No cell exceeded 16,183,760 visits even summing both directions. Combining this result with Follow-ups 8 and 11 gives a **lower bound of five total edits** at the original starts under the original fixed table. It also requires at least three edits on one side. No claim that five suffice.

### Follow-up 13 results

The radius-two search represents 29,169,747,180 nominal pairs of alignment paths. No pair even agrees on the injection for the named positions. This holds when discarding both the action bits across panels and the extra width from holes. A direct table of incompatible name/slot choices and the original index with action bits removed agree. They also agree with 8,192 small explicit comparisons, including forced move changes. The two-edit obstruction therefore occurs before the shared-move requirement is needed for the join.

### Follow-ups 14 and 15 results

All four restricted plants passed at 64 in the intended cell. Each scored zero on every one of its 199 shuffled packets (inclusive p = .005 per plant). Across the 19,200 cell tests, five reached 64 and all others scored zero. The first three plants each hit one cell. The fourth hit two. The Finnish D9 gather c3 source at normalized offsets 210 and 299 also occurs literally at English offsets 244 and 333. These two pairs of 64-character windows belong to the shared front matter. Both re-encrypt exactly with the same planted table after translating the alphabet index for space. Each book gives one offset pair. A match here cannot identify the language of the verse.

The two plants using verse outside the first 512 starts reached 64 in their full-book cells and zero across their restricted menus. These controls demonstrate sensitivity to included excerpts and the cost of the restriction. They give no recovery-gate credit. The 21 compact JSON receipts total 269,506 bytes.

## Limits

The primary result covers the two specified editions, normalizations, word starts, resets, move pairs and a common table with distinct nonzero readers. At c3 the 24/20 tests include two characters beyond each shared triple opening. Even using just the first 14 characters of both passages fails everywhere in the primary menu. All primary cells completed. No negative relies on a capped run.

The pinned-head comparison is conditional on the deals and opening cards. The first 512 starts include shared publication material. The full-book result is exploratory, and the extra controls and relaxations answer separate questions. The five-edit bound applies to the original menu and starts only. It need not survive combining changes to spacing, moves, sources or framing. Other books, freely composed messages and other update rules remain open. No fitted Eye recovery was attempted.

## Next

The supplied books and moves have been checked through the joint contradiction, including independent replays and source-error bounds. Further widening needs a specific source or move clue. If an independent clue identifies another edition, normalize it and repeat the same full and restricted screens with the 199 controls and physical replay (about 15 minutes for one comparable book).

WORK_SUMMARY id=W714 verdict=NOTHING readable=no gate=none eye_data=yes minutes=58
