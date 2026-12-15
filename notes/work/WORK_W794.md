# W794 — Do letter classes hide the echoes of all seven edits? (Codex worker 5, GPT-6, 2026-12-14 23:42:16–2026-12-15 00:39:24 UTC)

## Result

**UNCLEAR.** We tested whether keeping one bit per letter can hide seven changes while leaving few adjacent rank matches elsewhere.
34 of 36 eye comparisons fell in the lowest 1%. The best fixed comparison caught only 394 of 500 NC50 practice packets, short of the required 400.
Two-bit memory on either rotating reader contradicts the assumed E4/E5 copy at c40. A later test using the positions of mismatches also disfavors the longer random-table models.
Shuffles preserving all seven visible returns usually fail that later test too. Choosing replacement letters to preserve the entire remembered sequence makes the outside count much easier to match.
The result depends on the assumed edits and tables. Nothing was decoded.

## Test as fixed before running

Tier 1, W794 only, following batches 51, 47 and 46. The panels, their openings, the fork windows and earlier measurements are exposed. A targeted search in notes/IDEAS.md and data/research-map.json found two-class deck histories and earlier same-clock tests, including 817-contract and 1948. [W772](WORK_W772.md) uses forced input counts. [W774](WORK_W774.md) tests full-letter echoes. [W778](WORK_W778.md) reports outside pairs and short bit histories. [W780](WORK_W780.md) supplies the five-edit schedule and NC50. I found no previous joint test of the seven copied continuations and the outside adjacent pairs on this source. New quantities here are the joint packet ranks and control performance. No independent discovery, key fitting, text inference or gate.

* Rebuild all values of data/derived/messages.json in E1 W1 E2 W2 E3 W3 E4 W4 E5 order from base-five digits in data/derived/trigrams.csv. Check results/work/W671/deck.json by descending swaps i=82..1, identity, advance s from 234899046 by 16807 mod 2147483647 before each rounded draw of i s/p. Check states 1465118639, 278659395 and 1914101305 after 9, 82 and 83 draws (last a singleton), slots 74..82 against c0, 66,5 and 24/20 shared openings. Reset at raw c1, t=0, external c0 throughout. Use D and D9, SD deletes the previous glyph from fresh B (initial B[0]), M reads positive slot r, swaps with zero and rotates the tail left by zero or r (U0/U1). Ranks 0..81, r−1 on M. The singleton gives the same D.
* Natural-order W780 five, lengths fixed. Use whole data/reference_texts/kalevala_english_pg5186.txt and kalevala_finnish_pg7000.txt, NFC uppercase, runs outside A–Z (also ÅÄÖ for Finnish) to one space, trim, space last. Use W773 N, no shifted ties. Match the first-difference tree, including differences, with E1/W1 tied through c49 except c25 and 33 for four letters each, different c50. E4/E5 tied through c42 except c21,28,32,36,41 of lengths 4,1,3,2,1. No forced c43 difference. Edit endpoints must change, interiors can agree. Preserve W780 span draws, panel redraws and caps. Check ties and inequalities independently.
* Per language and depth m=2,3,4 draw independent packets, a fresh fair permanent bit for each letter including space, then a fresh uniform injection into 82 ranks per (clock, preceding m bits), shared by all nine panels, using available bits at the start. Only occupied entries need drawing, without replacement within a table. Six rank streams per packet are coupled by encoding identical ranks. Use independent labelled random streams rooted at 794. Check at least 100 packets per cell by direct bit substrings, injection constraints, physical decks, independent inverse readers and direct counting. Encode and reread all own controls with every reader.
* Mismatch count M covers E1/W1 c29–32,37–49 and E4/E5 c25–27,29–31,35,38–40,42 (28 cells). R counts pairs of equal ranks at c and c+1 for the same two panels on W778's fixed 3,514 other cells. Include overlapping pairs, never bridge a gap. Record bit retention of each last edited letter, jointly and separately. For each of six language-depth laws train on 10,000 packets, multiply the two empirical inclusive lower fractions (integer product of counts suffices). Use 9,999 fresh packets to rank that product, p=(1 + number no larger)/10,000. Ties included throughout. No independence of edits or counts assumed.
* At p ≤ .01 require ≤10 flags among 500 fresh own packets and ≥400 among 500 valid W780 NC50 packets per reader, language and depth. Generate NC50 on the same text law, one half-active key per packet, encode those same texts on each tested B, then read the glyphs with that B and reader. Replace forbidden first cards with fresh cases, record exclusions. Pair with 500 memory-zero per-clock injections on the same texts, separate counts only. Use the same controls across depths when possible. Before the eye decision, score 99 W773 N3 draws with external c0, eight common body bijections and eight shuffled deck-head pairs preserving the deal, descriptively. Record invalid readers separately. Verify U0 equality aliases and replay all eye counts independently. Include batch 47 X₄ (W778 isolated edits, 2,000 per language, m and k=1..4, 20 shared then k different then 60 shared, censor >40 at 41).
* Menu 3 depths × 2 languages × 6 readers = 36 comparisons. Each depth requires rejection with power on every reader and language. NOTHING requires all three depths, otherwise UNCLEAR. This intersection rule makes no separate discovery from a low individual rank. Caps, missed controls and failed checks leave that scope UNKNOWN. Any further tests will be marked separately and cannot revise this rule.
Fixed 2026-12-14 23:43:38 UTC before any W794 computation.

### Follow-up 1 — exact constraints on where an echo can occur

Controls show that NC50 is hard to distinguish by the two counts. Before the new eye score, freeze a check of the actual positions. In each edited pair separately track only whether corresponding letter bits differ. At a copied position the letters and bits agree. At changed endpoints the letters differ. Interior letters are free. If no bit differs in the previous m places, injection requires rank difference exactly when letters differ. Otherwise allow either outcome and charge one coincidence for equal ranks. Begin with identical histories and stop at c49 or c42. Compute the minimum charge or a contradiction and first impossible prefix by a small state recursion. Check by enumerating the possible bit differences on the 8 and 11 edited positions. No key or letters are sought. Give explicit forced-equality violations after m copied letters. Verify using practice cases and deliberate violations, both N3 controls and the batch controls. Record NC50 and zero-memory sensitivity. This is a separate necessary condition, valid even for arbitrary injections under these ties. No inference from compatibility. No change to the primary verdict.
Fixed 2026-12-14 23:47:23 UTC.

### Follow-up 2 — use the placement check and resolve the small tails

After the fixed results. The fixed lower tails miss many NC50 packets even though Follow-up 1 finds impossible timings. Test one sharper comparison. Keep the two original counts and multiply their lower tails by the **upper** tail of Z, the sum of the two minimum coincidence charges. A timing contradiction always rejects. Use inclusive training fractions, the same whole-packet calibration at .01 and the same intersection over the 36 comparisons. Freeze 200,000 fresh training, 499,999 calibration and 5,000 own per language and depth plus 5,000 valid new NC50 and paired memory-zero packets per language. Require ≤100/5,000 own and ≥4,000/5,000 NC50, give first 500 counts too. Reuse descriptive controls. Report the two-count rule on the same fresh draws to distinguish precision from new information, and sensitivity to adding one to each training count. Use exact integer comparisons, independent source and rank generation, direct placement checks and per-cell binomial uncertainty on the calibration rank conditional on training. The new comparison was motivated by the eyes and practice results. It cannot change W794's fixed verdict.
Fixed 2026-12-14 23:49:19 UTC.

