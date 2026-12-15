# W809 — Can a keyword on the previous card turn any spelling book? (Codex worker, GPT-6, 2026-12-15 02:17:34–2026-12-15 03:10:30 UTC)

## Result

**NOTHING.** None of the 576 literal settings completed a single panel. The longest legal prefix had six glyphs.
A repeating word of length 2..8 cannot turn any 27-, 30- or 37-group book to spell all nine messages under the specified draws.
For these short words at least **70 groups** are necessary. I verified a 77-group book for each stop and frame. Large books also work on the comparison packets.
The 27- and 30-group exclusions extend through length 27. At 37 groups they extend through length 25, with 17 longer settings still unknown.
This rules out the proposed short-word rule for ordinary alphabets. It gives no readable text or conclusion about unrestricted turn tables.

## Test as fixed before running

[Queue W809](IDEA_QUEUE.md), batches 54, 46 and 47. The present owner order is for this one Tier 1 screen. All nine panels are exposed. Searches of notes/IDEAS.md and data/research-map.json for previous-card, turned spelling books, keyword pools and rotating homophones found related fixed-cycle work, no duplicate of the free partition test. [W709](WORK_W709.md) indexed words by clock, [W764](WORK_W764.md) fixed the slot turn, [W775](WORK_W775.md) arm B left unrestricted turns unresolved. [W795](WORK_W795.md) already excludes the literal books even with arbitrary turns and common draws. The literal arm here checks the specified words directly. The new decision varies the grouping without restriction and couples turns by slot remainder.

* Rebuild data/derived/messages.json from the trigrams.csv digits in E1 W1 E2 W2 E3 W3 E4 W4 E5 order. Replay results/work/W671/deck.json from identity with p=2147483647, s=234899046, advance s ← 16807s mod p before each draw. R(m) rounds (m−1)s/p half up, F(m) floors ms/p. Descending i from 82 swaps with R(i+1). Check c0 at slots 74..82, 66,5 and the two 24/20 body starts. Take (D9,1465118639), (D,278659395), (D,1914101305), the last after R(1). Keep c0 external. Reset each panel at c1 and separately at c3 with prior fields intact, clock zero there. Advance once per body position from that stop even on singletons.
* Let x be the actual previous slot 0..82 in B (initial glyph B[0] or retained c2). Remove that card from fresh B to obtain index y of the current glyph. Reject a deleted start. Verify inverse positions by physical lists. With a=(x+w[x mod L]) mod 82 and b=(a+y) mod 82, the letter owning b must occur exactly R(m) or F(m) times among the first y sites from a for m total copies. Slot 82 indexes the word before reduction modulo 82.
* First literal trials, crossing 12 stop/frame/sampler settings with W795's six original 82-site books (EN27/FI30 group, layers, cycle checked via W672) and all eight W709 uppercase keywords, Unicode values mod 82. Replay every prefix and first conflict independently. Read every complete panel. Require sustained English or Finnish under a single setting with independent exact re-encryption of all nine including frames. Stop widening if credible.
* Then all lengths 2..8 and every word in Z82, all partitions into exactly 27, 30 or 37 nonempty sets. No names or text fitting. Subtract w[0] from every correction and rotate every book position by the same amount. This bijection preserves all arc counts. At each endpoint try sizes m=1..83−A. Include length/count pairs (0,0),(81,m−1). In order of increasing arc length, each count difference must be between zero and the length difference, including ties. These conditions suffice locally by filling each disjoint gap, and are necessary even on partial words. Precompute pair conflicts by relative correction. Branch by residue. Reject if the sum of reciprocals of largest feasible sizes over all 82 sites exceeds A, since actual reciprocals sum to A. May use cap 56 and threshold 37 jointly to reject all three. For every surviving word require a disjoint cover satisfying every arc, including all unseen sites, in exactly A groups. Check any witness by physical forward emission in memory. Verify negatives by separate reverse arc counts and exhaustive branch replay. Report proofs and counts only.
* Controls first. Exhaust tiny words and partitions by physical forward spelling. Include incompatibility of individually possible groups. Check at least 48 full-length bilingual practice packets with both samplers and frames, wraps, repeated corrections and supplied books, including free layouts. Use the local Kalevala English pg5186 and Finnish pg7000 files including front/back matter, NFC uppercase, runs outside A–Z (plus ÅÄÖ in Finnish) to one space, trim, space last. For each encoder arm, language and k=1..4 use 2,000 forks cycling settings with 20 shared letters, k substitutions to different letters and a common suffix. Report median X₄ and fraction ≤4, from first difference to the start of the first four consecutive equal glyphs, censor >40. Use separate Python Random streams labelled by 809 and arm.
* Repeat on eight common permutations of glyphs c1 onward and eight common permutations of slots 0..73 on both decks retaining the deal. Keep generator instructions fixed. Descriptive only. Per route allow 1,500 CPU seconds on eyes and 600 on controls, including nulls. NOTHING requires literal misses and complete checked exclusion of every free Eye case with controls passed. A cap, failed check or unresolved cell stays UNKNOWN, compatibility alone UNCLEAR. No fitted recovery, no gate or new statistical claim.

<details>
<summary>Follow-up rules recorded before each extension, in run order</summary>

### Follow-up 1 — longer words and flexible keyword values

Fixed after all original cases closed in at most three residues. First independently verify the Eye decisions with a stand-alone Python reader, spelling each surviving branch's complementary counts afresh. For each of the eight named keywords allow **arbitrary** Z82 values for each distinct letter, the same value wherever repeated, including the 27-character keyword. This includes Unicode on any book, any alphabet numbering and arbitrary renamings. In parallel extend unrestricted words to **all lengths 9 through 13**, covering the other keyword lengths. Same stop, frame, sampler, partitions, packets and success rules. May put the most constrained residue first and fix it to zero by the same rotation, converting back if needed. Verify the indexing map against direct repetition for slots 0..82, require small exhaustive controls, full-size bilingual positive paths and two opposite arc checks for each negative. Reject any number of groups from 27 through 37 only if the shared bound clears 37. Time-slice within remaining route limits. Any cap leaves that extension UNKNOWN and does not change the main decision.

