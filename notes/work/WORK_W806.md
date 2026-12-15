# W806 — Can Finnish verse predict when the generator pauses? (Codex worker, GPT-6, 2026-12-15 01:33:31–02:25:38 UTC)

## Result

- No pair of Finnish Kalevala excerpts can produce both 64-character openings under the pause rule in any of the six settings.
- E1 fails by event 24. Three E4 excerpts reach event 20, and every one fails at 21. The longest equal-length fit is 11 characters per opening.
- Four repeated-card checks per opening eliminate every eligible start under any rule where each card always names one letter.
- This closes the supplied passages. It leaves open other Finnish texts and W743’s search with no text supplied.

## Test as fixed before running

Tier 1, W806, batch 53. Fixed before testing the openings. All nine panels have been seen. Here a spelling book means the assignment of deck slots to letters. An ordinal is a card’s zero-based place in its letter’s ordered group. The main question is whether **supplied** Finnish excerpts can produce the two observed prefixes. No inference of other letters, fitted recovery, reading claim or gate. Only counts, checks and proofs leave memory.

Targeted searches in notes/IDEAS.md and data/research-map.json for W710/742/743, Finnish allocation, ordered pools, singleton draws and Kalevala homophones found related cyclic and reshuffled pools and drawing habits (I2292-6), no identical decision. [W743](WORK_W743.md) already tests this pause rule without supplied text. Its Finnish multiset search capped. [W710](WORK_W710.md) uses private strides, [W742](WORK_W742.md) a rotating table. Here the exact **named** sizes and proposed letters fix the draw sequence once the retained card's owner is specified. This also means W743's existing encoder needs no new fork-length measurement.

- Check data/derived/messages.json in E1 W1 E2 W2 E3 W3 E4 W4 E5 order against indexed data/derived/trigrams.csv (25a+5b+c). Replay results/work/W671/deck.json from identity with s=234899046, p=2147483647, advance s to 16807s mod p before a draw and take R(n)=floor(((n−1)s+1073741823)/p). Swap i with R(i+1) from i=82 down to 1. Check c0 at slots 74..82, 66,5 and the 24/20 body prefixes and forks. Use D9 after nine draws at 1465118639, D after 82 at 278659395 (D82) and D after one more R(1) at 1914101305 (D83). Each panel resets at raw c1 with no deletion or raw c3 with c2 retained and barred at event zero. Earlier fields stay intact. No other rank transform.
- Use data/reference_texts/kalevala_finnish_pg7000.txt including front and back matter, NFC uppercase, runs outside A–Z ÅÄÖ collapsed to one space, trim, space last in FI30. All normalized word starts including zero with 64 characters available. Use W709 allocation(1,83,'group') for counts only (its raw frequency convention). Assign all 83 cards once to the 30 letters in any way. Within each group retain B order. Group identical excerpts with multiplicities. Allow equal or different starts. Six cells, three stops × two frames. For E1/E4 check 24/20 **events** then 40/40 then 64/64 at those same starts. Always retest the combined constraints, never lock in one short completion.
- Index repeated-card equalities and required owners. Each card including the retained c2 must have a single owner shared across openings. At c3 test all possible retained owners, collapsing cases with identical requirements. Remove the preceding card if present. Empty is forbidden, one card spends no draw, otherwise take R(size). On a double, restore a deleted lower card by adding one to the required zero-based ordinal. Force one owner and ordinal per emitted card, increasing with slot in B within each letter. A retained card without emitted ordinal must also fit its owner's group. Fill all missing entries, including end gaps and unseen letters, by matching slots to gaps. Independently build ordered lists and check feasibility. Replay positive witnesses by explicitly deleting and drawing per panel. Compare individual survival to always drawing (including R(1)) and free choice among legal cards. Count first contradictions, aliases and multiplicities.
- Controls first. Exhaust small layouts against direct generation and use 48 Finnish practice pairs including forbidden starts, both types of pause, retained 5 in a used group, and separate successes with incompatible joint requirements. Use reproducible Python Random streams labelled W806 and arm. Repeat the same decisions on eight common random bijections of all body glyphs, c0 fixed, and eight permutations of head indices 0..73 shared across decks, keeping the dealt tail, bodies and generator instructions. Use the actual relabelled c2. The original decision is descriptive and uses no p-value.
- Count up to two million distinct excerpt joins per cell after compulsory owner indexing, 1,500 CPU seconds per route. Capped, unchecked or failed-control scopes stay UNKNOWN. NOTHING requires independently checked absence of any joint 64-character pause pair. A verified fit is UNCLEAR. The comparisons cannot change this rule.

<details>
<summary>Follow-up protocols and implementation changes, in test order</summary>

### Follow-up 1 — Are three E4 hits unusual?

