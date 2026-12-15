# W813 — Can any short word turn the book from the last spelling? (Codex worker, GPT-6, 2026-12-15 02:35:14–03:34:00 UTC)

## Result
**NOTHING.** No repeating word of one to six turns fits the Eyes in any of the twelve settings, even with any arrangement of the 82 entries into 27, 30 or 37 groups.<br>
Even allowing any copy in the indicated half of its group, the rule fails with any one panel removed.<br>
With rounding or flooring allowed separately at each visit, all words through length 13 fail. Through length six, at least 29 copy choices would have to break both rules.<br>
All 16 comparison packets fail too. This excludes the specified mechanism and says nothing about whether the messages are unusual.<br>
With the length and other settings supplied, each of 48 practice packets admits exactly one turn word. This does not identify a plaintext. No Eye text was decoded.

## Test as fixed before running

[W813 in batch 55](IDEA_QUEUE.md), Tier 1 decision only. All nine panels have been seen. The batch work order applies here, beyond the older gathering brief. Targeted searches for book turns, homophones, spells and arcs in notes/IDEAS.md and data/research-map.json found related rotating books (IM7-N01) and fixed cycles but no identical test. [W719](WORK_W719.md) tests eight named words with book-index feedback. [W775](WORK_W775.md) allows a table indexed by the preceding glyph. W809 indexes a correction by the preceding slot. Here turns are arbitrary periodic **increments from the last spelling**, even when a phase or book entry recurs. This is a test of group positions alone. It uses no letter names, fitted text, recovery gate or held-out panels.

A book is a ring of 82 positions. Each letter owns a group of positions, one per spelling. A turn moves the pointer from the previous spelling. The draw selects which copy of the next letter to use, counting forward from that new pointer. The observed rank gives the distance to the chosen copy. The test asks whether even unnamed groups can satisfy all these distances.

* Rebuild data/derived/messages.json from the digits in data/derived/trigrams.csv in E1 W1 E2 W2 E3 W3 E4 W4 E5 order. Check every swap in results/work/W671/deck.json from identity with seed 234899046, p=2147483647, advance s=16807s mod p before every draw, descending i=82..1, swap i with R(i+1). Check slots 74..82 against c0, initial 66,5 and the 24/20 body openings. Keep c0 external. Reset each panel at c1 or separately c3 including the original earlier fields. Use D9 after nine draws (1465118639), D after 82 (278659395), D after R(1) too (1914101305). SD as in W721, y is the index after stable deletion of the predecessor from fresh B, initially B[0] at c1 or retained c2 at c3. A deleted first glyph rejects that setting.
* Clock t starts at zero. From b[-1]=0, a[t]=b[t−1]+w[t mod L], b[t]=a[t]+y[t] mod 82. Common w ranges over all 307,759,840,206 words with L=1..6 (including repeats). One common book partitions every entry into exactly 27, 30 or 37 nonempty groups. A visit to b requires exactly q other members of its m-member group in the forward arc [a,b), empty for equality. q=R(m)=floor(((m−1)s+floor(p/2))/p), separately F(m)=floor(ms/p), one step per event including singletons. Twelve deck/frame/draw settings. All book layouts free.
* For each L and each sum S, let phase j have shift h[j] equal to its inclusive partial word sum, with h[L−1]=S. Base visits end at cumulative y + floor(t/L) S. Adding h[j] gives the true endpoint. Invert by differences starting at zero. Check all single phases and all pair separations mod 82, retaining the W719 feasible sizes at every common endpoint. Arc counts including (0,0),(81,m−1) must increase by between zero and the change in length. Sum 1/(largest feasible size) across all 82 entries, including unused ones. Above 37 rejects every completion. Join compatible phases, recomputing the test on unions. Require a disjoint cover at an allowed total for any complete survivor. Check by counting complementary cyclic gaps and independently traversing the shift choices. Verify all covered word counts. Return only counts and proofs, check any witness in memory.
* Controls first. Exhaust all words of lengths 1..3 and all partitions for small circular books under both selectors. Check 48 nine-panel cases, balanced EN27/FI30, cycling settings and lengths, nonzero drift, wraps, singletons and empty arcs. Compare with physical forward enumeration at the supplied word and book, and require wrong shifts where individual phases pass but their union fails. Use both complete data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt, NFC uppercase, runs outside A–Z (also ÅÄÖ for FI) replaced by a single space, trim, space last. Use Python Random(813) for comparisons per batch 46, labelled streams derived from 813 for practice. Repeat the full decision on eight common permutations of c1 onward preserving c0, then eight shared permutations of head slots 0..73 keeping the deal and continuation states. No statistical selection.
* Fork prediction for the free-word extension. A changed letter changes the glyph immediately. Even if the next letters agree, a different b can keep the turns apart. Equal b and glyph synchronize permanently on a shared continuation. Expect some quick returns when a common letter has few copies, with longer delays possible. Measure X₄ after 20 shared letters, change each of k=1..4 consecutive letters to a different uniform alphabet member, then shared continuation. First start of four equal glyphs from the first edit, censor above 40. Report median and share ≤4 in 2,000 cases per language and k cycling settings. Descriptive only.
* NOTHING requires verified exhaustion, all practice controls passing and both routes checked. Any survivor, cap, failed check or unresolved scope gives UNCLEAR with the unfinished scope UNKNOWN. No statistical or plaintext claim. Each route gets 1,800 CPU seconds on eyes and 600 on comparisons. Two CPU processes at most.

