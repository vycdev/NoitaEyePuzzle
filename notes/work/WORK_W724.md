# W724 — Require one swap count per returning reader (Codex worker, GPT-6, 2026-12-14 11:41:56–12:34:41 UTC)

## Result

**NOTHING. All 95,382 surviving starts in all 198 width-37 blocks fail.** None is compatible or unresolved.<br>
The same reader sometimes has to spend different numbers of shuffle instructions. In one case just nine events on three panels force both zero and 82.<br>
Even allowing a different fixed table for each panel fails at all 2,943,537 independently viable starts.<br>
Using the last three readers can satisfy the timing constraints. Two readers remain undecided.<br>
These are structural results for the supplied deal and reader geometry. They give no language reading or evidence that the author used the tape.

## Test as fixed before running

Fixed before opening the two Eye inputs for this job. Tier 1, W724 only. This is a finite **existence** check on the supplied tape, with no reader naming, table extraction, language search or fitted recovery run. No table or text will be retained. No statistical inference, gate or holdout.

* Prior overlap. Targeted searches of notes/IDEAS.md and data/research-map.json for the swap tape, deal swap sequence, returning reader, count per rank, W685/W700 and width 37 found no matching test. IDEAS 397d uses eight-swap actions. [W685](WORK_W685.md) checks repeated use of supplied actions on other banks. [W700](WORK_W700.md) follow-ups 7 and 9 allow fresh advances per event or per entire prefix. A clock depending on absolute index failed there. The change here is equality of counts even between unrelated prefixes that reach the same reader.
* Allowlist for computation. Cross-check data/derived/messages.json and data/derived/trigrams.csv in E1 W1 E2 W2 E3 W3 E4 W4 E5 order. Verify results/work/W671/deck.json against the rounded generator (state 234899046, multiply by 16807 mod 2147483647 before each draw, nearest integer to i times state divided by modulus for i from 82 down to 1). Reuse scripts/work/W700/{history.cpp,phase.hpp,fast.hpp}, following history.py and warm.py without their output paths. Check the two results/work/W700/history_{1,-1}.json. Control sources are data/reference_texts/kalevala_{english_pg5186,finnish_pg7000}.txt. Writes confined to this note, scripts/work/W724, results/work/W724 and ignored generated/work_W724.
* Treat c0 (dealt from D[74..82]) or c0..c2 as external. Reset each panel to D untreated or after exchanging its preceding frame card with slot 0. Start at the boundary of the original 82 swaps. Choose a common direction (+ first instruction 0 or − first instruction 81) and any common warm-up phase in 4484 × 82 charged ticks. Carry on in that direction, wrapping. Skip swaps touching zero but charge them, and charge self-swaps. Read r in a shared 37-slot set 1+((lo−1+i·step) mod 82), i=0..36, lo=1..82, step=1..40. Reversal gives the other orientations, step 41 cannot give 37 distinct readers. Emit, exchange r with slot zero, then spend f(r) ∈ {0,…,82}. One function across all nine bodies. Nominal menu 26,240 blocks including framing and direction, all phases.
* First reproduce width-37 independent, common-history and clock totals by direction, frame and preload, requiring 1,192 independent blocks / 2,943,537 phases, 198 shared-history blocks / 95,382 phases and zero clock-only. Abort refinement on mismatch. Use coordinates ignoring tape motion (only exchange emitted and held labels). Keep viable time sets for trie nodes. A parent needs one next time in the intersection for **all** children. At exposed times read the forced rank, intersect its count domains at all exposed uses, advance singletons and branch on the smallest remaining exposed domain. Allow sound necessary pruning with unexposed times by relaxing equality, intersecting only forced constraints. Cache failures with relevant bindings, never equate counts merely because they agree now.
* In increasing number of surviving phases then W700 loop order (forward first, step, lo, c1 before c3, untreated before preload), increasing phase within a block, stop each pair on existence, exhaustion or 200,000 branches. At most 1,500 CPU seconds per implementation overall. Independently check negative covers using physical decks and precomputed interval permutations. Controls include exhaustive tiny count tables, a history-only counterexample and full-scale English and Finnish plants with zero and full turns, reverse wraps and ranks repeated on separate branches. Distinguish testing a supplied path from finding existence without the counts.
* A pair is excluded only on complete contradiction checked twice. Compatibility requires a legal common schedule through every body. A block passes on any compatible phase, fails only if all phases fail. Unchecked, capped, discrepant or unvisited cases are UNKNOWN. Complete rejection implies rejection for nested narrower blocks. Compatibility alone gives no text or statistical signal. Report NOTHING for full rejection, UNCLEAR for incomplete or merely compatible results. Preserve every cap separately from any later independent proof.

