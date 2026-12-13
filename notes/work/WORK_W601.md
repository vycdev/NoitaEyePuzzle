# W601 — Find a sequence of instructions in the printed signs (Codex worker, GPT-6, 2026-12-13 04:18:46–05:05:59 UTC)

## Result

Neither printed command fits any contiguous payload window under the specified letter rule. Two repeated-letter checks suffice to reject each one.
No placement among 20,552 can predict four ending positions, even if all other cells may be erased.
Only after allowing skips inside words does a sequence fit. It uses 28 cells spread over at least 130 on E3.
That freedom also admits many rearranged signs. The fit supplies no readable text or reliable evidence for an instruction.

## Test as fixed before running

Use Batch 29 E, C, N. GATHER_2265 F2265-9 and CHECK_2265 support the seven spellings, including REFRESHIMG. They do not establish completeness or an instruction order. CHECK_2266 I2266-18 motivates fixed roles. Targeted searches of notes/IDEAS.md and data/research-map.json for REFRESHIMG, BRING THE TREASURE HERE, CONVERGE THE EDGES, treasure, teleport, mimic and crib found no identical test. W586 tested a location list, W596 a continuation about the gods. Reuse W596 screen.py for physical reconciliation, NFC/flag and equality utilities.

Read only data/derived/messages.json and trigrams.csv for E, via scripts/corpus.py and a separate triangle reconstruction. Use ascending body ranks after dropping raw index 0, keep head 66 at body 0 and search starts from 1 through the last fitting start in each of E1 W1 E2 W2 E3 W3 E4 W4 E5. No crossing panels. All coordinates below are zero-based body cells.

Take A = BRING THE TREASURE HERE / SEEK THE END, B = TELEPORT / CONVERGE THE EDGES, C = YOUR REWARD / NOT A MIMIC. Test ABC and ARBC with R = REFRESHIMG. Strip internal spaces. Join clauses with nothing or one common nonletter # consistently. NFC uppercase, alternate even copies in each contiguous identical-letter run to dedicated letter-specific variants after joining (lower case in receipts). All 32 combinations count. Equal tokens iff equal ranks over the entire span. Learn through the last join. Record how often the last clause extends these exact training hits, including repeated fresh letters and all inequalities. Count predicted letter positions by membership in the training token set before any ending is read, excluding separators. Count placements with every clause internally valid but joint conflicts separately. Compare every other clause permutation including literal reversals with its own last clause withheld, diagnostic only.

Use first-occurrence codes and independent pair constraints. Plant 24 positives including first/last starts and 24 errors that preserve each clause's internal pattern but break a shared letter. Check all 32 patterns additionally. Print all hits and first contradiction on the longest matching prefix, breaking ties in enumeration order. Repeat the full primary scan in 999 N (uniform independent per-panel payload shuffles rejecting doubles including head join) and 999 within-word controls (one independent shuffle per distinct word reused throughout a replicate, rebuild flags). Use Batch 29 SHA256 W601|arm|replicate big-endian, Python random, arms plant/N/text, indices from 1, words in A,B,C,R first-appearance order, panels in E order.

Zero full hits excludes these exact placements. SIGNAL requires a full hit with at least four predicted final letters and total full hits strictly above both 999-control maxima, plus inclusive plus-one upper tails passing Holm .05 for both controls. Other hits give compatibility only. Report insertion strata separately without selecting between them. Errors or incomplete tests leave affected claims UNKNOWN. No fitted recovery, named completion, gate or plaintext claim.

### Follow-up 1 — Independent replay and null support

After the primary zero, reconstruct wording, flags, panels, all training and full coordinates, longest failures, internal consistency and all cross-only failures without importing the main script. Replay controls via a different scan. Test necessary multiset capacity for every panel and wording. In decreasing multiplicity order each token needs its own rank with sufficient count. For every failure record a threshold where too few distinct ranks exist. For every success try to exhibit a count-preserving no-double rearrangement containing the span at payload start, retaining the head (existence only, leave unsolved cases UNKNOWN). Verify by direct count and equality tests. Record which individual clauses ever match anywhere, and capacity of training without its last clause. This separates failure by count from failure by order. No additional statistical test.

### Follow-up 2 — Is the ending predictable even if training is damaged?