<details>
<summary>Follow-up rules recorded before each run, including the separate practice checks</summary>

### Follow-up 1 — let the choice of draw change even inside the word

The fixed R and F menus both fail by single phases and phase pairs. Try a stronger counterexample. At **each individual visit**, even across panels at one clock, allow either R or F from the same advanced state. Changing the sampler still spends precisely one call. Run L=4,5,6 (every shorter periodic word is represented by repetition). Repeat all settings, practice and comparisons. A count must lie between the two ordinals inclusive. They differ by at most one. Test the interval endpoints in both directions on every nested pair and against the end capacities. Use the same reciprocal bound on unions. Require the exact book with allowed ordinals if reached. A survivor is only compatible, a cap is UNKNOWN. This relaxation covers any rule that switches between the two samplers, including by letter or phase. Use the remaining original aggregate CPU allowances per route, reserving room for comparison runs.

### Follow-up 2 — longer repeating words

Even with visit-by-visit choices, no L≤6 sum needs a third phase. Extend the very same stronger rule to L=7 and 8. Fix the two traversal orders (last to first, last then first upward), rechecking all cross-phase size restrictions on each union. Check 48 further packets under the variable sampler and both complete traversals on all 16 comparisons. A cover alone remains inconclusive. Record exactly where the extra phases become necessary. No change to the original decision if an extension is unresolved.

### Follow-up 3 — how many exceptions would a short word need?

Allow both samplers as before, plus some entirely free copy choices. Keep all ranks, all turns and all clock advances intact. Removing a failed visit can decrease the reciprocal sum by at most 81/82 because only one endpoint changes. For an arc subset whose sum is B a G-group book therefore needs at least max(0,ceil((B−G)·82/81)) exceptions inside the subset. Use a disjoint phase split so these lower bounds add. For each S use the least B over **every** relative shift inside each block. Also report the least required group count if there are no exceptions (maximum of block ceilings). Minimize both statements over S and all settings. For L=1..6 take successive blocks of three phases from phase zero and a final remainder of one or two. Run all 16 comparisons too. Cross-check two ways of walking these shifts and the exact integer thresholds. Compare against exhaustive tiny minimum failures and 48 bilingual packets with arbitrary copy choices injected on the same clock. A positive minimum is an exclusion up through one fewer exception, never an attained minimum. No new statistical claim.

### Follow-up 4 — test nine and ten increments

L=8 needs at most four phases in the initial traversals. Try L=9 and L=10 with the stronger per-visit sampler and all comparisons. To reduce cost, order phases by decreasing single-phase reciprocal sum at each S, tie by phase number. Test all relative shifts in that order. Pin the first selected shift to zero by rotating all entries together, restoring h[L−1]=S by rotation if a complete assignment is reached. On the gap route exchange the first two phases, traverse shifts backwards and compare counts at each depth. Build pair intersections as needed. The bound and disjoint cover rule are unchanged. Verify exact small cases including non-last anchors and 48 positive supplied settings. Treat any unfinished length separately as UNKNOWN.

### Follow-up 5 — reach the next two W719 keyword lengths

An exhaustive test through ten includes KIRJOKANSI's length. Try L=11,12,13 in sequence to include all words of lengths up to those of TAIVAANNUPPI and KORTITRIIMUJA. Keep the per-visit R/F freedom. Use the same two orders and shift counts, with larger integer accounting for the number of completions. A fast preliminary bound may keep m=1..15 and merge any possibilities above 15 into the single upper bound 82. Flooring these reciprocals only weakens rejection. Recheck every surviving branch with the exact sets. Compare all shift counts at each depth, test the fast bound against full masks on controls and use 48 additional packets. Complete the same comparison menu per length within the remaining budgets. Beyond 13 leave longer words open.

### Follow-up 6 — keep only one bit of each draw

The regular sampler is not essential if the following stronger screen closes. W764 compares upper and lower quarters at a single entry. Here discard everything except which half contains s/p and allow **any** ordinal in the corresponding half of the copies. For m=2r or 2r+1 allow q≥r on high draws and m−1−q≥r on low draws (so the middle copy of an odd group is always allowed). One call per event remains fixed. Reuse SD, the three matched stops and both frames. Check all L≤6 by L=4,5,6 and repetition. Test the same comparison packets. No change to the main verdict. Claim the stronger exclusion only on two complete independent proofs, otherwise report survivors of this necessary test or UNKNOWN.

For each endpoint e the r-th previous copy has to lie within H(e), the shortest y at a high draw. The r-th next copy must lie within T(e), the shortest 81−y at a low draw. Use 81 when missing. Cut the circle immediately before any entry c. Among the m copies in linear order, the first r must be able to reach back across the cut, the last r forward across it. They are disjoint. Since ∑floor(m/2)≥ceil((82−G)/2), a book of ≤37 groups needs **at least 23 possible first sites, 23 possible last sites and 46 in their union, at every cut**. In positions x=0..81 from the cut these eligibility tests are H≥x+1 and T≥82−x. Intersect the per-phase sites at the correspondingly shifted cuts. Try shifts in two orders, check reversals by direct visits versus extremal distances, and count rejected completions. Validate tiny words against all partitions, and 48 further bilingual packets made with choices anywhere in the permitted half. Check the claimed first and last members for every cut of each true group. A surviving word would still require an actual book.

### Follow-up 7 — can one bad panel explain the failure?