The primary necessary pruning step works on a whole contiguous run of viable starts before testing any remaining single starts. Use unrolled times, intersect with the periodic viable sets, and propagate constraints along each edge from the time of a request to the common time of its children. For any consistent pair of times the difference has to be in the count domain of the forced reader at the earlier time. Retain the projections onto both time sets. Restrict a reader's global count domain only if **all** supported earlier times force it. Thus the relaxation can safely reject a whole run, but cannot certify compatibility. Split any remaining starts for branching with full exposure rules. CPU accounting charges the common rebuild to both budgets. Controls use Random(724), NFC uppercase, A–Z with ÅÄÖ added for Finnish and one collapsed space. Verify 66,5 and the 24- and 20-symbol shared openings from c1.

### Follow-up 1 — can two visits alone prove the contradiction?

Fixed after the interval filter and before the independent replay. For each of the 2,327 contiguous runs of starting phases, keep **all** shared-history schedules, dropping the count law. Project each nonfinal visit onto its possible readers and counts. Look for visits whose reader is forced over the entire run. For each forced reader intersect all these visits' count sets. Count empty intersections and separately test whether just two visits have disjoint even min-to-max count ranges. One such pair proves rejection of every starting phase in the run without carrying any other equality. Record only contradiction locations and gaps, never a schedule. Also distinguish conflicts within a single panel from those requiring visits to different panels. The timing projections can still use all nine panels.

Use an independent physical implementation for this proof. Hold the requested card on each panel, compose physical interval permutations for both directions and check the endpoints of the conflicting visits directly. Build groups from physical readings with zero elapsed time, requiring a single next tick across the group. Recompute the viable phases in whole turns, then propagate reachable times forward. Require exact agreement on starting phases and independent contradictions, or else keep any missing negatives unverified pending stronger replay. This checks the primary result without relying on its conditional pruning or branching.

### Follow-up 2 — split the gaps left by two-visit certificates

Fixed after 384 phases had no two forced visits with separated count ranges at run resolution. Keep the 2,319 successful run certificates. For these eight remaining runs alone, repeat the projection separately for each starting phase. Allow a conflict from noncontiguous count sets as well as ranges. If a reader has several visits forced under unrestricted history, all its counts must lie in their intersection. Check for any subsequent visit with no legal reader/count pair left in those domains. If needed, propagate feasible physical arrival times again under those necessary constraints, relaxing equality otherwise. Check the edges used for rejection with physical interval products. Do not accept the primary result alone on any leftover phase.

### Follow-up 3 — how much must a reader's count vary?

Fixed after independent rejection at span zero. Keep the 37-reader geometry and deterministic shared prefixes. Allow each reader its own unknown inclusive count interval of length K+1 anywhere inside [0,82], with free choice **within** it at each distinct history. This permits any deviations whose maximum minus minimum per reader is at most K, including bounded jitter. Test whether any starting pair survives necessary time and interval-domain propagation. Search K=0..82 monotonically for the first non-rejection, splitting runs to single starts wherever necessary at the boundary. An interval offset can survive a forced visit only if some count in the interval connects the visit to its children. At an unforced visit keep the union of possibilities. K=0 must reproduce rejection and K=82 must permit shared-history schedules. Report a lower bound only, including if multiple offsets remain. Independently recheck the complete rejecting boundary on physical time sets, validate small interval-offset menus exhaustively, and check supplied plants. No branching on offsets or recovery. A stronger cap or a disagreement invalidates any extension that lacks replay.

### Follow-up 4 — could one special reader account for all failures?

Fixed after the span test. Preserve the same shared history (including any word or separator policy determined by the letters so far). Let an arbitrary subset of readers vary their counts freely by history. For a set A of readers, impose equality only at readers in A, and reject only on necessary propagation. A contradiction forces at least one exception in A. Count **pairwise disjoint** such sets, obtaining a lower bound even for a hand-picked exceptional subset. This is stronger than testing a named space. It does not choose a count table.

For each contiguous run greedily collect disjoint contradictions. Shrink the used readers by deletion before removing each set. Recheck each claimed set in isolation with independent physical propagation. Take the minimum number of checked disjoint contradictions over all runs. To sharpen the minimum, split weak runs if useful. Use no more than 200,000 subset tests per phase, 300 additional CPU seconds per implementation within the same overall budget. If an extension caps, count only the completed, checked lower bounds. No maximality claim. Check relaxations on the exhaustive toys and supplied plants.

### Follow-up 5 — overlapping contradictions