Fixed after the six original cells and 16 comparison packets. The three individual pause hits at E4 length 20 and zero always hits suggest a post hoc comparison. For each of 12 panel × frame × stop cells, count **distinct supplied prefix strings** accepted by just one of pause and always. Score the maximum of these counts across all 12 cells and both directions, including zeros. Count offsets separately for description. Extend each actual pause hit one character at a time through 64, at every associated original start. Record the actual forced pause types, the first failure of always and the first failure on extension. Rebuild positive ordered lists independently. Do not treat agreements across settings as independent.

Run 9,999 fresh body permutations and separately 9,999 fresh dealt-tail-preserving head permutations under the same menu (Python Random streams W806/extra-labels and W806/extra-head). Use inclusive plus-one upper ranks, correcting for the two null families by requiring both unadjusted ranks ≤.025 for a descriptive anomaly. This cannot promote a short passage or change the original rule. Compare two implementations cell by cell, replay positives and validate against the original comparisons and Finnish plants before interpreting. Same CPU and join caps.

### Follow-up 2 — How much verse can fit jointly?

Fixed after the E4 hits all failed at event 21. Keep the original offsets. For each of six settings and both draw conventions find the largest **equal** length n ≤ 64 for which at least one pair fits. Do the same for free choice (only the frame matters). Use monotonicity, counting every compatible distinct and weighted pair at the boundary, proving zero at n+1 and distinguishing failure of individual, common-owner, capacity and common-layout checks. Intersect shared-card signatures before enumerating pairs. If enumerating every positive pair would exceed the original cap, report only a verified lower witness and the checked upper failure, with the count UNKNOWN. Repeat the boundary decisions on the 16 original packets. Reuse the two independently checked individual filters. Check both decision routes for joints, and verify any positive book by physical replay. Use no short-length score as a lead. Same caps per cell and route.

The owner-only index checks many pairs whose shared cards already need different ordinals, especially at c3. For an independent faster index also key shared cards by their required ordinal. Index both possibilities for equality of the first letter with the retained owner, or the one forced value if c2 occurs. Intersect the actual admissible-owner masks. This is necessary pruning only. Keep the two separate full decisions for surviving pairs and check the ordinal index on small Finnish passage sets against direct joint tests. Preserve any caps of the owner-only traversal separately.

### Follow-up 3 — Could the word boundaries be wrong?

Fixed before searching for alternative spacing. Remove every space from the normalized Finnish source. Permit **any** start in the stripped sequence and insert spaces anywhere, including both ends and consecutive spaces. Even let the choice of legal card be free at every step. This tests far more than skipping some printed separators. Use the common raw c3..64 subwindow of both 64-event frames (62 events). Omit all other fields and predecessor constraints in this relaxation. The only remaining conditions are one letter per card and the named FI30 capacity for each letter, common across both panels. They are necessary in either frame at every stop and invariant under all packet and deck permutations. Equal and overlapping source positions are allowed.

Enumerate placements by growing a contiguous interval around an interior point. At each end allow the next letter in source order or a space, consuming no letter for space. Enforce all repetitions and capacities. Count starts and placements separately from distinct strings. Intersect survivors on every shared owner, then test joint capacities. Check by a second growth order with an independently maintained mapping. Exhaust small cases and inject Finnish cases first. A checked empty join excludes all these spacing conventions under free choice, hence under either draw convention. If a pair remains, it is only a relaxed fit. No inferred text, same caps. All 17 original packets must give identical equality diagrams.

### Follow-up 4 — How much supplied text would need to change?

Fixed before computing mismatch counts. Return to the 71,536 original eligible starts, 64 supplied events on each side. Bound the total number of substitutions needed even if card choice is completely free. For an observed card, inconsistent supplied names require dropping at least the number of observations minus the largest name count. Sum over the union of both openings. First minimize this bound ignoring capacities. Then, if possible, enforce each named capacity by maximum-weight matching of observed cards to the available copies of named letters. The objective counts only agreements with supplied positions. No inferred letters or completion on omitted positions are reported. This answers a relaxation about discarding observations, with no claim of a valid draw schedule at the bound.

Use bitset intersections for the common-owner cost, ordering by the separate lower bounds. Enumerate at most two million distinct pairs per frame after indexing. Verify the optimum independently by a second set intersection or threshold calculation and independently check matching costs by feasible assignment and dual bounds or a second solver. Exhaust tiny layouts and check planted passages with known edits before using this bound. The two frames cover all aliases under both rules and all packet permutations. Same per-route CPU cap. Unfinished optimization leaves only a checked lower bound. No change to the original decision.

### Follow-up 5 — A short proof that does not depend on the draw arithmetic

Fixed before selecting equality subsets. For each panel and frame take every pair of equal cards inside the first 64 events. Find a smallest set of resulting equal-letter requirements that no 64-eligible Finnish word start satisfies, if one exists. Repeat with all starts in the normalized book including inside words and on spaces, and all starts in the letters-only version. Prefer the earliest last event and then lexicographic order among equally small sets. Search by intersecting bitsets in increasing subset size. Independently test each displayed contradiction by explicit substring comparisons. Check minimality with another enumeration of the smaller sizes, and validate on artificial sequences with and without a perfect match. Include all card-label and deck aliases. This is a finite necessary condition for disjoint fixed ownership even with unspecified sizes. No claim about the likelihood of the pattern.