An exception to the copy choice is different from a wrong glyph, which can move the endpoint for the whole suffix. Drop each of the nine panels in turn, retaining every setting, reset and the one-bit relaxation of Follow-up 6. Check lengths 4,5,6 by the same cut argument, including L≤3 by repetition. The stronger claim needs zero survivors in all nine deletions with independent checks, tiny and supplied-book controls, and the same deletions on the comparisons. A proof would tolerate arbitrary corruption confined to any one panel, conditional on keeping the generated decks and starting rules for the other eight. If needed for speed, first apply a necessary matching condition. At a cut, the r arcs from each of the last r copies to the r-th following copy arrive at the first r. Tail x and head y must have x>y and both T(x) and H(y) at least 82−x+y. Fewer than 23 eligible distinct tails or heads, or 46 endpoints in their union, also excludes. Any optional pruning must be checked on the same controls. No conclusion if the budget prevents completion.

The original two routes both completed the eight-panel Eye checks. To fit the comparison cost, check a parent's tightest cut first and cache its two site sets for that cut on the direct route. This changes which conflict is recorded first. Require identical survival counts and surviving-shift digests on all 54 Eye deletions before the faster comparison pass. No optional matching or further site pruning in this optimization.

### Follow-up 8 — why do matching glyphs sometimes return so quickly?

For the fork diagnostic only, revisit W719's conditional shared-letter question without fixing the word. At a shared clock the difference of the two b values is exactly the difference of cumulative SD ranks. The entire word cancels. Once the glyphs agree, subsequent matching glyphs have equal ranks, so the displacement stays fixed through the rest of that run. Compare the four batch 47 return runs at E1/W1 c29–32,37–49 and E4/E5 c25–27,29–31, plus the later E4/E5 equalities at c35,38–40,42. Use the same 28 positions on comparisons. No assumption of equal plaintext in the main screen.

At each return, ask whether **just those two events** can be the same letter. Rotate b₁ to 0 and b₂ to the known displacement. For each m=1..56 (the largest group with ≥27 groups total), force both entries into a common set and require both arcs' ordinals with R, F, then either per visit. There are four membership regions of the two arcs. After deducting the forced entries, the number chosen in both regions determines all other counts. Check the four capacities by integer intervals and independently by a cyclic prefix check. A local failure disproves only the conditional shared-letter premise there, even if common increments are not periodic. Compatibility is inconclusive. Validate the pair test by tiny exhaustive subsets. Replay the 16,000 practice edits with separate spelling lists and measure how often a four-glyph return actually brings the book positions together. Report counts only. No gate or change to the main verdict.

### Follow-up 9 — a short proof for the two E1/W1 returns

Several rejoin failures have two small, disjoint arcs under a high draw. Test the one-bit enlargement from Follow-up 6 on the same return menu, unrestricted letter size for this local test. For distinct endpoints each permitted side (the y predecessors for high, the 81−y successors for low) must be nonempty and at least one must contain the opposite endpoint. An empty side cannot supply even one member. If neither side contains the other endpoint, the sides are disjoint and would need at least 2 floor(m/2)>m−2 additional members. Conversely, if both contain the other endpoint take m=2. If just one does, add any third entry in the opposite side and take m=3. Coincident endpoints allow a singleton. Check this criterion against every tiny subset and the direct four-region test, both signs, then apply it to all comparisons. Find a smallest set of E1/W1 positions covering the six settings if possible (exhaust subsets by increasing cardinality and lexicographic raw position). The conditional claim is only that those equal glyphs cannot **all** be equal letters. The positions are chosen after seeing the local failures, with no statistical credit.

### Follow-up 10 — end-to-end positive decision on full books

The main Eye calculation stops before a complete assignment. To check the entire route on positives, regenerate the 48 original practice packets. Supply n, the correct length, deck, frame, continuation, sampler, ranks and group total only. Do not send the word or book to the search. Check all shifts using both traversals. At complete leaves seek a disjoint anonymous cover at the supplied total. For unused entries it is enough to enumerate groups containing an observed entry, then split the rest arbitrarily into the needed number of nonempty groups. Check each positive witness independently by reading off the group sizes and selecting the requested copy in forward order. Report the number of words reaching the cover test and whether the planted word was among them. This is a synthetic existence control without letter names, with no blindness, text recovery or gate claim. Keep the existing Eye and comparison decisions. Allow at most 25 additional native CPU seconds per route here.

### Follow-up 11 — separate the word test from cover ordering

Both small-groups-first positive traversals hit the 25-second extra cap on practice index 1. Index 0 passed. Those receipts stay UNKNOWN for the remaining synthetic cover attempts. Neither real nor comparison data reached this code. In a separate constructive validation, run the full unknown-word screen at the same 48 settings. Require the registered practice word in the arriving set regardless of the following cover heuristic. For the new cover order, try groups wholly supported by observed entries first, largest size first. Permit mixed groups next, preferring other observed entries. Avoid allocating unused fillers to an isolated active entry when choosing a singleton does as well. Limit cover work to 250,000 nodes per arriving word, 15 native CPU seconds per route for the batch. Verify the first anonymous witness physically in Python, and verify the original book at every registered word independently. No inference about untried covers from a miss. Keep any incomplete constructive result distinct from the original supplied-book controls.

### Follow-up 12 — verify the remaining positives by gap candidates