Keep the ending exact. For each ending hit with enough room, allow arbitrary training positions to be unreadable, even all joins. Count an ending position as predictable if its own rank occurs at any occurrence of its token in training. This is the exact maximum simultaneous prediction under masking, since those pairs inherit an injection from the ending. First use the original 32 contiguous layouts. Then allow arbitrary unscored gaps of independent nonnegative lengths between clauses on the same panel, using the 16 stripped patterns. Keep clause interiors as printed. Scan every ordered nonoverlapping placement. For each ending report the maximum and a witness. Independently compute the maximum by a dynamic program over reachable sets of ending positions. Verify recovery of the available bound positions on implanted patterns with and without gaps. Zero placements predicting four rules out even this relaxed reading. Any survivors give only compatibility, with no change to the primary verdict.

### Follow-up 3 — Stress test the 28 gapped extensions

Only E3 at 113 produced four-position extensions after permitting gaps and masking. For all such placements preserve the entire ending and the four-position minimum. Compute the fewest masked training cells by keeping every training pair consistent with an ending token and optimizing the remaining independent token/rank pairs by maximum weight bipartite matching. Report all Eye survivors, witnessed masks, dependence on REFRESHIMG and distinct bound types. Verify the optimum independently by maximum independent set in the position conflict graph. In each of 999 N and 999 text replicates reuse the original seeds and enumerate the full 16 stripped gapped patterns. Flags refer to the stripped template before any gaps or masking. Compare total four-or-better extensions and minimum number of masks (infinity for no survivor), separately reporting incidence anywhere and maximum prediction. Use inclusive plus-one tails and Holm over four comparisons (two main diagnostics × two controls), descriptive only after selecting the relaxation. This cannot promote a near miss. Require full retrieval on exact gapped implants and agreement against direct enumeration on a control subset.

### Follow-up 4 — Exhaust the text control support

The 999 text replicates all failed. Test whether any permutation from that control law could work at any original coordinate. This is a feasibility question about the controls. It does not change the stated null or claim. For each distinct letter consider its occupancy mask in the placement. Its positions must be the union of one rank class (odd run positions) and at most one other (even run positions), with exactly its printed count per word and the same offsets in repeated words. Require correct run parity. Include # as fixed. Count starts admitting E alone, all letters separately, then a disjoint cover simultaneously. Test training too, allowing the last join in training. In the zero case seek an independently verified small obstruction using direct enumeration of positions for only E or a few letters. Verify the decision on synthetic shuffled examples including cross-word doubles and on tiny exhaustive words. No inferred named key or continuation.

### Follow-up 5 — Could arbitrary padding or word breaks rescue the template?

Keep all letters but now allow an arbitrary increasing subsequence of one payload. Require the number of skipped cells at a seam to be positive if treating it as a word break that changes flags. Only THE END, THE EDGES and YOUR REWARD can change their equal-letter runs there. Try all subsets of applicable breaks. Other gaps are arbitrary ignored cells with flags fixed, covering absent, shared or unrelated separators and even padding inside words. Use both original clause sequences and all eight wording combinations. First impose only the equality of individual repeated token types, then pairs and larger sets. Respect room for all intervening and outside positions. For a minimal decisive subset try dropping rank inequalities too. If all repeated types still fit, test all remaining singleton positions under C. Check full training separately with room reserved for the ending. Report minimal obstructions or verified embeddings per panel and variant. Verify decisive constraints by independent search and test small exhaustive examples and full padded positives. No selection or significance claim.

### Follow-up 6 — How much freedom does the one padded survivor require?

Only SEEK THE END / TELEPORT / YOUR REWARD on E3 survives arbitrary padding. Its first witness is scattered across 133 cells. Measure the shortest possible span, and separately the smallest achievable largest inter-letter gap. Count variant × panel pairs admitting any full placement with at least four bound ending positions. Compare all three statistics over the full padded menu to 999 N and 999 text replicates. Include a third stress control N24 fixing the first 24 body positions (same rejection sampler over the remaining payload, preserving the join), because this witness starts in a shared opening. For shuffled wording recompute applicable word-break alternatives (all subsets where runs cross a word boundary), use the same flags and mandatory spaces as Follow-up 5 and assess actual training-bound counts. Count one per distinct token sequence and mandatory break pattern per panel and original stripped wording choice. No occurrence counts over alternative embeddings. Use inclusive plus-one tails and Holm .05 over nine comparisons. None can turn this retrospective freedom into a primary hit. Exercise exact optimization versus exhaustive short examples and gapped plants, and independently verify the Eye bounds. Budget 1,200 seconds for native control search, with incomplete draws UNKNOWN.

