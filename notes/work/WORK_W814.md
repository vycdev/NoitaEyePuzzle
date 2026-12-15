# W814 — Let the read slot choose a pair in a second shuffled deck (Codex worker, GPT-6, 2026-12-15 02:46:27–03:41:47 UTC)

## Result

* None of 2,613,504 literal settings completed a panel. All 984 common-distance settings fail within eight reads even when every visit gets a fresh mark.
* E1 c1…11 and E3 c1…9 suffice. No collection of panel beginnings totaling fewer than 20 glyphs rules them all out with fresh marks.
* Even allowing doubles, every common-distance setting needs at least 38 reader slots across the panels. The limit was 37.
* Letting the distance change freely can admit arbitrary continuations without adjacent repeats, including on all 16 comparisons. That gives no reading.
* Arbitrary permanent partners on up to five marked slots remain unresolved in eight of twelve settings. The puzzle remains unsolved.

## Test as fixed before running

Tier 1, W814 only. The deal, all nine panels, their openings and forks are public and previously examined. No holdout claim or fitted reading. Searches of notes/IDEAS.md and data/research-map.json for slot-indexed swaps, Q[r], second shuffled decks, reader banks, near-class hybrid and the three W numbers found earlier bank and hybrid work but no identical test. [W798](WORK_W798.md) used disjoint pairs indexed by named letters and verse. [W791](WORK_W791.md) removed a shuffle instruction. [W773F](WORK_W773F.md) studied sparse swaps by statistics. Here the forced slot itself selects one end of a potentially overlapping exchange and one common distance selects the other.

* Use only this note, scripts/work/W814/, results/work/W814/ and generated/work_W814/ for writes. Inputs follow the batch header. Check data/derived/messages.json against base-five reconstruction of data/derived/trigrams.csv in E1 W1 E2 W2 E3 W3 E4 W4 E5 order. Replay results/work/W671/deck.json from identity, s=234899046, p=2147483647. Before each exchange advance s by multiplying by 16807 modulo p. Exchange descending i=82…1 with floor((i s+floor(p/2))/p). Check slots 74…82 for c0, then 66,5 and the opening tree including 24/20. Use B and state at D9 (1465118639), D (278659395) and D plus one singleton draw (1914101305). From each stop shuffle two identities consecutively as above for S then Q. Reset B unchanged per panel at raw c1 and separately c3, with t=0 there. Preserve preceding fields externally. No restriction on the external seam.
* Print from r, gather new[j]=old[S[j]] using S or its inverse consistently, then if marked exchange Q[r] with Q[(r+d) mod 83]. Use each common d from 1 through 82. Require the card just printed to land outside the entire bank for every reader, including itself. No additional disjointness rule before the exchange.
* Literal menu per cell uses 83 cyclic starts of Q, EN27/FI30 (A–Z, FI adds ÅÄÖ, space last), eight W709 KEYWORDS in encounter order without duplicates or out-of-alphabet characters then unused letters in ordinary order. Mark keyword members or odd zero-based keyed indices. Scan Q once from the start, accepting the next slot for the current letter exactly when all ordered pairs in the enlarged bank are safe. Count short banks. Independently build banks, verify legal prefixes through the first forbidden read, preserve frames and read any complete literal panel. Flag sustained English or Finnish. A solution needs one common setting with independently checked exact re-encryption of all nine panels.
* Free the bank of at most 37 used slots and its permanent marks. Decide feasibility on all panels together in 3 × 2 × 82 × 2 = 984 cells. Trace forced positions through the common prefix tree, retaining both choices until a safety check or a queried card distinguishes them. Recheck all ordered pairs on each addition. Compare through the first 12 clocks to fresh choices on every visit, even on equal panel prefixes, with each choice safe against the shared bank. Check every exclusion independently with a second traversal or a verified stronger contradiction. Verify any complete witness physically in memory. Record only counts and proofs. Limit 500,000 splits per cell and route, 25 CPU minutes per route on eyes and ten on comparisons.
* Controls first. Exhaust tiny decks against direct enumeration. Check 48 nine-panel bilingual practice cases covering both frames and orientations, reused marks and intersecting exchanges. Include later additions invalidating earlier moves, and check cap handling. Use Python Random seeded by 814 with labelled streams. Use the whole data/reference_texts/kalevala_english_pg5186.txt and kalevala_finnish_pg7000.txt, NFC uppercase, runs of nonletters collapsed to a single space, trim. Predict median X₄ near k since each changed letter can disturb at most four slots relative to the other reading. Use W767's 80-letter windows, 20 shared letters, replace k=1…4 by a passage with both ends different, continuation shared. For 2,000 pairs per language and k cycling settings report the first offset 1…40 with four matching outputs, censored otherwise, median and share ≤4. Descriptive only.
* Repeat the full decisions on eight common uniform c1-on label permutations keeping c0 and eight uniform index permutations of the 74-slot heads keeping the deal, same permutation across stops, S and Q fixed. Report aliases, forbidden starts, first conflicts, costs and coverage. NOTHING requires literal misses and checked exclusion of every permanent setting. Mere compatibility is UNCLEAR. Any cap or failed check leaves its scope UNKNOWN. No recovery gate, language scoring or statistical lead from these decisions.