The observed-first route reached all true words. One traversal capped at index 39 and the two constructive passes together left practice indices 14 and 18 without an anonymous witness. Both have a single surviving word under the completed word filter. Check the word counts of all 48 with the ordered traversal, explicitly separating out the cover. For the two outstanding cases enumerate legal groups up to size 12. Each pair of consecutive nested cuts demands exactly k members of its gap. Zero gaps forbid peers and a fully occupied gap forces peers. Intersect these restrictions across members, verify every completed group, and seek an exact disjoint cover at the supplied total. Check the candidate lists against tiny exhaustive subsets. Verify any full witness independently with the forward copy rule. Use 30 CPU seconds for this additional synthetic implementation. Failure to find a bounded group construction proves nothing. Preserve the capped trials and make no fresh-validation or recovery claim.

### Follow-up 13 — portable proof of the requested exclusion

For review, independently reproduce the all-nine L≤6 exclusion in a standalone Python file with no project imports, compiler or stored decision tables. Read the base-five CSV digits, build the deal and continuation directly, walk a reference word with last increment S and all others zero, count impossible first and last sites at every boundary by the one-bit argument. Exhaust L=4,5,6 modulo the one global rotation. Include the explicit three-position conditional test. Require full agreement with the stronger all-nine exclusion on all six deck/frame settings. This verifies existing decisions only.

### Follow-up 14 — remove shared speed shortcuts

Recheck the sole five-phase prefix that reached a sixth phase in the deletion test, including all its sibling branches (D after 83 draws, c3, W3 omitted, L=6), using the portable verifier. Separately repeat the L=11..13 Eye gap calculation with all packed preliminary rejections disabled, using the full 82-size sets and exact sums at every step. Require identical survival counts and digests for every setting. This directly tests possible implementation errors in optimizations shared by the two original routes. No new menu.

### Follow-up 15 — do the extra practice words actually fit?

The 2,149 word instances include 2,101 alternatives, all on ten practice packets. The earlier constructive searches stopped after the first witness. Check whether any other word really remains plausible with the packet's length, group count, sampler and stop supplied. No new Eye or comparison run. At each size m from 2 through 83−G, use the gaps of the sorted visit arcs at each site. A second member must be a possible site for the same size, fall in a positive gap and allow the first member in return. Iteratively remove a site if any gap has too few such peers to meet its quota. This leaves every member of any real group by induction. Recompute the reciprocal lower bound using these sizes, including size one. Run independently from forward arcs and reflected arcs on the words returned by the two ordered traversals. Check tiny partitions and every true group. Require identical masks. Count a unique word only if both traversals reject every alternative and the planted word passes physical replay. Any extra survivor is unresolved. Allow 90 additional CPU seconds per route on synthetic checks. This tests identification of a word under supplied settings only, with no inference about letter names, the book, or fresh recovery.

### Follow-up 16 — can the sites share the same groups?

The peer test leaves 141 practice alternatives across seven packets. Try a stronger exclusion for those words. Make a graph connecting two sites if some common size survives and both sites allow the other in a positive gap at that size. Every legal group is a clique. Find G+1 mutually disconnected sites by a greedy selection or bounded search, or assign nonnegative integer weights with total above G times a unit. For a weighted proof check that for every potential group size at every site, even the heaviest permitted m−1 neighbours of that size plus the site itself fit inside a unit. Start with reciprocal weights rounded down, then spend any spare capacity on individual sites. Independently validate any certificate by testing forced peers directly against every visit interval. Test the same necessary conditions on all 48 original books and on tiny partitions. Limit search to 90 more synthetic CPU seconds, no new real input. Unproved alternatives stay UNKNOWN.

The first 5,000-node search found 134 sets. For the other seven use a second bounded order with greedy colouring and 100,000 nodes per word, followed if needed by the integer weight test. Same 90-second total. Use a separate receipt for the extra certificates.

### Follow-up 17 — require common neighbours

Four practice alternatives in index 41 have no certificate yet. At a fixed size m, if e and j belong together, then every other member has to be a neighbour of both. Within each prescribed gap of e, count j plus the remaining common neighbours and require enough sites for that gap. Apply from both endpoints. Repeat deletions to stability, union the graphs over sizes and try the same G+1 site certificate. Independently check by comparing simultaneous reflected deletions with forward edge deletions. Repeat on the true word and tiny books. Preserve the earlier trials. This additional practice check has 60 CPU seconds. If necessary try an exhaustive partition into at most G cliques by assigning the most restricted site first, capped at 200,000 calls for each word. Any remaining case stays open unless a full book is checked.

### Follow-up 18 — replay the practice certificates without size masks

Check all 141 sets of incompatible sites directly in Python, using the ordered list of practice words but no saved or native size masks for the actual pair test. For each size from 2 through 83−G start with all other sites. For a proposed peer, reserve its place and require the remaining cumulative counts to fit in the remaining eligible positions between each pair of successive arcs. Shrink the available common positions on each pass. Check that no two sites of any listed set can share a group. Require the actual group to remain possible in each of the seven affected packets. Limit this extra synthetic replay to 150 CPU seconds. This checks only saved proofs.

</details>

## What was run

**Shortest independent check.** From the repository root run `python3 -B scripts/work/W813/proof.py`. This [standalone proof](../../scripts/work/W813/proof.py) uses the CSV alone. It took 31.852 CPU seconds for all nine panels, the entire requested word menu and the conditional three-position check. Run `python3 -B scripts/work/W813/audit.py` for the read-only [receipt checks](../../scripts/work/W813/audit.py). The audit checks 76 receipts totalling 1,685,464 bytes, largest 286,357 bytes. All [results](../../results/work/W813/) and [scripts](../../scripts/work/W813/) are under W813.