### Follow-up 3 — power ceiling for the two counts

W778 Follow-ups 5 and 10 considered outside counts alone. Here use the original 9,999 calibration draws and 500 valid NC50 controls per cell. For every reader and language separately, optimize over **all** downward-closed rejection regions in (M,R), allowing even rules chosen after seeing these controls. At .01 inclusive plus one, at most 99 calibration points can be rejected. Use exact integer dynamic programming over M columns, remaining calibration budget and a nonincreasing upper limit on R (including −1). Also bound all arbitrary two-count tests by a fractional knapsack using each exact pair's control/calibration frequencies. Verify the monotone optimum by a second dynamic program with swapped axes and exhaustive small examples. Repeat with the larger calibration and NC50 samples (budget 4,999). These are optimistic finite ceilings, never new tests, and ignore the own-control requirement.
Fixed 2026-12-14 23:51:36 UTC.

### Follow-up 4 — exact effect of sharing one alphabet partition

A correct bit on just the last edited letter need not erase the history. On fresh synthetic texts count the exact fair-bit probability of A (all seven last letters keep their bit), B (the histories agree throughout the 28 continuations) and each event jointly with zero or at most one **forced** adjacent pair outside. Compare these with the unconditioned forced-pair probabilities, including the fraction of practice texts admitting any assignment. A and B give equality graphs on alphabet symbols. Contract their components, then reuse W778's matched-bigram clauses for all other cells. Count allocations exactly with component-flip multiplicities. Verify tiny exhaustives, graph probabilities and a second counting route on a subset. Aim at 20,000 texts per language shared over m, allowing 10,000 or 5,000 if a 200-text pilot projects over 15 minutes on two processes. Use a 2^26 active assignment cap per reduced problem. Bracket unresolved mass between zero and the bit-only event probability. No recovery, no table search. B ensures M=0, but random unequal histories can also coincide. The forced count is a lower bound on R. These practice probabilities supply no eye p-values.
Fixed 2026-12-14 23:52:39 UTC.

### Follow-up 5 — condition on the observed rank returns

The returns were already known. How surprising is the outside count if we grant the complete ordered 28-cell **rank** agreement pattern? Estimate its model probability and the conditional fractions R=0 and R≤1. This checks sensitivity to selection. The original process for discovering the glyph windows is unknown. Four distinct placement masks (D.SD, D9.SD, U0, U1), six laws, skipping the impossible two-bit U1. No glyph conditioning, edit-interior rank conditioning, target fitting or choice of a new rejection threshold.

Use fresh practice packets with importance sampling. Enumerate abstract edit bit differences per pair to group them by unequal-history masks on the returns. Propose only masks that cover every required mismatch, favoring fewer accidental matches. Every possible mask must have positive proposal probability. Enforce equal histories by joining their bit components, draw one bit per component, charge the exact prior mass of those joins, and retain only the proposed unequal-history mask. At shared clocks account for interactions of both pairs under injection. Draw constrained ranks sequentially, charging the fraction of still available choices at each constraint, or its equivalent by merging equality inputs. Divide by the proposal probability. Check the law against small exhaustive examples, the unconditioned large simulations where resolvable, physical replay and direct counting. Use 20 independent batches per cell. Aim at 500,000 proposals per cell, reducing to 250,000 or 100,000 for a projected cost over 20 minutes on two processes from a 5,000-per-cell pilot. Report effective sample sizes and between-batch uncertainty, treat conditional estimates with effective size below 500 or fewer than 20 positive contributing draws as unresolved. Retain no texts, bit assignments, ranks or keys from this experiment.
Fixed 2026-12-14 23:56:28 UTC.

### Follow-up 6 — can a designer's fixed partition rescue these specific patterns?

Challenge the fair-bit assumption on practice texts only. In each language mark the 18 most frequent symbols of the whole normalized book (alphabet order breaks ties). Fix their bits arbitrarily up to global complement. Allow every other symbol's bit to adapt to each practice text. Bound, uniformly over these 2^17 choices, how often a fixed split can give R≤1 and agree on every copied rank except possibly E4/E5 c25,38,39. This envelope covers both SD and U0 masks. Also bound the specific U1 mask separately. These positions were chosen retrospectively, so the estimate cannot serve as a discovery test.

For each eligible bigram require that at most one such pair has forced-equal inputs. Count U, the number of distinct clocks at which at least one required copied agreement has different histories. For each of 20,000 fresh texts per language and m find all projected splits admitting that forced-pair limit with U=0, and with U≤1. For the latter, allow one clock to drop from the agreement graph at a time, retaining both panel constraints at other clocks. A feasible projection may use a different assignment of the other bits at each text. Count each projection only once per text. Bound the maximum success probability over projections via simultaneous one-sided exact binomial bounds (family error .01 across two thresholds × six cells × 2^17 projections). Conditional on text and a fixed partition the chance to conceal U clocks is ≤82^(-U), since each needs at least one prescribed independent-table match. Combine the two bounds and the U≥2 remainder. For the rotating pattern separately check the minimum number of **distinct clocks** needing coincidences by independent enumeration for each pair. A bound holds for partitions chosen independently of the random tables. Check small enumeration, include all counts as possible on a capped text. Cap enumeration at 2^24 reduced component assignments per graph and 2^22 emitted candidates per text, with a 200-text pilot reducing to 10,000 or 5,000 texts per language if the projection exceeds 20 minutes on two processes. Use only counts and retain no chosen partition.
Fixed 2026-12-14 23:59:31 UTC.

### Follow-up 7 — compare to shuffles that preserve all seven glyph returns

W773 N3 stops its E4/E5 pattern at c31. W772's version leaves out the c35 and c42 agreements. Use 19,999 independent W778 exact-null shuffles with the full W771 slot constraints. Fix c0..2, all first differences, no doubles, all aligned equality and inequality patterns in E1/W1 c25–55 and the last triple c21–42, and each panel's counts. Shuffle within identical panel membership sets, reject violations internally and then across sets. Check counts, openings and ties independently. Report the two-count and timing-aware decisions on all readers plus each packet's maximum rank over all 36 cells, compared to the exposed eyes by inclusive plus-one lower ranks. Score the original two counts with the original references and the timing-aware rule with Follow-up 2's references. Report the share simultaneously flagged on all 36 ignoring power and the marginal M,R ranges. Use both comparisons descriptively with Bonferroni factor two. No post-selection discovery or change to the primary verdict.
Fixed 2026-12-15 00:01:14 UTC.

### Follow-up 8 — when the author selects replacement spans by class

The preceding simulations fix the edit process independently of the letter bits. Try the strongest direct counterexample. Generate the same base W780 N text and fair bits. Holding all other letters fixed, redraw the seven replacement spans from uniform legal book starts with the same endpoint and sibling first differences. Require either **last** (last replacement letter retains its bit) or **suffix** (last min(m,k) replacement letters match the corresponding original bits). For suffix this ensures identical histories on all 28 copied positions. This changes the source law. The decision to restrict replacements instead of conditioning a fair-bit packet *after* reading it gives different weights to the letters and contexts. If rejection sampling is slow, count all eligible starts by word frequencies. Report unsupported spans and condition the statistics on packets with all seven available.

