# W553 — Decide end insertion driven by first visits (Codex worker, GPT-6, 2026-12-12T14:24:04Z–2026-12-12T15:23:55Z UTC)

## Result

Every two-state first-visit rule fails. The best needs 59 shared positions on 83 cards, even when each panel can start in a different state and order.
East 3 alone needs 35. With six states every panel can fit 27 individually, but East 3 and West 3 cannot share 30 even with different machines.
Two-state rules still fail if they can use exact visit numbers, or separately if they can make two exceptional updates per panel.
Even ignoring the opening 24 draws and selectively forgetting those visits cannot rescue the original two-state model.
These are capacity results for fixed absolute reading positions. They give no decoder or plaintext.

## Test as fixed before running

Use batch 27 E, cross-check JSON triangles, physical rows and CSV via W539. Omit only raw 0, keep 66, count visits afresh per panel. Use independent arbitrary initial permutations of 83 distinct cards and one shared set of absolute zero-based read positions. For each draw emit, remove, then insert according to the pre-update state and whether this card has already appeared here. Enumerate 4⁴ shared tables (rows 0-new, 0-repeat, 1-new, 1-repeat with choices F0,F1,B0,B1), including redundant states and constants, × 2⁹ start vectors in natural panel order. No order inference or text recovery.

Cache both starts per panel. A return needs one position determined by the last insertion of the card and the last insertions since then. A first visit needs any point in the untouched interval. Union forced masks then stab unhit intervals by earliest finish. Record exact return and full minima, histograms, 27 and 30 decisions and disjoint lower witnesses with matching abstract cover. Use lexical ties. Recompute all costs via explicit pile lists, separate transition logic and reverse greedy. Reject a budget only if the global minimum exceeds it. Above 30 gives NOTHING, otherwise report capacity only. Failure of controls, disagreement or incomplete enumeration gives UNCLEAR. This is a deterministic family test with no statistical inference.

Check every walk on 1–5 cards at lengths 0–5, including doubles, by physical subset minima. Quotient card names by first occurrence and reuse identical insertion words. Check 24 full-size supplied walks with both starts available, arbitrary independent decks, 66 heads, no doubles, banks alternating 27/30, SHA256(W553|plant|case) big-endian for cases 0–23. Include constant controls. Require all supplied reads legal and the computed minimum no larger than the bank. For each reject both a cover of minimum size minus one and a supplied bank stripped of a forced point under that law.

Prior overlap checked in notes/IDEAS.md (1163-MTFRANK27 printed ranks, October 11 move-to-back and October 13 recency bounds), data/research-map.json (move-to-front and endpoint terms) and WORK_W539. W539 supplies the rank theorem and clock schedules. A common binary clock need not represent feedback from panel-specific visit histories. No identical test found.

### Follow-up 1 — private machines and more memory

East 3 alone needs 35 with two states. Remove both sharing assumptions, allowing each panel its own table, state and bank. For each panel find the first state count from 1 through 5 permitting 30 and 27, stopping at both crossings or the cap. Also count return-only survivors and record exact minima at each tested size. Enumerate reachable rooted Mealy machines by first discovery in row order, including all outputs. Smaller reachable machines subsume extra unreachable states. Independently check the catalogue and costs with a second method (unrestricted labelled enumeration where tractable, otherwise a different canonical order), replay winners and test on supplied packets. No exclusion above a tested cap. A private fit only removes an obstruction.

### Follow-up 2 — keep the shared bank

For sizes 1 through 5, take all private return masks of size ≤30 for E3 and W3, then test union size ≤30 and ≤27 by two independent methods. Include smaller machines. If necessary add panels one at a time in decreasing two-state private demand (natural tie order), retaining all distinct feasible unions. Check first-visit constraints if a full return-only combination survives. Stop per budget at the first return-only nine-panel survivor or size 5. Limit to 10 million distinct unions per stage and 900 seconds per search, incomplete means UNKNOWN. Test the joins on supplied sets and tiny brute products. An empty join excludes even unrelated tables with independent starts. No plaintext or deck fitting.

For Follow-up 2 the catalogue continues beyond a private crossing wherever the join needs masks. Keep both reflections, storing one representative per return mask for reconstruction. Save compact counts and reproducible checksums rather than bulk masks. In both extensions report minima at exactly m reachable states and carry smaller sizes forward for at-most decisions.

### Follow-up 3 — distinguish second and later returns