Fixed when greedy disjoint packing fell to one group in block index 196. Attempt a lower bound of **three** exceptional readers. For any run without three disjoint groups, start with the actual equalities imposed and find a contradiction involving a subset A. Branch on which reader in A is exceptional. Under that exemption find a new contradiction in the remaining readers and repeat, stopping after two exemptions. Rejection requires a checked contradiction at each leaf for every choice. A leaf without a contradiction is UNKNOWN, so split weak start ranges down to individual phases as needed. Only prove the weaker bound if every smaller exemption set fails. Replay all used contradictions in isolation on physical time sets. Keep these tests inside follow-up 4's caps.

### Follow-up 6 — split uncertain times in the remaining two-exemption cases

Fixed after 14 individual phases still lacked proof for two exemptions. For each of these phases enumerate all unordered pairs of readers that meet every checked contradiction in follow-up 5. Remove equality only for these two readers. If propagation alone fails to decide, split a time variable into two exhaustive ranges and repeat, preferring early shared visits. A binary tree is a proof only if **both** children are proved impossible, all the way to its leaves. Check the negative cover by physical propagation from the same time cuts. No equality pruning on either exceptional reader. Within follow-ups 4–5's remaining budget, allow at most 4,096 additional cuts per candidate exemption pair, never more than 200,000 total branches per starting pair. Count surviving/capped cells as UNKNOWN. No witness table or text.

### Follow-up 7 — can the panel choose the table?

Fixed after the two-exemption rejection. Remove even the common-history assumption across panels. Keep one block, frame, preload, direction and start, but permit **nine different functions** f_m(r). This is a counter-hypothesis to the cross-panel part of the test. Return to all 1,192 W700 independent blocks and 2,943,537 phases, including phases with no shared-prefix schedule. Rebuild them from scratch, require all per-cell independent totals, and verify that the W724 subset is contained. Do not apply a shared-prefix mask to an individual panel.

A single impossible panel suffices. Apply the same rank-equality projection separately to each panel of a run of adjacent starts. Split a run only when no panel yet excludes all its starts. Use the same binary time cuts as a secondary necessary test on still undecided single starts, at most 64 cuts per panel per start, no table search. Stop on the first negative panel, otherwise report UNKNOWN. Independently reconstruct the starts of all 1,192 nonempty settings and replay the rejecting panels physically, checking both children of any cuts. Test differing panel clocks on fresh bilingual plants and compare the panel filter with exhaustive toy count functions. Maximum 450 more CPU seconds each within the overall limits. This does not address choosing nine independent initial phases or nine different reader banks.

### Follow-up 8 — how much recent history can be enough?

Fixed after the per-panel primary screen. W700 shows compatibility if the entire prefix can determine the count. Test the next family members, requiring equality after the same suffix of **two, three or four** readers. Pad missing ranks with 0 at the start of each panel, keep the same nine-panel rule, and count only advances with a following request (final advances are free to match any other occurrence). This brackets memory in this geometry. The targeted ledger hit for preceding rank was a different affine gain model.

Use the 198 shared-history blocks in the original order. First, project every whole run onto reader histories whose components are individually forced over all reachable times, and intersect their possible advance sets. Count resulting contradictions separately at lengths 1..4. Replay these necessary projections in physical coordinates. Second, look for a Boolean witness of feasibility for lengths 2..4 without fitting a language or assigning letter names. Construct schedules through the shared trie from its viable sets by predeclared local choices (earliest, latest, middle, then uniform pseudorandom reachable successor, 16 samples in total per viable start, deterministic integer generator seeded by 724). Test each complete schedule for suffix equality. Also allow a repeated suffix to reuse its first nonterminal advance if still feasible during construction. A witness requires independent verification on physical decks and an exact check of every repeated suffix. Stop on first existence per length. No schedule, count table, reader string or text retained. A miss does **not** reject a suffix length except on the separately proved forced conflicts. Respect the remaining branch cap per phase by counting every chosen successor, including repeated samples, with at most 96,000 choices per start total for this extension. At most 300 CPU seconds per implementation here, inside the overall budget. Include tiny panels and bilingual controls. A shorter sufficient history is a compatibility result only.

### Follow-up 9 — close the two-reader gap if possible

Fixed after three-reader existence and no two-reader witness from the simple schedules. The two-reader case is the sole gap in the minimum memory test. Stay in the same 198 blocks. First extend propagation to counts indexed by (previous reader, current reader). At an uncertain previous reader, temporarily omit the restriction. Use only a previous reader forced over all arrival times before imposing its row. Revisit after time shrinkage. Split to individual starts where useful. Check negative covers by a separate physical implementation. A passing relaxation never establishes existence.