Per language and depth use 500,000 fresh base packets shared by both variants, independent rank tables. Report M,R,K distributions, Z and the flags of both earlier tests descriptively. For the suffix policy only D.SD can have the measured ranks because M must be zero. Count exact 47-position **glyph equality** patterns (all 19 edits differ, 28 copies agree) under this reader, also the share with R≤1 and K≤56 conditional on the pattern. Include the same D.SD counts for last. Verify endpoint checks and rank laws, independent physical SD on 100 per cell and the frequencies of slow-case candidate pools. Retain the original batch X₄ as the reader-law control, since no encoder changes. No change to the primary verdict or claim of decoding.
Fixed 2026-12-15 00:05:50 UTC.

### Follow-up 9 — what would remain if tables were arbitrary?

Keep the original W780 N practice texts and fair bits. Relax independence of rank tables completely, even allowing tables chosen after the practice text is known. How often could common injections realize the same equality and inequality pattern over all 47 compared positions, with at most the observed number R of outside pairs? Report also K no larger than observed. Count exact feasibility, using no literal eye ranks. At each clock join identical inputs and required rank matches. Reject if a required mismatch collapses or a history would give two different letters one rank. Otherwise give each component a different rank. This simultaneously minimizes K and R because every other solution retains all these matches. At most nine ranks are used, so each history extends to an injection. Compare with the floor from identical inputs alone. Replay 100 cases per cell with a graph route and physical practice tables where feasible. This gives a ceiling. Fixed tables may attain less.

### Follow-up 10 — can intermittently ignoring history hide the edits?

On the same new practice packets test the continuum between the independent-table and memory-zero controls. At each clock independently with probability p ignore history, using one injection of letters, otherwise use W794 tables. The same choice holds for every panel at that clock. Draw an independent uniform ordering of all clocks. Any fixed p disables an initial segment (also covers a uniform subset of any fixed size). For each practice packet count whether **any** segment gives one of the observed 47-position comparison masks and R no greater than observed on that reader. Take the union over segments and readers within each language-depth law. Also count the wider event M≤2 and R≤1 over any segment for the nonrotating readers, to reduce dependence on exact mask placement. For this wider event use the monotone forced-pair floor at the first qualifying segment as a conservative upper bound. Verify the count implementation by direct scans on a subset. This gives a bound for every common dropout rate at once. It does not cover schedules designed for specific clocks.

Use 2,000,000 fresh cases per language-depth law shared between Follow-ups 9 and 10. Simultaneous one-sided .99 binomial bounds for the two Follow-up 10 events in six cells (factor 12). Use two processes, one per language. Reduce to 1,000,000 or 500,000 if a 5,000-case pilot per cell projects over 18 minutes on two processes. Use the same descriptive controls already reported for the two endpoint laws. These are structural diagnostics only.
Fixed 2026-12-15 00:09:25 UTC.

### Follow-up 11 — separate glyph selection from class-aware editing on SD

Follow-up 5 granted a **rank** mask. Follow-up 8 instead measured the exact 47-position **glyph** pattern on class-aware practice edits. Complete that comparison with the original independent source on SD. The SD law has the same output equalities on either consistently used starting deck. Estimate the probability of the exact 47 glyph comparisons, then the conditional probability of (a) no copied rank mismatches, (b) just E4/E5 c25 and 38 mismatches, (c) each together with its reader's R limit. Also report conditional R≤1 regardless of rank placement and K≤56 together with (a) and R≤1. Only select on equality positions. Use the same practice-text generator and history proposal as Follow-up 5 with no required unequal histories. On the first cell of each run, the predecessor may differ. Force the rank giving the other panel's emitted glyph when it is available, charging its exact probability as in Follow-up 5. Subsequent copied cells require equal ranks. Check all edit glyph inequalities, injection constraints and independent physical reads. Use D.SD as the direct comparison for Follow-up 8, since suffix forces M=0.

Aim for 3,000,000 proposals per law, 20 batches, reducing to 2,000,000 or 1,000,000 if a 10,000-per-cell pilot projects more than 14 minutes on two processes. Check a short window by direct unweighted sampling as well. Use the same low-effective-size and contribution cautions as Follow-up 5. This is the final planned sensitivity check. It changes no statistic in the fixed comparison and does not recreate the original discovery process.
Fixed 2026-12-15 00:12:41 UTC.

**Follow-up 10 replay fixed before rerunning.** The positive counts are small, so replay all original clock-order seeds. Instead of the third-largest switch on the copy side, find the second earliest forced bigram from the outside and count remaining copied mismatches just before it. This must reproduce the wider bound. For exact placement, inspect every still-possible prefix using ordered state changes, independently recompute the pair count and replay qualifying rank streams physically. Recompute the arbitrary-table minima by assigning common labels to merged input groups in reverse order. No new test or sample.
Fixed 2026-12-15 00:20:07 UTC.

**Follow-up 11 precision check.** The broad glyph proposal has fewer than 20 contributors to the D9 mask in the completed two- and three-bit cells. Keep those estimates marked unresolved. For this same event use a separate 3,000,000 proposals per law concentrated on unequal histories at E4/E5 c25 and c38. Use the complete D9 rank mask for the history proposal and check it after forcing the raw glyph comparisons. This has support for every draw contributing to the D9 numerator. Divide by the independent original estimate of the full glyph-pattern probability. Report numerator effective size, contributors, batch SE accounting for both estimates and the original low-count cautions. No replacement of the earlier decisions.
Fixed 2026-12-15 00:23:49 UTC.

**Follow-up 11 independent bound.** The broad D9 joint tail has zero contributors. Before inspecting the focused estimates, check a ceiling that needs no samples from that joint tail. Condition on all within-clock rank equality patterns. For a required pair of different ranks to yield equal SD glyphs, count the admissible ordered distinct ranks for every pair of previous positions. Verify the count by exhaustive deletion from 83 slots. Bound both D9 numerators by the corresponding rank-only masses from Follow-up 5 times the product of the two maximum fractions at c25 and c38. Divide by the broad G mass and give sampling error for each resulting ceiling estimate. The inequality is exact under uniform independent tables. The estimated right side is a sensitivity check, with no change to the low-count rule.
Fixed 2026-12-15 00:32:45 UTC.

**Follow-up 8 independent replay.** Since the strongest change in the interpretation comes from choosing replacements by class, repeat the four-bit suffix counterexample by a separate implementation. Freeze 100,000 fresh texts per language, direct W780 generation, scalar uniform excerpt rejection, direct exhaustive starts after 2,048 failed tries on a span, original sequential table draws and physical D SD output on all cases. Compute G from actual output equality and check R by direct loops on every G match. Compare G, R≤1 given G, and R≤1 with K≤56 given G against the original estimates. Flag any discrepancy over five pooled standard errors in these six checks for investigation. This only tests the simulation, with no new decision about the eyes.
Fixed 2026-12-15 00:37:22 UTC.