Keep two states. Instead of one bit, give the table the exact occurrence ordinal of the just-emitted card, including the current draw. The same side/next-state decision must apply for a given state and ordinal. Try both independent and shared tables. For a stronger necessary condition, use any panels or prefixes and let their tables be completely independent while retaining a shared 30/27 bank. First choose the longest prefix before any card reaches ordinal 5 on each panel. Use full panels if needed, in increasing maximum ordinal within descending two-state difficulty where feasible. Enumerate private tables by first use of each transition, allowing a free starting state by renaming, counting multiplicities for unused cells. Exhaust mask joins until either empty (exclusion for full shared and private laws) or all panels pass the relaxation. If nonempty test shared tables on those same panels, keeping the others as necessary if tractable. Check power on supplied walks, compare to literal tables on reduced alphabets and repeat the decisive enumeration independently. Limit 600 seconds per traversal, leave unfinished decisions UNKNOWN. This probes extra per-card memory without changing absolute readers.

### Follow-up 4 — six reachable states

The five-state East 3 boundary (27 forced, 28 complete) makes one further state informative. Test the six-state East 3 minimum and whether any shared six-state table can serve East 3 and West 3 on one bank of 30 or 27, independent starts. Include all roots reachable from East 3. If fewer than six are reachable, the pair has private sizes ≤5 and ≤6, respectively. Test the extra West 3 state in this case too, or explicitly leave the disconnected case open. Prefer the stronger private-table mask join if feasible. Include reflections and check necessary return conditions before intervals. Use independent enumeration and independent pair checks. Require agreement with both previous five-state catalogues and supplied controls. Time a partial block for planning. Cap per implementation per panel at 2,100 seconds, stop before the overall reporting reserve. If too costly, narrow to the exact subclass with both input transitions permutations, plus the private ≤5 catalogues. No extrapolation from an incomplete traversal.

For the large join use two exact filters. On the first path, if masks have sizes a,b and union at most k then their Hamming distance is at most 2k−a−b. Among that number plus one disjoint blocks one must agree exactly. Test every indexed candidate and count each pair at its first agreeing block. Alternatively traverse a bit trie, pruning a prefix only if it has >k−b first-only bits or >k−a second-only bits. Check the full union at leaves. Test both against Cartesian products and actual supplied masks. Count all pairs at 30 and both budget decisions. If ≤30 unions exist, independently test the surviving pairs against first visits by retrieving all relevant transition witnesses, within the same caps, or mark interval feasibility unresolved.

### Follow-up 5 — a short, checkable obstruction

Find the shortest contiguous single-panel span forcing >30 (and >27) positions for every two-state rule, disregarding everything outside. Allow any incoming order and state. First keep the true visit flags, then recompute them from the start of the span and use a direct length scan for this second convention, which need not be monotone under restriction. Check also whether an obstruction survives wholly after clock 23. Use internal returns alone, then all first-in-span intervals. Give endpoints, costs for the winning span, and boundary checks via a separate implementation. A span with true flags certifies the original rule locally. Recomputed flags test independent restarts only. No obstruction found means no such single-span proof under that convention. In addition verify the global 59 lower bound without the optimizer, using per-panel rank bits for every table and both starts.

### Follow-up 6 — exceptional state updates

A misclassified visit could change the end, the next state, or both. Keep all draws and true visit flags, but allow up to two arbitrary exceptional (end, next state) actions per panel, including all resulting downstream changes. Allow independent two-state tables and starts as in Follow-up 2. On E3/W3 test return-mask compatibility at 30/27 after zero, one and two exceptional clocks using two traversal methods. Record exact private return minima and distinct masks at 30. Test against brute faults on short walks and injected faults on full plants. Count all pairs by both indexes. If any survive, report necessary compatibility only, no exclusion for that cap. Limit 600 seconds per panel and traversal. An empty join is sufficient to exclude any shared policy with this error tolerance.

### Follow-up 7 — arbitrary opening treatment

No individual span after the first 24 draws excludes 30. Ignore those draws entirely for rank and order constraints. Allow a new arbitrary incoming order and state, independent two-state rules per panel, and any subset of labels actually seen in the first 24 to retain their visited flag. This covers both reset conventions, every intermediate reset time and selective forgetting. Continue normal flag updates on [24,end). Test E3/W3 shared return masks at 30 and 27, extending by E4 and then E2 only if needed. Enumerate all relevant flag subsets (absent suffix labels irrelevant), checking independently against direct first-in-suffix choices. Use supplied suffixes and tiny subsets as controls. Stop at the first empty pair join, else test every pair of the four panels and leave compatibility only. Limit 600 seconds per traversal. This is the last planned extension.