### Follow-up 7 — What is forced in the padded E3 compatibility?

Enumerate every increasing embedding of the sole surviving 28-letter pattern on E3, grouping first by placements of repeated types. Report the exact count or verified bounds, the set of possible body positions for each source slot, how many distinct tuples actually supply the five predicted ending positions, and how many exclude the common first 24 cells. Minimize the number of skipped runs and word-interior interruptions separately. Verify with a second route, and explicitly check witnesses. Count structural embeddings only, with no named completion and no inference from the number of ways of placing singletons. This is a description of the existing padded survivor. Stop at 600 seconds of enumeration and report only certified bounds if unfinished.

### Follow-up 8 — Training-only choice versus hindsight

A full padded fit can select a successful training alignment using the ending. Determine the earliest training completion for each of the 21 surviving padded training cases (hold the same minimum room open). For the only full case, test if any embedding at that first completion extends. Then count the training ambiguity without inspecting later glyphs at the successful cutoff. All complete E3 hits have TELEPORT ending at body 49. Among all legal E3 embeddings of the exact 18-letter prefix ending there count distinct predicted rank tuples (O,R,E,R,D in order), and how many such tuples can extend to the printed ending later. Compare counts of training embeddings as well as tuples. Cross-check the repeated-letter backbone and the projected continuation by independent enumeration. Do not retain rank-to-letter tables. A hit selected with the ending remains retrospective.

### Follow-up 9 — Is this particular reward necessary?

Keep the printed training text. Exhaust the end-word control support by independent permutations inside YOUR and REWARD (24 × 360), or NOT, A and MIMIC (6 × 1 × 30), preserving word order and rebuilding flags and optional breaks. Use every eligible padded layout and panel for the corresponding ending, with ≥4 positions bound. Record the number of ending spellings that can extend, those matching the original E3 training variant on E3, and those fitting within the best actual span or largest gap. Compare the printed ending with the full finite list, counting permutations uniformly by distinct spelling (identical multiplicity). Cross-check by testing all compatible repeated-type patterns for the observed E3 prefix or a reproducible subset by a second solver. No new significance claim, cap at 1,200 native seconds. No interpretation of synthetic anagrams as plaintext.

### Follow-up 10 — Does the suffix add information conditional on training?

The earliest feasible exact training completion anywhere in the padded menu is E3 at 49. Use this cutoff and all training embeddings reaching it, selected without the suffix. This leaves SEEK THE END / TELEPORT with two YOUR REWARD flag choices (the alternative NOT A MIMIC predicts fewer than four). Freeze their union. For each of 9,999 N49 suffix shuffles, preserve all panels through body 49 and shuffle remaining positions independently in E order with the same no-double rejection at the join and SHA256 scheme. Later training cannot enter this earliest-completion comparison. Test the number of distinct training predictions that can be extended (count each five-position tuple once across both flag choices) and number of successful training placements, plus report how often any extension exists. Check matched rank pairs, fresh-rank exclusions and compulsory break between identical Rs in the unflagged case. Replay by independent suffix enumeration on a subset. Use inclusive plus-one tails and Holm over two comparisons, purely conditional and retrospective. This addresses choice of training binding after seeing the ending. It cannot change the primary outcome.

### Follow-up 11 — Replay the small padded tails and restore the order comparison

Independently regenerate all 2,997 padded controls, reconstruct flags and breaks by a different route, and verify for each packet the hit count and existence of span ≤130 or largest gap ≤15. Use a second solver with multiplicity bounds, fixed type order and direct position tests. In the actual padded search also run every permutation of the selected signs, withholding the last as in the original diagnostic. Compute training and full variant × panel incidence (reserve room for the entire ending), and separate those with ≥4 predicted letters. A reversed ordering could be constrained differently, so use the same stated criteria without selecting an order for significance. No new p-values. Budget 1,200 native seconds. Treat any discrepancies as unresolved until checked.

### Follow-up 12 — Can C detect the sequence under the actual count restrictions?