For non-rejected starts, allow a bounded search **only over timing choices** within the trie, retaining slot membership and a single successor time for each visit. Use pseudorandom feasible starts and local changes of visit times to remove instances where the same ordered pair would require different counts. Count proposed changes as branches. Only a zero-conflict schedule is eligible and must pass physical replay of every event and tuple equality independently. No language objective, named readings, persisted schedule or table. In W700 survivor order, at most 150,000 additional choices per starting phase (prior maximum 14,019 plus small exception tests), at most 480 CPU seconds for each implementation, inside the overall budget. Stop on first existence. Unsuccessful search remains UNKNOWN. Check on exhaustive tiny returns and bilingual plants. No change to W724's one-reader test.

For the local feasibility search, fix 150,000 proposed per-visit time choices per unresolved phase, one initial draw per nonterminal plus changes near a random conflicting visit. Use uniform viable choices, direct attempts to equalize a count with another occurrence, and redraws of short linear segments, accepting reductions or ties in the number of conflicting occurrence pairs and occasionally accepting increases during cooling. Use a deterministic integer stream from 724. Report only counts, never intermediate assignments. Charge even invalid proposals. Require an independent full physical replay at zero conflicts. The 480-second total includes the two-reader filter and its control runs. No near miss is evidence.

### Follow-up 10 — does charging an idle instruction matter?

Fixed before any compressed-clock screen. The given tape has three physically idle instructions when holding first, (5,5), (2,0), (1,0). A programmer might omit any fixed subset of the three from the count. Keep the original f(r) ∈ [0,82] measured in the resulting 79–82 charged instructions per turn. Check **all eight** choices together by erasing all idle ticks and measuring time in effective swaps. If j idle ticks still cost time, 82 charged instructions can include at most 0, 2, 3 or 3 idle ticks respectively for j=0,1,2,3 (one whole turn plus 3−j ticks). Thus each reader's effective counts lie in [0,82] with span ≤3. Identical histories still force identical elapsed effective times, including across erased warm-up ticks. This implication is one-way.

Use all 26,240 settings, 79 × 4484 effective warm-up residues (9,295,152,640 setting/residue pairs). Rebuild independent and shared-history starts on this clock. Map the original 95,382 phases into the new masks as a positive inclusion check. Propagate interval offsets at K=3 as in follow-up 3. Split to single starts and use bounded time cuts where needed (≤64 cuts per new starting pair). Check all negatives by independent physical replay or leave them UNKNOWN. Require erasing idle operations to give the same physical decks for every original warm-up and all interval starts, counts and submenus. Test bilingual plants and the old uncompressed clocks as controls. Up to 480 CPU seconds per implementation here, within 1,500 in total. No law, name or text will be retained. A surviving relaxation alone says nothing about whether any of the eight charge policies actually works.

### Follow-up 11 — wider sets and the missing two-step orbit

Fixed after the idle-tick result. Return to the **original** charging rule and one count per reader. Test two additional slots (width 39) for all 20 odd steps, starts 1..82. For even steps go straight to the whole 41-slot parity class, since every even step here generates the same two full orbits. Check the 41 opposite pairs (step 41, period two) separately as they need not be nested in a 37-block. With eight framing/direction settings this gives 13,464 tested cells. The step-41 check covers a boundary case only. Require containment of every original history start under widening.

Rebuild unrestricted shared-history masks. Apply the same range propagation, bisect runs if needed and allow 64 time cuts per remaining initial phase. No table search or inference from a surviving relaxation. Independently recompute the full shared masks with physical turn arithmetic, then check primary contradictions including any cuts. Require complete verified rejection to extend to all nested sets, otherwise report only checked negatives. Control on the earlier 16 supplied bilingual plants under the corresponding widened banks. Use up to 420 more CPU seconds each within the 1,500 total. Prioritize a complete pass over the menu. If the time-cut extension is too large, stop it and count the unfinished cases as UNKNOWN.

For follow-up 11 the first two hard odd-step cells consume much of the main pass. Reserve the last 12 of its 420 CPU seconds for a separate, direct check of both complete parity banks and the opposite pairs so these boundary cases have their own results even on a cap. No rerun or extension of the hard odd-step search. Use the same masks and rules and match these cells against the independent full physical menu.

### Follow-up 12 — a reproducible short contradiction

Fixed after inspecting the conflict gaps. Explain the first full 82-tick gap in run order (block index 4, phase 61,380) without W700 code, periodic masks or a fitted table. For this single case, check prefixes from one event to the full length, first W2 alone, then all nine truncated to the same maximum depth. Locate the shortest prefix forcing a visit to spend zero and another at the same reader to spend 82 under otherwise free shared histories. Verify directly by stepping finite physical decks and retaining common continuation times, using the original frame. No inference to untested cases or global minimum prefix length. At most ten CPU seconds for this illustration.