Python 3.9.6 on PATH had no NumPy. [inputs.py](../../scripts/work/W813/inputs.py) uses W709 and W719's standalone checker, loading just the original scalar functions from W719's library and controls and W721's SD reader. It checks physical deletion against position subtraction. W709 and W719 independently produce the same decks and states. The 1,027 c1 and 1,009 c3 events include the known openings. The frame before each start is retained. The c3 predecessor on relabelled packets is the relabelled c2.

The core test was recorded before computing Eye ranks. The 48 original cases use Random('813/practice'), loop index i=0..47, alternating language, settings in stop/frame/sampler order indexed by floor(i/2) mod 12, length 1+((floor(i/2)+3 floor(i/24)) mod 6). Draw a uniform word, retry a zero sum, make a shuffled W719 frequency book in the first half and an unequal book in the second, sample text starts in panel order, then copy 24/20 opening letters within the two triples (22/18 at c3). The additional 48-case batches use the suffixes mix, longer, ordered and wide, cycling the stated lengths. They choose R when the sum of previous site, clock and character code is odd, F otherwise. The half-draw cases use Random('813/half/practice') and uniform copies in the indicated half. Fork seeds are '813/forks/lang/k' with lang 0 or 1. Comparisons use one Random(813) stream, eight Fisher–Yates shuffles of 0..82, then eight shuffles of 0..73 indexing both head orders. Draws, states and the deal stay fixed. All comparisons had legal starts.

One import collision started W709's public practice script twice during the one-bit control setup. I stopped both before output, fixed the module path and restarted these controls. Neither attempt contributed evidence. W709 read its public W672 allocation reference. No historical answer or private fixture was used.

<details>
<summary>Reproduction commands, settings and CPU costs</summary>

Compile with Apple Clang 21, C++17 and unsigned 128-bit integers. The packed shortcut also has a scalar fallback. Temporary builds go only in generated/work_W813 and are left out of the deliverables. The commands below rebuild the programs. Search drivers write their own receipts, so use the read-only audit above to check this run. Keep assertions enabled.

```sh
S=scripts/work/W813
G=generated/work_W813
mkdir -p "$G" results/work/W813
export TMPDIR="$PWD/$G" CLANG_MODULE_CACHE_PATH="$PWD/$G/cache"
for name in scan ordered blocks half quick_test peers
do
  clang++ -O3 -std=c++17 -Wall -Wextra "$S/$name.cpp" -o "$G/$name"
done
clang++ -O3 -std=c++17 -DFULL_MASKS "$S/ordered.cpp" -o "$G/full"
```

For the following driver arguments, prefix each row with `python3 -B scripts/work/W813/` directly before the filename. Use P = eye then comparisons, R = 0 then 1. In decision drivers R = check verifies the two saved routes. Times are CPU seconds summed from the native calls. For other tasks the row names identify the file containing the measured runtime.

| Driver and arguments | Eye 0 / 1 | Comparisons 0 / 1 |
|---|---:|---:|
| `decide.py P R` | 4.56 / 5.47 | 69.45 / 83.10 |
| `decide.py P R mix 4 6 100` | 2.08 / 2.10 | 31.91 / 33.09 |
| `decide.py P R longer 7 8 B`, B=200 / 180 respectively | 3.17 / 4.84 | 49.04 / 72.07 |
| `exceptions.py P R B`, B=90 / 140 | 4.02 / 4.16 | 67.78 / 70.76 |
| `ordered.py P R more 9 10 B`, B=200 / 75 | 1.39 / 1.47 | 23.59 / 25.43 |
| `ordered.py P R periodL L L B`, substitute L=11,12,13, B=100,100,180 / 55,95,170 | 10.03 / 10.10 | 157.51 / 160.41 |
| `half.py P R B`, B=200 / 40 | 0.30 / 0.40 | 3.10 / 3.97 |
| `half.py eye R 150 omit`, before prioritizing cuts | 9.19 / 13.52 | same decisions below |
| `half.py P R B fast`, B=100 / 135 | 5.94 / 7.38 | 86.78 / 108.23 |

* Controls per stage were `controls.py` with no arguments, then with `mix 4 6`, `longer 7 8`, `ordered 9 10`, `wide 11 13` for those stages, `exceptions.py controls`, `half.py controls` and the latter with `omit` and `fast`. Run the compiled quick_test directly. Fork checks use `returns.py controls`, `returns.py P`, then `local.py`. The latter runs its own tiny check first.
* Extra practice trials use `positive.py R`, `positive.py R active` and `gap_cover.py`. Time-capped partial receipts are preserved. No anonymous witness or word is saved in the receipts. `replay.py deepest` and `replay.py full` check the two optimizations. The final JSON line of proof.py is [proof.json](../../results/work/W813/proof.json).
* Charging portable and local checks to route 0 and the full-size mask replay to route 1 gives 130.32 / 77.39 Eye CPU seconds and 490.05 / 557.06 comparison CPU seconds, including follow-ups. A final rebuild matched the original Eye rows, the mixed draws through length eight and the all-nine one-bit rows in a further 7.145 / 8.013 Eye CPU seconds. The five tiny menus and original supplied controls also agreed. Including that rebuild, the two Eye routes used 137.46 and 85.40 CPU seconds respectively. No Eye or comparison run hit its cap. Synthetic controls are separate. At most two CPU-heavy processes ran together.
* For the final synthetic checks use `peers.py`, `separate.py`, `extra.py`, `common.py`, `certificates.py` and `certificates.py indices`, in that order. The first step used 1.23 Python CPU seconds, plus 2.37 / 2.76 native seconds for the word and peer checks and 0.04 / 0.02 for tiny native controls. The next two programs took 8.08 CPU seconds together, the common-neighbour check 1.51 and the separate certificate replay 6.08. Matching indices took 3.22 seconds and 4.31 on the final packaged check. The indices are zero-based in lexicographic order among the words surviving the first reciprocal test at the supplied group count.