Implementation detail fixed during comparisons. The initial comparison traversal in Python duplicated each fresh choice on all copies of identical 12-clock rows. I interrupted it during the first relabelled packet, before its summary or any anonymous eye test. Reserve 65 CPU seconds for that attempt and give it no evidentiary weight. Keep the same decision and cap. In the fresh-mark comparison, duplicate **complete truncated rows** can copy a representative's entire path. This operation can only remove bank members and safety requirements. Distinct truncated rows still have independent visits even through identical openings. Use independent panel paths and check the union of their banks against all their landing positions. Check both decisions against the tiny truth sets and practice witnesses. Permanent marks continue to use the prefix tree.

### Follow-up 1 — does rejection depend on forbidding doubles?

Fixed after the primary result. Remove safety completely and permit independent choices on every visit. Broaden Q[r+d] to Q[(a r+b) mod 83] for every a,b including constants and no change. Keep Q[r], both orientations and frames, same shared bank of ≤37 slots. This gives 82,668 cells per packet, including the original 984. For each requested card propagate every possible slot from reset, allowing different cards to take inconsistent choices in earlier moves. At a given step a different card must be in a different slot from the printed one. Collect pairwise disjoint possible-reader sets, one required reader each. Stop on 38 or end of packet. Record thresholds 27 and 30 too. Failure to find 38 is inconclusive.

Verify by tracking occupants in coordinates that undo the common shuffle and independently by following individual cards. Check exhaustive small examples and fresh full-size known paths with changing marks, including unsafe banks. Same 16 comparison packets first, same CPU ceilings including earlier costs. A closed original cell refutes even a rule that avoids repeats only by the actual letter sequence. A claim about the full affine menu needs checked closure in every cell.

### Follow-up 2 — could each panel have a separate bank?

Fixed after Follow-up 1. Restore ordered-pair safety. Give each panel a separate bank of **any** size, a fresh choice on every visit and its own index rule, stop, orientation and frame. No shared-prefix requirement. For each of 8,856 original single-panel cells, find the first impossible prefix by both position and live-deck traversals. Include a separate extension to the 744,012 cells using all affine second indices if the first comparison packet projects within the remaining comparison time. Allow a faster contradiction from forced readers as needed. Check short exhaustive cases and full practice paths with changing decisions. Same 16 comparison packets first, same split and CPU limits. A negative for a panel requires every setting closed on that panel. A surviving panel alone earns no credit.

Practice budget clarification before the single-panel comparisons. I interrupted a separate attempt to find complete 100-plus-character practice paths with no guidance after about a minute. That extra unguided search is UNKNOWN. Reserve 80 CPU seconds for it. Check full-size positive controls by trying the known visit first at every split, and check the first 20 reads with unbound choices. No branch guidance on comparisons or eyes.

### Follow-up 3 — several distances, chosen anew on every visit

Fixed after Follow-up 2. Restore the shared settings, Q[r] anchor and ordered-pair safety. Let each visit do nothing or choose any distance in an unknown common set of three nonzero distances. This contains all rules using one or two such distances. There are 12 × C(82,3) = 1,062,720 cases per packet. Do not rely on the bank-size limit for a rejection by safety alone. This is a relaxation of the primary rule for diagnosis, with no attempt to assign letters.

Start with no exchanges and consider a pair that breaks safety. A change to a reader in either prefix needs an earlier exchange touching one of the requested cards along a default path. Otherwise an exchange must change the offending printed card's landing. Encode these necessities as sets of distances that must be hit. Check the sets independently from card trajectories and physical coordinates. For surviving distance triples use possible slots, forced readers and safety across all panels. Verify exclusions by independent propagation. Any unresolved triple stays open. Check tiny and supplied paths, then the same comparison packets first. Additional comparison allowance 95 CPU seconds in total for this stage. Only advance to all four-distance sets if triples close and the first comparison projects within the remaining budget. No inference from compatibility.

The first triple comparison took 5.63 CPU seconds, with 727,655 immediate clause rejections and the rest closed by propagation. This exceeded the projection for a 95-second stage. Count that pilot against the allowance. Add an intermediate test for forced readers before full propagation. Allow unmarked and marked moves without regard to safety or card identity in the reachability calculation. Two singleton demands are incompatible if one printed card has no landing outside the forced bank. Verify the slot sets through two directions of the exchange. Retain the same 16-clock bound, distance menu and decision.

### Follow-up 4 — resolve the open three-distance cases

Two eye triples and six comparison triples remain open after Follow-up 3. Keep those bounds. For each unresolved case only, partition the earliest uncertain reader into disjoint subsets and propagate each part independently. A singleton path for every panel must be checked by actual moves or remain open. Try 16 clocks, then 24 and 32 if needed, with 500,000 total splits per cell. Verify by a separate direct traversal with sets of possible moves per visit and a fresh choice on each visit. A single-panel contradiction suffices. Exercise both on supplied cases and small packets. No credit for a comparison or eye cap.

