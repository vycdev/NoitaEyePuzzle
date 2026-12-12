# W527 — Check Finnish stem and case codes inside continuous verse (Codex worker, GPT-6, 2026-12-12 09:10:16–09:32:26 UTC)

## Result
No registered atlas leg matched a continuous Finnish Kalevala passage encoded as one stem and an optional ending per word.
Only P03 could make four forecasts. Even allowing every possible literal suffix and a different cut on every word gave no solution.
At the three remaining verse locations, the stems force cuts that give different endings where P03 needs identical ones.
The fixed rule detected 303 of 338 qualifying passage plants and none of their corrupted versions.
This closes the specified verse comparison. It leaves lemma-based codes, other texts and changes of cipher state open.

## Test as fixed before running

Use Batch 25 E, A and Finnish K only. All nine panels and the selection of A are known. Compare equality relations, never fit a decryption key or extrapolate text. Reuse W516 screen.inputs to reconcile triangle rows, CSV, body ranks and both legs of all 18 pairs. Drop raw 0 only, keep 66. Count registered leg × runo × starting word, retaining duplicate patterns and reporting distinct signatures separately. IDEAS I2260-12 and CHECK_2260 motivate this. Targeted searches for stem/suffix, case and affix codes in IDEAS and research-map found no identical scan. W309 compared fixed physical endpoints, W516 tested specific Finnish excerpts at letter level.

From PG7000 between the first runo heading and line 23194 inclusive, exclude headings, NFC uppercase and take maximal alphabetic runs (split at punctuation including apostrophes). Longest eligible SSA SSÄ STA STÄ LLA LLÄ LTA LTÄ LLE NA NÄ N leaving ≥3 letters, else uncut. Emit a stem including uncut forms in the same namespace and an optional separate tagged suffix. Enumerate every complete-word interval inside a runo filling a leg exactly, across verse lines allowed. Training is floor(2L/3) cells. Require identical equality and inequality relations on training and on the entire interval, allowing new tokens to introduce fresh signs. Forecast every remaining cell whose token occurred in training. Require ≥2 suffix and ≥2 stem forecasts, and a complete split word in the remainder with both parts forecast but the pair absent from complete training words. Score lexicographically by largest forecast count among qualified hits then number of qualified hits, empty (0,0).

For arms suffix then word, cases 0..198, random.Random seeded with big-endian SHA256(W527|arm|case), shuffle in runo order, either just tags among split slots or whole segmented words. No resegmentation. Rescan full menu for each. Require a hit and both inclusive plus-one upper tails passing Holm .05 (.025 then .05). Zero hits closes this finite criterion only. Insignificant hits or failed checks inconclusive. Replay with a second segmenter and equality implementation, independently check carriers, plant a new combination and change one forecast ending to a fresh sign. Report 83-sign inventory constraints separately.

### Follow-up 1 — Separate opportunities from mismatches

Fixed after the observed zero, before opportunity counts. For every registered pattern, enumerate possible suffix positions by assigning stem/tag roles to repeated sign classes, requiring an initial stem and no consecutive tags. Compute feasibility of the forecast rule, and count complete-word K windows satisfying the source-side rule alone per length. Plant each such window under its own equality signature, then break one bound ending. Check whether P03's required training recurrences, held recurrences and new combinations can occur in Finnish K separately. Report necessary-condition counts without additional significance claims. Independently replay the primary including nulls using previous occurrences or regex and the role check by a second route.

### Follow-up 2 — Are the fixed cuts responsible?

Before testing changes, relax longest-match to any listed eligible split or no split, independently per occurrence, retaining ≥3 letters in a cut stem. This includes every subset of the ending list and permits inconsistent decisions on identical words. Check every K start against P03, the sole opportunity. As a stronger necessary test, allow extra equalities, checking only repeated positions, for training (possibly ending inside a word) and full windows. Also check injectivity and the original forecast rule. Independently replay through word lengths and intersections of token domains. Report survivors as diagnostic only. A complete failure excludes this expanded segmentation scope under the registered forecast requirements. Also check reversing punctuation treatment by joining parts separated only by an internal apostrophe or hyphen in a second fixed source. Neither relaxation can promote a result.