## What was run

Reproduce from the root with `sh scripts/work/W794/reproduce.sh`. The available system Python lacked NumPy. I put the existing `~/eyeloop/venv/bin` on PATH (Python 3.12.15, NumPy 2.5.4, SciPy 1.18.1). All paths below are under [scripts/work/W794](../../scripts/work/W794/) or [results/work/W794](../../results/work/W794/). Seeds are slash-separated strings starting 794 with distinct stage, language, depth and purpose labels as applicable. NumPy streams use the first 128 bits drawn from the corresponding Python Random. Elapsed seconds below are per script or per language. Some runs overlapped on two processes.

| Stage | Scripts and scale | Seconds |
|---|---|---:|
| Fixed | base.py, simulate.py, 122,994 practice packets including own checks | 36.6 simulation |
| Controls and decision | controls.py, forks.py, decide.py controls then target, verify.py | 12.6, 16.3, 0.47 + 0.07, 0.95 |
| 1 | placement.py, 12,805 distinct mask/depth/pair checks | 3.3 |
| 2–3 | fresh.py, 4,229,994 new packets, large_controls.py, large_decide.py, ceiling.py | 163/163, 23.8, 23.4, 0.88 |
| 4 | partition.py, 10,000 texts per language after 200 each for cost | 505/96 |
| 5 | condition.py, 11 million proposals, check_condition.py | 284/275, 2.6 |
| 6 | designer.py and recheck.py, 40,000 texts over 3 depths | 29/29, 30/28 |
| 7 | matched.py, 19,999 accepted draws | 13.8 |
| 8 | aware.py, 3 million texts × 2 edit policies | 245/244 |
| 8 replay | replay_aware.py, 200,000 fresh four-bit texts | 37/34 |
| 9–10 | forget.py, 12 million packets | 436/465 |
| 10 replay | replay_forget.py, same 12 million packets | 429/440 |
| 11 | visible.py, 18 million proposals and 600,000 short-window checks | 305/309 plus 47 |
| 11 precision | focus.py, 18 million proposals and sd_bound.py, 6,889 slot pairs | 299/301 plus <1 |

**Final checks.** `audit.py` took 2.1–2.6 seconds. It regenerated the first 100 training packets per cell, filled 325,404 partial tables with full injections and replayed all 600 packets with W772. It also checked the stored decision counts, larger ranks, retention totals, replay summaries and weighted estimates. `tables.py` compares 12 six-row tables to the results. This caught and corrected transcription errors in the draft. [audit.json](../../results/work/W794/audit.json) records the table counts. [manifest.json](../../results/work/W794/manifest.json) lists byte lengths and SHA-256 values for the sources and 54 local files under generated/work_W794. The 57 compact result files total 465,881 bytes. The largest is 142,005 bytes.

**Implementation and exposure.** The opening, shuffle and input checks are in [inputs.json](../../results/work/W794/inputs.json). The W780 plan used an empty list of shifted links with no other component changes. W773's existing header check also read its public atlas. No shifted ties entered the test. W772 supplies the eligibility mask. W778 supplies the packed histories, physical encoder, inverse reader and direct counts. Selected definitions are loaded without older jobs' file setup. The first import of a same-named helper accidentally ran W772's older published c3 glyph diagnostic. Its attempted write to the missing scripts/work/out directory failed, leaving no file. It produced no W794 score. I then explicitly selected W773's NC50 function. A second name collision loading W721 controls stopped at import before scoring. The fresh sampler's first equality assertion caught an unused c0 padding value. It was corrected before the larger run. The ceiling toy tests caught a finite negative sentinel being treated as an affordable path. The corrected sentinel is below minus all control weight. No target-dependent change to the original rule.

## Results

### Fixed comparison

All 1,036 glyphs agreed, including the dealt tail 50,80,36,76,63,34,27,77,33. Across the 1,027 body positions there are 3,514 outside comparisons and 3,478 eligible neighboring pairs. A rank is the position of a glyph in the reader’s list of 82 choices. M counts disagreements across the 28 assumed copies. R counts runs of two matches outside, counting overlaps. K below counts individual outside matches and is descriptive. All 19 edited positions have different ranks on every reader.

| Reader | M out of 28 | Copied positions with different ranks | R | Adjacent start | K |
|---|---:|---|---:|---|---:|
| D SD | 0 | none | 1 | W2/W3 c12 | 56 |
| D9 SD | 2 | E4/E5 c25,38 | 0 | — | 51 |
| D or D9 U0 | 1 | E4/E5 c39 | 1 | E4/W4 c65 | 69 |
| D U1 | 9 | E1/W1 c29,37 and E4/E5 c25,29,35,38–40,42 | 0 | — | 46 |
| D9 U1 | 9 | same as D U1 | 0 | — | 40 |

The two U0 traces have identical equality masks. After a common first read the tails contain the same set of cards, with a common permutation relating their slots. Swapping the chosen card with the top preserves the relation. Rotation can break it. On SD a shared glyph also makes the next deletion identical. In practice packets the six reader laws need only one set of rank tables, since physical readback is exact. Starting the same NC50 key on another B and reading through that B merely renames all cards, so the NC50 counts agree between D and D9 for each reader type.

NC50 serves as a different rule that a useful test should distinguish. It reshuffles a common 83-card deck after each read. Each letter has a 50% chance of also making its own fixed two-card exchange. All nine panels share the letter rules.

**Each eye entry below is a numerator over 10,000.** The flag threshold is 100. Four reader columns cover all six readers. Own and NC50 columns count flags out of 500. The same own count applies to every reader. The last column gives the number of last-letter bits retained out of 69,993 edit ends in the calibration sample and the number of packets retaining all seven out of 9,999.

| Law | Training median M,R | D SD | D9 SD | U0 | U1 | Own | NC50 SD/U0/U1 | Ends / all seven |
|---|---|---:|---:|---:|---:|---:|---|---|
| EN2 | 7,14 | 1 | 1 | 1 | 9 | 5 | 98/190/394 | 34,721 / 103 |
| EN3 | 11,8 | 1 | 1 | 1 | 45 | 3 | 77/105/17 | 35,057 / 100 |
| EN4 | 14,5 | 1 | 1 | 1 | 79 | 9 | 174/133/0 | 34,899 / 92 |
| FI2 | 7,10 | 2 | 2 | 2 | 6 | 7 | 62/149/286 | 34,785 / 113 |
| FI3 | 11,6 | 1 | 1 | 1 | 82 | 4 | 56/86/1 | 34,956 / 114 |
| FI4 | 14,3 | 1 | 1 | 1 | 142 | 4 | 125/94/0 | 35,220 / 110 |

34/36 raw flags. **Zero of 36 had the required NC50 power.** The fixed comparison rejects no depth. A concrete example is FI4 U1. Among the 10,000 training packets 876 had M≤9, 727 had R=0. The product threshold was 636,852 out of 100 million. Of 9,999 fresh packets, 141 were at or below it, including 47 in that joint rectangle. Counting only the rectangle would have given the wrong decision. The independent replays agree in [verified.json](../../results/work/W794/verified.json). [eyes.json](../../results/work/W794/eyes.json) gives coordinates, marginal counts, rectangles and decisions.