Refinement implementation note. A tiny positive replay caught that even a fixed set of readers can still need particular earlier moves. I added explicit move checks. During comparisons I stopped an expensive cross-product of those checks before it returned, reserving 38 seconds. With singleton readers the remaining constraints separate by panel. Check them separately by tracing the required slot backwards. No change to a reader or success rule.

One comparison did have a 16-clock path. I stopped another unguided reader search during that comparison (reserve 24 seconds) and used the physical witness check directly for existence. The move traversal runs first in the final script. Every negative requires the reader partition as well. A [1,1] in the refinement log denotes found and physically replayed. Four distances were conditional on the triple stage closing within the timing projection. That stage left unresolved triples, so the four-distance sweep was not triggered.

### Follow-up 5 — what happens with complete freedom of distance?

Fixed after the triple result. This tests the strength of the comparison. Consider a fixed nonempty safe bank of ≤37 slots. Require that **from every reader** and for **every** possible next card other than the one printed, some safe fresh move puts that card at a reader. Moves may depend on the next card. This would automatically admit every nonrepeating continuation once a start is in the bank. Compute the number and size range of banks with that property and the minimum number of distinct nonzero distances needed across their moves. Do this for each S orientation and Q. In both frames count how many of those banks contain every required first slot, on the same 16 controls first. Do not select or trace an assignment on the eyes. No conclusion of exclusion for a particular text when universality fails.

If Q[r] is outside the bank, the only external card that a swap could bring in is the one at Q[r]. At least two external positions other than the printed card exist, so Q must send the bank into itself. Enumerate unions of Q cycles and compare with a separate closure traversal. For each reader test the landing constraint and the need for partners outside the bank. Verify the resulting distance set by direct permutation of every possible next-card position, including the case where the printed card itself is at Q[r]. Exhaust tiny banks and distance sets to verify necessity and sufficiency wherever the size premise holds. This is an analytical bound with no inference about which readers, marks or text were intended.

### Follow-up 6 — can a short opening enter a universal bank?

Fixed after Follow-up 5. The six universal banks do not cover the required starts. Allow unrestricted fresh distances on every visit. Take each universal bank C with S⁻¹(C) disjoint from C. Allow transient readers outside C, but keep every reader outside S⁻¹(C). Look for a common enlarged bank of ≤37 slots and a path from every panel's start into C within the first six reads. Require safety of every transient move against the whole enlarged bank. From entry onward only readers in C are needed. For any requested next card different from the one just printed, leave it if already at a C reader, otherwise swap it into the anchor. The just-printed card remains outside the whole bank. Thus a proved entry admits **every** nonrepeating continuation. No need to fit any suffix or keep any paths.

Try increasing common bounds 0…5 transient moves. Check by physical deck replay and a second enumeration of the future cards' positions. Merge alternatives only when they agree on the landing and positions of every remaining query, or after successful entry on their bank and landing sets. Count a compatible bank once per core and setting, verify all subsequent one-step demands, and check for real adjacent repeats within each tested body. Use the same cap across depths, first on small and supplied examples and the 16 comparisons. Failure excludes this entry condition only. A positive would demonstrate why unconstrained changes of distance are uninformative. No relaxation changes the verdict on permanent marks.

### Follow-up 7 — a compact contradiction for the original menu

Fixed before minimization. Give every visit its own mark, keep the same 37-slot bank and one common nonzero d. The first eight clocks suffice for the primary eye failure in either frame. Inside the enclosing raw c1…c10 rectangle, choose an initial segment (possibly empty) per panel to reject **all** 984 cells. Minimize the sum of those segment lengths, then the number of nonempty panels. Count raw positions with multiplicity even when shared. The c3 test ignores the first two paid positions. Verify any upper bound independently, and certify optimality by a legal replay in at least one cell for every cheaper candidate. This is a retrospective certificate, with no statistical interpretation. Use the same 16 controls first. A packet passing the full rectangle has no certificate there.

Discard exact duplicate panels through c10 and any prefix already contained at the front of another chosen panel. A fresh-mark path can be copied onto that shorter prefix with no additional safety requirement. Use exhaustive candidate enumeration on the resulting antichains. Check both the reduction and variable-length tests on small controls. Maintain the 500,000 split cap per packet, cell and route across candidate tests. A cap leaves the minimum unresolved.

### Follow-up 8 — remove the ten-clock rectangle

The rectangle minimum was 33 raw positions. Any cheaper set of initial segments can use at most 32 positions in total, so there is now a finite global test. Include ties at 33. Keep the same per-visit decision and ordering, with no bound on a panel except that sum. For the 16 controls, any unresolved case through 33 is only a lower bound or UNKNOWN on a cap. Enumerate prefix antichains by increasing cost, cross-check them by independent prefix-length construction. Cache independent legal paths per panel and length, omitting a swap only when it moves neither the printed card nor any remaining requested card. Recheck discarded cheaper candidates with positive witnesses, and replay the final negative by position and physical traversals. Same aggregate split limit as in the rectangle, new comparison allowance 24 seconds total. No global optimum credit without the lower and upper proofs.