For the three E4 cases from Follow-up 1 also isolate any one- or two-event contradiction at the first failed extension. Hold the full supplied prefix fixed when computing its draw times. Test forced prefix counts on physical slots by the uncompressed difference constraints of W742 capacity.py. Confirm any small contradiction separately by enumerating the possible counts in the three intervals before, between and after its two slots.

### Follow-up 6 — Would supplied Finnish actually distinguish the two draw rules?

An empty free-choice result cannot distinguish a bad passage from a bad draw rule. Test that distinction on **new practice pairs only**. In each of six stop/frame settings take 512 pairs of independently sampled eligible Finnish starts with a uniformly shuffled multiset of named group slots. Use streams W806/power/<stop>/<frame>. Redraw the whole pair and book if either panel ever has an empty list in 64 events. Encode each accepted pair twice with the very same book, once pausing and once advancing on every event. No forced doubles or rare letters. Count empty-list rejections and the frequencies of lone-card and two-card pauses.

At each of the three original lengths, both encodings must pass their own rule on the supplied pair with unknown membership, and both routes must agree. Measure how often the *other* rule can also fit with any permitted reassignment, separating identical wires from actual alternative assignments. At c3 additionally test whether the retained card can change first-event pause status under the true rule, by forcing alternative feasible retained owners. Check those branches by direct list construction. For the first two pairs per setting also search the full Finnish word-start collection under both rules and both encodings. Require the exact planted prefixes, with multiplicities, to be present under the generating rule. Count accidental alternatives. This is diagnostic power on supplied examples, no gate, no inference about unsupplied letters. Same caps.

### Follow-up 7 — Could a missing line have shifted the rest of the verse?

The substitution bound does not cover a single skipped or inserted stretch. Test one arbitrary break in each 64-event excerpt. Choose any split 1..63 and take the two pieces independently from anywhere in the normalized Finnish source or its stripped version, mixing freely. This includes any one omitted span, and also two unrelated fragments. First drop all counts and all draw conditions, retaining only equal-card implications within and across the pieces. Index all equalities on either side of the split and intersect on the common card owners. If any strings remain, check the named capacities and actual pause rule on the full 64 characters, then pair surviving panels with shared membership as before. No alignment, omitted text or replacement letters will be inferred. No other sources.

Check the equality search by a reverse traversal and tiny exhaustive splits, and inject split Finnish excerpts. The free-equality step is invariant on all 17 packets and three stops. A complete zero here is sufficient for exclusion and stronger than a timing failure. Otherwise report only the checked scope. Keep the two-million distinct joins per cell after compulsory indexing and 1,500 CPU seconds per route.

### Follow-up 8 — What if some printed cards were copied incorrectly?

Fixed after the source-substitution calculation. Here the **verse is fixed** and it is observed card labels that may be wrong. Treat each panel separately at all 64 supplied events, then bound the total for a common pair. At a double, the preceding predicted full ordinal is known. Delete that list index even if its printed card is wrong. The new full ordinal is q plus one if the preceding ordinal is at most q. At c3 allow either no deletion or deletion at any initial ordinal of the first letter. Even allow incompatible retained owners between panels. This broadens the model. Optimize agreement within each ordered letter group independently, allowing competition for a slot to be ignored across letters. The best common subsequence of feasible (ordinal, slot) demands, weighted by repeated hits, upper-bounds agreements. Recheck by dynamic programming over all physical slots. Check tiny layouts by enumeration and Finnish practice examples with known misprints.

Use the original six settings, 64-eligible starts and 16 original comparison packets under pause and always. Sum separate minimum losses as a bound for every pair. To sharpen it, take the largest integer threshold whose entire set of distinct pairs with summed separate losses at most that threshold contains at most 10,000 pairs. Check all such pairs with each letter's demands combined across the two panels. All other pairs cost at least threshold plus one. Report the resulting **lower bound only**, even if attained in the relaxation. This bounded inequality does not require solving for any assignment or predicting replacements. Same 1,500 CPU seconds per route and overall join limit. It does not change the main decision.

### Follow-up 9 — When is a pause invisible even with the right book?

The practice pairs show that identical outputs dominate cross-rule compatibility. Compute the **exact** same-book fraction over all ordered pairs of eligible offsets, at each length and stop. Sample offsets independently with replacement and the book uniformly over multiset permutations, conditioning on both 64-event excerpts being legal as in Follow-up 6. At c1 there is one reset. At c3 the retained owner has weight equal to its named group count out of 83, shared across the pair. Compare pause and always ranks while the two outputs still agree. Any first rank difference forces unequal cards because both lists are then identical. Thus counts factor into products of eligible one-panel counts for each initial owner, independent of all other book details.