### Follow-up 2 — cover the entire length of the longest keyword

The named 27-character word has many repeated letters. Before measuring any longer free periods, extend the unrestricted menu through length 27 inclusive, retaining all eight named words' lengths even without those repetitions. Test periods 14..27 in ascending order, skipping a shorter one only if a verified multiple already covers it. Same 12 settings per packet and free partitions. Keep the 27..37 joint bound. A faster proof may use the greatest charge forced separately by each single residue or pair, with each 1/m rounded **down** to integer units. Use exact intersections to strengthen this as needed. The first chosen row may be rotated to zero. A negative requires independent reverse counts and branch coverage. Compare small cases to exhaustive words, plus complete bilingual positive paths. Test all nulls within the remaining budgets, taking short passes first. Report caps as UNKNOWN including any period that closes on only some configurations. This extension must not weaken or regrade earlier proofs.

#### Follow-up 2b — resolve the alphabets separately

The first brief passes leave some periods above 18 unresolved at the combined 37-group threshold. Before the deeper passes, keep every period and both proofs. For unresolved cases try the same relaxed size cap 56 at thresholds 27 and 30 as well as 37. A larger verified threshold covers every smaller one down to 27. A cutoff in a larger alphabet says nothing about a smaller one. Order the rows by the expected cost of leaving two selected rows in random relative position (sum the cost **after** aligning, average over the 82 offsets), or by their own constraints. This changes only the visitation order. Start with short slices at 30, then fill missing 27, then increase time per cell at 30 and 37 within the combined limits. Use all 16 null packets subject to shorter slices. Both routes must verify an exclusion. Never promote a partial search. Additional necessary bounds, if used, must be specified first.

#### Follow-up 2c — remaining length-27 cases

After the nine-second passes, two length-27 settings are still open at threshold 30. Finish the same proof at 30 with up to 100 CPU seconds per route and setting, falling back to 27 for five seconds if needed. For 37 prioritize completing an entire period, beginning with the shortest unfinished one, before moving on. Use up to 45 seconds per open cell within an additional 340 CPU seconds per route at 37. These are continuations of the same deterministic bound by rerunning from the root. Charge every attempt. Keep the comparison results at their shorter budgets and do not infer a rate difference.

### Follow-up 3 — how many errors would it take?

Fixed before computing error bounds. In the main model each individual printed glyph replacement can invalidate at most its own and the following SD visit. Each predecessor-slot exception to a repeating turn rule can invalidate only visits with that predecessor. Remove those visits for free. Bound how many changes would be necessary even then, keeping the deck, frame, stops, length and clock alignment unchanged.

For periods 5,6,7,8 take all cyclic blocks of four residues and every set of up to three residues. These periods cover all shorter main words by repetition. On each subset take the **minimum over the whole word on that subset**, one digit normalized to zero. At each endpoint use the greatest charge forced by any single row or pair within it, floor(252/m) for the largest feasible size there, minimum 4 even if unobserved (m≤56). A deleted visit can change the charge at only one site and can reduce it by at most 248. Therefore a subset with minimum total C requires at least max(0,ceil((C−252A)/248)) affected sites, hence at least that many visits. Sum across disjoint subsets, and separately divide the sum of all length-four block bounds by four, rounding up. Each original residue occurs in exactly four such blocks. A D-visit bound implies at least ceil(D/2) printed substitutions. For a slot correction, at most the distinct y values at that slot can be affected. Within a subset charge the largest such capacities first. Enforce all subset bounds together on the integer number of exceptions per residue. Keep bounds separate from achievable repairs.

Use both arc directions, revisit the complete subset products in opposite orders, and verify minima on tiny cases by explicit per-site size checks and by deleting visits. Check fresh bilingual cases with altered glyphs and with exceptional predecessor turns, plus all 16 comparison packets within the remaining budgets. This is a deterministic distance bound. No claim for insertions, shifted clocks, changed generator rules or optimality of the bounds.

### Follow-up 4 — unsure rounding and noisy copy selection

Fixed before testing this sampler. Keep the original freely grouped short words (maximal periods 5, 6, 7 and 8 also include 2, 3 and 4). Now let **each individual visit**, even a duplicate, independently use either R or F and independently displace the matched fraction u=s/p by at most ε, clipped to [0,1) without wrapping. Test ε=0, 1/16, 1/8, then 3/16 as time permits. This includes mixed conventions, keep-one-draw-per-clock computations perturbed within the indicated tolerance, and the unchanged original sampler. It does not cover skipping generator calls or arbitrary draw sequences.

For size m, allow every integer between the smaller rule at the lower end and the larger at the upper end (use m−1 at a clipped 1). In ascending lengths the lower requirement of an earlier arc must not exceed the later upper bound. The later lower requirement cannot exceed the earlier upper bound plus the intervening length. Include both anchors. Independently propagate the attainable range of complementary counts, starting at zero, increasing its upper endpoint by each gap then intersecting with the next range. Use the same price proofs with full intersections or a weaker maximum over row pairs. An exclusion requires two completed proofs. Check tiny settings against explicit enumeration and practice packets with variable draws and rounding, and repeat on all comparison packets with shorter time slices if necessary. Keep anonymous compatibility, caps and partial decisions distinct. Give no additional recovery or statistical credit.

### Follow-up 5 — exercise the full cover decision on practice cases