### Follow-up 9 — a standalone check of the short proof

Fixed after minimization. On the 20 raw positions selected above (E1 c1…11 and E3 c1…9), drop even the size limit. Verify independently with no compiled libraries, no imported search functions and no dependence on the result files. Generate both shuffles separately by modular jump and follow the observed cards. Enumerate the legal per-panel choices with a fresh mark allowed on each occurrence. Check each partial bank against all past landings, and check every pair of surviving panel paths. A failure before combining the panels already suffices. Distinguish E1-only, E3-only and joint rejections. Compare the same two fixed prefixes first on all 16 comparisons. No new test of statistical significance.

### Follow-up 10 — does the index origin or stride matter?

Fixed after the standalone check. The original slot-to-list convention fixes both the origin and step for the first endpoint. Give the entire list any affine reindexing. Equivalently allow Q[a r+b] and Q[a r+c], arithmetic modulo 83, a=1…82, 0≤b<c<83. This covers either traversal, any rotation and any common nonzero stride. Both ends move together. Follow-up 1 kept the first end at Q[r]. Restore shared ordered-pair safety with a fresh mark per visit. Require a checked contradiction for every setting before claiming closure. This is a fixed-index relaxation, separate from the multiple-distance question.

Use the default-path necessity argument with intercepts in place of distances, then the two independent ways to propagate positions in Follow-up 3. For any remaining cell, verify by independent path checks or leave it open. Test small and supplied cases and use the same comparisons. Stop after the first comparison if it projects above 27 additional CPU seconds for all comparisons, with no eye claim then. No effect on the primary decision.

### Follow-up 11 — two independent index formulas

Fixed after Follow-up 10. Let the endpoints be Q[a r+b] and Q[c r+e] with **all four** coefficients free modulo 83, including zero slopes. This is the full pair of affine index functions. Keep one pair across all visits and panels, one common orientation and start, independent marks per visit, safety and at most 37 readers. Count unordered pairs, merging diagonal pairs to one no-change rule. The original, affine-second and common-stride menus are nested in this one. This is a separate test of dependence between the indices.

Group affine functions by which default conflicts they could touch, comparing direct and reverse trajectories. Reject pairs missing a required touch. Use a stronger check on survivors by tracking possible readers in coordinates that undo the gather. Verify with a second method that moves physical positions. Allow exchanges to take either branch independently for this bound. Check remaining cells by exact panel paths or report them open. Work in the first 16 clocks for the bound, going to 24 and 32 only for unresolved cases. Check small and supplied examples then the 16 comparison packets first. Charge both calculations in full, with an additional 350 CPU seconds total on the two-index comparisons, including the pilot, within the ten-minute **per route** allowance including previous related propagation costs. Stop after the first packet if it projects above budget. Keep the 500,000 split cap per cell and the eye ceiling. No setting closed on runtime alone.

### Follow-up 12 — can five freely chosen permanent exchanges work?

Fixed after the two-index test. The shortest keyword marks cover five distinct readers. Keep the Q[r] anchor but allow the other endpoint to be any slot, independently and permanently at each of up to five marked readers. This is equivalent to choosing a separate nonzero d at every marked reader. Use all nine panels, the 37-reader bound, permanent marks, safety, three stops, two orientations and two frames. No letter assignment. If five caps or survives, try the weaker four-mark question in a separate cell. Three or fewer are covered by Follow-ups 3–4. This is the last change of model in W814.

Use chronological queries and partition the domain of possible partners only where it changes an observed position. Retain the identity choice where possible. Recheck all ordered pairs on every addition. If at least k domains have lost their identity choice, further readers must use identity or the budget fails. Validate complete partitions and all rejections by an independent gather calculation, including safety, and any full witness by literal replay in memory. Compare with direct enumeration on tiny examples, 48 supplied paths and the 16 comparison packets before eyes. Use 500,000 splits per setting and mark budget, with cumulative comparison and eye limits of ten and 25 CPU minutes for this separate decision route. Record residual uncertainty on caps.

### Follow-up 11, independent replay

The two-index exclusion covers the largest menu. Check it again from scratch without using either of the first implementation's pruning routines. On the literal all-off deck, record *card names* each affine endpoint could touch. Stop counting later demands as forced once an observed name has already been touched. Group endpoints by identical lists of remaining ordered conflicts. Two lists sharing a conflict reject the pair. For the residual, carry the physical positions of each requested card over the previous possible reads. For any remaining doubt use full 16-clock fresh paths, combining independent panels and checking all earlier landings. Require checked coverage of the same distinct rules and agreement on the default conflict counts, including the identity case. Use the same small controls, supplied paths and comparisons before the eyes. Retain the same per-cell and per-route ceilings and treat unresolved replay as a limit. No new model.