The original 32 positive injections test the matcher without preserving histograms. Repeat on each of the 38 count-feasible layout × panel pairs, using the constructive arrangements of Follow-up 1. Require the complete original menu and C decision with 999 N and 999 text replicates on every packet. Keep the same replicate streams as in the main run. Separate recovery of the planted coordinate, the ≥4-letter eligibility requirement and significance, and record unintended alternatives. Also corrupt a shared ending token only, keeping each clause valid and the panel histogram, head and no-double constraint. Verify cross-only rejection. This is a finite sensitivity check of C, with no inference about recovery or prevalence. No gate.

### Follow-up 13 — A direct check of interchangeability

The only surviving padded instruction has fixed SEEK THE END and YOUR REWARD roles. Test the stronger interpretation that two distinct panels carry those same flanks under a shared binding while the middle changes. On the second panel ignore the entire middle, allowing any length including zero, and retain arbitrary padding. First check necessary subsequences of physical ranks fixed by all E3 embeddings in the common flanks. Find a shortest subset of those slots whose rank sequence is absent on every other panel. Also check the command and ending separately. If a necessary filter survives, use the four E3 repeated-position backbones and their flexible singleton domains to check common flank feasibility. Shared printed letters require identical ranks. Never infer a name for an unobserved rank. Verify any rejection by a separate direct occurrence check and test on exact duplicated flanks with different middles. This deliberately stronger condition is diagnostic. The original claim did not require a second occurrence.

### Follow-up 14 — How specific are the command and destination in the survivor?

Hold two roles fixed at a time in the padded SEEK THE END / TELEPORT / YOUR REWARD survivor. Exhaust all 432 within-word permutations of the command, and separately all 10,080 distinct TELEPORT permutations. Compare to the 8,640 ending variants already scanned. Restrict to this triple, scan all panels and eligible flag choices with ≥4 predicted letters. Record any, E3, span ≤130 and max gap ≤15 incidences per distinct spelling, with no ranking as a signal. Verify a reproducible subset of positives and negatives by the independent solver. This tests each role's order contribution to the sole padded fit, not the primary C menu.

### Follow-up 15 — Do four letter links survive even if the ending is also damaged?

Go back to the original contiguous layouts. A necessary condition for predicting a held-out position under arbitrary erasures anywhere is that the same token and same rank occur together somewhere in training. Count such positions without requiring the links to be mutually consistent, then compute the exact maximum simultaneous links by considering all subsets of the final 9–10 cells. This removes even the requirement of an intact ending from Follow-up 2. Also test the two one-way relaxations, requiring only equal ranks to imply equal tokens (allow multiple glyphs per token) or only equal tokens to imply equal ranks (allow collisions). For the former count final ranks previously used in training for their token. For the latter count the token predictions. Keep the four-position threshold. Check via independent set intersections and pairwise constraints, verify plants with three and four links, and compare the four-or-more counts on both complete 999-control menus for the three relaxations (masking, multiple glyphs and collisions). No post hoc upgrade. A zero under unconstrained links bounds every consistent subset.

### Follow-up 16 — Preserve all suffix repetitions in the conditional check

The conditional count of individual extending placements passes Holm narrowly, although the less redundant distinct predictions do not. Test whether it also survives suffix relabeling that preserves the entire internal equality pattern. Keep every observed multiplicity by permuting ranks only within equal suffix-count groups. As a stricter control stratify additionally by each rank's count in that panel's first 50 body cells. Reject a doubled cutoff join. These are uniform shuffles within the indicated groups, in sorted group and rank order, panels in E order, arms S49 and J49, 9,999 replicates each. Keep the 84 training predictions and all tied placements as in Follow-up 10. Compare both counts under both controls, plus-one inclusive tails and Holm across four. Check exchangeability support of the crucial repeated ranks, including whether these controls freeze the answer mechanically. This is diagnostic only.

### Follow-up 17 — Minimal local certificate

For a compact check of the original negative, take each of the two commands alone, allow every payload start anywhere with no reserved room, and use only the repeated-letter equalities, ignoring all inequalities. Enumerate subsets in increasing size and find the smallest number of pair comparisons giving zero surviving starts. If equality alone cannot reject, add inequality checks and state their role. Verify the decisive pairs by direct rank lag intersections on the CSV, plus each proper subset. This explains the zero independently of fitting, nulls or the choice of later clauses.