The original Eye exclusions never needed a full cover. To check that distinction at full size, make 48 more bilingual nine-panel packets with the words and books withheld from the decision (no letter naming or recovery). Use 12 settings per language, once at its own letter count and once with a 37-group book with spare names. Use short words including repeated corrections. Test valid packets and one altered interior glyph per packet, replacing it by a different glyph distinct from both neighbors. The alteration is not presumed impossible. Require a physical rank replay on every positive. Report exact negative controls separately where the local bound admits a word but no simultaneous partition exists. First try the direct cover driver and an independent search using size-specific candidate groups. Time-slice in remaining control budgets with no extrapolation from caps. Check the latter against complete tiny enumerations including incompatible groups. Keep the primary decision unchanged. These are synthetic decision checks with unsealed practice inputs, no gate.

### Follow-up 6 — can the upper sizes fit into whole groups?

After the first 45-second cap on period 23 at 37 groups, try a stronger cut on remaining long-word gaps. Before applying it, fix this rule. Let c be the largest downward-rounded charge for an endpoint in the partial search, d=min(56,floor(252/c)). The actual group size cannot exceed d. Sort the d's in increasing order. Take the smallest remaining bound h, consume the next h sites including that one (or all that remain), and repeat. If more than 37 groups are necessary, prune. To see optimality for **upper bounds only**, in any feasible partition the first group can be filled to h by taking sites from other groups, as shrinking those groups never hurts. Exchanging a later site in the first group for an earlier one outside it cannot hurt either, since the incoming site supports h and the outgoing site has a weakly larger upper bound. Induct. This relaxation forgets every hole in the feasible size sets.

Use a histogram walk and an independent count of how many sorted sites k groups could reach, with separate arc tables, orders and coverage as before. Compare the greedy proof to exhaustive tiny partitions, test actual feasibility on the same tiny words and the 48 true paths. Try unresolved periods in increasing order for the eyes, then short passes on open nulls with the remaining CPU. The previously measured caps stay in the record. Only a complete checked proof changes the resolved scope. No extrapolation to longer words or promotion for a bound that passes.

#### Follow-up 4b — resolve the optimistic price survivors

At 3/16 the fast pair-price route can reach the last digit on some cells. That does not establish a valid book. Before rerunning those gaps, require the full size intersections, keeping every other rule, including the independent per-visit freedom, unchanged. Both routes must check the same branches. If complete words still pass, enforce the arc intervals for actual groups, including the requirement that enough possible partners exist in every gap. Removing a size at a site is safe if a required count cannot be achieved even with every other site allowing that size available. No inference from caps. Use shorter slices on open comparisons. Check against exhaustive tiny noisy books and true bilingual paths. No change to prior decisions.

For 4b apply the Follow-up 6 whole-group cut first, with the same 252 scale, computing the full all-size intersection and partner-capacity propagation only for **complete words** still surviving that relaxation. Scan both directions until stable or a contradiction and recalculate the lower bound. If a surviving word still needs an exact cover, report the relaxed result first. A partner-count failure cannot certify a working partition. Test whole-group pruning on tiny partitions before these runs.

#### Follow-up 5b — prioritize constrained entries on the withheld checks

Both original cover orders hit short limits on the spare-letter and uneven-frequency controls. Before the new ordering, specify a small charge first for digit trials, and test the most visited endpoints first for the direct groups, preserving every candidate. Check gap capacities with the remaining available sites and sum lower bounds for the unused part. Try a second, explicitly **positive-only** catalog limited to small groups or few unseen sites to resolve remaining compatible examples cheaply. It can supply only a replayed yes, never a negative. Time-slice the same 96 decisions again. Verify any exact negatives using both complete methods. Keep the original caps, no gate or power claim.

#### Follow-up 3b — errors and exceptional turns together

The distance checks bound two separate explanations. Before combining them, keep the same subset certificates. For up to k=0,1,2,3 arbitrary predecessor-slot corrections enumerate the possible numbers of exceptions in each residue. For each subset subtract the sum of the largest corresponding distinct-rank capacities in each of its rows, flooring the required remaining loss at zero. Take the strongest disjoint sum or cyclic average again, then minimize over the allocations and divide by two rounding up. Also let up to k **entire residue classes** have arbitrary per-slot turns by discarding all constraints meeting those classes. This second version is weaker for the same k but grants many more exceptions. Verify the computation on small altered cases and by a second disjoint union algorithm. This bounds fixed-frame printed substitutions still required on top of the stated exceptions, with no claim of achievability. Use all previous packets.

#### Follow-up 4c — finish the three remaining noise checks

The stronger cuts closed the two period-seven gaps and one period-eight gap. Three period-eight checks at ε=3/16 reached 12 s. Keep the same code, both directions, inputs, ordering, proof and threshold. Try these from the root with 32, 34 and 50 seconds respectively (second stop c3, third stop c1 and c3), charging earlier passes too. Only complete dual proofs count. No new null contrast or statistical conclusion.

### Follow-up 7 — remove the alphabet-size assumption

The earlier proofs start at 27 groups and therefore permit at most 56 copies in one group. Before changing that cap, test all sizes 1..82 at each endpoint and request ceilings of 37, 53 and 59 groups on maximal periods 5..8 under the original R/F rules. These include smaller alphabets and, at 53 or 59, ordinary English or Finnish with two cases and a space. Try the 37 ceiling first and the higher ones in order, within another 39 Eye and 56 comparison CPU seconds per route. Use the same price and integer-capacity methods with wider masks. Require dual complete proofs. Check tiny products, 48 full supplied controls and explicit large-group controls including size 82. Supplied-size tests may change the threshold but never use a smaller maximum size. No inference from caps. These are bounds, with the trivial all-singleton book as an upper example.

#### Follow-up 7b — bound both sides of the group-count question