### Follow-up 1, check the weak comparison bound

The receipt audit found one comparison cell in Follow-up 1 with a bound of 36. It belongs to the extended menu only. Keep the 36. For that cell alone, propagate each panel again, conditioning separately on its first move. For each of the 512 combinations of first moves take disjoint demands as before. If that still leaves a bound below 38, use exact initial histories of length two through six per panel and union the resulting supports within each first-move choice before making the same 512 checks. Require agreement with a second calculation of each support. This only tests the looseness of the comparison bound, with no change to any eye decision.

### Follow-up 8, check minimality with multiplicities

Check the lower proof independently in Python. Use the reported cost n and panel count m for each packet, with comparisons first. Count **all** raw length vectors of sum below n and all vectors of cost n with fewer than m nonempty segments. Keep multiplicity while processing panels one at a time. When the added segment is contained in an existing one it adds no constraint. When it contains a shorter one it replaces it. Check the total multiplicity by stars and bars. For every remaining collection require at least one setting with physically legal walks and check the whole union of their banks. Pair this lower check with the separate 20-position upper check. Same cap, no new model.

## What was run

All code is in [scripts/work/W814](../../scripts/work/W814/), with compact [receipts](../../results/work/W814/). Run from the repository root with the existing Python 3.9.6 standard library and Apple clang++ in C++17 mode. The full command rebuilds the native libraries in generated/work_W814/ and regenerates the receipts. No installation or network access. The first two commands need no compiled libraries.

```sh
python3 -B scripts/work/W814/proof.py
python3 -B scripts/work/W814/verify.py
sh scripts/work/W814/run.sh
```

The previous work used here includes W798's pure Python input functions, both independent-set counters in banks.hpp for an **unmarked control only**, and the receipt checks patterned on verify.py. W791's decision.py supplies both permanent traversals. I adapted the literal.cpp bank and replay checks, free.cpp domain partitions and support.cpp disjoint-set check. The new moves are post-gather swaps specified by slot number. The old omitted-instruction model is never assumed.

The six model indices, 0 to 5, are D9, D and D plus one singleton, each in forward then inverse gather order. The frame is 1 or 3. All arrays start at zero. W709 keywords in order are NOITA, SAMPO, LUMIKKI, SALAKIELI, KIRJOKANSI, TAIVAANNUPPI, KORTITRIIMUJA and EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE. Controls use Random(814).getrandbits(128) followed by Random on the string `814/{seed}/{arm}`. The changes to B always leave S and Q fixed. The same head index permutation is applied to B at all stops.

Measured decision CPU seconds are below. The comparison column sums the 16 packets. Where two calculations run together, the table charges both. The time limit applies per route. The columns exclude the separate practice checks, compilation, input preparation outside the timers and the interrupted work recorded above.

| Computation and script stem | Comparisons | Eyes |
|---|---:|---:|
| Literal, literal814 | 41.670 | 2.475 |
| Permanent and fresh, decision814 and visit | 16.701 | 1.055 |
| No safety, reach | 26.552 | 1.534 |
| Separate panels, panel, original then additional | 1.582 + 108.947 | 0.060 + 7.940 |
| Three distances, multiple then refine | 15.921 + 4.967 | 0.697 + 0.632 |
| Universal continuation, universal then entry | <0.001 + 24.736 | <0.001 + 1.106 |
| Prefix minima, minimum then shortest | 1.165 + 0.474 | 0.109 + 0.013 |
| Standalone upper and lower proofs, proof then lower | 0.499 + 8.175 | 0.035 + 0.234 |
| Shared stride, stride | 2.534 | 0.123 |
| Independent index rules, affine then replay | 68.024 + 124.451 | 3.422 + 7.933 |
| Sparse arbitrary partners, sparse | 17.617 | 1.259 |

Together these timed eye decisions took 28.63 CPU seconds. The comparison-only conditioning in condition.py added 0.905 seconds. The initial unaccelerated comparison in multi_pilot.json took 5.623 seconds. The final primary tiny tests took 35.863 seconds, the 48 practice packets and book checks 6.386 and the edit trials 5.055. I also ran the original tiny and practice checks before adding the independent visit join, and checked the final build on practice cases and the pilot. At most two CPU-heavy processes ran together.

## Results

### The 20-position proof

Only two numeric strings are needed after checking the deal. Count every digit group below as a single glyph. c0 remains external. For the c3 frame drop the first two labels from both strings.

```text
E1  66 5 48 62 13 75 29 24 61 42 70
E3  66 5 49 75 54  2 60 29 40
```

At a forced read, add the current slot to the set of readers. Move the still requested cards through the inverse of the gather, then try the optional exchange. Add the printed card's resulting slot to a forbidden set. Discard a path whenever its readers and forbidden slots intersect. Two panel paths can share a bank exactly when the union of their reader sets avoids both forbidden sets. The union itself suffices. There are at most 20 readers here. Fresh choices include every permanent marking, so failing this easier test also excludes all permanent markings.