### Follow-up 3 — Drop atlas boundaries and measure source coverage

Before scanning outside A, test all within-body substrings at the seven registered lengths plus missing lengths in 25..34, independently, keeping the same K rules and forecast criteria. Also index every whole body length, giving exact token-inventory minima and maxima, counts within the 83-sign ceiling, no-double counts and compatibility with the actual per-body inventories. No opening removal. Check all by an independent previous-occurrence index and compare counts. This is a deterministic necessary-condition audit only. An off-atlas match cannot promote a result. Compare training hits versus full hits and the number of source and target windows independently able to supply four forecasts. Cross-check Follow-up 1 plants by an independent train/extend test including the corruption. Check P03's projected feasible tag roles by exhaustive complete layouts. No new statistical test.

### Follow-up 4 — Power conditional on a planted opportunity

Before calculating plant tails, replace the two P03 comparison legs by the equality pattern of each of the 338 qualifying length-28 source windows in turn. Use each occurrence once, marking adjacent doubles separately. Retain the other 34 comparisons, which cannot score. Corrupt the first predicted suffix by assigning a fresh sign on both copies and test all corrupted targets too. Run the same full score and two Holm tails for every packet with the same 398 resampled books, using a shared index of all qualifying length-28 signatures in each book. Report the fraction meeting the original decision, distinct signatures, ties, losses and the fraction of unselected K windows having this opportunity. Compare to an atomic two-sign word dictionary compiled from the identical passage where each whole word always receives its observed one- or two-sign code. Equal wires imply equal decisions. This is a conditional sensitivity and identifiability check, not an estimate for independently drawn texts or an additional Eye test. Check null counts independently for all patterns that can affect a decision.

### Follow-up 5 — Distinguish stem and suffix constraints

Before the component checks, keep the same 47,773 K windows and P03. Compare binary stem/tag roles, then require exactly the equality relation of the suffix cells while allowing arbitrary stem identities, and conversely. In each relaxation, roles must agree on repeated signs and allow the same forecast criterion on the target pattern. Count both, their intersection, and the number of source windows requiring just one whole-word substitution at fixed widths. For the latter, delete both constraints on the selected word's identities but keep roles. A remaining match admits abstract fresh identities or forced repeats, with no grammatical claim. Also compute exact minimum changed words and minimum changed tokens at fixed widths over compatible layouts by enumerating the conflict graph's minimum vertex covers. Check by independent subset deletion or independent sets. No guessed words or ranking of plaintexts.

For the whole-body inventory check, count survivors of just the literal tagged N occupancy constraint (empty or exactly all positions of one sign), and all suffix classes separately from stems (each nonempty tag equals the complete occurrence set of one sign). Report separately even where a tag is absent. Check by reverse lookups. These are necessary conditions only, with no new tails.

### Follow-up 6 — Arbitrary boundaries and forecast splits

Before this extension, keep fixed segmentation but allow either edge inside a word. Audit every contiguous interval at least 25 cells long anywhere within a panel and a runo, with every nonempty proper training prefix. Index matching length-25 prefixes then extend exactly until the first contradiction or edge. Count exact pairs, maximum lengths, maximum forecasts and qualifying pairs both at the registered fraction and any cut. Require the novel pair to be wholly in the held interval, and its two earlier token occurrences inside training as before. Report the same quantities restricted to complete words. Independently replay from matching length-25 suffixes extending backward. No shorter snippets, fitted vocabulary, additional significance or lead selection.

### Follow-up 7 — Remove the suffix list entirely

Before the unrestricted test, allow any nonempty proper final substring of an alphabetic word as an optional tag, leaving even a single letter as stem. Uncut words remain possible. Permit different decisions on repeated words, keep P03, whole words and the original forecast rule. Test both punctuation readings of Follow-up 2. First enumerate every 28-cell word layout and retain those with consistent roles, forecast counts and a novel pair. Repeated stems force equal first letters, repeated tags force equal last letters. Count this relaxation and check survivors by exact string decomposition with injectivity. Replay independently by enumerating the word layouts backwards and intersecting domains for repeated signs. Plant compatible strings at admitted layouts and break a repeated initial or final. These are source consistency checks only. Failure would exclude every literal two-part suffix dictionary with these word boundaries and forecasts, including optional and inconsistent use. A survivor would show a limit of the fixed list only.