The full-size masks exclude all counts through 59, without spending most of the follow-up allocation. Add ceilings 63 and 69 (two cases, digits and a space) with the same two proofs over periods 5..8. Stop at 27 more Eye and 23 more comparison CPU seconds per route for these ceilings. Separately seek an upper example below 82. On period eight, try 6, 5, 4, 3 disjoint two-site groups, the rest singletons. A pair forces exactly one forbidden digit for each offending visit and choice of endpoint. Intersect the remaining digit sets separately in each residue, fixing digit zero to zero. A common digit at every row and disjointness suffice, as singletons are always legal and R(2)=F(2). Search by largest surviving digit sets first. Do this for both frames and three stops on all packets, with at most seven more Eye and 16 comparison CPU seconds. Check tiny exhaustive pair placements and full-size practice cases. For a yes, independently replay every visit with explicit rotated lists and both samplers, in memory. Record only counts, costs and checked compatibility. Incomplete searches or missing constructions give no lower bound. This is a question about necessary and sufficient numbers of groups, with no text interpretation or statistical promotion.

#### Follow-up 7c — use the proven lower bound

Both routes now exclude 1..63 groups in all Eye cases. For the six remaining Eye checks at ceiling 69, every possible group therefore has size ≤19. Repeat with 64..69, the integer cut and the full-word partner test using exact ordinals. Check the same implication only where both proofs exclude 1..63 on comparison packets. Use at most 29 additional Eye and 18 comparison CPU seconds per route. Tiny partitions and supplied practice groups must still pass. This does not assign any meaning to the letters in a larger compatible book. Count only complete dual exclusions.

One 69-group gap remains at the second stop c1 R, L=8. Within the same 29-second limit rerun from the root with eight CPU seconds per route. No new choices, and no credit for the prior partial traversal. End widening here.

</details>

## What was run

Use the repository root and the existing eyeloop Python 3.12 environment. The initial shell resolved python3 to 3.9. The venv supplies NumPy for W721. Source is under [scripts/work/W809](../../scripts/work/W809/) and compact receipts under [results/work/W809](../../results/work/W809/). The executables and console logs were built under generated/work_W809. The job’s temporary files were removed after verification.

* [domain.py](../../scripts/work/W809/domain.py) imports W795/model.py and literal.py, W775/common.py and controls.py, W764/w764lib.py and plants.py, W721 and W709. Inputs use exact original repository paths. All raw calls and swaps and the extra singleton agree, and the draw at clock t also agrees with the modular power at absolute draw number stop+1+t. Each printed rank agrees by inverse positions and physical deletion. W795 checks W672's archived 74- and 83-site allocations, then builds the original 82-site layouts using raw uppercase letter counts as in W709. The practice text normalization is separate. A literal trial consumes no extra shuffle before the first copy. For a known book, a backward distance count to b is checked against physical forward spelling on the rotated list, including a rational draw, equality of all legal prefix glyphs and inequality at the first error. Failure cannot be repaired by choosing a different letter since b has only one owner.
* [word.cpp](../../scripts/work/W809/word.cpp) and [decide.py](../../scripts/work/W809/decide.py) use distinct (x,y,t) constraints. Two rows r,h with base endpoints e=x+y and j coincide after correction precisely for w[h]−w[r]=e−j mod 82. First intersect all conditions within a row. At each new row position also intersect the masks for these pairs with the previous endpoint mask. This includes every pair, which is equivalent to checking adjacent gaps in sorted order. The second construction uses length 81−y and ordinal m−1−q, recomputed with state p−s. Since p is odd prime and the live multipliers are below p, neither a half-integer tie for R nor an integer floor boundary for F occurs. It merges sorted lists and fills gaps from the opposite side. Both routes use exact integer prices in units of 1/lcm(1,…,56). Each visited depth records tested and retained prefixes, minimum price, and a cross-check on the sequence of prices. For d assigned digits each rejected branch represents 82^(L−d) normalized words. A complete joint negative needs the represented counts to sum to 82^(L−1).
* Full-word cover search, needed on controls, takes a remaining site, tries its possible group sizes and enumerates subsets of the other unused entries allowing that size. For each member already chosen the remaining number of members required inside and outside each arc must fit in the unused candidates. At completion all equalities are exact. Recurse on the complement, including sites without visits. Every partition has one group containing the chosen site. Full practice paths constrain this recursion to the supplied groups. Tiny decisions leave both word and groups free.
* [recheck.py](../../scripts/work/W809/recheck.py) uses only standard Python, CSV, and the stored row order and counters. It rebuilds decks from scratch, indexes each glyph from the end of the shortened list, keeps even duplicate visits, and searches in descending digit order. It recalculates the maximum feasible size for each visited endpoint by scanning all complementary gaps, with reciprocal charges rounded down to billionths. It reads no compiled masks, draws or search program. All 84 main proofs close with the recorded counts. The two compiled routes share a branch driver, so this third check also tests that driver.
* [practice809.py](../../scripts/work/W809/practice809.py) uses seeds of the form 809/arm/packets/language and 809/arm/forks/language/k. EN=0, FI=1. The 48 full packets use each of the 12 settings once for each arm and language. Each preserves the 24/20 body starts within its two triples, reduced by two at c3. Letter offsets are sampled uniformly over valid starts. Free books shuffle weighted or extra-singleton layouts. Tests check the full forward and inverse spellings, and the normalized word and rotated partition in both native routes. The two null streams use 809/labels and 809/heads with altered c2 as predecessor on relabelled c3 packets. During setup Python twice selected an older same-named module. Both failed calls stopped before screening. The local practice file now has a distinct name and W809 is first on the path after the older imports.
* [longer.py](../../scripts/work/W809/longer.py) reindexes digits. For a keyword, put slots with equal printed letters together. For unrestricted words, put slots with equal remainders together. The largest class by distinct observed visits is first. Check that the slot list gives the literal repetition over 0..82. Tiny direct repetition and the indexed decision agree in 72 cases (152,304 word/partition trials, 38 yes and 34 no). All 48 supplied paths survive.
* [long.cpp](../../scripts/work/W809/long.cpp) and [extend.py](../../scripts/work/W809/extend.py) price every site by the maximum over its single-row and row-pair prices, floor(252 / maximum feasible size). Each of these charges is at most 252 times its true contribution. Even if the rows allow different sizes separately, a contradiction at this lower bound suffices. They combine by byte maxima, add only positions 0..81 and compare to 252A. Both proofs are exhaustive branches in their own right. The reverse route swaps the first two rows, reverses digit order and computes complementary counts. Each route checks the branch totals. This avoids relying on the two traversals agreeing on their first cut. Each of the two orderings on each route passed tiny enumeration (97,724 products, 31 feasible cases kept, 33 impossible cases excluded, eight impossible cases kept by this relaxation) and 48 supplied paths. These controls reuse the same packets across the two orders.
* [deep.py](../../scripts/work/W809/deep.py) subtracts each row's own charge from its pair charges when estimating the benefit of adding it next. This affects order only. [finish.py](../../scripts/work/W809/finish.py) uses the same calculation with more time. The 37 ceiling is tried first with 0.45 CPU seconds per Eye case and 0.045 per null. For gaps try 30 at 1.8 s, 27 at 1.6 s, 30 at 9 s and 37 at 6 s. Nulls get 0.058 and 0.054 s respectively at 30 and 27. Final Eye slices are given above. Only complete traversals count, with both directions independently closing at a threshold at least as large as the reported one. Counts at caps can vary.