Follow-up 7 implementation detail, fixed before joining any suffix pair. The provisional W3 catalogue has millions of small masks. Only the two yes/no decisions were requested for this relaxation. Stop a positive comparison once one actual mask pair is verified at 27 (it then fits 30 as well). If necessary exhaust the lower threshold separately. Keep full negative checks. Store concrete mask witnesses and report no counts of qualifying pairs for early successes.

At 27 the dedicated E3/E4 index traversals found zero pairs, so later pairs only need the 30 decision. For W3/E4 and pairs involving E2 use the same positive stopping rule at 30. The original E3/E4 30 enumeration remains unchanged.

### Follow-up 7 refinement — common bank across the four suffixes

The six pairwise decisions at 30 are positive but E3/E4 have only 33,472 compatible pairs. Test their actual unions against E2, then W3, retaining every distinct union of size ≤30. Keep all other assumptions of Follow-up 7. Check the same lists via the two join indexes and controls, stopping at an empty stage, with a 10 million distinct union cap and 600 seconds per traversal. Empty proves impossibility at 30. A survivor would show only compatibility on these returns. No other new variants.

## What was run

Use Python 3.9.6 with assertions and C++17 at -O3 from the repository root. Create results/work/W553 first if absent. All randomized controls use the batch SHA256 convention. The join, pairs, span, fault and merge controls use their respective arm names and zero-based case indices, as do plant and ordinal. The six-state accelerator uses ARM64 NEON. Sources are in [scripts/work/W553](../../scripts/work/W553/), compact receipts in [results/work/W553](../../results/work/W553/). Commands below use a local compiler temp directory and regenerate intermediate catalogues only under generated/work_W553. For the two panel jobs, run separately or concurrently.

```sh
d=scripts/work/W553
python3 -B "$d/main.py"
sh "$d/build.sh" catalog
python3 -B "$d/memory.py"
python3 -B "$d/join.py"
python3 -B "$d/ordinal.py"
sh "$d/build.sh" six
python3 -B "$d/six.py"
python3 -B "$d/six.py" 4
python3 -B "$d/six.py" 5
sh "$d/build.sh" pairs
python3 -B "$d/pairs.py"
sh "$d/build.sh" spans
python3 -B "$d/spans.py"
sh "$d/build.sh" fault
python3 -B "$d/fault.py"
sh "$d/build.sh" suffix
python3 -B "$d/suffix.py"
sh "$d/build.sh" merge
python3 -B "$d/merge.py" 0
python3 -B "$d/merge.py" 1
b=generated/work_W553
"$b/pairs" 2 30 "$b/union_0_2.bin" "$b/suffix_5.bin"
python3 -B "$d/audit.py"
```

Measured elapsed seconds exclude builds. Tiny physical checks took 6.62, supplied packets 0.71 and the primary enumeration with replay 25.47. The two five-state catalogues and their replays took 38.01 + 50.09 for E3 and 33.83 + 44.59 for W3. Smaller catalogues each took under a second per implementation. The largest five-state mask comparison took 138.61 including replay. The two decisive ordinal enumerations and joins took 32.94 and 58.38. Independent jobs overlapped.

## Results

### Why this counts readers exactly

All previously drawn cards are before or after a contiguous block of untouched cards. Each pile, seen from its own end, is in decreasing order of last draw time. Removing and reinserting at an end preserves both properties. On a return at clock t to a card last seen at a, count one card for each distinct intervening label whose **last** draw in (a,t) sent it to the same end as the draw at a. Call that count d. The forced absolute site is d after front or 82−d after back. On a first visit with f front and b back cards the possible sites are exactly the inclusive interval [f,82−b]. Every choice there is possible simultaneously with all the others. In a proof one can keep the untouched slots anonymous, assigning each new card to the chosen slot when needed. The slot has a unique original location and has never been assigned before. Unused labels can fill the rest. No initial Eye permutation was determined.

Each distinct forced point needs a reader. Delete intervals containing any forced point. Select the least right endpoint of what remains, delete every interval it hits, and continue. Every surviving interval now starts strictly after the selected endpoint. The intervals causing selections are pairwise disjoint and avoid every forced point, so they prove the lower bound. The selected sites together with the points attain it.

### Primary result