### Follow-up 8 — Minimal contradiction for unrestricted cuts

Before computing the certificate, relax even the unrestricted model. Retain the 1,096 feasible layouts, real word lengths and both source readings. Drop all inequalities. For each of the six repeated sign classes of P03, require only a nonempty intersection of token domains across its occurrences. A single word may use inconsistent cuts for its two classes in this relaxation. Count survivors over every subset of these six constraints by bitset intersection. Report the smallest subsets with zero survivors across both readings, if any. If all six still admit survivors, enforce consistent cuts jointly on just those witnesses. Verify the per-class tests via direct intersections and independently check a minimal empty set or every all-six survivor. This is a logical explanation of the registered negative, not a homophone test or a new candidate search.

### Follow-up 9 — Are all six repeated classes needed?

The independent-domain check leaves candidates, while joint cuts leave none. Before the joint ablation, test dropping each repeated class constraint separately, holding the layout menu fixed and allowing extra equalities. Check every remaining five-class intersection, plus the full set. For any ablation with a witness, validate the actual cut positions by direct token comparison. Six successful ablations would prove minimality in this relaxation by monotonicity. Otherwise continue down the subset lattice for minimal infeasible sets. Count distinct witness locations separately from layouts.

## What was run

Run from the root with `python3 -B scripts/work/W527/<name>.py`, standard library only. Receipts in [results/work/W527](../../results/work/W527/) have matching names. The main receipt pins the sources, input carriers, atlas and W516 reader. The second physical reader is W516 replay.rebuild. Neither reader writes normalized inputs. Each elapsed time below includes local computation and excludes other scripts.

| Scripts in dependency order | Scope | Elapsed seconds |
|---|---|---:|
| main, recheck | All 399 books, all 36 legs | 315.21, 336.83 |
| opportunity | Source controls, projected tag roles | 6.33 |
| optional, verify_optional | Variable cuts on both readings | 21.16, 5.93 |
| anywhere, verify_anywhere | Ten short lengths and nine body lengths | 68.00, 51.71 |
| power, verify_power | 338 paired controls and shared 398-draw menu | 286.78, 134.67 |
| components, verify_components | Role, distance and occupancy checks | 9.80, 2.87 |
| boundaries, verify_boundaries | Forward and reverse extension | 2.08, 2.20 |
| unrestricted, verify_unrestricted | Every internal cut | 18.08, 32.27 |
| certificate | 64 independent-domain subsets per reading | 24.19 |
| ablation, verify_ablation | Joint constraint subsets and witness checks | 46.94, 105.71 |

Replays used different implementations. The main scan checks a necessary repeated pair before assigning first-occurrence numbers. The recheck uses a character walk, independently cut words, a regex backreference, full equality matrices and bit counts of word boundaries. They agreed on the parsed book, window counts and zero exact matches for every draw. Both carriers and the physical triangles agreed. In the later audits, an overlong previous-distance byte array was replaced by integers for whole runos, and absent versus explicit zero counts were normalized on both sides. The unrestricted bitset initially included starts in inter-runo padding in its denominator. Requiring both endpoints real corrected the denominators without changing the 331 and 381 survivors. All reported numbers use the corrected runs.

## Results

### Registered screen

PG7000 provided 68,189 words in 50 runos, 28,003 split. All 12 ending types occur. There are 96,192 token cells. The 36 legs reduce to 12 distinct equality signatures. A match counts once per registered leg, including both sides. Each row below includes all lengths, starts and repeated registrations.