### Reproduction and costs

For the independent original Eye check, run just `python3 -B scripts/work/W809/recheck.py` from the repository root. Read all saved counts with `python3 -B scripts/work/W809/audit.py`. The latter uses no solver. The former regenerates its CPU receipt. For a fresh run, [build.sh](../../scripts/work/W809/build.sh) compiles the different C++17 routes into the temporary job directory. Run both indices for each route-dependent step before proceeding. The two directions may run concurrently. The commands regenerate the receipts in place, so use a separate copy for reproduction. Keep spent CPU from capped attempts in the totals. Later passes depend on which earlier jobs finished, so timing-dependent coverage can vary. Random labels and numeric settings are in each script.

<details>
<summary>Commands to regenerate the complete results</summary>

```sh
export PATH="$HOME/eyeloop/venv/bin:$PATH" PYTHONDONTWRITEBYTECODE=1
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
S=scripts/work/W809
sh "$S/build.sh"
export TMPDIR="$PWD/generated/work_W809"
python -B "$S/practice809.py"
python -B "$S/decide.py" controls
python -B "$S/domain.py"
python -B "$S/decide.py" decisions
python -B "$S/recheck.py"
python -B "$S/longer.py"
for step in extend deep finish blocks bands whole noisy last alphabet digits between between_last
do
    for route in 0 1
    do
        if [ "$step" = whole ]
        then python -B "$S/whole.py" "$route" 450 68
        else python -B "$S/$step.py" "$route"
        fi
    done
done
python -B "$S/blocks.py" collect
python -B "$S/joint.py"
python -B "$S/withheld.py"
python -B "$S/refine.py"
python -B "$S/pairs.py"
python -B "$S/rebuild.py"
python -B "$S/audit.py"
```

</details>

[Rebuild](../../results/work/W809/rebuild.json) repeated the 144 tiny sets, all 48 supplied packets and all 1,428 original decisions against the final source. Every recorded non-timing field agrees. The first small-case comparison needed JSON normalization of tuples to arrays before matching the stored file. The primary supplied controls took 4.31 elapsed seconds, forks 6.60, literal trials 1.58, both main decision routes with nulls 11.17, and the final rebuild 7.54. The stand-alone reverse check took 18.40 CPU seconds. Combined loss calculations took 3.21 CPU seconds. The following totals are native search CPU seconds per route from the saved receipts. They include unsuccessful timed slices. The pair search is charged in full to both columns.

| Stage | Eye forward | Eye reverse | Control forward | Control reverse |
|---|---:|---:|---:|---:|
| Original and rebuild |0.41|0.42|7.04|7.39|
| Named and 9..13 |0.98|1.01|15.51|15.99|
| 14..27 first |45.79|45.75|93.16|93.87|
| 14..27 separate thresholds |397.14|396.72|74.88|83.67|
| Longer slices |387.34|387.29|0|0|
| Whole groups |450.00|450.00|63.39|64.09|
| Subset minima |2.92|2.71|43.41|45.04|
| Noisy draws, all passes |125.45|125.49|81.80|82.71|
| Withheld controls |0|0|26.23|13.91|
| Larger alphabets and pairs |39.69|40.06|46.40|46.63|
| Total from unrounded receipts |1,449.72|1,449.45|451.82|453.29|

These totals omit Python orchestration, compilation, the separately timed checks above, an early development rebuild (≤0.17 s Eye and ≤2.45 s comparison per route) and interrupted practice-only setup including the counter check. The original, tiny and withheld setup interruptions consumed under 25 additional native control seconds per route. The main menu and the short-word size bracket are independently checked. The remaining CPU allowance cannot cover the longer unfinished 37-group cells on both routes, so I stopped widening before an hour. No material was downloaded, no software was installed and no Eye text was fitted. The 132 compact result files total 4,688,105 bytes. The largest is 299,319 bytes. The staged checker saw no staged files, so I separately checked every W809 result against both byte limits. Nothing was staged, committed or pushed.

## Results

### Original menu

**Why three word positions can settle an eight-position word.** An entry visited repeatedly has one fixed set of other copies. If a short arc has to contain two of them and a longer arc ending there has to contain only one, that group size is impossible. Short gaps also limit how many new copies can be added. If an entry has at most two possible copies in its group, it must use at least half of one group's capacity. Add these fractions across all 82 entries. Even the most generous size left at every site can require more than 37 groups. Once that happens no unused word position can undo the earlier visits.