Report exact counts for absence of pauses, presence of pauses but no later non-singleton choice, and equal outputs despite a later choice. Independently check by comparing physical lists, and by finite enumeration of small books. These synthetic fractions describe distinguishability at a fixed book only. They are invariant to relabelling and do not measure feasibility of a second book.

### Follow-up 10 — What supplies the short pause matches?

Before classifying any surviving text, separate material inside the Finnish Gutenberg start/end delimiters from the surrounding material. Work on normalized offsets and category counts only. Split the three individual E4 pause hits and the longest joint pause pairs in each cell by whether they are wholly inside the publication. Count singleton, two-card and initial-deletion pauses. Test whether a pair also has an always-draw layout, and whether it can avoid each pause type using a different retained owner. Compare the same classification at each original packet's own longest lengths. Include duplicate offsets. Check every retained-owner claim by two list constructions with explicit replay. Reuse the boundary counts as checks. This is post hoc attribution only. The original source includes everything.

### Follow-up 11 — Can rearranging the book hide the pauses?

Final synthetic identifiability check, fixed after the exact same-book calculation. At 64/64 events, use the same distribution of legal Finnish offset pairs and initial roles as Follow-up 9, with pause as the generating rule. Bound the fraction of cases where **any** always-draw book could give the same output. At each event predict the ordinal under either policy, deleting the previous predicted index on a double. For two occurrences of one letter, including across panels, both ordinals must have the same ordering (less, equal or greater) under the two policies. A disagreement proves that no placement works. Even allow the alternative initial c3 owner to differ by panel and ignore whether the retained card is ever printed. Treat compatible cases only as an upper bound. The same-book probability gives a lower bound.

Use bitsets for all ordered source pairs, sharing the generating initial owner and ordinal and integrating it with its exact weight. Verify the count by interchanging traversal or representation, checking small paired books and a direct sample of offset pairs, and recover the same-book lower endpoint independently. No unprovided or actual text. If this succeeds, the remaining unknown choices concern other texts and different rules outside W806. Same per-route caps.

**Weighting correction.** After seeing the first two stops under a uniform initial ordinal, I fixed this additional check. A uniformly shuffled multiset at a fixed retained **slot** g gives owner x weight m/83, but conditional on owner x the rank r has weight C(g,r) C(82−g,m−1−r) / C(82,m−1). Here m is its count. The first calculation averaged over the slot as well. Keep that value labelled separately and integrate the exact rank weights for g=5 in D9 and g=68 in D82/D83. Exhaust all small layouts at every g, and require the fixed-slot counts averaged over g to agree with the first calculation. This correction does not change the direct Eye tests or Follow-up 9, which needs only equality with the initial owner.

### Follow-up 12 — Does arbitrary spacing fail even on a single opening?

Before running the draw law on the arbitrary-space placements of Follow-up 3, give each panel its own book. At raw c3 retain c2 and allow zero, one or two cursor advances from the specified stop. This covers c3 reset and all possible cursor counts after two c1 events. Ignore those events' other constraints. Test the common 62 events under pause and always for all three stops, all original packets and all placements. Check decisions independently and replay any positives. Count distinct stripped starts as well as placements and strings. Independently of draws, measure the smallest number of shared cards with disagreeing owners between any two locally admissible strings. If possible isolate a short set of shared cards already excluding all pairs. Cross-check by direct counts and bitset intersections. Same caps. This last test distinguishes a contradiction within an opening from one requiring the pair, without changing the source or assigning unsupplied letters.

</details>

## What was run

For a short independent verification, run `python3 -B scripts/work/W806/verify.py`. This [standalone checker](../../scripts/work/W806/verify.py) needs only the public text, trigrams and [four proof rows](../../results/work/W806/certificate.json). It verifies the repeated cards and counts remaining starts directly.

All code is in `scripts/work/W806/`. From the repository root, using the existing Python 3.9.6 standard library and Apple clang++ with no installations, run the following in sequence. The shared libraries go only in generated storage. The indexed run replaces the slower optional `boundary.py --owner-only` traversal. Each script checks its own controls or uses those in `practice.py`.

```sh
mkdir -p generated/work_W806 results/work/W806
export TMPDIR="$PWD/generated/work_W806"
export CLANG_MODULE_CACHE_PATH="$TMPDIR/cache"
for file in compare spacing cost misprints hide
do
  clang++ -std=c++17 -O3 -Wall -Wextra -shared -fPIC "scripts/work/W806/$file.cpp" -o "$TMPDIR/$file.so"
done
for file in practice screen compare boundary spacing cost certificate power splice misprints invisible attribution hide spaced_draws verify verify_roles
do
  python3 -B "scripts/work/W806/$file.py"
done
```

[Input and menu receipt](../../results/work/W806/screen.json). The two indexed input files agree at all 1,036 glyphs. The deal, matched states, dealt cards, common pair and exact fork points all check. [W709](../../scripts/work/W709/w709lib.py) supplies normalization, group counts and draws. [W743](../../scripts/work/W743/) supplies the physical encoder, Finnish normalization and size check, independent step, deal, panel reconstruction and partition enumeration. I adapted the linear parts of [W742](../../scripts/work/W742/) input and capacity checks to avoid its unrelated rotation library.