There were 106,385 panel redraws, zero packet restarts. In each language the 500 accepted NC50 texts also supplied the separate memory-zero controls. The latter always give M=0 and all 500 flag on all laws. Their R medians were 35 and 30. A small product can come from just one margin. NC50's initial slot zero occurred at draw 197 in EN and 244,251,378 in FI (zero based). These invalidate every reader, independently checked on both starting decks. No replacements were needed for the rank laws. NC50 used W773's half-active fixed swaps and shared gather. The first 100 per language and deck were also replayed by scattering cards into their new positions.

The W773 N3 draws had a forbidden initial read at index 13 for D9 and 75 for D, leaving 98/99 per reader. W772 N3 had 99/99 valid. Neither the eight bijections nor the eight deck-head pairs lost a reader. Values below follow D SD/U0/U1, D9 SD/U0/U1 order. Labels and heads give the counts for SD/U0/U1 on either deck. All are raw flags.

| Law | W773 N3 | W772 N3 | Labels | Heads |
|---|---|---|---|---|
| EN2 | 95/90/91, 94/90/91 | 99/97/92, 99/97/92 | 8/8/8 | 8/8/7 |
| EN3 | 82/63/12, 83/63/12 | 99/85/28, 99/85/32 | 8/8/5 | 8/8/4 |
| EN4 | 87/46/1, 90/47/0 | 99/80/6, 99/80/7 | 8/8/5 | 8/8/4 |
| FI2 | 86/81/72, 87/81/66 | 99/91/69, 97/91/68 | 8/8/8 | 8/8/7 |
| FI3 | 78/42/1, 73/43/0 | 99/77/6, 96/77/7 | 8/8/5 | 8/8/4 |
| FI4 | 82/29/0, 75/30/0 | 99/74/0, 98/74/0 | 8/8/0 | 8/8/0 |

[simulation.json](../../results/work/W794/simulation.json) has retention per edit, [alternate.json](../../results/work/W794/alternate.json) has alternate counts, and [control_decisions.json](../../results/work/W794/control_decisions.json) has the sparse joint distributions. Training and calibration each had 100 physical packet replays per law per reader, plus all 500 own and 500 memory-zero per language. Independent substring checks used both forward and reverse partial injection tables. The direct CSV replay uses a tail deque on the machines.

### Isolated edits

X₄ counts how far after the first change the next four identical glyphs begin. These are medians followed in parentheses by the number returning by four out of 2,000, in k=1,2,3,4 order. Both decks agree. Every U1 median is censored beyond 40, so its column gives only counts. [forks.json](../../results/work/W794/forks.json) includes the censor counts.

| Law | SD | U0 | U1 |
|---|---|---|---|
| EN2 | 2 (1994), 4 (1639), 5 (879), 6 (355) | 3 (1711), 4 (1493), 5 (733), 6 (351) | 14,26,16,6 |
| EN3 | 4 (1655), 5 (857), 6 (428), 7 (169) | 4 (1576), 5 (753), 6 (371), 7 (158) | 15,15,9,3 |
| EN4 | 2 (1040), 6 (535), 7 (269), 8 (80) | 4 (1005), 6 (457), 7 (215), 8 (77) | 4,12,8,5 |
| FI2 | 2.5 (1995), 4 (1655), 5 (823), 6 (352) | 3 (1741), 4 (1448), 5 (701), 6 (320) | 6,17,16,8 |
| FI3 | 2 (1668), 5 (836), 6 (419), 7 (197) | 4 (1612), 5 (791), 6 (351), 7 (176) | 6,10,7,7 |
| FI4 | 2 (1053), 6 (501), 7 (275), 8 (79) | 4 (1006), 6 (430), 7 (207), 8 (81) | 4,10,3,2 |

### Follow-ups 1–3 — timing and power

**A direct contradiction at c40.** On either U1 deck, E4/E5 c40 ranks differ. Under the copy assumption c38,39,40 have identical letters across the two panels. At depth two both the history and current letter at c40 must match. This rules out that reader/depth combination even if the bits and injections are chosen deliberately. It does not rule out the other readers.

In the recursion a bit difference at the current letter enters memory only after emission. The state is the number of trailing equal bits saturated at m. Different bits require different letters. In a common history the letter equality must equal the rank equality. In different histories an equal rank costs one. The second implementation tries all 256 and 2,048 bit-difference subsets separately, ruling out subsets with an inconsistent same-history comparison. All own packets passed, their minimum costs never exceeded the simulated coincidences, and changing the rank comparison at c37+m made every own packet fail there. [placement.json](../../results/work/W794/placement.json) gives first failures on controls.

| m | Minimum Z on D SD / D9 SD / U0 / U1 | NC50 impossible EN, SD/U0/U1 | NC50 impossible FI |
|---|---|---|---|
| 2 | 0 / 0 / 1 / impossible | 448/499/500 | 456/498/499 |
| 3 | 0 / 1 / 1 / 2 | 412/495/498 | 427/488/490 |
| 4 | 0 / 1 / 2 / 2 | 393/489/495 | 395/480/486 |

For example, the isolated U0 mismatch at c39 requires different histories there. With the same c38 letter, those histories must already have differed at c38, where the ranks agreed. Counting just one mismatch discards that cost.

The independent sampler splices excerpt prefixes by hand, reproducing 1,000 W780 packets per language with identical seeds and redraws. For table draws it rejects a whole clock on a clash between first occurrences within a history, then assigns repeated inputs their first rank. Conditional on acceptance every legal set of distinct assignments has equal weight. The 100-packet substring and physical checks repeated in each sample. All 76,245 distinct timing checks agreed. Another 52 EN and 66 FI NC50 packets had forbidden first cards and were replaced.

The next table gives eye numerators over 500,000, in **D SD / D9 SD / U0 / U1** order. An X marks a contradiction. Last two columns are flags under the three-count rule. See [precision.json](../../results/work/W794/precision.json) for all control rates, first 500, plus-one training sensitivity and conditional 95% binomial intervals.

| Law | Two counts | Including Z | Own / 5,000 | NC50 SD/U0/U1 out of 5,000 |
|---|---|---|---:|---|
| EN2 | 1/3/3/108 | 3/10/3/X | 57 | 4800/4997/5000 |
| EN3 | 1/3/5/1895 | 26/9/13/48 | 51 | 4863/4997/4991 |
| EN4 | 2/5/7/3697 | 36/19/2/189 | 37 | 4927/4999/4972 |
| FI2 | 2/3/9/674 | 15/35/11/X | 57 | 4732/4993/4999 |
| FI3 | 2/3/7/5147 | 46/11/24/120 | 44 | 4847/4997/4986 |
| FI4 | 3/10/11/6585 | 54/18/4/329 | 49 | 4931/4998/4959 |

With more draws alone FI3 U1 crosses to the other side of .01 and even the best NC50 detection is 3,914/5,000. With timing included every cell flags with power, both with and without training smoothing. The largest finite rank is .000658 (conditional 95% interval .000587–.000731). First 500 own flags are 2–7, NC50 459–500. This strengthens the case against **this exact random law**, with the caveat that the extra statistic was prompted by these data.