All 1,027 draws were included, 558 first visits and 469 returns. The minimum over all 256 tables and 512 starts each is **59 forced, 59 complete**. There are zero survivors at 27 and zero at 30, even ignoring every first visit. The forced minimum occurs for 24,676 descriptions. Of those, 4,096 descriptions across 16 tables attain 59 overall. First visits add one site in 24,100 of the 131,072 settings and zero in the others. Both maxima are 83. These counts include redundant descriptions.

A concrete minimizing table is F0, F0, B0, F0 with start 1 on E5 alone. It sends just that panel's initial card to the back. The abstract cover is 1–51, 53–55, 60, 61, 63, 66, 82 inclusive. All 59 are forced. See [eyes.json](../../results/work/W553/eyes.json) under `best.complete.solution.witnesses` for one distinct singleton demand each, formatted [low, high, panel, clock, previous clock] with zero-based natural panel indices. Its last witness is E5 clock 104 returning to the head at site 82. The constant front and back controls each give 59 forced and 60 complete as in W539. The receipt gives the joint histogram and both minima for every table in lexical order.

The primary implementation keeps last-clock masks per end. It caches the union of return bits and drops redundant containing intervals before joining panels. The replay builds explicit piles with W539, checks every event, and stabs intervals from the right by greatest lower endpoint. All 4,608 panel/start records and every full cost pair agree.

### Controls

The physical enumeration fixes the identity deck. Relabelling by first use represents all initial permutations since the machine sees only novelty. For each insertion word and equality pattern the set of physical site sequences equals the Cartesian product of the predicted site intervals. Searching subsets by size then gives the same minimum. This checks 159,319 physical walks with insertion words (14,290,875 counting deck relabellings), 6,211 pattern/word/size groups and 129,536 pattern/table/start checks, including empty walks.

For each of 24 plants sample a sorted bank first. Use constant front and back for cases 0 and 1, then uniform tables. Sample starts, shuffle each deck, exchange 66 into a sampled bank site and draw uniformly from the bank, redrawing doubles. All 24 supplied walks passed at every clock. Full demand was 21–27 at 27 and 21–30 at 30. All 24 covers with the final minimizing site removed failed. Each also has a disjoint lower certificate proving no rearrangement can save that last site. All 24 original banks with the first return site removed failed too. [Control records](../../results/work/W553/controls.json) include both miss counts.

### Follow-ups 1 and 2 — private tables

Number the start state 0, scanning rows in state order and giving newly encountered targets consecutive names. This is unique for any rooted accessible transition graph. Unreachable states have no effect. If R(m) counts labelled graphs reachable from 0, subtract from m^(2m) the contributions of reachable sizes j<m, each binom(m−1,j−1) R(j) m^(2(m−j)). Divide by (m−1)! since a rooted automorphism fixes every reachable state. Multiply by 4^m for the outputs. The resulting counts at 1–5 states are 4, 192, 13,824, 1,343,488 and 164,531,200. Both enumerators check the counts. They fix one output bit then restore both reflected masks, including self-reflections only once in the distinct lists.

The first traversal uses new before repeat and sums transition weights over last draws. If a gap has d distinct cards and b last went back, rank is d−b plus 82−d when the anchor went back. The second uses repeat before new and scans gaps backwards, intersecting gap stamps with back clocks. All return histograms, complete counts through forced size 30, minima and distinct qualifying masks agree. Full costs above 30 are evaluated only where needed for the minimum. The per-catalogue histograms use −1 for omitted full costs. Winning codes alternate next state and insertion side, starting in state 0. Both winners were checked on explicit piles. On 24 supplied panels the size 1–2 catalogue unions also equal direct labelled enumeration.

| Panel | Private two-state minimum including smaller machines | First states meeting 30 | First states meeting 27 through size 5 |
|---|---:|---:|---:|
| E1 |23|1|2|
| W1 |26|1|2|
| E2 |29|2|3|
| W2 |24|1|1|
| E3 |35|4|>5|
| W3 |32|3|4|
| E4 |30|2|3|
| W4 |29|2|3|
| E5 |28|2|3|

For E3 the return/full minima with 1–5 reachable states are 41/41, 35/35, 31/31, 29/30, 27/28. W3 gives 33/33, 32/32, 30/30, 27/27, 24/24. First visits matter precisely at the five-state E3 threshold of 27.

