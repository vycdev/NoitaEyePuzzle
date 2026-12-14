# W664 — Test the draft speech line as two interleaved languages (Codex worker, GPT-6, 2026-12-14T05:20:53Z–2026-12-14T06:16:44Z UTC)

## Result

Neither letter nor word alternation matched any of the 748 windows, with shared or language-specific names.
Even arbitrary interleaving requires at least three unflagged copies each of A, O and S under shared names. No window supplies three disjoint triples.
Allowing both arbitrary skips and arbitrary interleaving produces matches, but the shortest skips 48 of 79 cells. Shuffled controls also produce matches that short.
This rules out the stated repetition patterns for the draft line. The cipher, its language and the possibility of other bilingual records remain open.

The [short certificate](#short-certificate-for-shared-names-follow-up-15) explains the obstruction. The [fixed results table](#fixed-c-menu) gives sites and first conflicts. Run `python3 -B scripts/work/W664/check.py` for the stand-alone CSV check.

## Test as fixed before running

G2218 and CHECK_2218, F2218-10, sheet 140 supply the Finnish direction and English draft line. The interleaving is conjectural. Targeted searches of notes/IDEAS.md and data/research-map.json for HAHMO, THIS SEEMS DANGEROUS, speech cue and language/speech interleaving yielded no matching test. W483 put the halves in sequence, trying physical seams, starts, gaps and occurrence cycles. Reuse its corpus checks. Here neither a single switch nor a seam is required. All nine panels have been described before, including no doubles and common openings. No holdout, key recovery or reading claim.

Batch 32 E and C. Check JSON through corpus.py and CSV, also reconstruct physical triangles directly. Drop raw 0, keep body 0 = 66 outside payload. Use ranks of the ordered body alphabet. Test every 31-cell span starting at body 1 or later, in E1,W1,E2,W2,E3,W3,E4,W4,E5 order, never crossing an end. Use NFC uppercase letters of HAHMO VOI SANOA and THIS SEEMS DANGEROUS. Alternate letters or intact printed words from either lead, draining the remainder. Flag copies 2,4,… in each consecutive run of the same woven letter, then use either (letter,flag) or (language,letter,flag). No separator. These eight arms require equal token iff equal rank throughout each placement. Compare first-occurrence codes and independently test pair constraints, reconstruct both tracks from every hit, give coordinates and all longest consistent prefixes with conflict examples. Plant each arm at left, interior and right, then force a cross-track split or merger preserving each track internally. Require all 24 accepted and all 24 rejected, respectively.

For each name convention count all full (arm,panel,start) hits. Repeat all eight arms on 999 N packets (independent uniform within-panel payload permutations rejecting adjacent equals including head join) and 999 text packets (independently shuffle letters within each distinct original word once per packet, reuse for all arms, rebuild flags). Use Python Random seeded by big-endian SHA256(W664|arm|replicate), arms N and text, replicates 1..999. Inclusive plus-one upper tails, Holm .05 over four tails. Require strictly more hits than every replicate of both kinds and both adjusted tails ≤.05 for a lead under that convention. Only shared names can support the stronger claim. Other hits are compatibility only. Zero closes the corresponding spelling and rule, both tails one. Failed checks leave the affected claim unresolved.

<details>
<summary>Follow-up rules, each recorded before its own run</summary>

### Follow-up 1 — Remove the alternating clock

Fixed during the primary controls, after inspecting the 21–30 distinct signs per 31-cell span. Allow every order-preserving interleaving, even uninterrupted halves, so every word schedule is included. Same spans. For shared and tagged names with the original flags, plus tagged names flagging consecutive identical (language,letter) pairs, count exact witnesses and also those satisfying only required equalities (allow token mergers). Report the longest equality-consistent prefix. Exhaust the binomial route space by forward prefix rejection with exact completion weights and independently by backward run processing and pair comparisons. Compare complete counts and unweave survivors. Check plants with both alternating and unrestricted paths, and short exhaustive controls. Zero closes each condition, a survivor is compatibility only. No additional statistical selection. Separately compute the exact distribution of token class counts over paths to identify any immediate cardinality obstruction.

### Follow-up 2 — Is the flag rule doing the work?

Fixed after the arbitrary-route misses, including a tagged equality-only prefix of 29. Keep all order-preserving paths. Relax C by allowing **any** assignment of either of two variants to each occurrence of a letter. Equivalently, every equal-sign pair must carry the same letter and no letter may occupy more than two distinct signs. Try shared and language-tagged letters. This contains arbitrary binary clocks, parity resets, run flags before weaving, and either initial flag. Test both the primary paths and the whole path set. Count surviving paths by span and, for shared letters, number of English cells whose sign also occurs on the Finnish track. Also measure the minimum capacity at which a shared solution can occur with at least four such ties (W483 comparator), up to five, the greatest letter count. No fitted decoder. A witness only defeats exclusion. No statistical promotion. Independently enumerate by enforcing repeated-sign constraints first on a reduced route graph, then checking capacities, and compare with direct search. Check known synthetic paths, small exhaustive instances and all returning paths by unweaving, storing counts plus example paths for large groups.

### Follow-up 3 — Explain and calibrate the flexible witnesses

Fixed after 11,309 unrestricted shared routes at capacity three to five with ≥4 bound English cells. Enumerate and unweave every such route. Compare with (i) disjoint per-letter cycles of distinct signs for each letter, period 1 through its multiplicity, advanced in woven order or per-track order with both tracks starting at phase zero, (ii) either track confined to a single sign per letter within itself, and (iii) arbitrary binary variants for all but one letter. These are partition predicates only. Compare full per-span counts to both Follow-up 2 algorithms. A zero excludes only that variant among ≥4-tie witnesses. Test cycles and failures on plants.

Calibrate flexibility descriptively using 999 fresh N and 999 fresh original-word scrambles (arms N3 and text3 as above). On each repeat the all-path search with capacity ≤3 and unrestricted (≤5), requiring ≥4 shared English cells. Count paths, distinct (panel,start) spans, distinct panels and maximum bound English cells (zero if empty) per capacity. Compare inclusive high tails with Holm over all 16 comparisons. Validate accelerated counts on the actual data, 24 independent synthetic placements, and first full packet in each control against the earlier code. The capacity and tie summaries were chosen after inspection. No promotion or change to C.

### Follow-up 4 — Are 25 cyclic paths independent evidence?

Fixed after seeing all 25 continuous witnesses within W4 [4,35). Count all ≥4-tie continuous paths, starts, panels and maximum ties, plus paths using a common period, in eyes and 999 each N3, text3 (same draws) and M4. M4 shuffles only positions outside [0,24) and both legs of all 18 atlas intervals uniformly within panel, rejecting doubles including joins, keeping all starts for this diagnostic of known structure. Verify atlas coordinates by partition equality. Holm over 15 inclusive high tails, descriptive only. Recount via a residue test at repeated signs, and compare with literal expansion on the eyes and first packet of each kind. Describe the path multiplicity via variable and fixed positions, exact cross predictions, required periods, number of independent locations and whether the same paths work at any other start. Any excess stays exploratory, with no change to the primary verdict.

### Follow-up 5 — How much damage would a match require?

Fixed after the binary-variant failure. For all eight primary arms and, separately, all three arbitrary-route conventions of Follow-up 1, minimize the number of unscored cells in a 31-cell placement required for exact equality on what remains. Keep flags and offsets unchanged, so this models missing observations, not a resynchronization or a change to the text. Compute by the minimum vertex cover of disagreeing pairs, independently check by matching partition classes. For the all-route minima, certify lower bounds by two searches using necessary counts of shared equalities, with a matching example at each minimum. Verify on exhaustive short inputs and planted corruptions. One-cell tolerance suffices iff the corresponding minimum is ≤1. No upgraded verdict. Any unfinished sweep leaves that minimum unknown.

### Follow-up 6 — Can any original-word scramble fit?

Fixed after the sampled text controls were all zero. Count the complete distinct within-word permutation space for the eight primary schedules on all spans. Test exact flags and equality in both directions. Count (scramble,arm,start) hits without counting rearrangements of identical letters twice. Enumerate source strings by prefix with multiplicities for remaining permutations, independently check by enforcing the same constraints on individual within-word permutations and their possible inter-word pairs. If any survive, unweave and check all hits, count distinct successful scrambles and infer the exact fraction with any hit. Zero proves degeneracy of this control on these data and arms. Check known planted words and deliberately repeated-letter toy cases. These are control strings only, never candidate readings.

### Follow-up 7 — Would the fixed C rule identify a clean plant?

Fixed after the exact scramble zero. On each of eight synthetic packets plant one fixed arm, positions cycling through left, middle and right. Use the actual count profile of each panel, choose a legal injection into a panel with sufficient counts and uniformly shuffle the remainder and all other payloads with rejection of doubles. Select eligible injections by decreasing demand then randomly among feasible remaining labels. Use arms plant7-a, N7-a, text7-a for arm index a, replicate 0 for construction and 1..999 for controls. Rerun the same eight-arm selection and Holm decision. Require all eight intended conventions to pass and the intended site to be found. Also plant exact typed words in the scramble filter, test across-word double runs. Check prepared placements by unweaving and verify all decisions by independent repetition codes. No recovery credit. For the unmodified packets compute an analytic upper bound on the chance of any N hit by summing unconditional injection probabilities over the full menu and dividing each panel's contribution by its exact no-double acceptance probability. Verify both pieces by brute force on short cases. This bound diagnoses the null, not a significance claim for an observed miss.

### Follow-up 8 — Allow arbitrary interruptions in each fixed weave

Fixed after the contiguous erasure screen. Keep the four printed schedules and the two primary flag/name conventions, flags computed on the woven letters ignoring everything else. Within each panel allow any strictly increasing subsequence of 31 payload cells. Find the shortest enclosing span for exact compatibility (or prove none) and separately for the weaker predicate requiring only same-token equalities. Thus free material may intervene even inside words, but no content letter may disappear. Compare two exhaustive methods, one enumerating ordered position tuples per repeated class and matching the remaining singletons within gaps, the other scanning constrained positions with direct pair checks. Verify chosen witnesses by unweaving, compare with brute-force short instances and intact/damaged plants. Zero rules out this particular interruption model. A shortest witness is only a counterexample to exclusion, with no evidence about the skipped material or the writing of a message.

### Follow-up 9 — Let the clock consume spaces and punctuation

Fixed after the contiguous all-path miss. Independently include or omit each of the four printed spaces, the colon after SANOA and the two quote marks enclosing the English speech (128 masks). Each included mark occupies one cell on its own track in source order. Allow **all** order-preserving paths through those extended tracks, all complete payload starts. Leave marker signs entirely untested. Test shared and language-tagged names on letter cells. Compare two flag rules, run broken by any marker or run computed on letters only. For each rule require exact equality both ways among the letters. Count every mask and schedule even where projections duplicate. In particular include the four-spaces-only and fully printed cases. Independently count with a second route traversal. Check printed and sparse marker plants, forced cross-track collisions and tiny exhaustive products. Unweave every survivor and check whether printed spaces and quotes also satisfy C if treated as ordinary shared punctuation tokens with run flags. A zero excludes the corresponding literal punctuation variants. A survivor is only compatibility under an expanded, retrospective menu.

### Follow-up 10 — Can both freedoms together rescue shared names?

Fixed after the arbitrary-gap misses for the four shared schedules. Test all C(31,13) order-preserving paths simultaneously with all strictly increasing 31-position selections in one payload. Stay with the main shared-name claim and primary flags, ignoring skipped signs. First enumerate attainable flag vectors in the two original track orders. A vector fixes which source positions must agree, but still requires a legal weave. For each panel/vector ask whether even those equalities can be embedded. If feasible, test full injectivity and report the minimum enclosing span where practical. Unweave every selected witness. Independently cross-check vector counts, rejections and minimum claims, with short exhaustive examples and full synthetic plants. Count existential (panel,flag vector) results, not distinct schedules or skipped-sign choices. Stop an unfinished implementation by 70 elapsed minutes and label its outstanding claims UNKNOWN. A miss closes this combined relaxation. A hit is compatibility only.

### Follow-up 11 — How much freedom do the matches actually use?

Fixed after the two surviving panels and shortest spans of 79 and 115. Count distinct compatible schedules per panel, their overlap, and shortest period of a binary scheduling clock before one track runs out (allow the final partial cycle). Also count compatible whole-word schedules. A necessary lower bound on interrupted joins is the number of nonempty excess gaps between consecutive repeated anchors after accounting for the intervening singleton count. Test the bound on every compatible projection and path. In particular ask if skips only at the five possible nonterminal word ends suffice. Independently validate the path and interruption conclusions. These describe flexibility, with no change to C.

### Follow-up 12 — How often does free clock plus free spacing yield so short a match?

Fixed after a preliminary multiplicity-only cost check on the real and two shuffled length-79 window menus. On 199 fresh N12 and 199 fresh text12 controls (same RNG, replicate 1..199), count packets admitting at least one exact shared match in span ≤79 over **all** paths, panels and increasing position sets. This is a retrospective one-threshold comparison. No source attribution or promotion, even for an extreme result. Each packet can stop at first certified success, otherwise exhaust. Unweave every selected path. Replay against the earlier unrestricted method on the real packet and one control of each kind, and against synthetic cases. If too expensive, stop by 75 elapsed minutes and report bounds treating all unfinished controls as either outcome. Use inclusive plus-one tails and Holm over the two comparisons for completed controls only.

### Follow-up 13 — How many interruptions and real suffix predictions?

Fixed after the interval lower bounds of 11 and 13. For every compatible shared path and repeated-position projection, optimize actual interruptions, charging one for each join between successive selected cells with at least one skipped sign. Count predictions after one track drains. A suffix cell is cross-bound if its token has occurred on the other track, and exclusively cross-bound if it has no earlier occurrence on its own track. Count the number of schedules reaching each level and the largest number of exclusive suffix predictions. This is a coverage diagnostic only. Check both by direct indexing and separate track occurrence lists. Certify the interruption minimum by a witness at the lower bound or by exhausting all cheaper allocations and independently replaying any raised lower bound.

### Follow-up 14 — Smallest contradiction inside the tracks

Fixed after the tagged equality-only zero. The only possible internally repeated base letters are FI H,A,O and EN S,E. Test all 32 subsets, ignoring every inequality and every cross-track requirement. For each subset demand just the within-language equalities on the indicated letters with the original after-weaving letter flags. Count spans admitting any path, show every inclusion-minimal zero subset and give witnesses upon dropping a member. Also test all 256 subsets of the eight shared-alphabet letters of multiplicity ≥2 (H,A,M,O,I,S,N,E), this time including required cross-track repeats for the selected letters. Infer zeros from any already proved zero subset. No scores or promotion. Verify any zero by an independent backward path traversal. A smaller contradiction diagnoses what kills this wording, without identifying a cipher.

### Follow-up 15 — A short order-independent certificate

Fixed after inspecting repeated ranks for the two-letter cores. Each of A and O occurs three times in FI, never consecutively there, and once in EN. Thus at most one disjoint adjacent pair per letter can be flagged. S has five occurrences and can lose at most two to flags. This needs three disjoint triples even if every unrelated token may merge. Count floor(count/3) summed over signs in all spans. Verify independently by direct occurrence lists. Find the shortest window per panel with capacity ≥3, also for three distinct signs. Check the same source bound after all 36 pairs of within-track whole-word orders. For the original orders, also find the minimum span admitting the full sorted token multiplicities of any attainable flag vector, ignoring positions. Independently validate the multiplicity threshold by looking for disjoint rank choices by demand. A shortfall is conclusive only for the corresponding necessary condition. A surplus is not a placement.

### Follow-up 16 — What if the source differs in one letter?

Fixed after the erasure and triple certificates. These keep letter identities or fixed flags. Instead allow one insertion, deletion or substitution anywhere in either source, including either end. Quotient letters by equality, so use the 14 original letters plus one fresh symbol for every unseen letter. Recompute duplicate flags on each new weave. Try all complete payload starts and order-preserving paths under shared and tagged names with the original after-weaving letter flags. Deduplicate identical edited string pairs. Pre-filter by safe letter-class bounds and verify with a second traversal. Also test omission of each intact printed word, separately from single-letter edits. Zero closes the corresponding edit. Survivors are spelling sensitivity only. Record menu, sites and witnesses, unweave every hit. No altered words count as readings. Check short exhaustive and full planted instances.

### Follow-up 17 — Check every adaptive control decision

Fixed after 10/199 text12 and 24/199 N12 hits. With the smaller tail close to .05, repeat the 398 threshold decisions with a separate solver. Use the same packets, masks, 79-cell threshold and no regrading or new significance test. Independent construction from repeated-rank position groups and a reverse check of singleton capacity must reproduce every boolean. If a disagreement arises, suspend the calibration until resolved.

</details>

## What was run

From the repository root with Python 3.9.6 standard library and the installed C++17 compiler. Reuse W483 screen.inputs, screen.pattern and blocks.physical. W664 reads the two derived files through those checks, plus the atlas coordinates for M4. Build products stay in generated/work_W664/. No input regeneration, fitting or downloads. Commands in dependency order follow.

```sh
D=scripts/work/W664
sh "$D/build.sh" routes variants count cover bound interruptions marks lattice backfill finish interval clocks quick cores audit
python3 -B "$D/weave.py"
python3 -B "$D/check.py"
python3 -B "$D/routes.py"
python3 -B "$D/variants.py"
python3 -B "$D/calibrate.py"
python3 -B "$D/cyclic.py"
python3 -B "$D/erasure.py"
python3 -B "$D/verify_damage.py" 0 7
python3 -B "$D/verify_damage.py" 1 2
python3 -B "$D/verify_damage.py" 2 4
python3 -B "$D/verify_damage.py"
python3 -B "$D/words.py"
python3 -B "$D/sensitivity.py"
python3 -B "$D/interruptions.py"
python3 -B "$D/marks.py"
python3 -B "$D/lattice.py" lattice
python3 -B "$D/lattice.py" backfill
python3 -B "$D/lattice.py" compare
python3 -B "$D/finish.py"
python3 -B "$D/clocks.py"
python3 -B "$D/quick.py" N12
python3 -B "$D/quick.py" text12
python3 -B "$D/replay12.py"
python3 -B "$D/joins.py"
python3 -B "$D/cores.py"
python3 -B "$D/triples.py"
python3 -B "$D/edits.py" 0
python3 -B "$D/edits.py" 1
python3 -B "$D/audit.py" N12
python3 -B "$D/audit.py" text12
```

The 28 receipts in results/work/W664/ total 392,678 bytes. The largest is 157,594 bytes. Route strings use 0 for Finnish and 1 for English. Starts are zero-based body positions. Conflict indices, erased positions and track positions are local and zero-based. The runs from `weave.py` to `verify_damage.py 1 2`, excluding the stand-alone check, took 89.25, 2.95, 9.31, 235.52, 330.61, 508.05, 125.64 and 76.25 seconds, excluding builds. Some ran concurrently. The count helper gained a separate residue mode for Follow-up 4 during calibration. An import of W483's same-named words module initially stopped the sensitivity driver before any trials. Removing the temporary import path fixed it.

## Results

### Short certificate for shared names (Follow-up 15)

Each of A and O occurs three times in the Finnish cue. These copies cannot become adjacent to one another because the intervening Finnish letters keep their order. There is only one English A and one English O, so at most one copy of each can receive a duplicate flag. At least three unflagged copies of each remain. Of five S letters, at least three must be unflagged even in a single run.

Each unflagged triple requires three cells bearing the same sign. Even if unrelated tokens may share a sign, these nine cells must be disjoint. A sign appearing c times can supply at most ⌊c/3⌋ triples. Of the 748 windows, **459 supply zero, 248 one and 41 two**. None can supply three. No sign occurs more than four times within a window. This proof survives all 36 pairs of intact word orders because none creates AA or OO in the Finnish track. It does not depend on alternating at a constant rate.

Direct occurrence lists confirm the counts. In panel order the shortest spans containing three disjoint triples have lengths 40,44,34,48,40,44,33,65,38. Requiring distinct signs gives the same lengths. Requiring enough sign counts for one of the 69 possible full multiplicity profiles in the original orders raises E1 to 41 and E4 to 37. The overall minimum becomes 34 (E2 21). Sorted counts and independent disjoint matching agree. See triples.json (1.62 s).

### Fixed C menu

The physical base-5 reader, JSON and CSV agree on 1,036 trigrams. Removing nine raw first cells gives 1,027 body cells. Reserving the nine leading 66s leaves 1,018 payload cells, hence 748 windows and 5,984 tests. All 24 plants passed at their intended sites. The independent CSV check uses forward and inverse dictionaries and reproduces all prefix histograms, tied sites and triple counts. All 12 cross-track splits and 12 mergers failed while preserving both within-track partitions. Codes and pair tests agreed for every real comparison and 11,956,032 control comparisons. Both observed totals were zero. Every N and text packet gave eight zeros (34,881 N panel draws with rejections). Raw and adjusted tails all equal one. No selected reading. The six input words are supplied cribs.

| Weave | Lead | Names | Classes | Equal pairs (cross) | Longest prefix, first site (ties) | First conflicting indices and ranks | Min erasures |
|---|---|---|---:|---:|---|---|---:|
| Letter | FI | Shared | 16 | 25 (13) | 9, E3 102 (1) | 7,9 → 63,64 | 13 |
| Letter | FI | Tagged | 23 | 12 (0) | 12, W2 13 (4) | 8,12 → 21,34 | 7 |
| Letter | EN | Shared | 18 | 21 (5) | 8, E1 42 (20) | 6,8 → 49,31 | 11 |
| Letter | EN | Tagged | 21 | 16 (0) | 8, E1 42 (20) | 6,8 → 49,31 | 8 |
| Word | FI | Shared | 16 | 25 (11) | 10, W3 75 (1) | 4,10 → 38,9 | 12 |
| Word | FI | Tagged | 22 | 14 (0) | 10, W2 20 (3) | 4,10 → 54,55 | 8 |
| Word | EN | Shared | 16 | 25 (11) | 6, E1 40 (6) | 1,6 → 48,47 | 13 |
| Word | EN | Tagged | 22 | 14 (0) | 9, W2 16 (5) | 3,9 → 47,34 | 8 |

Every displayed conflict demands equal ranks. primary.json lists all 60 tied prefix sites and the woven strings and flags. The Finnish track ends after 13 letters. When FI leads by letter, the English tail is GEROUS. When EN leads, the tail is EROUS. Even before checking positions, no window has the 16 or 18 signs required by the shared schedules.

### Follow-up 1 — All clocks

Each 31-cell window admits C(31,13) = 206,253,075 track paths, or 154,277,300,100 placements per convention. Every forward rejection counts all suffix completions. A second traversal works backward and delays flag assignment until it sees the start of the run. Both account for the full menu and return identical survivor lists. A separate dynamic program merges prefixes with the same consumed lengths, run state and token set. Short brute force (60 cases) and 24 full-size injections pass. See routes.json.

| Names and run definition | Class range | Placements with right number of classes | Longest prefix requiring equalities only | Full equality-only / exact |
|---|---:|---:|---:|---:|
| Shared, letter | 14–21 | 29,856 | 16 | 0 / 0 |
| Tagged, letter | 21–26 | 5,551,756,938 | 29 | 0 / 0 |
| Tagged, tagged letter | 21–23 | 3,248,153,265 | 23 | 0 / 0 |

Only one window has 21 distinct signs, the minimum observed. Just 29,856 shared paths reach 21 classes. The 29-cell tagged prefixes at W3 66, E4 44 and W4 46 permit mergers of unrelated tokens. Even this weaker predicate fails by the end. Any partial sharing of language names that preserves each tagged token's internal repetitions also fails.

### Follow-ups 2–4 — Vary the number of signs per letter

Allowing arbitrary binary variants yields zero hits in both name conventions, even with arbitrary paths. The shared multiset needs at least nine repeated signs beyond first occurrences to use ≤2 variants per letter. H,A,O,S,E need 1,2,2,3,1 respectively. This leaves only the 13 windows with ≤22 signs even eligible. A forward enumeration and a separate count choosing track indices only at repeated signs agree. Between those indices, a gap of length g consuming f Finnish letters contributes C(g,f) paths. Checks include 120 short exhaustive cases and 24 full plants. See variants.json.

With ≥4 English cells sharing a Finnish sign and no sign shared by unlike letters, the counts by (capacity, ties) are (3,4) 1,322, (3,5) 324, (4,4) 6,595 and (5,4) 3,068. None uses the four primary schedules. I reconstructed both tracks for all 11,309 placements. Neither track can use one sign per letter internally. No path needs only one exception to binary capacity. Restarted cycles give zero. Continuous cycles give 25. Independent checks on 24 plants and both first calibration packets agree. For each column below the entries are paths / starts / panels / maximum bound English cells. See calibrate.json.

| Capacity | Actual | N3 medians | text3 medians | N3 raw tails | text3 raw tails |
|---|---|---|---|---|---|
| ≤3 | 1646 / 7 / 6 / 5 | 757 / 3 / 2 / 4 | 544 / 3 / 2 / 4 | .338 / .056 / .019 / .409 | .245 / .093 / .032 / .472 |
| ≤5 | 11309 / 20 / 7 / 5 | 24361 / 21 / 8 / 5 | 27061 / 26 / 8 / 5 | .850 / .627 / .830 / .867 | .899 / .837 / .849 / .890 |

Smallest Holm tail .304. In particular W4 33 and E5 32 are starts of known paired core P18. Counting panels alone can duplicate a repetition pattern.

All continuous paths are at W4 [4,35). Each matches `11100010001?????011110?????0010`, with exactly one Finnish letter in each five-cell variable group, giving 5 × 5 choices. FI/EN indices are H 2/1, I 7/2, S 8/3, N 10/11 throughout. Minimum periods are A,O 4, S,E 3, H,M 2 and the rest 1. No common period fits. To replay, for a letter using d signs, test that all occurrences of each sign have the same occurrence index mod d. All d residues occur, so this also enforces distinct signs across residues. Expansion agrees on the real and first three control packets. N3/text3/M4 raw tails for paths are .108/.309/.075, for starts, panels and maximum ties .144/.362/.102 each, and for common-period paths 1/1/1. All 15 corrected tails are one. The 448 free M4 cells exclude the opening and atlas legs. Only nine free cells of this W4 window remain, positions 24–32. See cyclic.json.

### Follow-up 5 — Erasures

The primary minima appear in the first table. Two retained positions cannot disagree about equality, so erasures must cover every disagreeing pair. Equivalently, each retained token class must match a different sign class. Weight each such class pair by its intersection size to maximize the number of retained cells. Both computations agree on all 5,984 placements and 248 single-cell corruptions. See damage.json.

For a path with u token classes and a window with v signs, at most min(u,v) retained cells can be first uses. Every additional retained cell must have an earlier witness to both equalities. The forward search counts these possible extra cells across windows and solves vertex cover where an improvement is possible. The backward search counts all coincident pairs instead, a looser upper bound, and verifies the remaining cases by weighted matching with dual certificates. Each visits all 206,253,075 paths per rule. Both checked against 48 short exhaustive cases. The final backward sweep took 80.20 seconds and the combined certificate check 2.90 seconds. See lower0.json through lower2.json.

| Names and run definition | Minimum | Example site | Missing local indices | Forward covers | Backward matchings |
|---|---:|---|---|---:|---:|
| Shared, letter | 7 | E1 34 | 3,5,9,11,13,19,26 | 582 | 62,784 |
| Tagged, letter | 2 | E3 91 | 11,30 | 1,982 | 289 |
| Tagged, tagged letter | 4 | W3 20 | 2,14,20,30 | 792 | 31,573 |

### Follow-ups 6–7 — Control specificity and sensitivity

There are 60 × 6 × 60 × 24 × 30 × 362,880 = 5,643,509,760,000 distinct word scrambles. The class ceiling leaves 13 windows for shared names and 428 for tagged names. At every equal rank the original word inventories must supply the same base letter with sufficient multiplicity, and tagged names cannot cross languages. Across all eight arms only six (arm,site) pairs pass these filters. Prefix enumeration with suffix weights and a separate word-at-a-time search both reject every remaining scramble. This accounts for 33,770,762,403,840,000 comparisons including the original word order. Checks include 32 small permutation products. See words.json (1.28 s).

For N, a pattern with class sizes r and a panel with sign counts c has unconditional probability equal to the sum over distinct class-to-sign injections of the product of falling factorials (c)ᵣ, divided by (payload length)₃₁. Count injections by assigning at most one class to each sign. Bound conditional probability by dividing by the acceptance rate, computed by signed inclusion-exclusion on glued consecutive copies of each sign, including the fixed head's seam. Rates range from .1872 to .3238. The sum over all sites and arms is an upper bound of 3.315 × 10⁻¹⁴ for any N match, with no site independence assumption. Both calculations agree with brute force on 40 small multisets.

All eight count-preserving packets used eligible E1 sites, at 1,34,67 cyclically. Each produced only the planted hit and zero control hits in either arm of 999 draws. All intended tests pass at raw .001 and adjusted .004. First indices and distances to previous copies agree. See sensitivity.json (235.48 s). This detects exact plants, with very little tolerance for damage.

### Follow-up 8 — Arbitrary gaps, fixed weave

Each arm has 3,331,710,863,475,022,278,516,500,550,784 choices of positions across the panels. The first implementation intersects compatible tuples of occurrence positions for repeated tokens, then matches singleton letters to available distinct signs between them. The second scans from the right and tests Hall's condition on every subset of intervening singleton runs. An earlier direct singleton search was interrupted for cost before the completed replacement. All 96 short enumerations and 24 positive or damaged controls agree. See interruptions.json (3.20 s for the completed run).

No exact placement exists. Even discarding inequalities, just the tagged FI-leading letter weave works in one panel. It needs a minimum 99-cell span in E3, for instance [3,102), skipping 68. This permits unrelated letters to collide.

### Follow-up 9 — Optional printed marks

All 128 masks under all four rules give zero hits. The full multiplicity is 1,131,623,895,743,280 (mask, rule, start, schedule) comparisons. Four spaces alone (mask 51) account for 2,312,535,529,920 per rule and the full punctuation (127) for 15,234,382,484,550. Bits in increasing order are the two FI spaces, colon, opening quote, two EN spaces and closing quote. Forward binding checks and backward run closure agree including branches rejected in bulk, 48 short exhaustive tests, 24 planted routes and their 24 cross-track contradictions. See marks.json (233.62 s).

### Follow-up 10 — Arbitrary gaps and arbitrary weave together

There are 5,744 attainable assignments of duplicate flags to the 31 positions in the two original source orders. Direct enumeration and a dynamic program agree on the number of paths for each assignment. A repeated position is one whose flagged token occurs at least twice. A projection records body coordinates for all such positions, leaving singleton letters blank. Two searches returned identical sets of projections that admit all required equalities, allowing unrelated tokens to collide.

* The forward search enumerates increasing tuples of equal-sign positions for each repeated class, preserving order on each track. At fixed consumed lengths and previous track, the last flag is known. An earlier ending leaves at least as much room for continuation. This permits testing partial tuples by retaining the earliest feasible ending at each state.
* The backward search keeps sets of possible positions for whole classes, uses the latest feasible suffix starts, then expands surviving sets into positions. The two searches ran 338,180,662 and 14,547,637 feasibility checks. The first comparison tried reading the forward E3 output before it was ready. The rerun wrote a separate copy of every backward result and compared complete files after both runs ended.
* For exact completion first reject mergers of different repeated classes. Distinct signs for singleton letters can then be chosen by matching inside the gaps. A second implementation checks all subsets of gaps in reverse path order. For this wording the last cell is always a repeated token. The first is a repeated H or the singleton T followed by a repeated H. Thus for fixed repeated positions the shortest span is obtained by maximizing the first usable position.

| Panel | Flag vectors, weak / exact | Repeated-position projections, weak / exact | Shortest span, weak / exact |
|---|---:|---:|---:|
| E3 | 488 / 488 | 82,432 / 66,168 | 79 / 79 |
| E4 | 48 / 48 | 120 / 120 | 115 / 115 |
| Other seven combined | 0 / 0 | 0 / 0 | none |

Every selected completion was unwoven and verified. For example, E3 with schedule `1011110000001101011010101111110` uses positions 10,11,12,13,17,21,26,27,33,35,36,40,43,44,45,49,50,51,53,57,58,59,60,61,62,66,67,77,78,85,88. This example leaves 48 unaccounted cells. E4 needs at least 84 skipped cells. A match in a sparse subsequence does not describe the intervening signs.

Both projections pass 36 short exhaustive examples and 24 full plants. Both completion methods agree on 24 further plants and their 24 forced mergers. See lattice.json, backfill.json and finish.json (201.19, 19.33 and 85.99 s). projections.json gives byte counts and SHA256 for the corresponding generated/work_W664/NAME.json and back-NAME.json files, with NAME the panel ID. The three lattice.py commands regenerate and compare them after the build. I removed the temporary projections and binaries after verification because this worktree did not ignore the generated directory. The build script now creates a local ignore file inside generated/work_W664/ for reruns.

### Follow-ups 11 and 13 — Schedule and interruption costs

There are 152,200 compatible (projection,schedule) pairs in E3 and 768 in E4. These yield **12,072 and 304 distinct schedules**, respectively, with zero common schedules. Neither panel admits any of the 20 order-preserving whole-word schedules. Through the cell where one track drains, the shortest possible clock period is 16 in E3 and 30 in E4. Periods were checked by testing each shift and by longest proper prefix/suffix overlap.

For consecutive repeated positions, any excess of the distance on the panel over the distance in the weave forces at least one interrupted join in that interval. Forward and backward enumeration give lower bounds of 11 and 13 interrupted joins. Explicit selections attain both, checked by allocating singleton positions directly and by allocating the lengths of skipped runs. Even one interruption after every nonfinal word accounts for at most five. These minima and the span minima use separate objectives.

| Panel | Tail length after one track drains | Schedules with 0 / 1 / 2 cross-bound tail cells | With 0 / 1 exclusively cross-bound |
|---|---|---|---|
| E3 | 1–4 | 5124 / 6036 / 912 | 10248 / 1824 |
| E4 | 1 | 152 / 152 / 0 | 304 / 0 |

No matching schedule predicts two new tail cells exclusively from the drained track. All leave shorter tails than either original letter alternation. See clocks.json and joins.json (10.59 and 14.77 s).

### Follow-ups 12 and 17 — How exceptional is 79?

The threshold search uses attainable event positions for each flag vector to reject incompatible sets of repeated cells. It stops at the first independently verified placement per packet, otherwise exhausts all vector/panel combinations. Panels were visited in E3,E4,W3,W4,E5,W2,E2,E1,W1 order for speed. A plant exposed out-of-order singleton positions after later matching changes. Sorting each interval after completing all augmentations fixed witness reconstruction. Both control arms were run from the beginning with the same seeds after this fix. The final implementation passes 24 full plants and an all-distinct negative. The unrestricted projection method agrees on the real packet and both first controls.

| Control | Vector/panel cases visited / available | Packets with a match of span ≤79 | Inclusive tail | Holm |
|---|---:|---:|---:|---:|
| N12 | 9,222,354 / 10,287,504 | 24/199 | .125 | .125 |
| text12 | 3,416,493 / 3,690,405 | 10/199 | .055 | .110 |

See N12.json, text12.json and replay12.json (153.47, 54.44 and 46.03 s). These controls measure how often a flexible search can pick such a subsequence. Neither comparison supplies a lead.

The separate audit selects subsets of positions of each repeated rank, distributes them to the two sources and runs the order test backward. It checks all subsets of singleton intervals for sufficient remaining signs. The audit agrees on all 398 packet decisions and all flag-vector counts. See audit-N12.json and audit-text12.json (268.07 and 103.59 s).

### Follow-up 14 — Minimal contradictions

Test only selected repeated letters. Every other letter participates in the flag clock but has no equality constraint. A forward search records the consumed lengths, prior track and flag and the earlier rank for each selected token. A backward replay takes maximal runs from their right ends. For every admitted span a path was checked directly. Zero subsets imply zero for their supersets.

With all language ties removed and unrelated tokens allowed to collide, 8 of 32 subsets have no placements. There are exactly three minimal contradictions. Dropping each listed letter in order leaves the following numbers of compatible spans.

| Required repeats | Spans after dropping one letter |
|---|---|
| FI A, FI O, EN S | 3, 1, 125 |
| FI A, EN S, EN E | 11, 137, 1 |
| FI O, EN S, EN E | 11, 170, 3 |

Under shared names 198 of 256 subsets fail. Of 17 minimal contradictions the eight pairs are AO, HS, AS, MS, OS, IS, OE and SE. For instance A alone admits 20 spans, O alone 18, and no path works with both. This uses order information absent from the three-triple proof. See cores.json for all minimal sets and witnesses after removing each member (37.42 s, 24 full plants).

### Follow-up 16 — Edited wording

A base name can split into at most two classes. If no other track supplies that letter and no adjacent copies occur in its own track it cannot split. Enumerating possible class-size partitions and independently consuming observed class sizes agree. Each admitted edited span was then checked in both directions. Counts include all schedules even for shapes rejected in bulk.

| Change | Unique input pairs | Spans | Survive size filter, shared / tagged | Placement paths per convention |
|---|---:|---:|---:|---:|
| Drop word | 6 | 4,767 | 276 / 2,235 | 37,033,922,580 |
| Delete one letter | 29 | 21,953 | 422 / 10,210 | 2,301,711,130,425 |
| Replace one letter | 434 | 324,632 | 4,910 / 152,852 | 66,956,348,243,400 |
| Insert one letter | 464 | 342,896 | 3,654 / 164,685 | 137,174,336,091,600 |

Zero hits in all rows under both conventions. See edits0.json and edits1.json (9.67 and 124.77 s). Each branch also checked 32 short exhaustive cases and 24 full plants. Repeated insertions of a letter next to itself collapse to a single spelling.

## Limits

The fixed negative covers the printed letters, the specified two naming rules and the contiguous framing. The stronger three-triple argument requires deterministic reuse of each unflagged letter. State-dependent or many-sign encodings can break that implication. The arbitrary-gap results assume skipped cells do not change the flags. The one-edit tests do not combine every relaxation. A different source, other punctuation or another cipher remains open.

All nine panels and known repeats were exposed. Only the original C menu decides this item. Later comparisons describe sensitivity to changing the assumptions. Even the flexible witnesses provide no interpretation of the extra material and no independently readable output. No unknown key was recovered or fitted, no recovery gate was run, and no search remains capped.

## Next

No further expansion recommended for this wording. All order-preserving schedules have been tested. The only exact shared selections under the original flag rule require at least eleven interruptions. A new source or an independently justified encoder would be needed to make another trial informative.

WORK_SUMMARY id=W664 verdict=NOTHING readable=no gate=none eye_data=yes minutes=56