| Possibility on these prefixes with fresh marks | Settings |
|---|---:|
| Neither panel possible on its own | 227 |
| E1 impossible, E3 possible | 327 |
| E3 impossible, E1 possible | 308 |
| Both possible individually, incompatible together | 122 |
| Compatible | **0** |

For example, with D at draw 82, forward S and the c3 start, **all 82** distances pass each short prefix individually and fail jointly. At distance 2, E1 needs slot 17 as a reader and sends a printed card to slot 43. Both legal E3 paths need slot 43 as a reader and send a printed card to slot 17. Either conflict rules out a shared bank. The standalone proof regenerates both permutations by jumping to each rounded draw. It checks all possible paths up to equality of remaining card positions, used readers and forbidden slots. See proof.json for counts per stop and frame.

Inside c1…10 there are 2,621 distinct collections after discarding contained prefixes. The cheapest contradiction costs 33 raw positions, E1 7, W2 10, E3 8, W3 8. Removing the rectangle leaves 12,580 distinct collections through cost 33. The first failure after 655 cheaper or earlier tied candidates is the 20-position pair above. The search enumerates the collections both along the prefix tree and from pairwise longest shared prefixes. A separate lower check counts the original nine-length vectors with multiplicity. There are C(28,9) = 6,906,900 vectors costing less than 20, and nine one-panel choices at cost 20. They collapse to 584 distinct requirements. A physically replayed path in at least one setting exists for **every** one of those 584. The lower check used at most 493 splits in a setting. This proves both the minimum total cost and the minimum panel count at that cost. It makes no claim of uniqueness.

The same optimization on comparison packets gave minima 20–23 on label changes and 18–24 on head changes. Keeping the selected E1 and E3 lengths fixed instead gave 7–25 compatible cells on label changes and 0–22 on head changes. This distinction matters because the pair was selected using the eyes. Two comparisons had no contradiction within the smaller rectangle.

### Literal readings

The menu has 984 × 83 × 2 × 8 × 2 = 2,613,504 settings. Every bank filled. There were **zero short banks**, 2,581,888 distinct framed settings and 31,616 duplicates. Within one law, equality is by the slot and bit of every named character. The six common gathers differ in at least 81 places, too many for a single exchange on either to cancel. A marked reader determines d uniquely at fixed Q. No key order is entirely unmarked.

| Start | Alphabet | Settings | Forbidden first reads across nine panels | Longest legal panel prefix |
|---|---|---:|---:|---:|
| c1 | EN27 | 653,376 | 4,219,272 | 7 |
| c1 | FI30 | 653,376 | 4,047,471 | 10 |
| c3 | EN27 | 653,376 | 4,495,176 | 10 |
| c3 | FI30 | 653,376 | 4,161,165 | 10 |

Of 23,521,536 panel trials, 16,923,084 failed on the first read. The per-panel maxima in natural order are 10, 10, 10, 8, 7, 8, 7, 7, 7. Only 384 trials reached ten letters. Each legal prefix was re-encrypted on a live deck and the first missing card checked against all assigned slots. There were **no complete panels to read**. On the 16 comparisons the same bank counts held, no panel completed and the longest legal prefixes ranged from 7 to 13. See literal.json and literal_cells.json.

### Free readers and the effect of permanence

The position search shares identical preceding histories, looks up the requested card and splits a bit only if the two movements disagree on a queried position. A bank addition can also force a bit. The other traversal keeps separate live decks and erases both ambiguous occupants. It replays with each choice when an erased card is asked for. On each new reader, both directions of safety are imposed. Older reader pairs are unchanged. In the fresh comparison, one calculation follows positions of future requests, and the other physically tries both moves at each step. The two joins check the safety of the whole union. All completed prefix lengths agreed.

| First impossible read, counting from 1 after reset | Permanent | Fresh visit |
|---:|---:|---:|
| 3 | 155 | 155 |
| 4 | 165 | 164 |
| 5 | 329 | 329 |
| 6 | 247 | 243 |
| 7 | 23 | 25 |
| 8 | 65 | 68 |

Of 984 settings, 511 needed no permanent split. Both permanent traversals used 801 splits total, at most 25 in one cell. At the last failing depth the position traversal reported 529 conflicts with an earlier move and 455 failures of the current move. Ties use the traversal's first reason. No cell needed the bank-size bound. The fresh routes used 2,540 and 248,369 splits, with maxima 44 and 2,192. No cap occurred. The receipts use zero-based failure times, one less than the read number in the table.

Fresh choices delayed the contradiction in only six cells. These were D9 inverse c1 at d=41,66,72, D forward c3 at 24, D inverse c1 at 69 and D plus one singleton forward c1 at 25. All other failure depths were unchanged. All 15,744 comparison cells failed under each policy by the twelfth read. Fresh marks helped at 30 relabelled and 19 changed-head cells. The first read was already impossible in 162 and 324 respective comparison cells, versus zero on the eyes. See decision.json and decision_cells.json.