For the illustration only, the first nine body events across all panels already force this conflict, while W2 alone does not. Minimize the number of panels needed at that prefix length by exhaustive subsets in increasing size. Count the minimum subsets and report one in natural order. This only explains one failure. It does not set a corpus-wide minimum.

### Follow-up 13 — independent check of the upstream zeroes

Fixed after checking the extension, before closing the original result. The initial rerun used W700 to find the nonempty settings. A matching total could in principle hide replacement of one setting by another. Verify the discarded cells too. Independently compute root sets from physical decks and 82-bit turns over **all** 26,240 width-37 settings, reading the trigram digits directly without the W700 headers or the W671 deal file. Require exactly the same nonempty independent and shared settings and **every** corresponding start, not only counts. Recompute that no index-only schedule survives on any shared setting. Empty subtrees may stop early. Up to 270 CPU seconds in the independent budget. This is an upstream implementation check, without a new menu or widening.

## What was run

Run from the repository root with `sh scripts/work/W724/reproduce.sh`. Scripts are in [scripts/work/W724](../../scripts/work/W724/). The driver compiles C++17 with Apple clang++ at `-O3` and assertions enabled, and uses Python 3.9.6 with `-B`. No new dependencies. A local ignore rule inside generated/work_W724 keeps logs, binaries and compiler cache out of Git. The timed searches can stop at different places on another machine. [Compact receipts](../../results/work/W724/) include the block list, phase covers, control counts, generated-log hashes, CPU times and the separate partial width results. Settings and coordinates use zero-based payload offsets. Identifiers 0..3 mean c1 untouched, c1 preloaded, c3 untouched and c3 preloaded respectively.

| Part | Native programs, with matching .cpp files | CPU seconds, primary / replay |
|---|---|---:|
| Verify inputs and W700 | prepare.py, rebuild | 66.22 shared |
| Reader equality | main / replay, residual, propagate | 2.74 / 5.11 |
| Count span | slack / elastic | 3.30 / 2.60 |
| Exceptional readers | groups, hitting, split / exception, cutcheck | 9.73 / 12.99 |
| Panel-specific clocks | independent.py, independent, then panel / panelcheck | 51.92 shared, 149.51 / 177.77 |
| Short history | memory / memorycheck | 7.29 / 2.65 |
| Ordered pairs | pair, timing / paircheck | 454.57 / 6.41 |
| Idle instructions | compress, idle / effective, idlecheck | 116.77 / 176.07 |
| Wider sets | wide / widemenu, widecheck, plus special | 402 cap / 62.08 + 320.08, 0.97 shared |
| Example | example.py | 1.69 |
| Upstream check | upstream.py, upstream | 99.53 replay |

The main solver uses the W700 headers in place. The independent physical checker builds D using Schrage multiplication, constructs charged-interval permutations for all 82 origins and 83 lengths per direction, and uses word masks of one turn apiece. The primary uses consecutive 64-bit words. Its packed intervals store exact unions. No two advances were identified merely because they currently produce the same deck. The supplied 82 pairs, raw draws and D matched the W671 record, with generator states 1465118639 after nine draws and 278659395 after 82. Both derived files agreed on every glyph, including c0, 66,5 and the two long openings. The primary search retained no count choices between cases. The compact CPU ledger is in [summary.json](../../results/work/W724/summary.json). The recorded production passes plus shared checks total about 1,276 primary and 995 replay CPU seconds, including the time-capped width pass at its limit. These totals exclude compilation, the standalone illustration, preliminary correction runs and repeat checks. Even including those extra calculation runs, both implementations stayed below 1,500 CPU seconds each. At most two CPU-heavy processes ran together.

## Results

### Width 37 and upstream replay, follow-up 13

The 3,280 sets are distinct by direct enumeration. Framing and direction give 26,240 nominal cells and 9,648,133,120 cell/phase pairs. Two phases can have the same physical deck when an instruction does nothing, but the next cursor can differ. The exact independent and clock totals and eight frame-specific checks are in [rebuild.json](../../results/work/W724/rebuild.json). The final physical sweep from CSV digits matched all 26,240 settings, including the empty ones, and every independent and shared starting residue. It also returned zero for index-only timing.