The normalized Finnish source has 539,802 characters and 71,536 eligible offsets, giving 5,117,399,296 ordered pairs before indexing in each cell. At lengths 20, 24, 40 and 64 they give 62,236, 64,828, 68,852 and 70,726 different excerpts. Group counts in FI30 order are `6 1 1 1 5 1 1 2 6 2 4 4 2 5 3 2 1 2 4 5 3 2 1 1 2 1 1 3 1 10`. Eleven letters have one card and seven have two.

**Why the test is exact.** At every visit after the first the last card belongs to the last supplied letter. Thus, for group size m, the eligible count is m minus one on a double and m otherwise. At c3 there is one more comparison against the owner of the retained card. Names other than the first supplied letters have identical first-draw behaviour, but the retained slot must still be reserved for a legal owner. For an observed slot v, a reduced-list choice q skips over a deleted group member below v exactly when that member was deleted and its slot is less than v. This fixes the full ordinal. Consecutive forced entries of ordinals i and j need j−i−1 entries between them. Sentinel ordinals −1 and m cover the ends. Subtract the retained card in its own gap if it has no ordinal.

`ordered.py` fills these interval demands by increasing right endpoint, using the first available slot in each interval. Given any solution, if a later demand uses that earlier slot, exchange the two slots. The later demand still accepts the larger slot because its right endpoint is at least as large. This proves the greedy decision. The independent route builds descending lists, explicitly removes the last list position on a double and uses augmenting paths for the vacant entries. It sorts each gap after assignment. Either construction gives complete groups with the required order, so replay can test each choice directly.

## Results

### Controls and the fixed decision

[Controls](../../results/work/W806/controls.json). The finite checks used 1,761 named layouts with 108,576 exhaustive small queries and 434 larger queries. For sizes (1,2), (2,2) and (1,1,2) they enumerate every three-event text and card pair split 2+1 over all stops and reset cards or none, with all three rules. Larger tests use (1,2,3) and (1,2,2,3) with all layouts and sampled queries. Both decisions agree with direct generation, including failures from competition for slots. The 48 full-sized pairs comprise 30 pause positives, six always positives, six separate successes with incompatible card owners, three c3 forbidden starts and three impossible c1 doubles. There is no initial prohibition at c1. In the positive encodings, 117 events used lone-card groups and 24 doubles left one choice. Of 201 deletions (three at reset), 106 removed a lower card and 95 a higher card. Direct small joins agree with both indices on 900 pair tests. Practice checks took 3.24 CPU seconds before the index tests.

The table counts starts including multiplicity. E1 is tested for 24 events and E4 for 20. The free column applies at all three stops. All six pause cells and all six always cells have zero E1 survivors, so no pair even reaches the joint layout check. At both 40 and 64 events neither side passes free choice.

| Start | Panel | Free | Pause D9 | Pause D82 | Pause D83 | Always, each stop |
|---|---|---:|---:|---:|---:|---:|
| c1 | E1 | 0 | 0 | 0 | 0 | 0 |
| c1 | E4 | 400 | 0 | 0 | 0 | 0 |
| c3 | E1 | 32 | 0 | 0 | 0 | 0 |
| c3 | E4 | 3,373 | 0 | 2 | 1 | 0 |

For E1 at c1, equal-card checks first reject 67,015, 4,193, 302 and 25 offsets at events 12, 13, 21 and 22 respectively. The sole remaining offset already exceeds a named capacity at event 15. At c3 these checks leave 52 offsets, then capacities remove 20. On D9 and D82 the 32 remaining offsets all fail ordinal consistency. On D83 31 fail there and one fails order. Reasons for branched calls are from the last failed branch, with every branch checked before rejection.

All 16 original comparison packets also give zero joint pairs. Free choice is invariant under the global bijections and deck permutations. It suffices to check their equality diagrams, including the retained card. The 102 stop/frame/packet decisions were checked by both routes, comparing exact sets and weights, in 5.27 and 8.84 CPU seconds for the scans (15.37 seconds elapsed including checks). After adding practice-only options I repeated the main controls and screen. The receipts match apart from timings. The supplied-text decision produced no literal decoded panel to read.

### Follow-up 1 — Individual E4 hits

[Comparison receipt](../../results/work/W806/compare.json). Both D82 excerpts used singleton pauses (one and two respectively). The D83 excerpt used five. None required a two-card pause. With a draw at every event their first failures are at events 13, 19 and 12 respectively. With pauses **all three fail at event 21**. They have one offset each.

Across the 24 directional counts the actual maximum is two. The inclusive ranks are 599/10,000 for relabelled bodies and 171/10,000 for random heads. The second alone crosses .025. This misses the stated two-control rule. The score was chosen after seeing the short hits, and a short match does not establish that a generator paused. The two compiled checks agree on 185,659,140 individual comparisons per law including the original packets. Python rechecked 15,567 positive cases in the union. The native routes took 30.94 and 42.10 CPU seconds, with 107.19 seconds elapsed for the complete comparison.