### Follow-up 18 — Joint spelling specificity of the padded survivor

The one-role permutation rates need not be independent. For the sole padded triple, test the full product of 432 commands, 10,080 destinations and 8,640 rewards, with within-word permutations, ≥4 predicted letters and the same optional breaks. Count a spelling once if any panel and permitted break choice works. Reduce exactly by swapping singletons within the same word (S/K, L/P, Y/U, W/A), then by necessary prefix tests. In particular unflagged E must recur in REWARD at relative position 4 or later in the ending. D and R need later copies as well. Check the original spelling, selected one-role totals and a subset against direct padded enumeration. Budget 1,200 native seconds. If the full product cannot be resolved, report rigorous bounds from completed and unresolved prefixes. This is an exact conditional text-control check on a retrospectively selected triple. It does not replace the original full-menu test.

## What was run

From the repository root, run `sh scripts/work/W601/run.sh` to rebuild and reproduce all results. Run `python3 -B scripts/work/W601/audit.py` for the receipt checks alone. Use the existing system Python 3 standard library and C++17 at -O3. All native helpers, including the two extracted headers, go under generated/work_W601/. W596 distance.cpp supplies the weighted matching implementation. Reproduction requires no additional data. Results below and all JSON filenames refer to results/work/W601/. Times are elapsed seconds reported by the successful runs, approximately, with some overlap. No more than two CPU-heavy processes ran together.

| Scripts in scripts/work/W601/ | Scope | Seconds |
|---|---|---:|
| signs, replay | All starts and orders, injections, controls, count support | 40.5 + 29.3 |
| ending, gaps | Masked training, arbitrary clause gaps and controls | 2.2 + 23.8 |
| textsupport, verify_support | Full permutation support of the primary text control | 42.0 + 5.0 |
| padding | All letter subsequences, training and full certificates | 30.7 |
| compact | Exact span and gap thresholds, three control ensembles | 72.5 |
| census, check_census | All E3 paths by dynamic programming and direct count | 33.5 + 4.4 |
| train, predict | Earliest fits and frozen training predictions | 1.1 + 2.3 |
| rewards | Exhaustive conditional endings | 89.0 |
| conditional | 9,999 suffix randomizations | 27.3 |
| second | Independent padding solver and alternative orders | 52.5 |
| power | Count-preserving plants and controls | 340.5 |
| flanks, roles | Shared binding and spelling specificity | 0.6 + 238.4 |
| links | One-way restrictions and arbitrary erasures | 19.9 |
| strata, local | Suffix repetitions and short command proofs | 25.0 + 0.2 |
| joint_run 0 108, joint_run 108 216, joint_check | Conditional within-word product and checks | 146.3 and 302.3 in parallel, then 5.4 |

The initial static-order searches, a slow Python endpoint replay and a suffix replay were stopped and replaced with complete runs using dynamic domain order or tighter position bounds. I isolated the W596 module import after a name collision in a check. A repeat of the primary run and replay reproduced all four receipts (42.6 + 30.9 seconds). Compiler wrapper cache attempts outside the workspace were denied. The final build invokes the toolchain directly on this host. All task outputs are local. All declared cells finished. No binaries or intermediate partitions are needed in version control.

## Results

### Original C decision

| Order | Layouts | Starts | Training fits | Full fits | Local fits with a cross-clause conflict |
|---|---:|---:|---:|---:|---:|
| ABC | 16 | 11,032 | 0 | 0 | 0 |
| ARBC | 16 | 9,520 | 0 | 0 | 0 |
| CBA (diagnostic) | 16 | 11,032 | 0 | 0 | 0 |
| CBRA (diagnostic) | 16 | 9,520 | 0 | 0 | 0 |
| All other nonprimary orders together | 416 | 253,568 | 0 | 0 | 0 |

All 30 orders have undefined extension rates because each has zero training fits. No hit coordinates exist. Even checking each clause separately at its required place gave zero simultaneous local fits. The primary total was 20,552 starts, of which 19,002 had a potential four-letter prediction. Only SEEK THE END / TELEPORT / NOT A MIMIC without REFRESHIMG falls short (N,O,T). The other 30 patterns predict 4–9 positions.

