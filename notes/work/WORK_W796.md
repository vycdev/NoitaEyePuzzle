# W796 — Does the printed card reverse the next shuffle? (Codex worker, GPT-6, 2026-12-15 00:17:48–01:17:18 UTC)

## Result

Letting the printed card change the shuffle direction gave **no excess** of early reader coincidences on the Eyes.
The best of 24 settings scored 1.328%, with p=.2775 against reordered decks and .3495 against unrelated moves.
All 800 practice cases cleared both cutoffs, compared with 5 of 500 unrelated cases. Matching the opening still left the Eyes below every one-exchange reference score at the three stops.
Under the separated-reader rule, one fixed exchange per active letter needs at least six active letters at the matched stops and at least three even with an arbitrary common shuffle.
A check averaging over all shuffles also challenged the one-exchange practice model. The same check was inconclusive with two exchanges.
No text was decoded. Other message sources, move choices and exchange rules remain open.

## Test as fixed before running

The question is whether a visible choice of direction restores W777's missing concentration of reader positions. Targeted searches of notes/IDEAS.md and data/research-map.json for printed card, signed shuffle, shuffle direction, cross-clock collisions, common shuffle, reader bank and feedback found other feedback rules and reader problems, no duplicate. W777 already tested fixed directions (including our 12 control cells), W773F tested letter exchanges and W693 literal moves. Here each *printed* glyph sets the direction anew, using its slot in the **initial** deck. The deal, prefixes, four forks and earlier misses are known on all nine panels. No held-out claim, letter-name or reader fitting, plaintext selection or gate.