The 576 literal settings (3 × 2 × 2 × 6 × 8) give 5,184 panel trials. **None completes a panel**, so there is no complete output to read. The exact prefix histogram at lengths 0 through 6 is 3,267 / 1,257 / 408 / 137 / 75 / 23 / 17. For example D9 c1 R, English group, NOITA on E1 first fails at t=2. After 5 the output is 48, y=47. The letter appears four times and two copies precede this entry, but the draw selects copy index one. [literal.json](../../results/work/W809/literal.json) stores all nine first errors per Eye setting. Across 82,944 null panel trials there are no completions and the longest prefix is seven. No first glyph was forbidden in any packet.

For the free book, the 252 requested combinations collapse to 84 joint proofs per packet. At a given length L there are 82^(L−1) normalized words. This is 25,236,306,896,974 length-labelled words per base configuration, before identifying repeats across lengths. Periods 2,3,4 are contained in 8,6,8. Distinct normalized functions on all slots number 25,236,306,338,716 by inclusion-exclusion (two periods in this menu impose their gcd, since there are 83 slots). The two D stops are distinct because of the one-call shift. No shifted frame aliases are assumed.

| L | Tested prefixes across 12 settings | Deepest digit needed |
|---:|---:|---:|
|2|12|1|
|3|12|1|
|4|832|2|
|5|914|2|
|6|996|2|
|7|1,406|3|
|8|33,550|3|

All [84 Eye proofs](../../results/work/W809/decision_eye.json) and 1,344 null proofs close. The Eye search needs one digit in 27 cases, two in 42 and three in 15. Of 37,722 tested prefixes, 459 continue and none reaches a cover decision. For D9 c1 R at length eight start with residue zero, then 6, then 5. Eighteen of the 82 relative values at 6 survive. Across 1,476 extensions the least group bound is 46.8458749678. Thus even a much shorter list of visits than the full packet suffices. These are lower bounds on necessary group counts, never constructions.

### Controls

[Small products and 48 practice packets](../../results/work/W809/controls.json) pass. At n=3..6, L=2,3, direct enumeration checks 1,086,048 products including every unnormalized word and all partitions for 144 visit sets. The 648 decisions across all A comprise 288 yes and 360 no, including 63 no cases requiring cover rather than just local sizes. For example, n=6 and A=2, last stop R, corrections (0,0,0), every site has a possible nonsingleton group. The only possible triple is {1,2,3}, no larger group works and its complement fails. Even two individually legal groups can compete for the same site.

The 48 full supplied controls include 26 repeated-correction words, 44,429 distinct visits, 22,545 wraps, 386 empty arcs, 422 uses of slot 82 and 2,136 visits to singletons. The encoder and independent physical replay agree. The counts below are **median X₄ / number ≤4 of 2,000** from [32,000 edits](../../results/work/W809/forks.json). A match after the edits synchronizes immediately because the next predecessor and draw then agree. Censor values above 40 to 41 when finding medians.

| Arm | k=1 | k=2 | k=3 | k=4 |
|---|---:|---:|---:|---:|
| Literal EN |30 / 205|31 / 211|31 / 154|32 / 97|
| Literal FI |33 / 171|32 / 157|34 / 117|34 / 90|
| Free EN |37 / 158|35 / 177|37 / 105|37 / 74|
| Free FI |39 / 153|38 / 138|39 / 104|40 / 69|

### Follow-up 1 result

[All 156 cases](../../results/work/W809/longer_eye.json) exclude the full 27..37 range on the eyes and all 2,496 null cases do too. This took 945,124 Eye prefixes. At most four digits were needed, at most two for each named keyword. Here NOITA and SAMPO both mean five independent values, already contained in the main menu. LUMIKKI is a subcase of period seven. The other words except the last are contained in the newly tested lengths. The 27-character keyword closes using just one or two of its distinct letters.

### Follow-ups 2 and 6 — longest unrestricted words

[whole.py](../../scripts/work/W809/whole.py) checks 2,352 upper-bound profiles on 2..7 sites against the size profiles of every partition. The two count recurrences agree with valid control words. In each remaining gap the new searches had up to 86 CPU seconds per Eye setting, 450 total on eyes per route, and 0.035 per open null, 68 total on controls. The 23, 24 and 25 gaps all close in both directions. The table counts **checked exclusions**. Eye denominators are 12 per period and comparison denominators 192. Each entry is 27 / 30 / 37. [audit.py](../../scripts/work/W809/audit.py) joins the threshold proofs for each cell and takes the smaller verified ceiling across routes.

| L | Eyes | Comparisons |
|---:|---:|---:|
|14|12 / 12 / 12|192 / 192 / 192|
|15|12 / 12 / 12|192 / 192 / 192|
|16|12 / 12 / 12|192 / 192 / 182|
|17|12 / 12 / 12|192 / 192 / 157|
|18|12 / 12 / 12|192 / 192 / 134|
|19|12 / 12 / 12|192 / 192 / 79|
|20|12 / 12 / 12|192 / 192 / 34|
|21|12 / 12 / 12|191 / 176 / 0|
|22|12 / 12 / 12|190 / 164 / 2|
|23|12 / 12 / 12|190 / 142 / 1|
|24|12 / 12 / 12|184 / 132 / 1|
|25|12 / 12 / 12|174 / 102 / 0|
|26|12 / 12 / 7|146 / 56 / 0|
|27|12 / 12 / 0|86 / 12 / 0|

The 17 remaining 37-group Eye settings are period 26 on D at 278659395 c3 R, all four period-26 settings at 1914101305, and all 12 period-27 settings. These are UNKNOWN because of caps, including cases with billions of prefixes visited. Both smaller alphabets are closed through 27. Much shorter comparison budgets make differences in completion counts unsuitable for inference. Every decision is conditional on the continuation and the stated turn rule.

### Follow-up 3 result — changes needed in the original rule

[blocks.cpp](../../scripts/work/W809/blocks.cpp) enumerates all normalized subset words at once. If a subset has j residues, both directions must return exactly 82^(j−1) cases. The reverse route takes the last residue first. [blocks.py](../../scripts/work/W809/blocks.py) compares every integer minimum, then solves the integer exception constraints by selecting a violated subset and adding one exception in each possible constituent row in turn. It also checks the Eye minima by exhausting allocations up to the first feasible count. [Raw minima](../../results/work/W809/blocks0.json) and [reverse minima](../../results/work/W809/blocks1.json) agree throughout. There are 48 period/setting cases per packet. The receipts give subset minima for each case.