</details>

## Results

### All short words and all books

A group of size m contributes m terms of 1/m, exactly one group. Thus a site whose largest possible group is M contributes at least 1/M. More visits can only remove sizes. This proves the reciprocal test at every partial assignment. For example, D9 c1 R, length 1, turn 0 visits all entries. A direct W719 chain and independent all-pairs check force 79 singletons. Only entries 0,48,69 have maxima above 1, respectively 3,2,3. The sum is 481/6, requiring at least 81 groups.

The forward route compares every two nested counts at the same endpoint, including both end capacities. The other route counts the remaining cells from b+1 to a, of length 81−y, using the reflected fraction (p−s)/p and checking both copies and holes. This gives m−1−q since there are no ties or integral floor boundaries. One route merges identical clock/rank/cumulative-rank visits and the other keeps all visits. The phase-pair table records each relative shift exactly once. The intersection of pair tables on a larger union includes every pair of its visits. The reverse route for L≤8 instead adds the new gap observations directly. Integer sums use lcm(1..82) as denominator. The forward route can decide clear cases by flooring at a million units per group with an 82-unit error bound. Even 240 times the common denominator fits in 125 bits. The largest word count per setting, 82¹³, needs 83 bits. Both use 128-bit arithmetic.

For mixed ordinals a lower constraint at length x forces at least that many copies at any larger length and at least the same number minus the missing places at a shorter length. The maximum of these propagated lower constraints is nondecreasing and rises by at most one per place. It respects every upper constraint exactly when the pair checks pass. This explains why interval comparisons work even though the same site may be visited many times.

All six L=6 stop/frame combinations reject shift zero for phases 0 and 1 at S=0 under both samplers. Each row below covers 12×82 = 984 setting/sum combinations. A **dead pair** has no separation left. A single-phase rejection takes precedence when attributing a whole sum. The routes agree on the counts, the ordered checksums of the size sets and the first contradictions. The full tables are [forward](../../results/work/W813/eye0.json) and [reverse](../../results/work/W813/eye1.json).

| L | Words per setting | Sums rejected by one phase | Further sums lost to a dead pair | Pair shifts passing / tested |
|---:|---:|---:|---:|---:|
| 1 | 82 | 984 | 0 | — |
| 2 | 6,724 | 984 | 0 | 0 / 80,688 |
| 3 | 551,368 | 984 | 0 | 0 / 242,064 |
| 4 | 45,212,176 | 923 | 61 | 0 / 484,128 |
| 5 | 3,707,398,432 | 95 | 889 | 0 / 806,880 |
| 6 | 304,006,671,424 | 0 | 984 | 3,078 / 1,210,320 |

The 20,664 single-phase and 2,824,080 pair-shift tests account for **3,693,118,082,472 word/settings** before the three group counts. No complete assignment even needs a partition search. The 307,759,840,206 listed words represent 307,759,275,226 distinct periodic sequences after subtracting repeats of proper divisors. D's last two stops have identical ranks and different continuation draws. R and F coincide at m=1,2. The table counts the declared menu with these overlaps. Neither the 8 relabellings nor the 8 changed decks left a working word in any of their 192 settings. This is a deterministic exclusion with no tail probability.

### Follow-ups 1–5 and 14 — mixed draws, longer words and exceptions

Allowing either ordinal on every visit leaves 6,466 of 605,160 pair shifts at L=6. All 492 setting/sums still have a pair with no shift. L=4 and 5 have zero passing pairs. [The larger menu](../../results/work/W813/longereye0.json) needs actual joins. The table counts partial assignments tested by the forward route after prior cuts, across all six stop/frame settings. The last column is the number of phases in the deepest rejection. No word survives in any comparison either.

| L | Three phases tried | Four | Five | Deepest |
|---:|---:|---:|---:|---:|
| 7 | 6,012 | 0 | 0 | 3 |
| 8 | 1,216,953 | 880 | 0 | 4 |
| 9 | 2,361,354 | 246 | 0 | 4 |
| 10 | 3,180,206 | 240,998 | 0 | 4 |
| 11 | 3,305,338 | 6,956,880 | 82 | 5 |
| 12 | 3,308,126 | 53,511,806 | 37,720 | 5 |
| 13 | 3,308,208 | 170,370,990 | 3,381,188 | 5 |

At L=8 the reverse traversal needed 50 four-phase checks because it used a different third phase. At L=9..13 the two anchor choices test the same phase subsets, and every depth agrees. Each rejection at depth d accounts for 82^(L−d) completions at that sum. The packed shortcut at depth four kept all 50,000 test rows on the safe side of the full bound. The [full-mask replay](../../results/work/W813/full.json) reproduced all 18 L=11..13 rows including the surviving-shift checksums. The checksums are diagnostics, with exclusion established separately by each traversal.