| Input | Books | Window × leg comparisons | Exact matches | Best forecasts, hits | Inclusive tail |
|---|---:|---:|---:|---:|---:|
| Original | 1 | 1,718,786 | 0 | 0, 0 | — |
| Suffix permutation | 199 | 342,038,414 | 0 | 0, 0 | 200/200 |
| Word permutation | 199 | 341,443,904 | 0 | 0, 0 | 200/200 |

There was no selected plaintext to read. The constructed control trained on two split words and four uncut stems. Crossing the endings on the two known stems gave four forecasts and one hit. Corrupting the last ending removed it.

### Why the registered statistic is so sparse

Only P03, W1 [28,56) and E2 [33,61), has four held cells already present by the training cut. The other 17 pairs each have one to three. At P03's cut of 18, cells 18, 19, 21 and 22 repeat cells 11, 2, 12 and 5 respectively. The projected tag positions on these four cells can only be {18,22}, {19,21} or {19,22}. Enumerating all complete layouts confirmed those three possibilities. Among 47,773 length-28 windows, none satisfies even the three training repeats (1,9), (2,15), (13,16). None satisfies all four held links either.

With optional use of the listed endings, 30 paths per punctuation reading satisfy the three training repeats. All have extra equalities, first at (1,3) on 20 paths. No full path preserves even just the required repetitions. Independent layout bitsets confirm the word-by-word expansion. The joined reading has 67,291 words.

### Calibration and the word-code ambiguity

Across the seven registered lengths the numbers of qualifying K windows were 246, 251, 279, 338, 383, 460 and 578 in length order. With 29, 31 and 32 included, all 3,748 qualifying windows passed as their own direct plants and all failed after a predicted ending was corrupted. This verifies the structural test before null calibration.

At length 28, 338/47,773 windows (0.71%) qualify, representing 333 patterns. Under both resampling tests, 303/338 were detected, including 297/332 without adjacent doubles. Zero corrupted cases were called. The whole-word tail was 1/200 throughout the positives. The suffix tail ranged from 1/200 to 37/200 and accounted for all 35 misses. Independent replay reproduced every grade and all nonempty relevant null blocks. These overlapping windows are conditional controls. They do not measure power on unselected text. A dictionary storing the emitted one- or two-sign string per complete word reproduced all 338 wires exactly, so even a detection would not uniquely identify stem coding.

### What changes away from the atlas

The 7,705 Eye windows at lengths 25–34 include 1,296 with at least four bound cells. Against 477,120 same-length source intervals, the 367,637,799 comparisons gave 1,444,021 exact training matches and 3,172 exact extensions. Counts from length 25 through 34 were 1,950, 926, 229, 40, 16, 8, 2, 1, 0 and 0. No extension qualified.

Allowing partial words and every length ≥25 gave 5,221 exact interval pairs, longest 32. Testing all 127,960 proper training cuts on these pairs yielded at most two forecasts and zero novel bound pairs. This also covers all 77,755 cuts on the 3,172 complete-word pairs. Forward prefix and backward suffix enumeration agree. These coincidences do not supply a selected reading.

### Inventory and component checks

A dictionary for the entire book needs 17,317 stems plus 12 tags. Even individual runos use 429–1,687 types. A local interval may fit easily. Of 410,403 whole-body-length intervals, 317,164 use ≤83 types, 3,393 match their target's distinct count and 3,184 also avoid adjacent repeats. None matches the training signature. The N tag alone occurs 18,102 times in the book. Every whole-body interval contains it, but in none do its positions equal the full occurrence set of a single sign. This already rules out a fixed dedicated N sign for those windows, even ignoring every stem.

| Body | Length | Distinct signs | Range of K inventories | Right inventory and no doubles |
|---|---:|---:|---:|---:|
| E1 | 98 | 56 | 17–86 | 465 |
| W1 | 102 | 56 | 17–89 | 235 |
| E2 | 117 | 61 | 21–99 | 144 |
| W2 | 101 | 61 | 17–88 | 1,014 |
| E3 | 136 | 67 | 24–111 | 139 |
| W3 | 123 | 65 | 21–103 | 172 |
| E4 | 118 | 61 | 22–100 | 141 |
| W4 | 119 | 68 | 21–101 | 502 |
| E5 | 113 | 63 | 18–96 | 372 |