### Practice and return times

All pairs of three-read panels at n=3 and two-read panels at n=4 were tested with identity reset, every S, every Q and every nonzero d, limiting the bank to n−1. Direct enumeration tried every reader sequence and visit bit, separating the consistent-bit subset. The two policies disagreed often enough to check the distinction.

| Deck | Cases | Permanent possible | Fresh possible |
|---:|---:|---:|---:|
| 3 | 52,488 | 3,768 | 4,128 |
| 4 | 442,368 | 79,888 | 82,960 |

All 48 practice packets (24 per language, nine panels each) passed complete supplied-path replay and literal round trips. Both unbound decisions passed the first 12 clocks. Each packet had 5–12 marked readers seen at least twice and at least one overlapping pair of active exchanges. For each law a companion two-panel check forced a first reader whose landing under either mark was the second reader. Each one-read panel was safe alone. All 48 combinations were rejected for the earlier landing. See tiny.json and practice.json.

| Edit length | EN median X₄ | EN by four | FI median X₄ | FI by four |
|---:|---:|---:|---:|---:|
| 1 | 1 | 1,956/2,000 | 1 | 1,948/2,000 |
| 2 | 2 | 1,872/2,000 | 2 | 1,822/2,000 |
| 3 | 3 | 1,767/2,000 | 3 | 1,648/2,000 |
| 4 | 4 | 1,546/2,000 | 4 | 1,392/2,000 |

These medians agree with the quick-return prediction. A changed letter can put the two decks out of agreement at up to four additional slots. The common continuation then permutes those disagreements. Short matching runs can occur while the two decks still differ. The measurements do not identify a source passage.

### Follow-ups 1–2, two separate reasons for rejection

**Shared bank, no safety.** Every requested card has a set of possible readers. Two disjoint sets must use two distinct slots, even if they come from different panels. The checked packing bound passed 27, 30 and 37 in every eye cell. In the 984 original cells the last such crossings were by reads 13, 15 and 19. In all 82,668 affine-second cells they were by reads 15, 16 and 22. These are sufficient horizons for a lower bound. They are not estimates of an exact required alphabet size. Two implementations agreed at all 11,066,283 tested eye events in the larger menu. Checks include 419,904 tiny paths and 48 changing-mark packets with unsafe banks.

On comparisons all original cells closed, as did all but one of the larger cells by the initial calculation. The exception was label2, D inverse, c1, constant second index 32. It had a certified bound of 36. Of 512 first-move combinations, 480 already required 38 readers after conditioning on that move. The other 32 reached 37 with two through four exact initial moves and 38 with five. See reach.json, reach_core.json and condition.json.

**Safety, no shared bank.** Every panel failed independently even with no size limit. Each entry below is the maximum legal prefix before a forbidden read, allowing separate settings and fresh choices. The two rows overlap.

| Allowed second index | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| r+d | 24 | 31 | 24 | 31 | 30 | 28 | 30 | 36 | 31 |
| a r+b | 36 | 34 | 36 | 42 | 36 | 41 | 39 | 73 | 38 |

There were 8,856 original and 735,156 additional panel cells per packet. Both traversals agreed throughout, with no caps. The largest eye split count was 134,555. No comparison panel completed either. Controls were 26,244 small cases and 432 practice panels, checked through 20 reads without guidance and in full with supplied branch order. See single.json and single_depths.json.

### Follow-ups 3–4, a common set of three distances

A default conflict cannot be removed without touching one of the earlier requested cards or the unsafe landing. For the first departure from the unmarked readings, all earlier readers are still known. Therefore a default conflict yields a list of distances, at least one of which must be present. Hitting every list is necessary but does not guarantee a legal sequence.

| First 16 reads, all 1,062,720 triples | Count |
|---|---:|
| Miss a necessary list | 786,662 |
| Forced reader and landing collide in the fast check | 246,109 |
| Rejected by further propagation of possible positions | 29,947 |
| Initially unresolved | 2 |

The remaining triples were {1,15,68} and {15,68,76}, both D plus singleton, forward, c1. Neither reaches 16. The exact move partitions took 2 and 1,068 splits. Dividing the earliest uncertain reader took one split each. Thus the original Q[r] anchor needs **at least four different nonzero distances** if the common bank is to be safe and the distance may change at each visit. This gives no sufficiency claim for four.

Six comparison triples initially remained. Five failed by 16. The other one admitted a physically verified prefix of 16 and failed by 24. Control checks include 650 legal small paths, 48 supplied distance sets and, in refinement, 324 small decisions and 12 further supplied examples. See multi_pilot.json, multi.json, multi_open3.json and refine.json.

### Follow-ups 5–6, why a completely free distance can fit