With a shared bank, at most four states give 12 × 1,302 E3/W3 masks of size ≤30. At most five give 838 × 124,370, or 104,222,060 pairs. **No union fits 30** at either cap. At 27 the five-state return test gives 4 × 1,068 pairs, again zero. A direct product and a bit index counting sites outside the other mask agree, including all pairs of subsets on five sites and 24 positive joins. Smaller caps fail already on E3. The [join receipt](../../results/work/W553/joins.json) lists state cap, budget, panel, input mask counts, passing pairs, distinct resulting masks and elapsed seconds.

### Follow-up 3 — exact card visit counts

E2 and W2 reach ordinal four but never five. These entire panels need only 4⁸ = 65,536 table descriptions each with start renamed to 0. Defining transitions on first use and weighting by unvisited rows gives the same mask multiplicities as literal tables with last-occurrence scans. This also passed 24 binary and 24 count-sensitive supplied controls. The latter use a separately seeded three-bin rule (first, second, later), arm ordinal, one panel per case in cyclic order.

E2 and W2 individually force at least 26 and 20 sites, respectively. Their 1,204 and 24,124 distinct masks at 30 give **zero compatible pairs in 29,045,296**, checked directly and by the bit index. At 27 the result is 0 of 323,232. Thus even exact visit counts and different two-state tables per panel cannot serve the full packet. Higher ordinals on other panels cannot change these two. This result uses only forced returns.

### Follow-up 4 — six states

Both enumerations covered 5,931,540 rooted transition graphs times 4,096 outputs, or 24,295,587,840 rooted descriptions per panel. The acceleration splits the subset sum for a rank into byte-sized parts and processes 16 output assignments together. Each rank sets a bit in one of 11 bytes. The two paths share this vector routine and enumeration framework. They discover states in opposite orders, derive the gap lists by opposite scans, sum back versus front contributions and reflect opposite output representatives. Scalar recomputation verifies every retained cost, and the 3-state synthetic comparisons and both complete 5-state mask sets match. The pilot used 20,000 graphs in each order on E3 for timing only. The reported counts are from fresh full traversals.

| Panel | Forced / complete minimum | Tables with ≤30 forced | Distinct masks at ≤30 | Tables with ≤27 complete | Seconds, two paths |
|---|---:|---:|---:|---:|---:|
| E3 |26 / 26|268,756|117,940|112|923.881 / 936.652|
| W3 |23 / 23|49,740,822|13,778,164|286,550|991.493 / 995.963|

Thus six is the first private state cap at which **every** panel individually fits 27. But after merging all lower sizes (which add no new masks), [both independent indexes](../../results/work/W553/pairs.json) found **zero of 1,624,996,662,160 pairs** fitting a common bank of 30. The block index visited 55,899,876 candidate entries in 5.92 seconds. The trie examined 670,163,042 leaf entries in 96.51 seconds. Repeated visits and hash collisions count as work only. Both indexes matched brute force on all 21 small subset tests, 24 supplied mask mixtures and the full five-state join. This settles even unrelated rules per panel through six reachable states. Unreachable states and distinct starting components cannot avoid the private-table bound.

### Follow-up 5 — local certificates

At each possible start, fix the flag convention and extend the right edge. Each additional demand can only maintain or increase the necessary bank size. For each of 256 tables, the initial state can be called 0 by renaming. A pile scan and a reflected last-use replay with both starts agreed on every longest feasible length. Direct Python pile checks verify feasibility at the last admissible length at each start, plus the minimum over all rules on each winning obstruction. Four supplied prefixes and four shuffled walks were included in the double enumeration. Separately, a CSV replay with anonymous blanks and a 4+5 split of start vectors reproduced all 131,072 return costs as a histogram, including the 59 lower bound. Total time 47.21 seconds.

| Flags | Budget | Shortest using returns | Shortest using all visits | Shortest using all visits, start ≥24 |
|---|---:|---|---|---|
| Original |27|E3 [1,109)|E3 [3,109)|E3 [24,134)|
| Original |30|E3 [0,119)|E3 [14,132)|none|
| Reset |27|E2 [6,111)|E4 [5,108)|E3 [24,132)|
| Reset |30|E3 [5,120)|E3 [8,120)|none|

Every listed span forces exactly one above its budget at the minimum. The spans retain no order constraints from outside. With original flags, only the new/repeat input can reflect an earlier occurrence. With reset flags, an earlier occurrence has no effect at all. The latter is a different framing.

### Follow-up 6 — exceptional updates