| Direction | Start | Preload | Independent blocks / phases | Shared blocks / phases | Contiguous runs | Rejected phases |
|---|---|---|---:|---:|---:|---:|
| Forward | c1 | No | 198 / 617,186 | 25 / 10,004 | 260 | 10,004 |
| Forward | c1 | Yes | 192 / 585,282 | 27 / 19,540 | 451 | 19,540 |
| Forward | c3 | No | 131 / 112,205 | 24 / 4,563 | 209 | 4,563 |
| Forward | c3 | Yes | 134 / 109,041 | 22 / 4,387 | 228 | 4,387 |
| Reverse | c1 | No | 145 / 643,217 | 21 / 10,925 | 203 | 10,925 |
| Reverse | c1 | Yes | 143 / 614,933 | 30 / 31,360 | 526 | 31,360 |
| Reverse | c3 | No | 132 / 126,585 | 24 / 5,924 | 204 | 5,924 |
| Reverse | c3 | Yes | 117 / 135,088 | 25 / 8,679 | 246 | 8,679 |
| Total | | | 1,192 / 2,943,537 | 198 / 95,382 | 2,327 | 95,382 |

**Why the contradiction works.** The hold exchanges a named output and the card at zero. Every effective tape swap avoids zero, so this exchange commutes with the tape motion. On each panel, applying the holds with no elapsed time gives the requested original coordinates. At any cumulative time the tape permutation sends each coordinate to a unique reader. The coordinate prefix determines the ranks and times by induction under a deterministic count law. Conversely, after a shared prefix, different requested coordinates force different readers at the same time. This justifies the trie even for panels with different preloads.

A time is viable before a request when the current slot belongs to the bank and some advance reaches **all** its child requests at a common time. For a state before the current read at t and a successor at s, let r be the forced slot at t. Keep the pair only when s−t is in the current domain for r. Project onto both times. Where every remaining pair uses the same r, also intersect its count domain with the possible differences. These operations only discard unsupported choices. If a legal schedule existed, every one of its times and counts would survive every projection. Lifting times past the end of the period makes subtraction unambiguous through wraps.

[All 198 blocks](../../results/work/W724/blocks.csv) failed in the first propagation round, after 165,574 edge checks across 2,327 runs. **Zero actual-input branches** were needed. The fallback intersects all children at each exposed occurrence, propagates singleton counts, branches on minimum domain size, and caches conflicts with the decisions needed for them. The small-deck checks exercised that fallback separately.

### Physical checks and short example, follow-ups 1, 2 and 12

| Physical certificate in order | Newly excluded |
|---|---:|
| Two forced visits with separated count ranges over a whole start run | 94,998 |
| Separated ranges after splitting the eight remaining runs | 229 |
| Two disjoint sets with overlapping ranges | 3 |
| No reader and count left after applying the forced-visit intersections | 95 |
| No continuation after two physical propagation sweeps | 57 |
| Total | 95,382 |

[Runs](../../results/work/W724/runs.csv), [single starts](../../results/work/W724/single.csv) and [second sweeps](../../results/work/W724/sweeps.csv) cover the inputs. A panel mask uses bit 0 for E1 through bit 8 for E5. A depth of −1 means no two-visit location is used. The recorded pair minimizes the later visit depth among separated pairs, while the largest gap can belong to a different pair. Single-start kinds 4, 3, 1 and 0 correspond to rows two through five. There were 11,896,556 explicit interval checks at the physical visits. The final code repeated the primary and physical records exactly apart from runtime. An additional undefined-behavior sanitizer run (`sh scripts/work/W724/sanitize.sh`, after the main reproduction) gave identical normalized results on test, memorytest, main and replay.

Of the 94,998 whole-run range rejections, 93,487 allow a conflicting pair in one panel and 92,741 allow two visits on disjoint panel groups. These counts overlap. In 82,096 cases a pair appears within the first 20 events. The constraints forcing it can depend on much later glyphs.

**A nine-event example.** Take block 4, forward, c3, untouched D, lo 7, step 3, phase 61,380. On W2, E3 and W3 truncated to c3..c11, W2's read at c5 requires all **82** instructions. Its read at c10 reaches the same slot and requires **zero**. This follows even with free history-dependent timing. The standalone [example](../../results/work/W724/example.json) uses finite physical decks, checking all 83 differences without any periodic viability data. Nine events are necessary for this extreme conflict at this start across common truncations. Four three-panel subsets suffice, no smaller subset does. W2 alone does not force that extreme pair even at full length.

### How far a count must move, follow-ups 3–6

* Every shared-history schedule needs **at least one reader whose counts differ by 12 or more**. For K=11 the physical check closed every run without even splitting the starting phases. K=12 is the first span at which the necessary propagation leaves a possibility. It supplies no witness. Each visit to a forced reader narrows its possible interval offsets by intersecting the offsets that cover at least one supported difference. A count remains usable if at least one surviving offset covers it.
* Every schedule also needs **at least three distinct readers with varying counts**. Disjoint groups alone proved a minimum of only one on the weakest runs. The primary used 12,518 group tests and 856 additional tests for overlapping conflicts. The replay checked 21,683 groups across 2,375 ranges including subdivisions. The two-reader exemption test is a hitting-set problem. If the proposed exemptions miss even one contradictory group, all its equalities are still required. The search repeatedly tested such candidate sets and added new contradictions, and the independent checker enumerated every singleton and pair against the resulting groups.
* This proved the three-reader lower bound for 95,368 starts. In the remaining 14 (block 196, phases 79,714..79,727) only two hand-picked exemption pairs per phase still needed checking. Of 28 tests, 14 failed directly and the other 14 each needed just one binary cut. Physical replay proved all 42 leaves impossible. This leaves the actual minimum number of exceptional readers open above the lower bound. The span and exception bounds hold **separately** for every legal shared-history schedule under the original charging rule.