### Follow-up 2 — Longest equal-length pairs

[Boundary counts](../../results/work/W806/boundary.json). Each cell shows the largest common length, followed in parentheses by the number of distinct pairs and then the number of offset pairs. A longer fit would restrict to a fit at the next event, which the two routes rule out.

| Setting | Pause | Always |
|---|---:|---:|
| D9 c1 | 9 (1,506 / 4,510) | 9 (1,689 / 5,034) |
| D82 c1 | 9 (323 / 976) | 9 (343 / 1,022) |
| D83 c1 | 9 (30 / 45) | 9 (8 / 13) |
| D9 c3 | **11 (7 / 8)** | 8 (1 / 4) |
| D82 c3 | 10 (16 / 37) | 10 (4 / 8) |
| D83 c3 | 10 (1 / 4) | 7 (38 / 257) |

At c1 free choice reaches 18 (3 / 3), then no shared-owner hit. At c3 it reaches 19 (5 / 6), then all four shared-owner pairs exceed capacity. At c3 D9 with pauses, 98 pairs pass shared names and possible shared ordinals at length 12. Full checks reject 94 on ordinal consistency and four on capacity. Among the 16 comparison packets, maximum pause lengths were 10 (three packets), 11 (eight), 12 (four) and 13 (one). Always maxima were 9 (eleven) and 10 (five).

I stopped the slower owner-only traversal during the first c3 comparison packet after all actual settings had finished (668.28 CPU seconds at the last actual cell). That partial traversal supplies no comparison result. The indexed version checks both sets of admissible ordinals and retained-owner masks before joining. It reproduced the actual boundaries and finished all 102 cells for each policy in 355.63 CPU seconds, including 1,040 small index checks. At most 13,813 pair tests per cell and policy. The observed maximum is tied or exceeded in 13 of the 16 comparison packets.

### Follow-up 3 — Arbitrary spacing

[Placement counts](../../results/work/W806/spacing.json). The common 62 events give 340 placements (324 different expanded strings) for E1 and 5,975 (5,860 strings) for E4. **No pair agrees on every shared owner.** Each placement uniquely fixes the source anchor at the interior cut by the number of letters consumed to its left. Both routes cover every cut anchor in the 468,256-letter sequence. They assign a space or take the next letter at the expanding end, with repeats forced. The reverse route uses first visits in a different expansion order. Both give exactly the same sets of start and space masks. This rules out even mixtures of arbitrary inserted spaces and mid-word starts with the specified capacities.

The order of expansion only changes time. The primary visited 26,482,237,881 and 96,337,294,903 partial states respectively, the reverse 26,478,141,750 and 96,341,439,808. Both verified 101,052 tiny choices and 72 practice excerpts. The initial practice buffer filled before the eye run. I increased it from 500,000 to four million entries and checked the known placement directly in that buffer. All controls then passed. The routes took 426.09 and 463.59 CPU seconds. All 102 packet/stop/frame diagrams coincide for this subwindow.

### Follow-up 4 — Substituting source characters

[Erasure bounds](../../results/work/W806/cost.json). At either reset, at least **40 of 128** supplied characters must be dropped just to have consistent names on every card. With the named group sizes the minimum rises to **42 of 128** in both frames. Seven c1 pairs and two c3 pairs attain the first minimum. One pair per frame attains the second. These are exact minima for dropping observations with free choice. The true draw rule could require more changes.

For card v, let a and b be the two vectors of letter counts. The added loss on merging is max(a)+max(b)−max(a+b). Bitsets represent the right-side strings where max(b)−b[x] is below each threshold. This permits simultaneous integer addition of losses across all 70,726² distinct pairs. A second traversal swaps sides and maximizes retained votes. Only a pair whose unlimited-size loss could tie or improve the current bound needs a capacity check. Expand each named letter to its number of available slots. Assign observed cards to distinct slots at cost equal to the observations of other names. For every matching, column prices are nonpositive and row plus column price never exceeds edge cost. A direct recount equals that dual lower bound.

There were 3,837 and 274 capacity checks at c1 and c3, then 343 and 182 in reverse with the first bound supplied. Both sets of minimizing pairs agree. Controls cover 7,500 tiny pairs against every assignment and 252 planted edit counts. Both traversals together took 51.70 elapsed seconds.

### Follow-up 5 — A short check by hand or script

[Certificates](../../results/work/W806/certificate.json). Number supplied events starting at **1** within each frame. In each row require the two letters in every displayed pair to agree. The last column gives remaining word starts after adding each requirement. No three equalities suffice in any row.