The longest initial agreement lasted nine letters in E1 starting at body 36, for BRING THE TREASURE HERE. Relative offsets 1 and 9 both require R. Body 37 has rank 21 and body 45 has rank 13. For SEEK THE END the best was seven letters at W1 start 52. The flagged Es at relative 2 and 7 have ranks 43 and 1. These are pattern prefixes, with no decoded text. Both control ensembles also gave zero training and full fits in every draw. Each inclusive tail is 1.000.

All 32 positives and 32 isolated cross-clause errors passed both checks, covering all layouts. In the corrupted examples the final clause on its own still fits, and all training cells agree. A token shared with training receives a different unused rank throughout the ending. The two independent scans agreed on every coordinate, longest miss and control total. In primary.json and orders.json a suffix after the order names the zero-based A, B, C choices and whether # was used, in that order. controls.json records training then full counts in ABC and ARBC order, first N then text.

### Why the exact screen fails

**Follow-ups 1 and 4.** For ABC, 44/144 panel and layout pairs had enough copies for training and 34/144 for the full text. ARBC had 8/144 and 4/144. In each rejected full pair at least one required multiplicity exceeded the maximum available. In every surviving pair a legal rearrangement existed. support.json records certificates as [multiplicity, types needed, ranks available]. No inference of order is needed for these failures.

Only YOUR REWARD passed alone (YOURrEWARD, with the second R in the double flagged). Its nine starts are W1 50,80 · E2 53,88 · W2 29,41 · E3 32,113 · E5 19. Each of the other six signs failed even alone. Thus the literal command itself blocks a continuation test.

The text control cannot produce a hit on these panels. Even if every word is permuted, all Es must occupy one rank class plus at most one class for even copies, with the required E counts inside every word. No training or full placement passes that test. The independent replay picked E positions inside the words and propagated run parity instead of choosing classes. Checks covered 192 tiny cases and 128 shuffled implants, 62 with cross-word doubles. See text_support.json. This explains the tied zero without implying anything unusual about the actual word order.

### Letting training fail while keeping the ending exact

**Follow-ups 2 and 3.** Of 108 contiguous placements with an exact final clause, 95 predicted no positions, nine predicted one and four predicted two. The latter four only reuse the same R twice. Even deleting all other training constraints cannot yield four. With arbitrary gaps between signs, 56 ending and layout combinations gave 508,983 placements. The counts for 0 through 4 predictable positions were 423,715 / 50,228 / 31,019 / 3,993 / 28. No placement predicted more. Enumeration and a backward program tracking which subsets can still be placed agreed. All 48 test layouts with and without gaps attained their planted prediction capacity. The native search agreed on eight small control packets and 16 additional padded plants.

All 28 four-position cases have YOUR REWARD at E3 113 and require REFRESHIMG and CONVERGE THE EDGES. They predict R,E,R,D at relative 3,5,8,9. BRING contributes 20 cases and SEEK eight. Keeping the full ending forces every training occurrence sharing its token or rank either to agree or to be masked. On the other cells a maximum weight matching counts the largest mutually consistent subset. A separate conflict-graph calculation confirmed losses of 21/23/31/32 training cells in 6/2/10/10 cases. See ending.json and gaps.json for exact coordinates and kept-cell masks.

Any such extension occurred in 660/999 N and 541/999 text controls. At least 28 occurred in 359 and 262 draws, and a loss of 21 or better occurred in 543 and 458. The four inclusive tails are .360, .263, .544 and .459, all Holm-adjusted to 1. This relaxation fails even as a specificity check.

### Short proofs, damaged endings and sensitivity

**Follow-up 17.** Two comparisons per command suffice even before reserving room for any continuation. These minimal certificates use command-relative offsets. local.json gives a witness for each proper subset. The counts agree by physical and CSV routes.

| Command | All starts | First equality alone | Second alone | Both |
|---|---:|---|---|---:|
| BRINGTHETREASUREHERE | 847 | R at 1 and 9, 11 starts | R at 1 and 14, 19 starts | 0 |
| SEeKTHEeND | 937 | E at 1 and 6, 11 starts | e at 2 and 7, 11 starts | 0 |