The entries below are **minimum lower bounds** over the twelve settings, in the order affected visits / printed substitutions / exceptional slots. The two repair operations are alternatives in this table.

| Period | A=27 | A=30 | A=37 |
|---:|---:|---:|---:|
|5|62 / 31 / 5|56 / 28 / 5|41 / 21 / 4|
|6|56 / 28 / 5|50 / 25 / 5|38 / 19 / 4|
|7|53 / 27 / 6|48 / 24 / 5|35 / 18 / 5|
|8|50 / 25 / 6|44 / 22 / 6|30 / 15 / 5|

One consequence is that even treating predecessor slot 82 as zero **before** indexing cannot save the model. That changes at most one slot. Among all original settings, the A=37 minimum of 15 substitutions compares with 14–17 across the 16 null packets. Every null also needs at least four exceptional slots. [Losses by case](../../results/work/W809/losses.json) are deterministic bounds. There is no evidence for a special near fit to the eyes.

The tiny deletion check covers 148,373 products in 32 cases, including 13 with positive deficits. At a fixed word, direct enumeration of earlier partners checks each mask minimum. Over all words and partitions the number of failed visits and distinct failing predecessors must meet the computed lower bounds. The altered controls use 24 packets with 1, 5, 20, 50, 100 or 250 substitutions (repeated edits allowed), and 24 with 1, 3, 6, 12, 24 or 40 slot exceptions. All respect the true budgets, with a nonzero visit bound in 24 packets. [joint.py](../../scripts/work/W809/joint.py) checks combined losses twice, once by splitting at the lowest set bit and once by inserting disjoint subsets in turn. An exceptional slot can change only the sites reached by its distinct ranks before any edits. An exception touching a replacement at either end of a transition is already covered by counting both adjacent visits for that substitution.

[Combined bounds](../../results/work/W809/joint.json) pass 459,000 small checks. The table gives minimum **additional substitutions** over the short-word menu at each exception budget. Each entry is “arbitrary individual slots / arbitrary entire remainder classes.” Thus even if all slots belonging to three remainder classes can depart from the word in different ways, two or more printed substitutions are still needed at A=37.

| A | No exceptions | 1 | 2 | 3 |
|---:|---:|---:|---:|---:|
|27|25 / 25|20 / 20|14 / 14|8 / 8|
|30|22 / 22|16 / 16|11 / 10|6 / 6|
|37|15 / 15|9 / 9|5 / 5|2 / 2|

### Follow-up 4 result — mixed rounding and draw uncertainty

**All 24 maximal-period Eye cases close at each of the four tolerances**, including 3/16 of the full unit interval. The bound is symmetric around the matched draw. At the two clipped ends, use the first or last copy. The reverse route uses 1−u and complementary ordinal m−1−q. The interior cut points here cannot be ties since p is prime, larger than 2m and coprime to 16. The same interval can be reused for identical visits, even with separate choices, because their required ordinal for a fixed book and size is identical.

[bands.py](../../scripts/work/W809/bands.py) compares independent integer ranges with rational R/F bin intersections. At 0, 1/16 and 1/8 the price bound excludes all 24 Eye and 384 null cases each. At 3/16 the fast pass closes 18 Eye cases. The other six reach the end of at least one branch. No valid partition follows from that fact. [noisy.py](../../scripts/work/W809/noisy.py) uses the integer group count and [partner.h](../../scripts/work/W809/partner.h). For each full word and m, start with all possible sites. At b the difference in the number of still possible sites in successive nested arcs is the maximum increase of the copy count. Intersect the interval after each gap and check that m−1 is reachable in total. Eliminate impossible sites and repeat to stability. A true m-group can never lose its first member to this test. Then check the exact reciprocal sum with these surviving sizes. If the count is already impossible on all branches, no cover can exist.

| Stop and frame | L | Full words requiring the partner test in the completed pass |
|---|---:|---:|
| D c1 |8|0|
| D c3 |8|2|
| D after R(1) c1 |7|4|
| D after R(1) c1 |8|468|
| D after R(1) c3 |7|32|
| D after R(1) c3 |8|221|

Both directions check the same completed totals. All 727 terminal tests close before partition construction. At a terminal partner cut, 9,325 in the final depth field is a rejection flag. Three period-eight cases needed [longer passes](../../scripts/work/W809/last.py) from scratch. At 3/16, 277/384 null cases have dual proofs and the other 107 lack a completed proof in at least one direction. The null limit here is 0.06 then 0.43 CPU seconds per route and case, against three then twelve seconds on eyes before final passes. Controls cover 98,291 tiny products across 96 settings and 48 noisy English/Finnish practice paths with per-visit deviations and both rounding choices. Both checks retain all 49 possible tiny cases. The fast bound keeps six false positives, the stronger one keeps one. No statement about larger tolerances follows.

### Follow-up 5 result — full-size partition decisions

[withheld.py](../../scripts/work/W809/withheld.py) draws a separate 809/withheld stream. Every packet has nine independently selected text windows with the public lengths. For 37 groups the additional names each occupy a site taken from a letter having at least three, and never occur in the input text. The altered packet changes a uniformly chosen interior position in a randomly chosen panel to a different glyph distinct from both neighbors. There are 24 ordinary and 24 spare-name packets. [Original attempts](../../results/work/W809/withheld.json) allow 0.25 CPU seconds per route and case. Direct subset order capped on all 96. The catalog order verified 28 valid and 21 altered packets as compatible, rejected seven altered ones and capped on the other 40.