| Panel and frame | Required equalities | Remaining starts |
|---|---|---|
| E1 c1 | 1=12, 4=13, 5=22, 16=29 | 4,521 → 328 → 32 → 0 |
| E4 c1 | 2=19, 5=35, 7=30, 15=25 | 5,059 → 398 → 33 → 0 |
| E1 c3 | 2=11, 5=19, 13=35, 14=27 | 6,430 → 514 → 54 → 0 |
| E4 c3 | 2=35, 3=37, 4=8, 5=28 | 4,881 → 313 → 14 → 0 |

For example, every E1 c1 candidate has to repeat its first letter at event 12. Only 4,521 starts do that. Three further checks empty the set without using the generator or counts. With all 539,739 normalized starts or all 468,193 stripped starts, five equalities suffice and four do not, for every row. The second test marked all smaller subsets witnessed by actual substrings. The certificate checks took 33.33 CPU seconds.

For E4 c3 the first extension failure is particularly simple. Here the numbers (slot, ordinal) are zero based. For D82 one excerpt requires (6,3) then (36,1) at events 1 and 21. Another requires (68,0) then (36,1) at 17 and 21. Each reverses B order for one letter. D83 requires (21,2) then (36,2) at 18 and 21, giving the same ordinal to two different cards. Direct gap enumeration and the physical prefix constraints agree.

### Follow-up 6 — Power on supplied practice pairs

[Practice results](../../results/work/W806/power.json). All 3,072 accepted pairs passed with both generating rules at each stage. Forty-two draws of a pair and book were discarded because a single-card letter doubled. Of the 1,536 c3 pairs, 20 began with a deletion that forced a two-card pause in at least one opening. No accepted pause example could flip its initial pause status at any of the tested lengths while retaining the same observations and supplied letters.

| Events | No pause | Identical printed pair | Pause also fits always | Always also fits pause |
|---|---:|---:|---:|---:|
| 24 / 20 | 1,903 | 1,943 | 1,953 | 1,960 |
| 40 / 40 | 1,408 | 1,431 | 1,431 | 1,434 |
| 64 / 64 | 951 | 971 | 971 | 973 |

At 64/64 there were 3,336 lone-card and 1,774 two-card pauses. In two cases the always output differed from pause under the true book yet admitted a pause explanation with a different book. The reverse happened zero times. In the 12 full-source practice searches per generating law all true passages survived. Under the generating rule two trials per law had extra distinct pairs at the short stage, none by 40. At 64 one trial per law still had three equivalent offset pairs. Initially the practice driver requested joint counts from the individual-only always comparison. I added a practice option to run its joint check and restarted the controls. The completed run took 75.85 CPU seconds.

### Follow-up 7 — Two arbitrary fragments

[Split results](../../results/work/W806/splice.json). Even with no count restrictions, no 64-event panel in either frame can be assembled from two contiguous pieces in the tested books. Of 63 split points, the two halves have some individual support at 0, 1, 6 and 3 splits for E1 c1, E4 c1, E1 c3 and E4 c3 respectively. All fail across the break. Forward equality masks and reverse longest-consistent runs agree after 161,280 exhaustive small split choices and 72 Finnish injections. The routes took 4.62 and 2.85 CPU seconds. This allows mixing stripped and normalized pieces. It does not combine a break with arbitrary re-spacing inside each piece.

### Follow-up 8 — Misprinted card labels

[Lower bounds](../../results/work/W806/misprints.json). For the six settings in the order D9 c1, D9 c3, D82 c1, D82 c3, D83 c1, D83 c3, the counts of necessary wrong **printed cards** out of 128 are at least 51, 50, 52, 50, 52, 51 under pause and 51, 51, 53, 52, 52, 51 under always. These are conservative lower bounds. They assume the correct original supplied words and carry forward the card that should have been printed.

For a group of m cards, requiring slot v at ordinal j is possible only if 0 ≤ v−j ≤ 83−m. Across increasing ordinals these differences cannot decrease. Identical demands count with multiplicity. A maximum-weight chain gives the best local agreement. The second calculation selects m slots from 83 by a take-or-skip recurrence. Neither needs a global book. Combining the demands of the best separate pairs raised their losses above the first omitted score in every actual cell. The 96 control cells per rule gave lower bounds of 49–54 under pause and 49–57 under always. The two calculations agreed on 720 tiny tests, 216 practice error counts and every scanned score. In the 102 cells, they refined 522,592 pause and 524,751 always pairs total, never over 10,000 per cell and rule. The routes took 87.72 and 230.27 CPU seconds, plus 3.73 shared.

### Follow-up 9 — Exactly when the two policies agree

[Exact counts](../../results/work/W806/invisible.json). The fraction giving **identical outputs on the same book** is 63.22–64.62% at 24/20, 46.96–47.77% at 40/40 and 31.72–32.44% at 64/64, across six settings. For example, D9 c1 has 5,045,260,900 legal 64/64 offset pairs. Of these 1,601,440,324 never pause. Another 24,423,360 pause only when no later choice remains on that panel. No other pair gives identical D9 c1 outputs. At D82 c1, 10,743,341 more pairs coincide despite a later choice.