**Follow-up 15.** Even if the ending can also lose letters, the necessary count of aligned token and rank links never reaches four. Just seven placements reach three and only five of those can keep all three links at once. Allowing multiple ranks per token leaves five complete windows whose ranks consistently identify tokens, but four of those predict only one position and one predicts none. Allowing rank collisions while enforcing one rank per token leaves zero. Four mutually consistent links after masking occur in 75 N and 148 text packets out of 999, unrestricted links in 165 and 350. Neither one-way rule had four in any packet. All Eye upper tails are 1. See links.json. A test fixture initially reused ranks that the ending already contained. Allocating fresh ranks corrected it and both implementations accepted the four-link case and rejected the three-link case at threshold.

**Follow-up 12.** Among all 38 count-feasible implants, all 38 had exactly one hit at the intended coordinate. Every control count was zero on all 38 menus (38 × 999 draws of each kind). All 38 corrupted versions failed only jointly and still trained. The four-letter rule admits just 20/38 true implants. The 18 genuine but ineligible ones are the two join variants of SEEK / TELEPORT / NOT A MIMIC on all nine panels. This is a sensitivity limit of the prescribed rule. See power.json.

### Padded exception and controls

**Follow-ups 5–7 and 11.** Compare all 54 word-break and wording variants on nine panels. Breaks only need separate treatment when the neighboring letters are identical. In padding.json, equal means the indicated token repeats alone cannot be placed, without even testing rank inequalities. One repeated type rules out 462 of the 486 full placements, two types another 21, three and four one each. Of 21 training fits one extends. Omitting the two variants with fewer than four predictions leaves 14 training fits in 468 panel cases, still one extension. For every other permutation combined, 336 training fits in 8,208 cases produced zero extensions. See second.json for each order. Full positive and negative checks included 960 tiny exhaustive cases, 54 padded plants, 500 independently optimized small examples and 52 eligible implants.

The exception is **SEEK THE END / TELEPORT / YOUR REWARD** on E3, with flagged doubles and no required breaks. One shortest subsequence uses

```
4 5 6 7 8 9 16 27 28 31 | 33 35 36 40 41 42 43 49 | 50 52 53 66 67 77 78 79 110 133
```

This is a coordinate witness for an imposed pattern. A second enumeration checked all 71,013,482 embeddings, confirming just four arrangements of repeated positions. Independent minima are a span of 130, a largest gap of 15 skipped cells, 12 runs of skipped cells and eight interruptions inside words. Every path uses the shared opening. census.json records the position set for each slot and the four possible coordinate tuples for predictions.

| Padded control (999 each) | ≥1 eligible panel case | Span ≤130 | Largest gap ≤15 |
|---|---:|---:|---:|
| N | 17 | 16 | 13 |
| Within-word permutations | 4 | 4 | 2 |
| N24 | 29 | 26 | 19 |

Each packet searched the full eligible menu, 52 patterns for glyph controls and 15–108 after reshuffling words. The independent solver reproduced the counts and threshold decisions for the actual input and all 2,997 controls. Holm-adjusted tails in table order are .085/.085/.084, .040/.040/.027 and .085/.085/.085. Only the text comparisons pass. compact.json uses indices 1–999, 1001–1999 and 2001–2999 respectively. A result of 999 in a distance field means no compatible subsequence.

### How much did the training really predict?

**Follow-ups 8, 10 and 16.** E3 at 49 is the earliest completion across the padded training menu. The repeated positions of the 18-letter prefix are fixed at that cutoff, yet its 33,560 placements allow 84 distinct predictions for O,R,E,R,D. Only three of the 84 work, accounting for 144, 144 and 372 training placements. Forward enumeration and an independent projection from full paths agree. Thus it is possible to choose 660 successful training paths retrospectively. The prefix alone supplies no rule for choosing one of them.

| Suffix control after body 49 (9,999 each) | Any extension | At least 3 predictions | At least 660 paths |
|---|---:|---:|---:|
| N49, shuffled order | 2,363 | 512 | 221 |
| S49, preserve all suffix equality patterns | 3,393 | 847 | 266 |
| J49, also preserve prefix frequencies | 8,076 | 3,488 | 1,161 |