Fix start 0 by renaming states. Exactly j exceptional transitions give 256 × binom(n,j) × 3^j descriptions because each outgoing pair has three alternatives. One implementation branches on XOR differences, sharing prefixes and computing returns by gap intersections. The second selects clocks first and cycles through the other outgoing actions, starting in state 1, with explicit piles. They agree on all counts and the sorted distinct masks. Four small words match brute replacement with no-ops allowed. For 24 physical controls two forced changes lie in the first 18 draws. Full supplied reads pass the pile constraints and the enumerations contain the true 18-draw masks.

| Panel | Minimum forced at exactly 0 / 1 / 2 changes | Two-change descriptions | Masks ≤30 at up to two | Seconds, two paths |
|---|---|---:|---:|---:|
| E3 |35 / 32 / 29|21,150,720|18|19.71 / 120.96|
| W3 |32 / 29 / 27|17,286,912|8,696|13.94 / 90.61|

At most one change fails on E3. At most two changes per panel give 0 of 156,528 pairs at 30 by both indexes. This allows wrong state transitions as well as end changes. It assumes every emitted card is still moved and every actual visit is recorded.

### Follow-up 7 — after the opening

On the suffix, an incoming card's status can affect its first observed transition only. Later observations are necessarily repeats. If q header labels reappear then exactly 256 × 2^q rooted descriptions need consideration. Branching only when the possible actions differ (with multiplicities for equal actions) and directly enumerating retained subsets agreed on counts and sorted masks. A development control cut at six left a 130-clock synthetic suffix, exceeding the implementation's 127-clock bound. The assertion stopped that attempt. The supplied check now cuts at nine. All 24 supplied suffixes and three tiny complete subset controls passed. No Eye cut changed.

| Panel | q | Descriptions | Least forced | Distinct masks ≤30 | Seconds, two paths |
|---|---:|---:|---:|---:|---:|
| E3 |15|8,388,608|20|336,928|4.13 / 15.12|
| W3 |19|134,217,728|18|8,721,562|38.60 / 206.26|
| E4 |15|8,388,608|18|849,162|3.07 / 13.79|
| E2 |14|4,194,304|18|198,344|1.88 / 6.46|

At 27 the E3/E4 return pair alone excludes all 15,013,060,920 combinations (0.64 and 3.74 seconds). At 30 **all six pairs pass individually**. E3/E4 have 33,472 compatible pairs in 286,106,454,336 (46.82 and 143.94 seconds). Other pairs stopped on witnesses in both directions. In [suffix.json](../../results/work/W553/suffix.json) −1 counts mark early success. Each corresponding witness file gives the two masks as [high,low] 64-bit halves and the popcount of their union. The audit checks membership against the sorted catalogues.

For the refinement, the initial parallel validation jobs wrote to the same temporary control filenames. One assertion failed. I separated those files by traversal and repeated both jobs from the controls onward. The controls compare complete union sets with brute products for 24 mixtures of in-bank and arbitrary masks per path.

The 33,472 E3/E4 pairs leave 10,044 distinct unions. Adding E2 leaves exactly two of 1,992,167,136 combinations. These 30-position sets are reflections of one another. Adding W3 leaves **zero of 17,443,124**, also verified by a direct Cartesian scan in 1.23 seconds. The [audit](../../results/work/W553/audit.json) contains both three-panel sets and intermediate file sizes and digests. Thus even ignoring every opening read and selectively retaining visit flags cannot admit 30 fixed positions in the two-state model. The obstruction needs no first-visit constraints from these suffixes.

Both implementations reproduced the identical sorted union lists at all three stages. Block and trie times were 50.31 / 141.46, 0.46 / 0.33 and 1.88 / 0.59 seconds. The final audit passed the certificate, histogram, witness, digest and size checks. The 52 result files total 38,116 bytes, largest 6,978. Local generated intermediates were removed after verification.

## Limits

The exclusions assume one card per glyph on 83 sites, fixed shared absolute positions, and removal followed by immediate insertion at an end. They do not address duplicate card labels, moving readers, other deck edits or unrestricted feedback. The extensions relax separate assumptions. Their negative results do not license combining the relaxations. No unknown deck, key, language model or plaintext was fitted. No language candidates were produced and no planted recovery gate was run.

## Next

The requested family is settled. A separate test could let each reader count from either end at each draw and repeat the two-state enumeration with folded intervals. Allow about 20 minutes including dual-orientation subset controls.

WORK_SUMMARY id=W553 verdict=NOTHING readable=no gate=none eye_data=yes minutes=60