### Panel-specific timing, follow-up 7

Dropping shared histories altogether increases the search from 95,382 to 2,943,537 viable starts. Even if every panel has its own function, **all 2,943,537 fail**. A full-packet common start is still required. We can reject one panel without referring to any other panel's timing.

The primary partitioned these starts into 84,915 ranges and singletons. For 13,522 single starts the chosen proof used a further split on internal visit time. It tried 387,983 cuts in all, including attempts on panels where the cut limit was insufficient. The final negative proofs use 199,695 cuts and 284,610 leaves. The physical replay verified every start, including 1,228,596 settled by forced-reader intersections alone. Its additional 255,372 leaves took 584,563 sweeps using cached physical slot images. In the fixed panel order E3, E2, W4, W3, W2, E4, E5, W1, E1, the numbers first rejected by each panel were 1,612,267, 737,239, 219,204, 177,749, 78,099, 48,757, 28,392, 24,503 and 17,327. These depend on order. A cap on one panel contributed no rejection. Another panel supplied the checked contradiction.

### Recent history, follow-ups 8–9

| Number of most recent readers including current | Starts rejected by forced suffixes alone | Sampling attempts | Finding |
|---:|---:|---:|---|
| 1 | 95,058 | — | All 95,382 impossible by the full check |
| 2 | 41,761 | 1,715,872 | 51,427 proved impossible after propagation |
| 3 | 5,491 | 16,784 | At least one compatible schedule |
| 4 | 988 | 4 | At least one compatible schedule |

Attempts include early conflicts. Both successes reused the earlier advance on repeated suffixes. The three-reader witness had **901 distinct suffixes in 907 nonterminal trie visits**. The four-reader witness had 905 in 907. Replaying the physical reads and holds, looking up every glyph directly, and checking suffixes as tuples reproduced every event with a common advance at every repeat. Last moves with no subsequent request can always be extended consistently. The high number of distinct suffixes explains the limited constraint. Three-reader compatibility only bounds the history that could suffice in this family.

The two-reader propagation rules out 51,036 starts in groups and another 391 individually, closing 82 blocks outright. Of 43,955 undecided starts in 116 blocks, the local timing search tried 16,214 at 150,000 time choices each (2,432,100,000 in total). No witness. The 367-second CPU cap left 27,741 unvisited at this stage. All 43,955 remain UNKNOWN. The number of recent readers needed is **two or three**. The 16 basic schedules per eligible start were attempted both without and with reuse, with early stop on success. Maximum basic choices per start were 14,019. No schedule, reader assignment or candidate text was selected for decryption.

### Skipping idle ticks, follow-up 10

The effective 79-swap period is 354,236 ticks in either direction. All 95,382 prior starts mapped into the new masks. The two implementations agree on all nonempty settings, their independent counts and every shared initial residue. Independent timing admits 2,357 blocks / 8,956,153 pairs. Shared history admits 580 blocks / 370,394 pairs. At span three, 9,525 ranges or singletons and 426 time cuts suffice. **All 370,394 fail** in 9,951 physically checked leaves. This covers all eight fixed charge policies by implication. The settings overlap, so the counts do not multiply by eight. The additional physical test checked 106,904 complete interval permutations, including all paid lengths and starting instructions, as well as both full warm-up orbits.

### Wider banks, follow-up 11

Both full parity banks fail. Across 16 parity settings there were five shared-history survivors with 1,570 phases. All 1,570 were rejected in the independent boundary check. This rules out even-step blocks **through width 41**. All 328 settings of the opposite-slot pairs fail already at the shared-history stage.

For odd steps at width 39, 897 of 13,120 settings had shared starts, with 2,439,183 block/phase pairs. The separate physical sweep covered all 13,464 settings including the special cases and checked inclusion of the 95,382 original starts. The harder equality extension is **partial**. The first implementation hit its 402-second limit. The replay hit its 320-second limit after checking the whole 36,241-start cell and part of the next. Of the 897 surviving odd-step blocks, **155 are fully excluded and 742 are unresolved**. [Wider results](../../results/work/W724/wider.csv) give the breakdown.