The three Q cycle length lists are (10,19,22,32), (18,23,42) and (1,10,30,42). Only 26 nonempty unions of cycles of size ≤37 needed checking counting both orientations. Six qualify, all from D plus singleton. In each orientation the sizes 1, 10 and 11 require 81, 82 and 82 nonzero distances respectively for universal one-step coverage. No bank by itself contains all first readers of the eyes in its corresponding frame. Two head comparisons do have such starts.

Allowing a short path into one of those banks changes the answer. Entry works in **7 of 12** bank and frame combinations on the eyes. Under the forward gather, c1, all three admit entry after at most three moves per panel. Under the inverse gather, the sizes 10 and 11 each suffice after five moves at c1 or four at c3. There were five other eye cases without entry inside the bound. Once inside, Q sends the reader to another member of that set. A fresh partner can bring any requested different card there while leaving the printed card outside the enlarged bank. This verifies the whole nonrepeating continuation without selecting any suffix text.

All 16 comparisons had an entry too. Of 192 combinations, 100 worked, 87 lacked entry within five moves and five hit the split cap and stay UNKNOWN. The caps were one relabelling and four head cases. The controls include 60,416 tiny universal tests, 2,400 tiny entries and 48 supplied entries. See universal.json and entry.json. Choosing moves with knowledge of the next card is a much weaker explanation than a fixed mark.

### Follow-ups 10–11, moving both endpoints

For a fixed nonzero common stride the two intercepts are unordered. This gives 12 × 82 × C(83,2) = 3,348,552 settings. All fail by 16. The default conflicts alone rejected 3,053,609. Forced readers accounted for 294,942 more and the remaining cell failed further propagation.

For independent strides there are 83² = 6,889 possible formulas per endpoint. All equal pairs give the same no-change action. A distinct pair is identifiable as an unordered pair of functions. Except at at most one reader where the endpoints coincide, their sum and product can be read from the unordered pair of indices. These determine polynomials of degree at most one and two, hence both affine factors up to exchange. Thus there are 12 × (C(6,889,2)+1) = **284,708,604** settings including the no-change cases. These counts include the original slot laws.

* The first traversal rejected 259,814,811 by default conflicts, 24,893,580 by forced positions and 213 by further propagation.
* The independent replay grouped endpoint formulas by the actual cards they could touch. It obtained the same default count in every cell. Physical position sets then closed all 24,893,793 remaining settings by read 16. No alphabet-size bound was needed.
* All 16 comparisons also closed. The independent replay needed exact panel joins on 53 of their settings. The checks include 4,536 small common-stride paths, 287,712 tiny independent-index trials with 26,064 legal paths and 48 supplied examples per test. See stride.json, affine.json and replay.json.

### Follow-up 12, sparse permanent marks

For an arbitrary fixed partner, a card arriving at the anchor can move to any partner still allowed. A card arriving elsewhere can move only if that particular slot was chosen as the partner. Separate just that choice when necessary. Each restricted domain is checked against the literal gather rows, and every closed binary search has one more rejected leaf than splits. The cap applies separately to each mark bound.

| Maximum marked readers | Closed eye settings | UNKNOWN on cap | Found compatible |
|---|---:|---:|---:|
| 5 | 4 | 8 | 0 |
| 4 | 8 | 4 | 0 |

The four five-mark closures also exclude four marks. They are the c3 starts at D9 and D plus singleton in either orientation. At four marks the unresolved cases are D9 inverse c1, D forward c1 and c3, and D inverse c3. The searches used 4,750,859 and 2,696,886 eye splits, including caps. No comparison yielded a witness. Of 192 five-mark comparison cells 111 capped. At four marks 35 were still capped. Checks cover 78,732 tiny decisions and 48 supplied packets. See sparse.json. These unknowns concern separate arbitrary partner choices beyond the original family.

## Limits

The W814 exclusion depends on the three deals, the matching S and Q draws, the two reset positions and the order of gathering and exchanging. It leaves other deals and update rules open. The short proof assumes every printed card must leave the entire reader bank. Its minimum counts initial segments from c1, including repeated positions across panels and positions skipped at c3. It says nothing about a minimum using isolated glyphs or imposing permanent marks.

All primary decisions finished within their limits. The five capped comparison entries and the capped arbitrary-partner searches remain UNKNOWN. The free-distance construction uses advance knowledge of the next card. It supplies no decoding rule. All nine panels were already public and examined. The comparisons give context only. No fitted plaintext recovery or gate run took place.

The requested menu is exhausted and the independent proof checks even the smallest total length. Repeating the capped extensions with the same search would add no coverage. The receipt audit checks 25 files totaling 255,187 bytes, with a largest file of 80,260 bytes.

## Next

1. Combine forced positions from all nine panels before splitting on a partner in the four unresolved four-mark cases. Test whether every branch requires a fifth mark. Allow 60–80 minutes including controls.
2. Group sets of four shared distances by their first forced conflict to screen all 12 × C(82,4) = 20,988,720 settings. Allow 80–90 minutes including a timing pilot and controls.

WORK_SUMMARY id=W814 verdict=NOTHING readable=no gate=none eye_data=yes minutes=55