[Disjoint phase blocks](../../results/work/W813/blockseye0.json) give these lower bounds, each minimized independently. The final column shows the range of the corresponding 37-group bounds across the 96 comparison cells.

| L | Groups needed with no exceptions | Free choices needed, 27 | 30 | 37 | Comparisons, 37 |
|---:|---:|---:|---:|---:|---:|
| 1 | 77 | 50 | 47 | 40 | 38–42 |
| 2 | 75 | 49 | 45 | 38 | 36–40 |
| 3 | 73 | 47 | 44 | 36 | 35–39 |
| 4 | 65 | 44 | 39 | 29 | 27–33 |
| 5 | 54 | 51 | 44 | 30 | 29–37 |
| 6 | 52 | 50 | 43 | 29 | 27–38 |

The bounds allow any arrangement of unused entries. They do not say 52 groups or 29 exceptions suffice. The two shift enumerations agreed on the exact minimum reciprocal sum for each block at each drift, with Python fraction checks of the exception thresholds. Checks against 57,760 tiny word/book pairs and 48 full practice packets with 7,972 injected exceptions never exceeded a known feasible error count. The lower bound was positive in 26 of the 36 altered packets.

### Follow-ups 6, 7 and 13 — the one-bit proof

Let r = floor(m/2) for a letter with m copies. Either sampler puts at least r copies in the preceding y positions on a high draw, or at least r copies in the next 81−y positions on a low draw. For each endpoint keep just the shortest such distance on each side, taking 81 when no draw restricts it. Call these two limits H and T.

Cut the ring anywhere and number positions x = 0..81 from the cut. For each letter, its first r copies have fewer than r previous copies on this side of the cut. To reach the r-th previous copy they need H ≥ x+1. Its last r copies similarly need T ≥ 82−x. The first and last sets are disjoint. With at most 37 groups the sum of r is at least ceil((82−37)/2) = 23. Thus **every cut needs 23 possible first sites, 23 possible last sites and at least 46 sites in their union**. Intersect the eligible sites as each word phase is added. A single cut with too few positions rejects the whole branch. This proof never needs the name of a letter or its exact number of copies.

The combined [all-nine run](../../results/work/W813/halfeye0.json) leaves just two four-phase assignments at L=6 and neither permits a fifth phase. The [deletion run](../../results/work/W813/omiteye0.json) covers all 54 combinations of omitted panel and setting. Only D after 83 draws at c3 without W3 allows any five-phase assignment at L=6. Exactly one reaches that point. All 82 final shifts fail. The [standalone replay](../../results/work/W813/deepest.json) matched the full branch counts there in 57.72 CPU seconds. Prioritizing the tightest cut reproduces both original traversals. The optional matching condition was unnecessary. All 864 corresponding eight-panel comparison settings also fail.

With different ways of choosing first and last sites, both cut programs and direct set enumeration agree on 16,656 tiny word/group-total decisions, covering 371,334 word/partition pairs. All 7,560 valid pairs pass. All 48 full half-draw packets pass 261,580 site checks per route, with 17,838 copy choices outside R and F across those packets. Repeating with one panel omitted also passes.

### Follow-ups 8 and 9 — a conditional three-position contradiction

E1 and W1 cannot have equal letters at **all of c31, c32 and c39** under any common increment sequence and the tested half rule. This small [certificate](../../results/work/W813/local_eye.json) only concerns the repeated-letter premise. All three raw positions have matching glyphs. Let d be W1's endpoint minus E1's and y the common SD rank there. The table gives one conflict per setting.

| Draws before reset stream | Start | Raw position | d | y | Advanced state |
|---:|---|---:|---:|---:|---:|
| 9 | c1 | 32 | 60 | 0 | 1,186,358,376 |
| 9 | c3 | 31 | 60 | 19 | 1,147,583,507 |
| 82 | c1 | 32 | 60 | 2 | 1,307,685,602 |
| 82 | c3 | 32 | 60 | 2 | 1,777,309,463 |
| 83 | c1 | 39 | 20 | 0 | 2,049,788,651 |
| 83 | c3 | 32 | 60 | 2 | 1,890,098,518 |

Each state exceeds p/2 and y is strictly below both d and 82−d. If the two different sites belonged to one m-copy letter, their disjoint arcs would need at least 2 floor(m/2) members between them. Only m−2 members remain. This contradiction uses **no period bound**. It does not assert that a glyph match represents a letter match.

Of 168 setting/position pairs, 24 fail even locally with R, 28 with F, 24 with either choice and 17 with only the half fixed. For the 2,688 comparison pairs the corresponding counts are 739, 813, 739 and 678. Twelve of 16 comparison packets have some E1/W1 half-draw contradiction covering their six settings. The local interval and prefix checks agree on every size and on 76,849 tiny decisions. The simpler half test agrees with 2,574 tiny checks. No p-value or surprise claim is attached to these selected positions.

[Practice forks](../../results/work/W813/forks.json) give the following median X₄ and count returning in at most four, out of 2,000 per entry. Word lengths and settings cycle and the book style alternates every 72 trials. There was no censoring. The [second encoder](../../scripts/work/W813/returns.py) reproduced each histogram, and all 16,000 first four-glyph returns had equal book positions. The Eye E1/W1 runs have nonzero displacement throughout both runs at both decks. E4/E5 c29–31 has zero displacement on D. The practice behavior does not imply a universal synchronization rule.