| Width-39 odd-step phase outcome | Pairs |
|---|---:|
| Confirmed rejection | 356,949 |
| 64-cut limit | 20 |
| Primary rejection, no completed independent check | 24,502 |
| No primary decision before time cap | 2,057,712 |

The last three categories are UNKNOWN. No wider-bank compatibility claim follows. The two width caps were enforced by the native CPU timers. The wide executable exits with status 2 at its cap and only a physically confirmed prefix of its partial output is credited.

### Implementation checks

The controls use generated packets with supplied readers or exhaustively small domains. The nine lines have 116 synthetic events each in the full-size checks. Every line contains an A with count zero and a space with count 82. The spaces recur on different branches. The warm-up phases are one to four ticks before the wrap, including reverse traversal. They provide no blinded recovery credit.

| Check | Result |
|---|---|
| Two length-three lines, four slots, two directions, four banks, all nine phases | 5,832 panel pairs / 52,488 cases. Full search matched all exhaustive decisions. 16,074 allow shared histories, 15,490 survive the preliminary projection, 13,968 have a fixed count law. 29,652 branches and 120 cached failures reused. |
| Single-panel toys, three banks and both directions with skipped ticks | 18,432 five-slot cases, 7,860 feasible. The projection rejected 10,560 without losing any feasible input. |
| Offsets and exemptions | 1,312,200 interval-offset checks, no valid option removed. All 183,708 exemption tests retained every one of the 60,162 feasible cases. |
| Ordered-pair suffix controls | 118,098 four-event cases against all 4,096 pair tables per start and direction. 45,072 shared-history passes, 43,572 feasible with two readers. Necessary filter removed 1,416. Local construction found 43,096 feasible cases within 100 choices each. No false positives. |
| Synthetic prose, both languages | All 16 nine-panel packets passed supplied counts and full physical replay (16,704 events), including zero, full turns, distinct continuations and reverse wraps. All 16 four-event prefixes passed with counts withheld. The 96 span and 64 history-length checks passed. |
| Changed clocks and banks | All 144 fresh panel-specific lines, 128 packets / 133,632 events at eight charge policies and 16 widened packets including seven parity cases passed. |

A small history-only counterexample is the tape (3,1), (2,1), (1,0) forward with zero skipped, one reader at slot 1 and phase 2. In the nine-tick cycle, the original coordinates visiting slot 1 are 1,3,2,2,1,3,3,2,1. Two copies of the request sequence 2,1,1 force advances 2 then 0, each after reading slot 1. History can distinguish those visits. A fixed count cannot.

Three implementation checks required correction. The first detailed sweep audit compared a forced reader with discarded arrivals after an in-sweep domain change. Freezing domains over each sweep corrected the comparison. The first four-reader sample replay caught overflow in the base-83 suffix index. A 64-bit product corrected it and the entire sampling screen was rerun. Finally 42 two-reader projections initially lacked physical confirmation. A changed row can force the preceding reader on the next sweep without immediately changing a count. The replay now requires a further stable sweep. All 51,427 negatives then checked. These corrections preserve the rules, caps and original one-reader result.

## Limits

The width-37 rejection applies to the specified D, frames, preload options, direction, common warm-up phase, carried cursor and progression of distinct readers. A narrower progression can be extended to a tested wider one without changing any used reader's count. The separate opposite-pair check handles the period-two exception. These arguments do not cover arbitrary unstructured reader sets, different initial decks, a different hold rule, a rewinding cursor, independent warm-ups or a different shuffle. The wider, charging and panel extensions were tested separately. Their conclusions cannot be combined into an untested joint extension.

The matching schedules are anonymous Boolean feasibility witnesses. No alphabet, fitted key, reader sequence or text was saved. No output was classified as readable, and there was no recovery gate. The supplied deal, earlier history filters and shared openings were known in advance. No statistical discovery claim follows.

I stopped after completing and independently checking the specified menu and its nested cases. The two-reader and width-39 extensions reached their fixed budgets. Further runs of those searches would either exceed the budgets or repeat checks already made.

## Next

1. For the 43,955 unresolved ordered-pair starts, propagate **joint** states of preceding reader and arrival time instead of ignoring the row while the preceding reader is uncertain. Check on exhaustive short cases before repeating the decision test. Estimated cost 60–90 minutes.
2. For the 742 unresolved width-39 blocks, try splitting an internal visit once across an entire starting range before subdividing initial phases. Adjacent starts often used the same internal split. Require a second physical cover of the union. Estimated cost 60–90 minutes.

WORK_SUMMARY id=W724 verdict=NOTHING readable=no gate=none eye_data=yes minutes=53