The comparison uses the first unequal rank criterion and, independently, physical lists. All 65,610 tiny tests and 424,356 first-letter cases agree. The count took 35.20 CPU seconds. A retained 5 has owner x with probability m[x]/83. At c3, multiply the two panel counts **within** owner x before weighting them. The denominator for c3 thus has an extra factor of 83.

### Follow-up 10 — Where the short hits come from

[Attribution](../../results/work/W806/attribution.json). The Gutenberg-delimited material occupies normalized offsets [780, 522256). One of the two short D82 E4 hits is outside it. Both remaining hits are inside. None needs an initial two-card pause. The seven distinct longest D9 c3 pairs (eight offset pairs) are all inside, and **every one needs a two-card pause at the first event** in at least one opening. None fits the always rule. Thirteen of 16 D9 c3 comparison packets likewise have some longest pair needing an initial pause. This is a feature of the short fits. The maximum length remains ordinary among comparisons. The repeated checks of all compatible retained owners took 208.63 CPU seconds.

### Follow-up 11 — How much can changing the book help?

[Bounds](../../results/work/W806/hide.json). In the practice source, a pause output can also be generated by an always-draw book in the following fraction of legal pairs. The lower endpoint uses the same book. The upper endpoint allows every order-preserving explanation, including some that may violate gap capacities. Percentages are rounded.

| Setting | Same book | Upper bound allowing a different book |
|---|---:|---:|
| D9 c1 | 32.22556% | 32.23955% |
| D9 c3 | 31.72365% | 31.73742% |
| D82 c1 | 32.43850% | 32.45312% |
| D82 c3 | 31.93299% | 31.94853% |
| D83 c1 | 32.30713% | 32.32450% |
| D83 c3 | 31.80396% | 31.82096% |

In each case changing the book can add less than 0.018 percentage points. This explains why all 971 pause positives that also fit always at length 64 in Follow-up 6 had identical outputs on the true book. It does not prove that the endpoints coincide.

For each eligible offset, the map from predicted pause ordinals to predicted always ordinals for each name must be strictly increasing and single valued, including across panels. The two routes enforce this by intersecting compatible positions and by taking the complement of conflicting positions with the maps reversed. The first c3 event either removes no card from its group or skips a card before or after the one selected. If the reduced-list rank is q then deleted ranks 0 through q have the same effect. Sum their probabilities with the fixed-slot weights above. For different initial names x and y, the weight of deleting neither is (83−m[x]−m[y])/83. For one common name x it is (83−m[x])/83. Only the generating rule must share its initial role in this upper bound.

Both routes agree at every offset, recover the Follow-up 9 lower endpoints and reproduce the uniform-slot result when averaged across all slots. The initial random tiny sample had no competing physical pair to test. I replaced it with all length-two pairs on six cards, giving 13,365 positive physical comparisons. Direct order comparisons checked another 24,483 pairs. [Fixed-slot replay](../../scripts/work/W806/verify_roles.py) compares the corrected weighting to 481,680 legal ordered pairs under every placement of a six-card book. The corrected routes took 86.80 and 116.51 CPU seconds. This is a result on supplied practice text only.

### Follow-up 12 — Individual openings with arbitrary spaces

[Spaced draw tests](../../results/work/W806/spaced_draws.json). The 340 E1 placements start at 133 different stripped offsets. The 5,975 E4 placements start at 1,053. **Neither panel has even one 62-event hit** under either draw convention at any of the three allowed cursor advances. The same holds for all comparison packets. There are 306 panel/packet/stop/advance cells per rule, 238 after identifying D82 advances 1 and 2 with D83 advances 0 and 1 respectively.

Even ignoring draws, the two sets of individually feasible strings disagree on **at least 12 of 21 shared card owners**. Of 1,898,640 distinct ordered pairs only 17 agree on as many as nine. The four raw (E1 c, E4 c) equalities (24,24), (20,6), (54,17) and (61,7) already empty the join. A bitset count and direct comparison agree on the entire distribution. Reconstructing the placements and checking these bounds took 411.76 CPU seconds.

## Limits

These exclusions assume each printed card has one fixed owner. The timed tests additionally use the specified sizes, B order, rounded draws, previous-card removal and resets. The four-equality proof does not need those additional assumptions. Other Finnish passages, changed ownership, more complex edits and W743’s search without a proposed text stay open. The 11-character match gives no reading. No fitted recovery, gate or unprovided message text was involved.

I stopped here because the repeat requirements themselves exclude every eligible source start in both frames, independently of timing. Neither moving the pauses nor trying more group assignments can restore these passages. The separate spacing, fragment and error tests address the main ways the supplied passages could have been misaligned. Further source or rule choices would be a different work item.

## Next

If a different Finnish source is independently motivated, first apply the four-equality filters in `verify.py` to it. This costs under one CPU minute for a source of comparable size. Only surviving starts would need a draw test.

WORK_SUMMARY id=W806 verdict=NOTHING readable=no gate=none eye_data=yes minutes=52