| Edited letters | English median | English ≤4 | Finnish median | Finnish ≤4 |
|---:|---:|---:|---:|---:|
| 1 | 3 | 1,700 (85.0%) | 3 | 1,657 (82.85%) |
| 2 | 4 | 1,346 (67.3%) | 4 | 1,309 (65.45%) |
| 3 | 5 | 743 (37.15%) | 5 | 771 (38.55%) |
| 4 | 6 | 5 (0.25%) | 6 | 4 (0.20%) |

### Controls and Follow-ups 10–12 — what happens when a book exists

* [Tiny exhaustion](../../results/work/W813/tiny.json) used rings of 3..6 entries and all 6,432 word instances of lengths 1..3 on 48 packets. Both routes reproduced every feasible nontrivial group total over 742,668 word/partition pairs. 4,242 words reached exact cover and 1,022 of those failed it. A singleton book always works at G=n and was checked separately. Each mixed-draw extension also passed 371,334 tiny comparisons.
* The original [48 full packets](../../results/work/W813/practice.json) include 24,030 wraps, 490 empty arcs and 7,999 singleton visits. The ceiling of the reciprocal sum at truth ranges from 17 to 23. Of 22,960 phase-pair shifts, 2,276 conflict at the true group count in 27 packets even though the single phases pass. No true shift failed. The four additional 48-packet batches also passed every supplied-word and book check.
* The optional [small-groups-first](../../results/work/W813/positive0.json) search completed index 0 and capped on 1 in both directions. The [observed-first](../../results/work/W813/active0.json) search verified witnesses for 44/48. The other direction verified 37/39 completed cases before capping on index 39. Those timed trials remain UNKNOWN where unfinished. Their combined witnesses cover 46 distinct cases. For the two outstanding cases, [gap enumeration](../../results/work/W813/gap_cover.json) found 242 and 266 candidate groups, then legal covers in 30 and 36 recursive calls. Candidate generation agreed on 24,550 tiny subsets. The ordered traversal also independently reproduced all 48 word counts. Across methods every packet has a physically replayed anonymous witness, 48,864 ranks in total. These are separate practice checks on reused cases.
* The true word reached the final screen in 48/48. There were 2,149 surviving word instances, one in each of 38 cases and 30–628 in each of the other ten. These are necessary-condition survivors. No uniqueness of a book or plaintext follows. No practice cap, candidate size restriction or constructive shortcut entered the Eye or comparison exclusions.

### Follow-ups 15–18 — does the practice word have to be unique?

**Yes, in all 48 original practice packets at their supplied settings.** The word was already unique in 38. The other ten have 2,101 alternatives before checking which sites can actually share a group. The planted word passed the physical copy check every time. The table counts only the alternatives.

| Check | Rejected | Still open |
|---|---:|---:|
| [Enough neighbours of the same size in every gap](../../results/work/W813/peers.json), then reciprocal sum | 1,960 | 141 |
| [G+1 mutually incompatible sites](../../results/work/W813/separate.json), first search | 134 | 7 |
| [Second search order](../../results/work/W813/extra.json) | 3 | 4 |
| [Require enough common neighbours](../../results/work/W813/common.json), then G+1 sites | 4 | 0 |

A letter cannot use a second position in a gap where its required count never rises. Even if a pair passes that test, any further copies must be possible neighbours of **both** sites. Removing a pair when there are too few common neighbours in any required gap preserves every real group. More than G mutually incompatible sites require more than G letters. All four final words were in practice packet 41, Finnish with length six. No weight proof succeeded on these four. No partition search was needed for this step.

Both ordered traversals returned identical lists. The forward and reflected size sets agreed at every entry. The tiny checks tested 123,778 word/partition pairs, preserved all 4,561 fits and separately checked the two graph conditions against 1,748 and 2,460 valid tiny books. One English certificate needs 28 different letters and 140 Finnish certificates need 31 each. The independent [Python replay](../../results/work/W813/certificates.json) ruled out all 65,478 listed pairs at every possible shared size without using the peer program. Matching indices then confirmed these certificates cover exactly the 141 alternatives left by that program. This conclusion concerns these same packets, with length, group count, deck, frame, continuation and sampler supplied. The book, letter names and text could still be ambiguous.

## Limits

The exclusions assume stable deletion from the fixed deck, a fixed shared book, reset at the stated raw positions, one matched generator step per event, and a common repeating additive turn from the previous book position. The half-draw and omitted-panel statements cover lengths through six. The mixed R/F result extends through thirteen with all panels. Arbitrary increments remain open outside the conditional same-letter test. Changing a glyph, skipping a draw and choosing a different copy are different changes. The exception count concerns only the last. No readable Eye output was selected or generated, no key fitted to the Eyes and no recovery gate attempted.

I stopped widening after the two remaining W719 keyword lengths below 14, the one-bit and one-panel relaxations, the conditional word-independent test and the full practice checks through uniqueness of the turn words. Among W719’s eight words, the only longer length is 27. Extending the same traversal to that period or freeing the clock would need a different search and a new comparison budget.

## Next

Allow each panel to start at a different phase of one shared turn word. Start with lengths two to four, fix the first panel’s phase by rotating the word, and apply the one-bit cut test as panels are added. Estimate 90 minutes including new practice and comparison checks.

WORK_SUMMARY id=W813 verdict=NOTHING readable=no gate=none eye_data=yes minutes=59