* Batch 52 with batches 46 and 47. Validate data/derived/messages.json in natural order against the base-five digits in data/derived/trigrams.csv, W671 deck.json draws, c0 in slots 74…82, 66,5 and all 36 opening lengths. Start 234899046, advance s ← 16807s mod p with p=2147483647 before each swap i with floor((i s + floor(p/2))/p), i=82 down to 1. Each of D9 after nine draws, D after 82 and D after 83 (singleton) supplies B. From that stop shuffle fresh identity once for S by the same 82 draws rule. Reset B at raw c1 or c3, preceding fields external. No top swap. No earlier shuffle.
* For slot x in fixed B use parity (even positive) or split (x<41 positive), each also negated. At each event print g at reader r, gather new[j]=old[S^e(j)] with that sign, then exchange two slots by the fixed T_r or do nothing. Before t let h be the sum of **earlier** signs in that panel. Project g to S^(−h)(slot_B(g)). One terminal event per distinct nonempty message prefix starting at the reset, t=0…47. Compare every unordered pair at different raw clocks, including equal h. Divide equal projections by all eligible pairs. Maximize exact fractions over 3 stops × 4 signs × 2 frames = 24 cells. Separately run the 12 cells with constant ±1 on the same inputs and null draws, descriptive only. Recompute by a second prefix traversal and signed physical motion including paths through zero. Check all generating encodings also by card locations.
* Per packet use 1,999 fresh uniform permutations of slots 0…73 shared by both B heads with tail fixed, as in W777's batch control. Separately use 1,999 fresh triples of independent uniform 83-slot permutations replacing the three S, keeping B. Re-evaluate the whole menu including signs on every draw. Rank each maximum against its own menu's maxima. Both inclusive upper p=(1+#≥)/(1+1999) must be ≤.01, i.e. strictly exceed both sorted 1-based order statistics 1980. Keep ties. No pooling or multiplying tails.
* Controls first. W773 N (opening tree and edits, no atlas ties), whole batch-46 Kalevala EN27 and FI30 × independent per-reader activity .5 and 1, 200 packets each. Use W777's cycle completion counts to draw a uniform size-A subset R disjoint from S(R), permute assignments uniformly. For each marked reader uniformly draw one unordered pair until S(T_r(R)) and S⁻¹(T_r(R)) both omit r. Record infeasible banks, redraw infeasible unrelated S. At c1 encode the whole text, at c3 keep 66,5 and start on the third letter. No seam conditioning. Cycle through cells with rotated starting points across strata. For 500 more independent W773 N packets cycle strata and within each cycle cells, generating with an independent uniform feasible S, testing the original menu. Use labelled reproducible streams rooted at 796. Include batch 47's eight common relabellings of c1 onward and eight random heads with the same tests.
* Power requires at least 160/200 true hits in **each** stratum and at most 10/500 unrelated hits. Use the specified maximum throughout and also require the supplied true cell itself to clear both maximum cutoffs in ≥160/200 per stratum to avoid crediting a wrong cell. Powered double hit on the Eyes → SIGNAL for structure only. Powered miss → NOTHING for this enrichment. Otherwise UNCLEAR. Incomplete checks stay UNKNOWN.
* Batch 47 return diagnostic. Predict slower returns when the two edited paths acquire different signed counts. Use W767's 20-letter burn, replacement length k=1…4 with first and last different, shared remainder through 80. For each distinct stop × sign (also fixed ±) × language × activity × k use 2,000 pairs, fresh keys. The reset precedes the burn, so frame labels here are aliases. X₄ is the first offset 1…40 from the first difference starting four equal emissions, else right-censored. Report median and share ≤4, descriptive only.

### Follow-up 1 — does the opening account for weak concentration?

Fixed during practice runs, before target scoring. A miss against unrelated moves would not by itself show that the Eyes look unusual under the proposed generator. Use W777's conditional comparison, now conditioning the exchange on **two** legal directions. For each of 24 generating cells × EN/FI × .5/1 draw 1,999 fresh W773 N reference packets and 199 own checks. Compare the same 24-cell maximum to each law with inclusive plus-one **lower** tails. Challenge the union of 96 laws only if every tail ≤.01, pooled own rejection ≤2%, and at least 90% of the 16 batch controls and 90% of 500 unrelated packets reject every law. Holding a fixed true component, rejection of all implies rejection of that component. No independence assumption across laws. Batch scores, including fixed-direction scores, remain descriptive. This follow-up cannot change the primary verdict.

For c3 reject reader assignments that start any panel with 5. For c1 force 66 then 5. With x=slot_B(66), y=S^(−e(66))(slot_B(5)), all matched cases have distinct nonadjacent x,y on nontrivial cycles and x has two different neighbors. For size A the first exchange has C=3403−2A legal pairs. Two of the 82 pairs touching a reader y are illegal. With activity q, F=1−80q/C is the probability of fixing y if it is the second reader. E=q/C moves any other reader to y. Given x as first site, let p=count(banks containing x and y)/count(banks containing x)/(A−1). Weight a doubled opening letter by E and a different pair by E+(F−E)p. For different letters mix the x-only prior (weight E, y still possible) with x,y forced for the two letters (weight (F−E)p). Given sites, force the unique exchange if needed, else condition the first letter's action on fixing y. Exhaust miniature cases, replay samples by card locations and check all scores twice.

### Follow-up 2 — reversals without supplying the move

Fixed before scoring. Two opposite steps restore the common move, which can return a card to its reader. More generally a zero signed sum needs an even gap. Predict more repeats at even than at neighboring odd gaps. Count within each panel, for every raw start c≥25 with c+13 available, matches with c+2,4,…,12 **minus** matches with c+3,5,…,13, summed over all panels. Compare one signed integer without selecting a gap. This avoids shared starts, immediate repeats, and fitting any move. Earlier I2289-1 concerns just the lag-two deficit, and notes/ROTATION_SHUFFLE_ABA.md concerns a different rotation rule.

* Let S now be a uniform feasible permutation, R and exchanges as above. Test any independent fixed set of b positive glyphs, b=0…41, and by sign reversal also 42…83. Under this prior conjugating S, readers and exchanges relabels slots freely and preserves equality patterns when the sign set is transported too. Inverting S and complementing signs gives identical moves. Thus the law depends only on the smaller side's size. No inference over sets. Also test the actual three supplied moves and four direction rules. Use W773 N, both activities, languages and frames, same unconditional framing as the primary. A common set of simulated texts, moves or keys across comparisons is allowed. Check by direct comparisons and a second gap counter, with physical samples and conjugation tests. Apply also to the 16 batch controls and verify invariance.
* Use 4,999 fresh references and 500 validation packets per law. For the 42 sizes × 8 laws and 96 supplied laws use inclusive lower tails. Report each size's **largest** tail over its eight laws. At .01 require all 96 for a supplied-move challenge and all eight for balanced b=41. For exploration of skew use Bonferroni .01/42 on the worst tail per size. Require pooled own rejection at nominal .01 ≤2% and ≥90% rejection of constant-direction b=0 controls for a challenge to balanced reversals (all component laws). No claim for deliberately dependent moves, nonuniform exchanges, other sources or the exact external fields. This is a separate model check, never an additional opportunity to call a primary hit.

### Follow-up 3 — all balanced splits after a linear change of slot numbers

Fixed after primary practice calibration and before target scoring. Parity and the midpoint are two cuts of a cyclic arithmetic progression. For fixed starting slot x take positive when (a x + b) mod 83 < 41, and also the complement. Cover a=1…82, b=0…82. Identify (a,b) with (−a,40−b). Check all distinct rules including the four original signs. Use all three matched moves, both frames, the same prefix fraction and **one** maximum over the expanded menu. A common shift of h over all the overlapping c1/c3 events preserves their pair equalities. Check any use of this shortcut against independent walks. No sign fitted outside this finite menu.

* Use 999 fresh draws per arm with plus-one upper tails at .01, including heads, independent triples and a third null preserving the shared generator stream. For the third, choose a uniform nonzero pre-deal state and rebuild moves at offsets 9,82,83 from that same state while holding B fixed. This checks whether the overlap of calls for the last two shuffles matters. Evaluate all three on the Eyes. On each batch control allow stopping an arm at ten inclusive crossings, which proves failure even if all remaining draws miss. Verify the entire observed, batch and null menus by a second scoring route. Count complete scans. Cap at 25 elapsed minutes after practice generation, unfinished arms UNKNOWN.
* For sensitivity take 999 independent W773 N packets per language × activity, choosing the generating rule uniformly among these splits, with independent uniform stops and frames. Measure the generating cell and compare its score with the **entire observed maximum**. This gives a conservative lower tail under the practice mixture, since the practice maximum cannot be smaller than its generating score. Check the generating cells by physical motion. Record the share above .020 (the W777 benchmark) and require ≥90% above it per stratum. A maximum clearing all three nulls with this calibration merits separate investigation only. Lower-tail challenges require all four plus-one ranks ≤.01. No upgrade of the primary verdict.

### Follow-up 4 — prevent a few short cycles from dominating

Fixed after Follow-up 2 missed its constant-direction control requirement. A card on a short cycle can contribute many pairs even with no reversals. Test the same short gaps but compute even minus odd separately for each glyph, limit each contribution to [−2,2], then sum. This asks for an excess spread across cards. Retain the original failed check. Use fresh draws only, under uniform feasible S, independent balanced signs (the b=41 equivalence class), both reset frames, EN/FI and .5/1. As a stress test increase the number of disjoint exchanges per marked letter to k=2,4,8 alongside k=1. Sample a uniform matching by shuffling endpoints without replacement and rejecting the **entire** matching on violation of either no-repeat condition. All k exchanges recur together for that letter. Compare to paired constant-direction packets with the same keys.

* For each k × eight strata draw 9,999 references, 1,000 fresh own and 1,000 fresh fixed-direction controls. Only use the latter two for validation. For each k the Eye lower-tail plus-one rank must be ≤25/10,000 for **every** stratum (Bonferroni four k at .01), with ≤2% own rejections and ≥90% fixed-direction rejections pooled over strata at that same threshold. Check thresholds both per corresponding stratum and simultaneously against all eight, requiring both. Verify the statistic by grouped and direct counts, validation by card motion, and the same invariant batch comparison. Report the first failing disruption level, if any. This new check studies an unconditional distribution, not exclusion of individual keys.

### Follow-up 5 — a necessary number of exchange endpoints

Fixed after the primary miss. A deterministic companion can ask whether *any* text using very few active letters could work, independent of how those exchanges were drawn. No fitting. Use the original 24 cells, first 48 and whole messages. Let E be the union of slots touched by any active exchange. Before its first touch, a printed glyph g has followed the clean path from x=slot_B(g). With signed heights h₁,…,h_t after the first through t-th moves, the projected site p=S^(−h_t)x must be a reader unless E hits the set of S^(−h_i)x for 1≤i≤t. At t=0 this set is empty. Otherwise it is a cyclic interval containing p, since steps are ±1. Two adjacent projected sites cannot both be readers, so E must meet the union of their intervals, still a cyclic interval. Include self-conflicts on fixed points. Two conflicting resets are impossible. Drop the bank size, keep only independence. Minimize endpoint count exactly for these necessary conditions by circular interval stabbing. Check by an independent opposite traversal with explicit slot histories and by tiny exhaustive subset enumeration. Report ceil(minimum endpoints / 2) as a lower bound on active letters for one exchange each. Check the same bounds on all 16 batch controls and on fresh legal practice packets including zero activity. A lower bound may rule out fewer active letters only within these assumptions. It does not show the bound is attainable.

Also allow **arbitrary S** while keeping the observed sign path. For a common glyph at heights differing by one, at least one path must touch that card. For each integer height band containing zero count distinct such glyphs witnessed by two prefixes staying within the band. Each endpoint can account for at most one original card per height at first touch, so divide by band width and round up. Maximize the bound over bands. Check by explicit path sets and verify on practice data. This extension gives a source-independent bound without selecting any permutation.

### Follow-up 5a — short proofs of the endpoint bounds

Fixed after the two minimizations. Try to certify the six-active-letter claim using only pairs of events with **disjoint** required intervals, 11 or more pairs per matched cell in the first 48 events. Try each seam of each cycle, keep only intervals not crossing it and pack by earliest end. Eleven such pairs suffice because a transposition has two endpoints. For arbitrary S supply a height band and distinct glyph witnesses proving at least five endpoints in each whole-message case. Save only event coordinates, with zero-based panel in natural order and raw c, no key information. Verify proofs separately from trigrams by literal slot motion and by counting signs on each prefix. A weaker packing does not change the exact minimizations.

### Follow-up 6 — calls between the deal and the signed move

Fixed after the matched-stop and linear-split scores, before a delay score. The alphabet and exchanges could have consumed draws before S. W777 allowed 0…65,535 intervening calls with fixed directions. Use **every** delay in that range after the three matched stops with the four original signed rules. No pre-deal block. This covers more than a full 83-by-83 table. Keep B fixed. Offsets from the original pre-deal state are 9…65,544 for D9, 82…65,618 for D (merge the overlap). That is 131,073 deck/offset pairs, 1,048,584 cells with the original two frames. Score the same maximum through t=47.

* Three inclusive plus-one upper tails as in Follow-up 3. Random heads shared across decks, independent uniform moves per distinct offset (reuse at equal offset), or one uniform nonzero pre-deal state with all offsets rebuilt. Require all ≤.01 for a notable result in this exploratory comparison. For batch controls use 199 draws per arm with stopping at two inclusive crossings. A partial arm with two crossings is a proved miss. Use both CPU slots for independent draws. After timing the 16 batch comparisons, use the largest of 199, 499, 999, 1,999 draws per arm projected to fit within 32 elapsed minutes for **batch and target together**, estimating time per draw by aggregate wall time divided by total complete scans including observed scans. Budget another 10% margin on the projection. If none fit use 199 with the same cap. Unfinished tails UNKNOWN. All calibration independent of the Eye delay scores.
* Require two independent enumerations agreeing on each score or on the complete maximum with sampled physical checks. Independently validate the overlapping starts and check for additional move aliases. Use 999 fresh W773 N packets per stratum with uniform random delay, stop, frame and rule. Use the same .020 practice sensitivity and conservative mixture lower-tail rules as Follow-up 3. A delay result cannot alter the matched-stop verdict. This tests a finite range and makes no all-state claim.

### Follow-up 7 — keep the printed sign but average out S exactly

Fixed after inspecting the primary same-height contributions and the two failed sign-blind repeat controls, before computing this statistic. Distinguish an incorrect sign rule from an incorrect source for S. Here the sign still comes from B. Average the collision fraction over all 83! permutations instead of supplying or choosing a move. This is an arithmetic statistic. The permutation average does not condition on feasibility of a reader bank. Check it against exhaustive tiny permutations and by a second divisor-based method.

* For gap d=|h−h′| put τ(d)=#{1≤k≤83 : k divides d}, including τ(0)=83. The cycle length of a given slot under a uniform permutation is uniform. Thus a projected pair collides with probability τ/83 if its glyphs agree and (83−τ)/(83·82) otherwise. Sum in exact units 1/6806. As before compare only distinct raw clocks, counting each prefix once. Use **all** events from the reset and separately the pairs whose two raw indices are ≥51 (compute h from the original reset). For each horizon take the maximum across the two decks, parity or midpoint, and two frames. Sign reversal gives identical scores and the two D stops are aliases. In the late slice the two frames also coincide.
* Compare to random heads and separately to one common uniform permutation of all 83 body labels. Recompute the entire maximum and paths each time. Use 1,999 new draws per arm on the Eyes and 199 per arm on practice and batch controls, inclusive upper plus-one p≤.01 in both arms. A descriptive excess needs both horizons, with the **same** deck and split clearing both maximum cutoffs on both horizons (frame alias in the late slice). This is a post-primary check on exposed panels and cannot promote the verdict.
* Generate 200 fresh W773 N packets per stratum as in the main test except S is uniform feasible, cycling original cells. Generate 500 fresh otherwise identical controls with direction fixed, alternating ± over successive complete rounds of strata. Require ≥160/200 true double hits per stratum and ≤10/500 constant-direction hits separately per horizon for a powered comparison. Check the same restriction across both horizons. Read no letters from the Eyes. Cap this extension at 15 elapsed minutes after the delay scan, leaving unfinished comparisons UNKNOWN.

### Follow-up 8 — can the test tell the two directions apart?

Fixed after observing 275 fixed-direction hits among 800 signed practice packets. Keep exactly those 800 texts, starting decks, frames, moves, reader assignments and legal exchanges. Re-encode each twice with direction always forward and always backward. Check both physically and repeat both primary menus on each with 1,999 heads and 1,999 triples using the same randomization streams as its original packet. No new Eye comparison. Report both hit rates, the frequency of a false attribution of signed feedback on fixed packets and the classification obtained by comparing the two maxima directly. A tie is unresolved. Call the comparison useful on these packets only if the correct maximum wins on ≥95% of the original signed and each fixed orientation in every stratum. Do not treat paired outcomes as independent or infer a direction from two low Eye scores.

### Follow-up 9 — condition the unknown-shuffle comparison

Fixed after Follow-up 7 passed its practice controls. Does a low averaged score actually challenge **uniform feasible S** after conditioning on 66,5? Use the same full and late scores. For each of k=1,2,4,8 disjoint exchanges per marked letter as in Follow-up 4, test 16 distributions (EN/FI, .5/1, c1/c3, D9/D). All four direction rules are covered within each. Compare the **generating** split's score to the entire Eye maximum for each horizon. This is conservative for lower tails. Use 4,999 fresh accepted references and 500 checks per law. Require both inclusive lower ranks ≤12/5,000 (Bonferroni .01/4) in every component for a challenge at k, ≤2% own rejections per horizon, and ≥90% of Follow-up 7's 500 fixed controls and of 16 batch controls below every component cutoff on both horizons. Keep the tests separate and never promote the primary verdict.

The majority sign class has 42 cards and the minority 41. For D9, 66 is majority and 5 minority for both partitions. For D both are majority for both. Take even positions as positive. Slot conjugation transports any split and its two labelled cards to this representative, inverting S for reversed signs. The random feasible S, bank and matching laws are invariant under these transformations. At c1 accept draws that start majority then the required class. Emissions are distinct. Within each class a uniform relabelling can map them to exactly 66,5 with a probability constant on the accepted event. The generating score is invariant to this relabelling. At c3 reject a first emission of the designated 5 slot, respecting its class. Use separate reference and validation streams, allowing common random numbers across laws. Check class equivalence, physical samples and independent score computation. Cap at 15 elapsed minutes, incomplete laws UNKNOWN.

## What was run

From the repository root with Python 3.9.6, the standard library, clang++ -O3 -std=c++17 and assertions enabled. [Scripts](../../scripts/work/W796/) and [compact results](../../results/work/W796/). No installation or download. The W777 model creates its paths on import, so core.py redirects those paths to W796 before loading it. It reuses W777's six public inputs, W767's W721 deck checks and W773's source builder. Only the six links and local executables are needed in generated/work_W796/. W777 screen.cpp supplies the rounded moves, prefix checks and exact fraction comparisons. Python Random on slash-separated labels beginning with 796 supplies 64-bit seeds. The C++ permutation streams use mt19937_64 with rejection before reducing to a swap index. The head and move streams are separate for every primary packet.

```sh
w=scripts/work/W796
sh "$w/build.sh" screen returns affine spread delay mean mixture confirm
python3 -B "$w/core.py"
python3 -B "$w/forks.py"
for part in power batch eyes; do python3 -B "$w/run.py" "$part"; done
python3 -B "$w/verify.py" eyes
for stage in conditional returns spread; do
    python3 -B "$w/$stage.py" generate
    python3 -B "$w/$stage.py" evaluate
done
python3 -B "$w/affine.py" plants
python3 -B "$w/affine.py" scan
python3 -B "$w/bounds.py"
python3 -B "$w/proof.py" build
python3 -B "$w/delay_plants.py"
python3 -B "$w/delay.py" 999
python3 -B "$w/average.py"
python3 -B "$w/paired.py"
python3 -B "$w/mixture.py"
python3 -B "$w/independent.py"
python3 -B "$w/recheck.py"
python3 -B "$w/confirm.py"
python3 -B "$w/audit.py"
```

Independent jobs overlapped within two CPU slots. Times below are elapsed seconds per command. The first conditional launch imported a different run.py after W773 changed the search path and stopped before generation. Importing the local scorer first fixed it. The first Follow-up 9 practice replay also stopped on the opening transport check. The reused simulator took a midpoint split while the new calculation required parity. I made the sign input explicit and restarted that simulation from its original seeds. No rule changed. The original delay command took no argument. Passing 999 reproduces its number of draws without repricing.

| Computation | Seconds |
|---|---:|
| Public inputs and tiny banks | 1.11 |
| Edit returns | 283.73 |
| Power and unrelated moves / batch / Eyes / independent primary audit | 433.23 / 5.54 / 2.63 / 0.45 |
| Conditional references and checks | 644.35 |
| Even and odd returns / limited contributions | 187.63 / 105.72 |
| Linear cuts, plants / scan | 16.96 / 279.25 |
| Endpoint bounds / short proofs | 79.49 / 0.96 |
| Delay plants / scan | 18.14 / 1,251.31 |
| Averaged move | 48.15 |
| Fixed-direction re-encodings | 526.88 |
| Opening-conditioned unknown move | 294.81 |
| Independent primary nulls / shared-code replay / conditional confirmation | 21.86 / 20.31 + 54.12 + 153.46 / 333.41 |

## Results

### Fixed test

All 1,036 glyphs, the 82 recorded draw and swap pairs, nine c0 cards, 66,5 and all 36 opening lengths checked. The three stop states were 1465118639, 278659395 and 1914101305. The next shuffles have cycle lengths (76,6,1), (77,5,1) and (82,1). A cycle of length L holds at most floor(L/2) readers, so the capacities were 41,40,41. All 24 signed cells and 12 fixed cells are distinct as frame and glyph-action rules and admit both bank sizes. No infeasible draw among the 500 unrelated moves. [Bank counts and input digests](../../results/work/W796/checks.json). Enumeration through seven slots checked 116,303 legal subsets over 5,913 permutations.

| Practice stratum | Signed hits /200 | Generating cell above both cutoffs /200 | Median maximum | Minimum maximum | Fixed-direction hits on the same packets |
|---|---:|---:|---:|---:|---:|
| EN .5 | 200 | 200 | .05474 | .03657 | 78 |
| EN 1 | 200 | 200 | .03866 | .02816 | 52 |
| FI .5 | 200 | 200 | .05233 | .03661 | 84 |
| FI 1 | 200 | 200 | .03868 | .02724 | 61 |

[Power](../../results/work/W796/power.tsv) passed. Every generating cell ranked in the first two, 482 in first place including ties. The two frames share most comparisons because dropping the common two initial signs shifts every surviving h equally. The score therefore distinguishes the starting frame poorly. Unrelated moves produced **5/500** signed hits and 1/500 fixed hits. Their median signed maximum was .01653. [Batch controls](../../results/work/W796/batch.tsv) gave 0/8 relabelled and 0/8 random heads on both tests.

For the Eyes the 323 distinct c1 prefixes gave 50,918 eligible pairs. The 339 c3 prefixes gave 56,134. The largest signed score was **676/50,918 = .01327625**, after nine draws, odd starting slots positive, c1. This includes 77 coincidences among 4,243 pairs with equal h. The unchanged-direction maximum was 726/56,134 = .01293334 after 83 draws, inverse, c3. All 12 fixed numerators agree with W777. The menu and nulls here differ from W777's.

| Maximum | Null | Median | 99th percentile | ≥ observed /1,999 | Of which ties | p |
|---|---|---:|---:|---:|---:|---:|
| Signed | Heads | .013041 | .014160 | 554 | 19 | .2775 |
| Signed | Triples | .013119 | .014297 | 698 | 19 | .3495 |
| Fixed | Heads | .012864 | .014180 | 877 | 17 | .4390 |
| Fixed | Triples | .012883 | .014219 | 940 | 17 | .4705 |

[Scores and null maxima](../../results/work/W796/eyes.json) use exact integers, with maxima scaled by the product of the two denominators. The prefix tree passed signed powers from parent to child and counted prior clocks in each slot. A separate panel walk used physical decks for net moves, counted all pairs in each slot and removed within-clock pairs. Both routes agreed for 189,600,588 cell scores across the primary packets and draws. Literal step-by-step gathers and scatters without exchanges also checked every Eye draw, including 4,189,512 returns to the original deck at zero. Independent [forward transport](../../results/work/W796/verify.json) applied the glyph permutation B S B⁻¹ to each earlier glyph for the signed height difference to each later one. All 36 counts agreed. All 1,300 practice packets also reproduced every printed glyph and final deck by following card locations. A stand-alone Python replay from the CSV rebuilt all 3,998 primary Eye null draws, including the 64-bit random number streams. Cycle indexing reproduced both ordered score digests, all individual ranks and both maxima on every draw.

### Edit returns

[All 288 groups](../../results/work/W796/forks.tsv) have 2,000 pairs each. Pooling stops, signs and activities gives 48,000 signed and 24,000 fixed trials per language per row. Median X₄ was the same in both languages. Counts in the language columns are returns by offset four.

| Changed letters | Signed median | EN | FI | Fixed median | EN | FI |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 2 | 31,340 | 31,309 | 1 | 22,970 | 22,929 |
| 2 | 5 | 21,969 | 22,002 | 2 | 20,499 | 20,445 |
| 3 | 9 | 15,254 | 15,495 | 3 | 17,300 | 17,348 |
| 4 | 13 | 8,736 | 8,712 | 4 | 13,910 | 14,071 |

For four edits, the two signed paths had the same h at the end of the edits in 28,273/96,000 pairs. Of these 17,447 returned by offset four, versus only **one** of the other 67,727. This is a plausible reason short edits often leave a long disagreement. It does not assign edit lengths to the Eyes. Signed censoring counts were 16,455, 24,894, 30,709 and 35,624, fixed counts 0,0,0,1. Direct slice matching agreed throughout and 11,520 pairs also passed physical replay.

### Follow-up 1 — opening-conditioned comparison

The conditional weights matched 604 miniature checks covering 44,840 tested pairs. There were 214,708 source draws for 211,008 accepted packets, including 1,877 where the first exchange moved the second emitted card. Both scoring routes agreed throughout and 2,112 packets had full card-location replay. Across the [96 laws](../../results/work/W796/conditional.json) the smallest reference maximum was .021839. Every law gave lower p=1/2,000, so even the largest tail was .0005. The check rejected 201/19,104 own packets (1.05%), 16/16 batch and 500/500 unrelated packets. This challenges the specified conditional practice distributions. A different text source or exchange law could change the result.

### Follow-ups 2 and 4 — both sign-blind checks fell short on controls

[Even vs odd](../../results/work/W796/return_summary.json) gave 60 even matches and 53 odd, a difference of 7. The twelve lag counts for 2…13 were 4,7,21,9,11,10,9,10,9,5,6,12. All 16 batch values were invariant. Across 432 laws (2,375,568 simulated packets) 2,413/216,000 own checks rejected at .01. The 96 supplied-move laws had medians 102…133 and worst lower p=.0004. Under a uniform feasible move and a balanced split, medians were 105…133 and worst p=.0002. But only 3,444 and 3,468 of 4,000 fixed-direction controls respectively rejected every law, below 3,600. The nominal Bonferroni criterion alone held for smaller side sizes 35…39 and 41. **No powered rejection** or estimated cutoff on sign balance follows. See the [per-law table](../../results/work/W796/return_laws.tsv). Independent pair counts agreed, with 110 whole input sets replayed physically, including slot conjugation and sign reversal for the random moves.

[Limiting each card's contribution](../../results/work/W796/spread_summary.json) gave 2 on every batch packet and the Eyes. There were 383,968 simulations and 254,497 rejected matching proposals. All validation packets passed physical replay. Own rejection stayed below 2%, but even the single-exchange case failed the fixed-control test. Counts below are out of 8,000 per column.

| Exchanges per marked letter | Worst lower p | Own / corresponding | Fixed / corresponding | Own / all | Fixed / all |
|---|---:|---:|---:|---:|---:|
| 1 | .0001 | 11 | 6,885 | 4 | 6,260 |
| 2 | .0002 | 21 | 6,659 | 7 | 5,862 |
| 4 | .0004 | 27 | 5,818 | 11 | 4,576 |
| 8 | .0116 | 10 | 3,834 | 1 | 1,804 |

### Follow-up 3 — wider splits

[All 6,806 distinct sign maps](../../results/work/W796/affine.json) give **40,836** settings. Midpoint uses (1,0) and odd-positive uses (41,82), with their complements. Independent separate frames with reflected parameters matched the combined signed traversal for 8,530 complete menus (348,331,080 cell evaluations, including three observed scans per packet). On the Eyes, 735/50,918 = .014435 had 728, 715 and 677 inclusive crossings in the three arms (heads, independent moves, shared generator). The tails were .729, .716 and .678. There were 5,482 completed batch null draws. One relabelling, body1, passed all three with 3, 2 and 2 crossings in 999 each. The other 15 controls failed. All [3,996 fresh supplied cells](../../results/work/W796/affine_plants.tsv) exceeded .020 and hence the Eye maximum. All four conservative mixture tails were .001.

### Follow-up 5 — minimum endpoints

The first 48 events required **12…16 endpoints** across the 24 matched settings. The whole messages also required 12…16. Thus one fixed transposition per active letter needs at least six active letters everywhere. With arbitrary S the band argument required 3 endpoints early and **5…6 over the whole messages**, at least three active letters. These are necessary conditions only.

For the supplied moves, the algorithm put a mark in a shortest required arc and covered the remaining line intervals by earliest deadline, trying each possible first mark. Independently, reversed cycles were divided into gaps between marks. Within a gap a site becomes compulsory when an entire first-touch history lies inside the gap. A gap cannot contain two such neighboring sites. Minimizing the number of gaps gave the same answers as the first method. There were 2,800 small exhaustive endpoint checks and 288 practice bounds, including zero activity. [Bounds](../../results/work/W796/bounds.tsv) on the batch controls gave full-message minima of 10…13 endpoints over feasible cells, or 4…6 with arbitrary S. Twelve batch settings already conflict at reset at both horizons, none on the Eyes. The limits do not single the Eyes out.

[Short proofs](../../results/work/W796/proof.json) certify all 24 early minima directly. Each gives 12…16 pairs whose required endpoint sets are disjoint. They were checked from the trigrams by moving the cards, without the minimizers. For example, with D at c1 and the low half positive, 33 distinct glyphs each occur at two heights one apart on paths that stay between −5 and +2. One endpoint can explain at most eight such glyphs regardless of S. Four endpoints can explain at most 32, so at least five are needed. The other cells have analogous certificates. Each event in the receipt is [zero-based panel, raw c].

### Follow-up 6 — delayed moves

The [delay scan](../../results/work/W796/delay.json) covered all 65,610 distinct state offsets. Merging coincident D starts left no additional equal or inverse moves. The 526 complete control menus took 157.65 seconds, selecting 999 target draws per arm. Every control arm reached two crossings, enough for a lower p bound of .015. Across 3,524 menus, the two routes agreed on all 3,695,210,016 scores. They used opposite swap orders and compared cycle offsets over the joined frames against explicit slot powers over separate frames. Direct physical walks also checked 200 cell scores per menu, including seams.

The Eye maximum was 818/50,918 = .016065. Against the 999 draws, heads gave 27 inclusive crossings (3 ties), independent moves 213 (15 ties), and the shared stream 204 (19 ties). The three p-values were **.028, .214 and .205**. All [3,996 fresh delayed practice cells](../../results/work/W796/delay_plants.tsv) exceeded .020, with minimum .021584. The four conservative lower tails were .001. This leaves longer or different setup procedures open.

### Follow-up 7 — exact average

[Averaged scores](../../results/work/W796/average.json) agreed across the gap-count formula, summing over divisors by equality of residues, and direct enumeration of all eligible Eye pairs from trigrams. The probability formula passed 332 finite checks through seven slots. Full c1, full c3 and late denominators were 417,695, 415,862 and 164,125. Reversing the sign changes h to −h with every absolute difference preserved, so eight full and four late settings remain.

| Practice stratum | Full hits | Late hits | Same split and deck on both |
|---|---:|---:|---:|
| EN .5 /200 | 198 | 198 | 198 |
| EN 1 /200 | 200 | 198 | 198 |
| FI .5 /200 | 199 | 200 | 199 |
| FI 1 /200 | 200 | 199 | 199 |
| Fixed direction /500 | 2 | 1 | 0 |
| Batch /16 | 0 | 0 | 0 |

The practice check passed. The full Eye maximum was .01215419 with D9 parity at c1 (p=.0345 heads, .0380 labels). The late maximum was .01217532, also D9 parity (p=.3345, .3420). Neither passed. This isolates a negative result for the visible partition with no particular S selected. It cannot rule out every possible shuffle.

### Follow-up 8 — direction specificity

The [paired test](../../results/work/W796/paired_summary.tsv) shows why even a hit would have needed care. All 800 signed cases passed the signed test, yet 275 also passed the fixed test. All 1,600 fixed cases passed the fixed test, yet **617 also passed the signed test** (315 forward and 302 backward). Comparing the two maxima directly picked the generating family on all 2,400 encodings, 200/200 in each of 12 groups without ties. These packets use the correct supplied moves. Comparing two low, unexceptional scores on the Eyes would not establish a direction.

### Follow-up 9 — opening-conditioned unknown shuffle

Only **one exchange per marked letter** passed the conditional comparison, with all 16 distributions giving p=.0002 at both horizons. The two-exchange case failed the control requirement despite small lower tails. [Full per-law counts](../../results/work/W796/mixture.tsv) and [summary](../../results/work/W796/mixture.json).

| Exchanges | Worst full rank /5,000 | Worst late rank /5,000 | Own rejection full /8,000 | Own rejection late /8,000 | Fixed rejected jointly /500 | Batch rejected jointly /16 |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 1 | 21 | 23 | 470 | 16 |
| 2 | 1 | 3 | 16 | 19 | 347 | 14 |
| 4 | 102 | 347 | 19 | 21 | 30 | 0 |
| 8 | 3,117 | 2,834 | 19 | 21 | 0 | 0 |

The 351,936 accepted comparisons used 44,247 shared source draws and zero infeasible moves. There were 513,078 discarded candidate matchings. Sample checks transported 4,400 accepted class examples across all four direction conventions. A separate replay of the 87,984 one-exchange reference and validation packets located each card physically and counted equal-height residues in reverse clock order. It confirmed the minima, cutoffs, medians, Eye ranks and own rejections for all 32 distribution-by-horizon comparisons.

## Limits

The declared primary decision concerns the three matched stops, first 48 events and four visible sign rules only. The high detection rate depends on the W773 N text generator, uniform reader subsets and particular exchange law. Cells and horizons reuse the same nine panels. The lower-tail checks ask whether specific practice distributions tend to produce much higher scores. They cannot exclude individual legal keys. In particular, uniform random S is a distributional assumption, while the bound of three active letters for arbitrary S is deterministic. The delay range and linear splits were varied separately. No joint scan of both extensions, other sign functions, unknown-key recovery, readable output or gate attempt.

The [receipt audit](../../results/work/W796/audit.json) checked ranks, thresholds, delay aliases, proof counts and file sizes in 2.16 seconds. The 25 results total 2,811,033 bytes, largest 1,028,602. After sharing code between follow-ups I replayed the affine practice packets, the averaged test and the limited-contribution experiment. All matched. The first replay checker compared Python tuples with JSON arrays and stopped at that comparison. I changed the checker to compare serialized JSON, reran that experiment and matched both files byte for byte. The successful replay timings are in the table. No prior result file was edited. Nothing was staged or committed.

## Next

* Test the two-exchange case with the late comparison restricted to nearby pairs returning to exactly the same signed count. Use independent fixed-direction controls and predeclare the lag range before scoring. Estimate 15–25 minutes.
* Tighten the endpoint bound by imposing the exact reader count along with circular independence, using allowed reader counts between consecutive marked slots. Verify on exhaustive small cases. Estimate 20–30 minutes.

WORK_SUMMARY id=W796 verdict=NOTHING readable=no gate=none eye_data=yes minutes=60