[refine.py](../../scripts/work/W809/refine.py) orders each node's digits by ascending bound and [priority.h](../../scripts/work/W809/priority.h) deletes peers in zero-count gaps, checks mutual support and removes sizes unable to fill each gap. The direct recursion chooses the most visited site, tries large sizes first and shortcuts when all remaining observed sites can be singletons. The independent [group_cover.h](../../scripts/work/W809/group_cover.h) orders by fewest groups. It enumerates each group anchored at its first visited site, permits unvisited sites on either side, checks exact arc counts and branches on disjoint groups. If only unseen sites remain, any split into the required positive number of nonempty groups is allowed. Catalog enumeration stops at 300,000 groups. The final positive-only variant restricts listed groups to size at most ten and at most one unseen member, keeping unseen-only completion. A failed restricted search never certifies a negative.

The direct refinement allows 0.75 s, ordinary reverse retries 0.45 s and positive-only retries 0.45 s each. A preliminary withheld run stopped at the timeout counter consistency check after 13 complete pairs. At the timer boundary a digit counted on entry can time out before the depth counter advances. The verifier now allows one untested entry on CAP only. All finished negatives still require exact prefix coverage. Replayed the same 96 trials from the beginning. The original catalog and both unrestricted refinements agree with 194,921 tiny trials on 120 decisions (57 yes and 63 no).

[Final decisions](../../results/work/W809/refine.json) with no book or digits supplied give **48/48 positive replays**, plus 41/48 after substitution. The direct refinement supplies 47 and 40, with the two remaining compatible cases verified by the restricted catalog. All seven rejections are joint negatives in the two unrestricted implementations. Each has one locally surviving word. Two already fail when peer availability is checked and the other five require group search in the direct refinement. Thus local feasibility can be misleading on full packets too. A positive means only that a partition emits all the ranks. No agreement with the planted names is needed and the original words and books are not claimed recovered.

### Follow-up 7 result — the smallest book alphabet is between 70 and 77

[alphabet.py](../../scripts/work/W809/alphabet.py) widens the domains to 82 bits. Even 83 times lcm(1,…,82) needs only 123 bits. All 48 supplied paths and 108 additional full-size cases with group sizes 57, 63, 64, 65, 66, 79, 80, 81 and 82 pass, including the exact supplied group and the relaxed screen. The unrestricted masks close all 48 original stop/frame/sampler cases at maximal periods 5,6,7,8 for ceilings 37, 53 and 59. All 768 comparison cases close at each ceiling. [digits.py](../../scripts/work/W809/digits.py) closes all 48 through 63. At ceiling 69, 42 close, four reach a full word under optimistic pair prices and two cap. All six gaps are period eight with R.

For each gap any book with at most 69 groups now needs at least 64. That leaves at most 82−63=19 copies for any one group. [between.py](../../scripts/work/W809/between.py) repeats the integer and partner tests for this narrower interval using exact ordinals. Five close in 4.7-second slices. D c1 R reaches the cap. A [full replay with an eight-second allowance](../../scripts/work/W809/between_last.py) closes the sixth in 5.63 / 5.69 s with 360,095,621 branches each. Of the 48 cells, **all 48 exclude every number of groups from 1 through 69**. Thinner null passes close 704/768 through 63 and 470/768 through 69. The rest are unresolved. These calculations supply lower bounds only.

For the other direction, [pairs.cpp](../../scripts/work/W809/pairs.cpp) collects visits at the same unshifted endpoint in one residue. If a pair's other member is at backward distance d, the visits choosing the first copy need y<d and those choosing the second need y≥d. The largest y in the first set and smallest in the second determine all allowed distances. Check both endpoints for each digit. Intersect the digit masks while adding disjoint pairs, ordering options by the product of their initial digit counts. Singletons impose no constraints. Per setting use at most one second on eyes or 0.11 s on comparisons, with cumulative slice endpoints at 68%, 89%, 96% and 100% for six down to three pairs.

[pairs.py](../../scripts/work/W809/pairs.py) checks 168,410 small products in 120 cases (54 possible, 66 impossible) and 24 positive full packets with six pairs. For **each of the six stop/frame combinations**, a period-eight word and a book with five disjoint pairs plus 72 singletons reproduce every rank. The six-pair attempts all cap. The same choice works for both rounding rules since only sizes one and two occur. Each positive was checked by direct rotated-book spelling under both rules and the independently checked rank traces. Only [counts and costs](../../results/work/W809/pairs.json) were kept. The 96 comparison combinations return nine six-pair, 85 five-pair and two four-pair constructions. Large books fit ordinary comparisons too. There is no language evidence here.

The 70..77 interval is for the minimum over words of length 2..8 **within each base setting**. The upper example always uses length eight. It need not give a single book across different frames, stops or packets.

## Limits

This tests the published fixed decks and their three matched continuations. It resets by panel, keeps the prior fields, and indexes one common word by the previous **slot**. The mixed-draw, error and larger-alphabet extensions are separate. Their allowances cannot simply be combined. In particular, the lower bound of 70 groups assumes the original matched draws and periods 2..8. The 77-group examples give group identities no language meaning. No readable text was selected and no unknown-key recovery gate was run.

Every negative in the original menu has a proof on both routes. A bound that passes is only permission to keep looking. The larger menu has 17 unproved Eye cases at 37 groups. Further unrestricted turns, different state updates, unknown generator delays, different book lengths and shifted message boundaries remain outside this result. The null packets test whether the same conclusions are generic. All nine panels were already exposed and no significance test or discovery claim is made.

## Next

1. Tighten the 70..77 interval by testing all small nonsingleton groups jointly with the digit domains, starting at six saved letters. Allow about one CPU hour per route. The two-copy constructions give a positive control.
2. Finish the 17 outstanding 37-group cells by splitting two fixed residue digits into independent subproblems and verifying disjoint coverage. Budget an initial three CPU hours per route. Completion time is unknown.

WORK_SUMMARY id=W809 verdict=NOTHING readable=no gate=none eye_data=yes minutes=53