**Why retuning only the original counts cannot fix the comparison on these draws.** For a monotone rule, at each M choose the largest R that still triggers rejection, or none. The height cannot increase with M. The recursion keeps the greatest control weight at each height and residual budget, with cumulative maxima over legal previous heights. Reverse traversal with M and R interchanged gave identical values. For arbitrary regions, allocating the calibration budget by decreasing control-to-calibration ratio and allowing a fractional last cell is optimistic. Zero-cost cells always count. The following are the best monotone counts and arbitrary upper bounds on **SD alone**, enough to prevent the required intersection.

| Law | Monotone /500 | Arbitrary ≤ /500 | Monotone /5,000 | Arbitrary ≤ /5,000 |
|---|---:|---:|---:|---:|
| EN2 | 117 | 168 | 1,159 | 1,370 |
| EN3 | 109 | 133 | 830 | 882 |
| EN4 | 201 | 252 | 1,725 | 1,849 |
| FI2 | 79 | 112 | 803 | 996 |
| FI3 | 72 | 114 | 728 | 761 |
| FI4 | 161 | 223 | 1,718 | 1,843 |

The ceilings let the rule see the comparison packets. They describe the finite histograms, with no population guarantee. Both recursions passed 250 tiny enumerations. Full [ceiling.json](../../results/work/W794/ceiling.json).

### Follow-up 4 — sharing one alphabet partition

Among 59,994 calibration packets 209,638/419,958 last-letter comparisons retained their bit. The counts for E1/W1 c28,36 were 30,009 and 29,876. For E4/E5 c24,28,34,37,41 the counts were 30,098, 29,783, 29,996, 29,879 and 29,997. All seven retained it in 632 packets. A graph with one edge for each ending explains why independence can fail. If a graph of required equalities on A symbols has d connected components including isolated letters, exactly 2^d of the 2^A assignments satisfy it. Cycles can make some of the seven constraints redundant.

For each matched bigram outside, a forced pair requires the preceding bits to agree at its first clock. Its first letter then shifts in identically. Thus each eligible bigram gives a conjunction of equality edges. Keep duplicates. Contract each required graph, fix one bit per remaining connected component for symmetry, count assignments satisfying at most one conjunction, then restore free flips. The largest active dimension was 25. No cap. The check used 576 exhaustive toys and separate parity branching on 20 texts per language across all nine combinations.

Here F counts forced adjacent pairs. A is the last-bit event, B the complete history event, and each probability averages **exact** per-text bit counts over 10,000 fresh texts. A alone averaged 1.0918% EN and 1.0815% FI. The last column counts texts admitting even one partition with B and F≤1.

| Law | P(F≤1) | P(A and F≤1) | P(B) | P(B and F≤1) | Texts /10,000 |
|---|---:|---:|---:|---:|---:|
| EN2 | .001917 | .0000130 | .0009964 | .000000560 | 186 |
| EN3 | .03318 | .0002218 | .0002364 | .000000937 | 508 |
| EN4 | .17875 | .0012449 | .0000977 | .000000952 | 847 |
| FI2 | .006663 | .0000411 | .0010795 | .000001694 | 333 |
| FI3 | .08372 | .0005366 | .0003019 | .000001886 | 572 |
| FI4 | .30024 | .0020713 | .0001424 | .000001576 | 627 |

Longer memory reduces forced outside pairs while making B rarer. The resulting probabilities reach about one or two per million **for this particular mechanism**. Random table coincidences can hide other differences and raise R. See [English](../../results/work/W794/partition_EN.json) and [Finnish](../../results/work/W794/partition_FI.json) for F=0 and sampling errors.

### Follow-up 5 — granting the complete rank-return pattern

Group all edit-bit difference vectors by the induced unequal-history mask on each pair. Reject masks missing a required rank mismatch. For f vectors inducing a mask with z required coincidences, use a 95/5 mixture of normalized weights f/82^z and f/9^z, separately per pair. Fix the bit parities common to all vectors of the proposed mask. Each independent parity costs 1/2, a conflict costs zero. Draw remaining component bits uniformly, reject a failure to reproduce the mask and divide the mass by both proposal probabilities. These disjoint proposals include every possible contributing assignment.

Query panels 0,1,6,8 first. Where equality is required and a fresh rank must equal a particular available rank, assign it with weight 1/(82−number already used for this history). A repeated query is deterministic. A blocked rank or failed inequality has weight zero. This also handles two constraints at one clock sharing a table. Weighted sums estimate mask probabilities. Ratios estimate outside probabilities conditional on those masks. [EN](../../results/work/W794/condition_EN.json) and [FI](../../results/work/W794/condition_FI.json) include 20 batches and their standard errors.

Entries give **mask probability / conditional probability of R as low as observed**. D SD and U0 allow one pair, D9 SD and U1 require zero. Each estimate uses 500,000 proposals. The m=2 U1 mask has no support.

| Law | D SD | D9 SD | U0 | U1 |
|---|---|---|---|---|
| EN2 | .001051 / .000327 | .000396 / .000095 | 1.25e−5 / .000565 | impossible |
| EN3 | .000245 / .00235 | 6.29e−7 / .00170 | 1.25e−6 / .00543 | 2.83e−8 / .00476 |
| EN4 | .0000988 / .00726 | 3.89e−7 / .0135 | 1.10e−8 / .0208 | 7.83e−9 / .0389 |
| FI2 | .001143 / .00107 | .000390 / .000402 | 1.25e−5 / .00213 | impossible |
| FI3 | .000312 / .00503 | 6.30e−7 / .00496 | 1.35e−6 / .0115 | 2.87e−8 / .0152 |
| FI4 | .000148 / .00838 | 4.01e−7 / .0212 | 1.31e−8 / .0301 | 7.67e−9 / .0701 |

For FI4 U1 the return pattern itself is exceptionally uncommon in this law. With the pattern granted, zero outside pairs occurs about 7.0% of the time (batch SE .0011). These conditional checks cannot be used as unconditional p-values. Effective sizes exceeded 13,900, with at least 23 positive contributions for the displayed tails. Independent small checks include 480 parity systems and 36 four-rank comparisons with exact masses. The largest absolute sampling error was .0054. All eight patterns with at least 20 expected unweighted hits in the large study agreed to within 2.34 combined standard errors. See [verify_condition.json](../../results/work/W794/verify_condition.json).

### Follow-up 6 — fixed class choices

This bound covers even deliberate splits fixed independently of the practice texts and random injections. Keep the 18 most frequent symbols fixed up to complement and let all others change per text. With R≤1 required, let q₀ and q₁ bound the probabilities that this relaxation allows at most one forced outside pair and U≤0 or U≤1, respectively. U counts clocks needing a copied-rank agreement despite different histories. Ignore E4/E5 c25,38,39, thereby covering all nonrotating patterns. All required equal-history edges except those at the permitted omitted clock must hold. Project feasible assignments onto the 17 free common bits. Count each projection once even when many omissions work.