Of P03's 47,773 fixed-cut windows, 1,269 give repeated signs consistent roles and 150 also allow the forecast structure. Among those 150, zero match the suffix equality pattern alone and zero match the stem pattern alone. At fixed widths the minimum conflict cover is four words or five individual token cells. Each conflict joins two positions where source and target disagree on equality. At least one endpoint must change. A separate maximum independent set calculation confirmed the bounds. They are necessary edit counts, with no grammatical repair claimed.

### A certificate independent of the suffix list

P03 has 1,096 eligible layouts spanning 15–24 words. Every layout admitted a synthetic positive and rejected a broken repeat in each implementation. A zero in the last column below holds even when distinct signs may happen to have identical substrings, provided each repeated sign keeps its role and value and one cut serves both parts of each word.

| Reading | Layout × starts | With enough letters | Matching first/last letters | Common domains per class | Joint cuts |
|---|---:|---:|---:|---:|---:|
| Split punctuation | 73,736,144 | 73,142,907 | 331 | 21 | 0 |
| Join internal apostrophe/hyphen | 72,751,936 | 72,751,936 | 381 | 24 | 0 |

All 45 common-domain cases collapse to the same three locations across the two readings. The following table gives one-based runos and zero-based starting word indices under the two conventions. For each row, the first two words must have a common stem at cells 12 and 21. The next three must share a stem at 2, 15 and 19. Each group agrees only on its first letter. The endings at 13 and 16 must therefore be the remainders of the first word of the pair and the middle word of the triple. They disagree in every row.

| Runo and starts | Cells 12, 21 | Cells 2, 15, 19 | Forced endings at 13 and 16 |
|---|---|---|---|
| IX, 216 / 215 | POLOISEN, PÄÄSI | RUPESI, RAUKAN, RAUTA | OLOISEN ≠ AUKAN |
| XXXI, 493 / 487 | KIIHOTTAVI, KUTRISEN | KYYNÄSVARSIN, KOKOELEVI, KARVANKANA | IIHOTTAVI ≠ OKOELEVI |
| XLVIII, 819 / 800 | KOIVUN, KANTOI | KUVUSSA, KOVIHIN, KATTILAHAN | OIVUN ≠ OVIHIN |

The six repeated classes in bit order are (1,9), (2,15,19), (5,22), (11,18), (12,21), (13,16). All 64 subsets pass somewhere if each class can choose its own cut independently of the adjacent class. With a single cut per word, the two minimal contradictory subsets have masks 62 and 55, dropping (1,9) or (11,18) respectively. Minimality is conditional on the eligible layout menu. Dropping any further class from either gives a verified witness in each reading. All other five-class masks have witnesses too. Two implementations agree on all 16 tested joint masks per reading, with smaller feasible subsets implied by monotonicity. The exact witness locations and cuts are in [ablation.json](../../results/work/W527/ablation.json).

The contradiction also tolerates clipping the outermost words of P03. Cells 0 and 27 are singletons. A leading tag without its stem or a trailing stem without its tag can be replaced by the corresponding whole word at that cell in the relaxed comparison. This leaves every required repetition and every forecast pair unchanged. Extra equalities are already allowed in that comparison.

## Limits

The tails test this source menu conditional on the published atlas. Both nulls tie the observed zero throughout. The result is a finite incompatibility, with no evidence about the relative likelihood of ciphers in general. The stronger cut certificate uses literal substrings, one stem plus at most one tag, and the original forecast requirement. It does not cover inflection-dependent changes to the stem, multiple suffix tokens, a different source or a changing sign map. No fitted recovery, gate, or new blind claim was involved.

## Next

None within W527. All literal internal cuts have been covered at the only eligible registered pattern, including decisions varying by occurrence. The fixed tokenizer was also checked at every continuous placement of atlas length or longer with every training cut. Further work would change the source, the token model or the forecast rule.

WORK_SUMMARY id=W527 verdict=NOTHING readable=no gate=none eye_data=yes minutes=22