For N49 the adjusted tails are .0513 for predictions and .0444 for paths. The placement count gives many votes to the same prediction. For S49 and J49 the four adjusted tails are .2544/.1068 and .3489/.2544. S49 has rank groups of sizes 2,4,17,32. J49 fixes four singleton groups but still has eight groups of size 2–17. Neither control fixes success. A reverse suffix checker verified sampled packets. These conditional comparisons follow discovery of the scattered fit. The small path tail does not persist when repeated glyph positions are preserved. See training.json, conditional.json and strata.json.

**Follow-up 13.** Every E3 fit fixes command offsets 1 and 6 and ending offset 5 at body 5,16,77 respectively. These three cells have rank 2. Other panels have only 1,2,1,0,1,2,2,2 copies in natural order excluding E3. Thus no other panel can carry the same command and ending under that binding, even with an unconstrained destination. No two fixed slots alone suffice for this rejection. The necessary rank subsequences agreed in both directions. All 24 duplicated-flank controls with replacement middles pass. See flanks.json.

### How much did word order matter?

**Follow-ups 9 and 14.** Keeping the printed training text and varying the ending, only YOUR REWARD variants with the E3 training pattern ever fit. No rearrangement of NOT A MIMIC works in the eligible padded menu. Two solvers also agreed on all 25,240 distinct equality and spacing patterns from changing one role at a time in the successful triple. Counts below are by spelling, with each word permuted internally and every other role fixed. Every successful spelling has an E3 hit.

| Role changed within its words | Spellings | Any eligible hit | Span ≤130 | Largest gap ≤15 |
|---|---:|---:|---:|---:|
| SEEK THE END | 432 | 16 | 12 | 16 |
| TELEPORT | 10,080 | 294 | 294 | 272 |
| YOUR REWARD | 8,640 | 960 | 792 | 336 |

See rewards.json and roles.json. Their four-bit keys mean any hit, E3 hit, span criterion and gap criterion, in order. A single hit need not satisfy both distance criteria at once.

**Follow-up 18.** Exactly 131,546,784 of 37,623,398,400 within-word spelling combinations (0.34964%) fit this triple somewhere under the padded rule. This is a conditional fraction for the selected triple. Its rarity agrees with the low shuffled-text incidence. It does not account for discovering the triple, the padding relaxation or how often shuffled glyphs admit the printed sequence.

For a reproducible count, swapping S/K, L/P, Y/U or W/A within their respective words cannot affect repetition patterns, breaks or predicted letters. Each is a pair of unique letters. This gives exactly 16 spellings per representative. Of 216 × 5,040 representative training pairs, 154,430 survive necessary conditions on at least one panel and break pattern. The filter places the repeated E and T positions, reserves room for the rest and requires later copies of E, D and R in REWARD. It allows extra possibilities for O when the destination ends in O. For a fixed tuple of ranks the earliest relaxed training finish leaves the most suffix room. Testing forced ending positions greedily there can reject an impossible suffix. Surviving cases still require a complete ordered placement with a single consistent equality partition and the four-letter threshold.

After skipping already successful spellings, the solver checked 12,529,955 final candidates and counted 8,221,674 successful representatives. The three single-role slices agree exactly with the table. The first four command groups agreed with a slower solver. A separate generic solver checked 143,067 panel and flag cases drawn from 10,000 independent within-word shuffles and 512 positive injections, without applying the joint filters. It agreed throughout, with 28 successful shuffled triples. See joint.json for command totals, starting with the zero-based command index, surviving destination count, training variants, passing variant and panel count, and successful representative triples. The last two counters accumulate separately in each half.

## Limits

The negative applies to the stated signs, order, flags, two join conventions, single-panel payload starts and two-way equality rule. The direct command certificates and the three-link ceiling settle that menu. They do not exclude other vocabulary, a different representation of repeated letters, a changing cipher or other readings of the panels.

The arbitrary-padding fit was discovered after the literal failure. There is no independent reason to discard those particular cells. Some retrospective text comparisons are small, but the result does not clear both glyph and wording controls. No decryption was selected, no readable text emerged, and there is no key fit or gate credit.

## Next

No further W601 search is warranted without an independently specified way to choose the skipped cells. The finite instructions, every clause order, arbitrary spacing, joint wording control for the survivor and a stronger shared-flank test have all been checked. Further variants would change the proposed text or cipher.

WORK_SUMMARY id=W601 verdict=NOTHING readable=no gate=none eye_data=yes minutes=47