A fixed assignment on a text needs prescribed accidental equalities at U distinct clocks. Each costs at most 1/82 independently across clocks. Thus an upper bound on the joint event is (1−1/82)q₀ + (1/82−1/82²)q₁ + 1/82². This separates the no-coincidence, one-coincidence and remaining cases and needs no independence of comparisons within one clock. Exact binomial bounds with error .01/(12 × 131,072) per projection and cell cover the entire calculation simultaneously at 99% confidence over the practice draws.

| Law | Largest projected counts U=0, U≤1 out of 20,000 | Joint upper bound |
|---|---|---:|
| EN2 | 5,12 | .001731 |
| EN3 | 6,17 | .001838 |
| EN4 | 8,21 | .002036 |
| FI2 | 6,16 | .001837 |
| FI3 | 5,16 | .001735 |
| FI4 | 6,21 | .001842 |

The rotating mask is impossible at depth two. At depths three and four it requires coincidences at two distinct clocks, hence probability at most 1/82² for that **particular** pattern. The required clocks can depend on the fixed text and bits, so first condition on both. The numerical bounds are useful for prediction under this source. The chosen return windows and exceptions preclude a new significance claim on the eyes.

All 540 small exhaustive checks passed. There were no caps. [designer_EN.json](../../results/work/W794/designer_EN.json) and [designer_FI.json](../../results/work/W794/designer_FI.json) give the projection histograms. An independent calculation replayed every text through W780. It joined only the equalities required at multiple clocks, then counted U and forced adjacent pairs directly on the remaining assignments. All histograms and maxima agreed.

### Follow-up 7 — specificity to the eyes

The matched shuffles retain the actual returns and panel frequencies. There were 896 slots, 15 exchangeable groups and 112 between-group constraints. Uniform permutations within groups, conditional on internal inequalities, give each admissible ordering equal mass. Repeated glyphs have the same multiplicity in every ordering. Rejecting a whole draw on remaining inequalities therefore samples the joint conditional law. The toy check gave 12 arrangements and 96 accepted permutations. Of 76,800 assembled packets 20,079 passed, and the first 19,999 were scored.

| Comparison | Eye maximum | Shuffles at or below it | Adjusted lower rank | All 36 flags ignoring power |
|---|---:|---:|---:|---:|
| Fixed | .0142 | 642 | .0643 | 248 |
| With timing | .000658 | 10,093 | 1 | 18,836 |

The median M counts were 2,5,13 on SD,U0,U1 for both decks. The median R was zero throughout. See [matched.json](../../results/work/W794/matched.json) for ranges. The timing rule rejects most shuffled panels retaining these windows as well. This is a source/model discrepancy with little specificity to the particular printed labels.

### Follow-up 8 — editing to preserve the classes

A shared last bit can still leave different earlier bits in memory. In the **last** policy, M=0 occurred in 24,206/2,658/562 EN and 23,486/2,562/612 FI packets at depths 2/3/4. The full 47-position SD glyph pattern occurred in 946/79/21 EN and 1,013/101/21 FI. Across those raw matches, none also had R≤1 and K≤56.

Preserving the **suffix** makes M=0 certain. It selects a different distribution of texts and bits from conditioning on successful returns. Below, the last two columns count subsets of the raw matches. The full glyph pattern requires every edited position to differ and every copied position to agree.

| Law | R≤1 overall | Full SD glyph pattern | Also R≤1 | Also R≤1 and K≤56 |
|---|---:|---:|---:|---:|
| EN2 | 614 | 20,078 | 24 | 1 |
| EN3 | 11,347 | 16,923 | 390 | 63 |
| EN4 | 65,396 | 12,831 | 1,687 | 848 |
| FI2 | 2,070 | 20,188 | 85 | 0 |
| FI3 | 28,900 | 17,280 | 1,002 | 181 |
| FI4 | 109,396 | 13,132 | 2,923 | 1,628 |

Denominators are 500,000 except FI2 with 499,999. One FI2 practice case had no eligible one-letter c41 replacement in either policy. It was omitted after exact frequency checking. No search cap. The original two- and three-count rules flag **every** accepted suffix packet because M=0 is so rare under their training law. Those flags cannot test a source that explicitly chooses matching suffixes. At depth four the conditional R≤1 shares are 13.15% EN and 22.26% FI. This is a counterexample to extending a negative across edit policies, without evidence for such an author choice. The six `aware_*.json` files include all histograms, medians, fallback counts and flags.

**Independent replay of the four-bit suffix result.** On 100,000 new texts per language, direct draws from book positions used exhaustive fallback on 22 EN and 19 FI spans. Every span had support. I encoded every panel using precomputed physical deletion lists. The full visible pattern held on 2,628 EN and 2,580 FI packets. Of those, 340 EN (12.94%) and 578 FI (22.40%) had R≤1. Adding K≤56 left 187 and 331. Direct counts on all 5,208 matching packets agreed, and all six comparisons to the first experiment were within 1.13 pooled standard errors. See [EN](../../results/work/W794/replay_aware_EN.json) and [FI](../../results/work/W794/replay_aware_FI.json).

### Follow-ups 9–10 — arbitrary tables and occasional memory removal

All 47 compared positions have rank differences at the edits and rank equalities or differences at the copies. All required equalities join **the same current letter**. Therefore any new component still contains only one letter. A required inequality within such a component is impossible. Otherwise separate ranks for separate components attain the minimum outside matches jointly, with room to extend every partial injection. A second implementation checked the graph one clock at a time on 100 cases per cell and encoded the legal practice witnesses on physical decks. No component assignments on the actual messages were sought.

The first four numerical columns count packets permitting the entire 47-position pattern and at most the observed R under arbitrary tables. The last two columns concern intermittent memory removal with random tables. All counts are **out of 2,000,000 per row**.

| Law | D SD | D9 SD | U0 | U1 | Any rate and reader, exact pattern | Wider bound M≤2, R≤1 |
|---|---:|---:|---:|---:|---:|---:|
| EN2 | 2,968 | 271 | 1,527 | 0 | 4 | 160 |
| EN3 | 52,913 | 8,769 | 40,614 | 1,165 | 2 | 502 |
| EN4 | 292,345 | 92,190 | 224,543 | 17,573 | 9 | 645 |
| FI2 | 10,944 | 1,080 | 5,683 | 0 | 19 | 606 |
| FI3 | 134,617 | 24,668 | 103,074 | 3,202 | 23 | 1,362 |
| FI4 | 487,884 | 166,170 | 373,935 | 31,489 | 15 | 1,492 |

The ceiling is substantial at depth four. Even requiring K≤56 leaves 291,899 EN and 487,282 FI on D SD. This is existence on separate practice cases. It gives no common table explaining the eyes.

For intermittent memory, each comparison's equality holds on an interval of prefix lengths in the random clock order. Intersect the two intervals for each adjacent pair. Summing interval starts and ends gives the exact R at every prefix. Intersect the required comparisons to get the allowed prefixes and check their minimum R. For the wider bound, M decreases when clocks lose memory. The forced-pair count can only increase. Test its value at the first prefix making M≤2, when all but two copied mismatches have switched. This can only overcount successes. Direct scans of all 137 prefix lengths agreed on the checked practice examples.

The six `forget_*.json` files include all minima, reader-specific counts, first 100 graph checks and simultaneous upper limits. Across the six laws the largest upper limit for the union of exact patterns is .0000212, and .000809 for the wider count bound. These are 99% simultaneous practice bounds over the 12 reported events. The order argument covers any fixed probability or a uniform subset of any given size. A rule specifically switching off memory in the edited windows would need separate treatment.

The independent replay reproduced the exact minima and both intermittent counts over all 12 million draws. It found 72 qualifying packets across the six laws, with 91 reader successes after counting aliases separately. All 91 passed physical readback. The second-earliest outside-pair calculation reproduced all 4,767 cases allowed by the wider bound. See [EN replay](../../results/work/W794/replay_EN.json) and [FI replay](../../results/work/W794/replay_FI.json).

### Follow-up 11 — granting the visible returns

Let G denote all 47 observed same-clock **glyph comparisons** in the two edited pairs. On SD a glyph in deck position z requires rank z minus one if the preceding position is less than z, otherwise z. If z is the preceding position, the draw is impossible. Sequentially require the first panel's glyph on a copied cell of the second, charging the probability of this particular second rank, with the same repeated-input checks as in Follow-up 5. The first copied rank is allowed to differ. Check the visible differences at every edited position. Unweighted and weighted estimates for c25–32 and c21–27 jointly agreed within 1.36 standard errors in all six 100,000-draw checks. The full estimates used 3 million proposals each, with effective sizes from 34,557 to 55,180.

The columns after P(G) are conditional on G. The last column also requires M=0 and R≤1. A dash means insufficient contributing draws. The six `visible_*.json` study files retain all batch totals, contributions and sampling errors.

| Law | P(G) | M=0 | R≤1 | M=0 and R≤1 | Also K≤56 |
|---|---:|---:|---:|---:|---:|
| EN2 | .00004269 | .9734 | .000252 | .000248 | — |
| EN3 | .00000918 | .9791 | .00238 | .00223 | .000101 |
| EN4 | .00000344 | .9869 | .00711 | .00689 | .00158 |
| FI2 | .00004651 | .9747 | .00180 | .00103 | — |
| FI3 | .00001164 | .9820 | .00474 | .00452 | .000439 |
| FI4 | .00000518 | .9907 | .00705 | .00681 | .00167 |

The two-bit tails have greater uncertainty, for example FI2 R≤1 has SE .00067. Once we grant the complete glyph pattern, D's zero rank mismatches are routine. The scarcity of outside pairs still matters. For four-bit memory, granting G gives the D SD combination in about 0.69% EN and 0.68% FI (SE about .04 percentage points each). The analogous fractions under bit-preserving suffix selection are 13.15% and 22.26%. Both calculations use the same seven edit lengths. The difference is whether replacements were selected with knowledge of the classes.

**D9 precision results.** Let J mean that just E4/E5 c25 and c38 have different ranks among the 28 copies. Let T mean J with R=0. Both columns of probabilities condition on G. The broad proposals had only 10, 2, 0 contributors to J for English and 10, 3, 1 for Finnish, none to T. The table uses 3 million further proposals per row targeted at J. Each size column lists contributing draws / effective size, rounded. Dashes mark a failed precision requirement. The ± values give one standard error over 20 batches and include the uncertainty of the separate G estimate.

| Law | J size | P(J given G) | T size | P(T given G) | J ceiling estimate | T ceiling estimate |
|---|---:|---:|---:|---:|---:|---:|
| EN2 | 15,380/723 | 1.48e-05 ± 5.86e-07 | 4/3 | — | 0.00138 ± 5.76e-06 | 1.32e-07 ± 2.85e-08 |
| EN3 | 9,329/2,638 | 9.63e-08 ± 1.94e-09 | 20/7 | — | 1.02e-05 ± 6.45e-08 | 1.73e-08 ± 1.13e-09 |
| EN4 | 7,829/867 | 1.49e-07 ± 5.13e-09 | 113/42 | — | 1.68e-05 ± 1.48e-07 | 2.27e-07 ± 1.44e-08 |
| FI2 | 14,589/2,670 | 1.3e-05 ± 2.83e-07 | 4/4 | — | 0.00125 ± 7.35e-06 | 5.01e-07 ± 8.04e-08 |
| FI3 | 7,468/945 | 7.87e-08 ± 2.25e-09 | 41/17 | — | 8.05e-06 ± 5.79e-08 | 3.99e-08 ± 2.42e-09 |
| FI4 | 6,131/353 | — | 155/77 | — | 1.15e-05 ± 7.2e-08 | 2.45e-07 ± 6.83e-09 |

**Why a ceiling is available.** Fix the practice text, letter bits and the pattern of which ranks coincide at every clock. This fixes J and R. Each clock still allows a separate uniform permutation of all 82 rank names. Conditional on the past, a required unequal pair is therefore uniform over 82 × 81 ordered pairs. Suppose the previous glyphs occupy slots a and b. Deleting those slots makes the ranks of a shared current glyph unequal only when its slot lies strictly between a and b. There are max(0, |a−b|−1) such glyphs, at most 81. Physical deletion confirmed this for all 6,889 ordered choices of previous slots. The chance is at most 1/82 per clock. We may ignore all other glyph conditions and apply the bound first at c25, then at c38 regardless of the intervening glyphs. Thus for either H = J or T,

P(H given G) ≤ P(H) / (82² P(G)).

The last two columns estimate the right side from Follow-ups 5 and 11. The formula is an upper bound. Its numerical estimates carry sampling uncertainty and are neither confidence limits nor discovery probabilities. The rare joint events remain possible. See [EN](../../results/work/W794/focus_EN.json), [FI](../../results/work/W794/focus_FI.json) and [slot counts](../../results/work/W794/sd_bound.json).

## Limits

* The fixed comparison has inadequate power against NC50 at every depth. Its low ranks cannot reject a depth under W794's rule. The c40 contradiction is exact for two-bit U1 only if all three E4/E5 letters c38–40 really are copies.
* The timing score uses exposed positions. It also flags 18,836 of 19,999 matched shuffles across all 36 comparisons. Neither the score nor any of the later conditional estimates accounts for how these particular windows were first noticed. The control families and six readers are dependent.
* The practice law assumes the W780 edits on English or Finnish Kalevala excerpts, a fixed fair bit per symbol and independent uniform tables. Changing how replacements are chosen changes the result substantially. Deliberate suffix preservation shows a possibility without establishing that any author used it. Correlated tables and other edit boundaries remain open.
* The D9 joint tail with no outside pairs remains unresolved in all six cells. So does the FI4 estimate of J alone. Further precision there cannot fix the primary power shortfall. After checking timing, table freedom, selection, editing and the independent replays, the useful remaining question calls for a separately specified source of edits.
* This was a structural screen. No letter assignment or key was fitted to the eyes, and there were no literal plaintext panels to read. No recovery gate was run.

## Next

Test a source that changes whole words or inflections without consulting the bit classes. Freeze the eligible replacements and their frequencies on separate practice passages, then measure how often they preserve the seven visible returns and the outside counts together. Allow about 60 minutes including a coverage check for the one-letter edits.

WORK_SUMMARY id=W794 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=57
