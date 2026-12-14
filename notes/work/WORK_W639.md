# W639 — Screen verse with letters qualified by their word edges (Codex worker, GPT-6, 2026-12-13T23:27:09Z–2026-12-14T00:23:07Z UTC)

## Result

I checked every full-length window in the English and Finnish Kalevala under four word-edge rules. None matched even one payload.
The longest agreement lasted 23 letters. The shortest payload has 97.
If each initial or final letter selects its own disjoint alphabet, seven panels fail even with arbitrary wording and breaks on up to 29 letters.
E1 and W2 remain undecided by that last test. It assumes each sign has a fixed meaning within the panel.
No plaintext was recovered. Rules that change sign meanings or encode larger units remain open.

## Test as fixed before running

Frozen 2026-12-13T23:27:40Z, before opening Eye inputs. Use Batch 31 E, K and C. Targeted searches in notes/IDEAS.md and data/research-map.json for I2228-2, word initials/finals/edges, line initials, word boundaries and Kalevala found the pattern dictionary proposal and [the earlier homophonic screen](../HOMOPHONIC_KALEVALA_SCREEN.md). The latter already rules out many stationary one-letter readings for eight bodies under its frames. [W581](WORK_W581.md) even allows arbitrary marks in Finnish on this frame. W639 newly asks for two-way equality of edge-qualified spellings in both languages on all nine payloads, with exact prefix witnesses, including word-aligned windows.

- Reuse scripts/work/W532/prepare.py eyes() to check physical triangles, JSON and CSV, ascending body ranks, excluding raw 0 and body 0 (66) from each scan. Natural order E1 W1 E2 W2 E3 W3 E4 W4 E5, lengths 97 101 116 100 135 122 117 118 112. No concatenation, holdout or key estimation.
- Hash-check both K texts against the manifest. Use W372 runo cuts as in W532, NFC uppercase maximal alphabetic words. No separators. Pair each letter with the initial (I) or final (F) of its whole word. In i and f replace that edge by membership in AEIOUYÄÖÅ. Append 1 for even copies in each consecutive run of identical pairs, 0 otherwise, across word and line boundaries, restarting at each runo. Then clip. Check every complete payload-width window and separately those starting and ending at word breaks.
- Match previous-occurrence distances with out-of-window predecessors treated as absent. Require exact equality in both directions within each window. Allow independent placements and relabellings across panels. Reparse and retokenize independently, check by explicit two-way mapping at every start and check first-occurrence codes and pair constraints for every hit and tied longest prefix (including the first failure if any). Report runo one-based, letter offset zero-based. No inference from prefixes.
- For each language × arm generate 24 legal injected patterns across payload lengths, including runo edges, clipped words on both sides, incoming doubles and word-aligned examples, plus 24 legal one-site forced contradictions alternating split and merge. Use SHA256(W639|language+arm|replicate) big-endian for Python Random, replicates 0–23. Require all known placements found and alterations rejected there. Failed checks leave affected tests UNCLEAR.
- Nine feasible panels in one edition and arm required. Zero coverage of that kind excludes this literal menu. For each nonzero arm count total complete matches against 999 N sets and 999 consistent within-word letter scrambles rebuilding tokens per C, seeded as Batch 31. Use inclusive plus-one upper tails and Holm .05 over 8 primary arms × 2 controls, assigning p=1 for zero counts. Require both controls and coverage for a lead. Word alignment is nested descriptive only. No fitted recovery or readable claim from compatibility.

### Follow-up 1 — Can the same glyph be reused in different word alphabets?

Fixed 2026-12-13T23:29:38Z after zero primary hits. For every primary window in all eight arms, repeat the two-way test allowing a glyph to mean different things at different edges. Compare (edge, glyph) to (edge, letter, flag). These independent alphabets strictly relax global equality. Measure minimum ignored positions for both tests, leaving flags and indexing intact. A retained subset is feasible exactly when its observed left–right pairs form a matching after collapsing duplicates. Weight by multiplicity, maximize weight, subtract from length. Do not recover any key or assign unused names. Verify the optimum at every competitive start by a disjoint matching of that weight and independent nonnegative vertex prices covering every edge at equal cost. Permit cheap pruning only by separately verified upper bounds. Check tiny cases against all position subsets and known plants at zero and one ignored position. Report minima and first coordinates, no inference from approximate matches. A minimum of m excludes any explanation ignoring fewer than m positions. For a full relaxed hit verify directly and treat as compatibility only, without statistical or plaintext claims.

Follow-up 1 implementation correction, 2026-12-13T23:32:15Z. Both pilots stopped in a synthetic assertion before any complete arm. A forced local contradiction looked for another member of the first edge bank without checking the crop end. Four controlled crops had singleton first banks (EN I 10 and 17, EN F 5, FI I 4). Changed the control to use a bounded adjacent pair in the same bank, with explicit existence check, before any scan in each arm. Rerun both editions from scratch. This additional local test can make an adjacent collision, independent of the 192 legal primary alterations.

### Follow-up 2 — What if each word can choose its own alphabet?

Fixed 2026-12-13T23:31:33Z. To separate conflicts inside a word from conflicts between words, allow independent glyph meanings by context. Compare fixed banks indexed by both edges jointly, the whole word type, and finally the individual word occurrence. Also allow each word to choose its initial or final separately, using disjoint banks for the two directions (at most twice the alphabet size). The latter includes any fixed choices by word type. For exact arms build flags on equal (bank, letter) runs before clipping. At the left boundary of the choice arm allow either incoming phase of a leading run even when its predecessor would not produce it. This enlarges possible matches. Additionally test the common relaxation with a freely chosen incoming phase for every word (disregard consistency at word joins). With one bank per occurrence this is an upper envelope for all such edge-dependent inventories including groupings, since only within-word comparisons remain. An impossible choice of phase is harmless to the negative inference, since this arm is an upper bound.

Scan clipped and word-aligned, count compatible starts. Use pair constraints within and between words, verify surviving choices by a second solver with explicit per-bank binding and flags, verify zero cases with both algorithms. Replay fixed banks separately. Check synthetic positives including either incoming phase, alternating edge choices and forced local conflicts. A zero count excludes that arm for the panel, nonzero means local compatibility only. Do not select or decode any passage or claim significance for this exploratory relaxation. It tests limits of the exclusion, not the primary C menu.

Follow-up 2 detail fixed 2026-12-13T23:32:45Z. Apply the free-phase relaxation to each of the four new bank rules (pair, type, occurrence, choice). The phase affects only the leading equal-letter run of a whole word, even if its beginning lies outside the crop. For fixed contexts the exact phase is computed on the runo. For the choice arm enforce all internal seams and allow free first-word entry. Exercise both solvers on every runo with controlled samples, using a distinct injection by bank and deliberate within-word mismatches. Include cross-word runs and clipped words, plus tiny direct enumeration. Do not mix the two direction alphabets even for matching edge letters.

### Follow-up 3 — How many whole words must be exceptional?

Fixed 2026-12-13T23:35:44Z. In all primary placements, allow arbitrary length-preserving changes to whole words without moving word boundaries. Ignore all positions of any changed word, including clipped words. For each retained word give the leading identical-letter run either phase independently, even if not obtainable from a changed predecessor. Check only positions visible in the crop. This deliberately relaxes propagation of changes outside and inside the crop. Under either global C or local edge banks, find the minimum number of ignored words over starts for each panel and arm. A positive bound rules out that many minus one word changes, hence also that many minus one single-letter substitutions preserving word boundaries. It does not show enough changes would work.

Make each internally compatible word and phase a vertex. Join alternatives of a word or any pair with inconsistent bindings. Maximize the size of an independent set. Independently validate conflicts from the original position equalities, and certify maxima by disjoint feasible choices and a separate recursion or clique covers. Check tiny all-subset examples, planted zero-cost cases, forced within-word errors and a case whose only repair uses a free incoming phase. Allow up to 1,200 seconds per edition for this optimization. Only complete edition/arm rows count. Report first coordinates. No text scoring, key fitting or significance.

### Follow-up 4 — Could *any* wording work with a shared edge inventory?

Fixed 2026-12-13T23:38:57Z. This separate test drops K and all word lengths but requires one global C convention across the nine payloads. Allow any fixed function of the initial (or separately the final) into disjoint banks, including merging arbitrary edge classes. No unknown-key search. W581 found no eligible flagged pairs across all nine. Recheck that each observed rank has at least two distinct internal predecessors, or handle any exceptions explicitly. An even copy would have to follow its unique unflagged counterpart. Without flagged copies each bank contains at most L ranks for L possible letters, and there are at most L distinct word-start ranks in I (word-end ranks in F), because the qualifying letter determines its own bank. For each of the other ranks x the bank must contain x and all observed immediate predecessors (successors for F). Panel edges create no transitions.

For L up to 29 (covers both printed alphabets and the expanded Finnish chart) enumerate subsets of these closed neighborhoods whose union fits one bank. Compute the least union size per possible subset cardinality. Give each bank its own unrealistically cheap minimum, and maximize total non-edge ranks under the 83-rank size budget by unbounded knapsack. If fewer than 83−L fit, that whole shared model fails. Also check the special case of distinct edge names by directed closure after allowing one entry or exit per bank. Independently rebuild neighborhoods from raw CSV and check extremal union counts in reverse enumeration order, recompute packing bounds by a separate recurrence. Exercise known arbitrary word sources and finite tiny graphs. No statistical claim, no assumption of one shared map in the main scan. If the simple flag premise fails, first bound exceptions conservatively.

### Follow-up 5 — Keep only the word lengths and change every letter

Fixed 2026-12-13T23:48:07Z. Restore independent conventions per panel. Use K only for its break positions. Permit every word to be completely respelled on an alphabet of L letters, keeping its length, even the two clipped words. The assumed C rank still determines one (bank, letter, flag) within a placement, and a word uses one bank. Therefore any two ranks in the same word belong to the same bank. Take connected components by transitivity. For a component of D ranks at most M disjoint pairs can represent opposite flag states of one preflag token. As in W581, permit pairing u with v when all noninitial occurrences of u directly follow v or vice versa, including the vacuous case. Require at least D−M letters in the component. Use the maximum of these bounds for each window. A component sharing its bank with another can only make the necessary condition stronger. This covers any number of disjoint word banks or any edge grouping, not only the two classes.

For the literal I or F edge each component also has at most one preflag edge token. All visible word starts (or ends for F) inside it must thus use at most two ranks, and two must be a possible flag pair. Check only actual visible edges. For a vowel/consonant grouping also check that the union of visible edge ranks can be covered by at most L preflag tokens. Report these as separate necessary tests. Find minimum component bounds, count survivors at 20, 26, 28, 29 letters and test the edge constraints at 29. Independently rebuild components via word overlap versus rank unions, verify pair limits by two matching recursions, allow pruning by the whole-panel matching upper bound. Test coarsened and literal banks on generated variable-length words including double letters, clipping and boundary joins. A zero count rejects that length template on that alphabet even with arbitrary spelling. A survivor earns no sufficiency or reading.

### Follow-up 6 — Remove all word lengths, and allow separate conventions

Fixed 2026-12-13T23:51:10Z. For literal I and F only, test one arbitrary text per panel with any segmentation and any clipping, no proposed words or keys. Consider the nine singles, all 36 pairs under shared conventions, and triples if any pairs survive. Each observed bank has an entry (I) or exit (F) set of size at most two, representing the same edge letter with two possible flags. Two must be a possible flag pair. I can use just one entry because a flagged word initial has the same bank as the preceding cell if observed, so cannot be entered from outside. If no such transition exists we can designate any one member. For F allow both, including a possible start-only flagged sign.

A bank containing x and candidate edge set A must include A and the closure from x by all predecessor (F successor) steps stopping at A. For each rank and each possible A, discard memberships whose closure requires more than L preflag tokens under the Follow-up 5 matching bound. Force both members of a two-rank A to be paired. Two ranks with no common remaining A must be in different banks. Strengthen by checking the union of their closures where useful. Construct a lower bound on bank count by greedily finding sets of mutually incompatible ranks in multiple deterministic orders. More than L disjoint banks excludes that alphabet. Test L=20,26,28,29. Cross-check all closures and every pair in the reported certificates via independent paths and matching, verify legal full word sources and tiny arbitrary partitions. No inference of possibility from a failed bound. This is a necessary-condition proof only. No assignment of letters to Eye signs, inferred segmentation or ranking of readings.

### Follow-up 7 — Can a damaged position rescue an unrestricted word-edge reading?

Fixed 2026-12-13T23:53:18Z. First independently verify the full Follow-up 6 incompatibility certificates from CSV by traversing the observed transitions and checking all stops for each reported clique. Use direct neighbor sets, a whole-panel matching upper bound and an exact induced matching where needed. Then erase one arbitrary payload cell at a time, keeping both fragments under the same inventory but with no constraints across the gap. This removes its two incident transitions and its occurrence. Test L=29 for literal I and F, all nine singles and every erasure, counting how many still have an incompatibility certificate of size at least 30. A uniform positive certificate rules out one substitution or spurious glyph at any location. Also test a missing glyph by cutting each inter-cell adjacency, dropping neither endpoint. Include clipped endpoints as the already tested full panel for a missing exterior glyph. For panels uniformly rejected after one deletion try all pairs of erased cells. Stop at the first unproved pair for each panel and direction, or after 600 seconds per direction for pairs, reporting incomplete results as such. Two erasures can also relax mixed damage by erasing one neighbor of an affected join. The same generator and tiny checks as Follow-up 6 apply. Independently validate decisive cliques by replaying the anchor closures and preflag prices or a stronger global bound. A failed bound gives no positive reading.

### Follow-up 8 — Could extra word breaks remove the size obstruction?

Fixed 2026-12-13T23:55:58Z. Continue Follow-up 5 allowing up to one or two new word breaks anywhere in addition to unlimited merging of words. Keep the total letters and one disjoint bank per word, otherwise arbitrary spelling and banks. For the component capacity test deleting an original break only adds constraints. Thus preserving every old break and allowing extra cuts covers moved or deleted breaks too. Compute the exact minimum over all starts and up to b=0,1,2 added breaks of the largest D−M component cost. This is a necessary bound, not an assignment. A minimum above L rules out all such segmentations, including boundary-only variants of the two editions.

Use within-word adjacent rank pairs as undirected multiedges, one per internal gap. A bridge is the only useful one-edge deletion. Two deletions can also disconnect when the edges participate in exactly the same nonempty set of fundamental cycles, as follows by testing whether their incidence vector is orthogonal mod 2 to the cycle space. Compute resulting parts by tree-subtree differences. Rebuild independently by a different spanning forest and compare minima or cut partitions. Check tiny all-deletion brute force and direct replay of all improving cuts. Use Follow-up 5 matching, with safe component bounds for pruning. Allow 900 seconds per edition, preserving UNKNOWN for incomplete panel optima.

### Follow-up 9 — Is Finnish failure inside words stable to verse rearrangement?

Fixed 2026-12-13T23:59:07Z. Follow-up 2 fails even for independent Finnish word occurrences. English already passes that relaxation, so only Finnish is informative here. Keep the same continuous runo, permit every permutation of the whole words inside each printed verse line including the clipped lines. As a stronger challenge, also allow every permutation within nonoverlapping pairs of consecutive lines from the start of each runo (last single if odd), then the other alignment with a single first line. No movement across runos. This differs from W581's line permutations, which retain a stationary rank-to-letter implication. Ignore *all* inter-word bindings here. A word passes if either incoming phase of its leading equal-letter run admits the visible rank pattern under C. Compare exact minimum numbers of failing words across all starts for printed order, single lines and the two pairings. A positive minimum excludes even that relaxation. Zero is local compatibility only. Replay all line permutations by exhaustive orders versus subset DP, larger blocks by independent forward and backward subset DP, using direct pair comparisons versus first-occurrence codes. Verify controls with clipped, reordered words and forced local conflicts. Up to 900 seconds total for these four arms, report only fully checked rows.

### Follow-up 10 — Can reordered English or Finnish lines share local edge alphabets?

Fixed 2026-12-14T00:01:53Z. Take E3 (longest payload, 135 ranks), required by the common rule. Keep every within-runo letter start, reorder whole words arbitrarily in each printed line including both edge lines, allow each exact initial (or separately each final) to have its own alphabet, with arbitrary incoming phase per word. This relaxes all four original rules even when letters can reuse ranks across banks. A coarsening can affect incoming flags but cannot undo equality within a fixed bank. One empty E3 scan rejects the corresponding joint rule. A survivor earns only compatibility. No significance claimed.

First test whether every touched line has an order whose visible words pass separately, replaying via prefix and suffix subset sums. For remaining starts give each word all locally allowed offsets and phases within its line. Forbid overlapping intervals in the same line, require bijection within the same bank. Disjoint intervals of the prescribed lengths automatically tile each line. Solve by propagation and search, checking domain generation and conflicts independently via binding or pair comparisons. Independently validate successful orderings, verify search failures with a second branch order and/or exclusion certificates. Check shuffled plants, forced local failures and tiny exhaustive cases. Stop at first verified compatible crop per edition and direction or complete exhaustion. Cap 900 seconds per edition and retain UNKNOWN on any unfinished arm. No inference about meter or authorship.

### Follow-up 11 — Paired English lines

Fixed 2026-12-14T00:04:54Z. Follow-up 10 finds 14,260 starts where reordered single English lines pass E3 internally, but none admit consistent local banks. Try the two fixed adjacent-line pairings of Follow-up 9 in English with Follow-up 10's exact E3 conditions, both I and F. Finnish E3 already fails both pairings internally. Retain the same controls and two search verifications, add explicit enumeration on tiny paired lines. Use at most 900 seconds per alignment from program start, counting preprocessing. Stop at first verified compatible crop per arm or exhaustion. Keep timeout or resource limits UNKNOWN. A positive means only that this extra flexibility defeats an exclusion. Do not select or decode any wording.

Additional solver verification fixed 2026-12-14T00:13:14Z. The paired searches introduced a line tiling check to avoid enumerating many equivalent orders of clipped words. Force that path from the root on 400 synthetic two-block cases with 2–3 words per block. Check both directions against every order and phase combination by direct pair comparison. Include shuffled injections and random ranks. Failure invalidates affected claims. This is a separate finite implementation test.

### Follow-up 12 — Unknown transposition after edge encoding

Fixed 2026-12-14T00:06:03Z. Restore the original eight globally bijective C arms and the printed wording, with exact flags and clipping. Drop all order information **after** clipping. Any transposition of a window must preserve the multiset of token multiplicities. Count matching profiles and confirm with a separate histogram computation. Among matching profiles measure the least possible largest absolute displacement of any position, minimizing independently over windows. Pairing equal-size classes in sorted occurrence order minimizes their largest displacement by uncrossing. Feasibility at bound d is a perfect matching of equal-size classes where every corresponding displacement is ≤d. Verify successful bounds by direct position bookkeeping and lower bounds by deficient Hall sets at d−1. Check against exhaustive short permutations and the planted patterns, plus independently transposed versions. Report only anonymous compatibility, first minima and denominators, no key, fitted transposition, reading or significance. Lack of a single common arm covering nine excludes even this wider rearrangement. Otherwise give the displacement threshold needed for all nine. This concerns reordering after flagging only.

### Follow-up 13 — Can whole words move before the double flags are computed?

Fixed 2026-12-14T00:16:06Z. Follow-up 12 fails on E2 and W3 even after arbitrary transposition, but reordering words earlier can change flags. Keep the two failing widths and all eight original arms. In each original crop allow any permutation of the visible word pieces, preserving the original edge qualifier and internal order of each piece. Give every word a free incoming phase on its leading equal-letter run, including cropped words. Count starts passing two necessary tests.

First ask if the entire multiplicity profile can match with these choices, ignoring order completely. For each preflag token of total count t, its unflagged count ranges from lo to hi. Each word can change that count by at most one, and can affect only its own leading token. All integers in the interval are attainable and the ranges are independent. Require a split into (k,t−k) with k in this interval for every token, matching the target multiset after dropping zeros. Compare two exhaustive recursions over split types and target counts. Second, each piece must fit somewhere intact in the panel under one phase, respecting two-way equality locally. The global multiplicity of each rank used there must be possible for its token and flag, conditioning the range on that phase. Ignore overlap between the placements of different pieces. Check both by explicit bindings and pair comparisons with independent counts. Test all primary injected crops and shuffled piece controls, plus tiny direct phase enumeration. Zero survivors for either panel rules out all such word reorderings in that arm. A survivor is only a passing necessary condition. Allow 480 seconds per edition and leave incomplete rows unknown.

## What was run

From the repository root, Python 3.9.6 standard library and Apple Clang C++17 with assertions enabled. Use at most two single-thread jobs concurrently. All timings below are elapsed seconds per executable. The generated inputs stay under generated/work_W639. See inputs.json, lines.json and enlines.json in [the compact receipts](../../results/work/W639/) for digests and sizes. These commands recreate the scientific results. Timings and interruption checkpoints are run-specific.

```sh
s=scripts/work/W639
d=generated/work_W639
o=results/work/W639
mkdir -p "$d" "$o"
export TMPDIR="$PWD/$d" CLANG_MODULE_CACHE_PATH="$PWD/$d/cache"
python3 -B "$s/prepare639.py"
python3 -B "$s/linecounts.py"
python3 -B "$s/english.py"
for a in screen erase words wordloss lengths closure damage breaks reorder linebanks couplets tilingcheck transposition pieces
do
  clang++ -std=c++17 -O3 -Wall -Wextra "$s/$a.cpp" -o "$d/$a"
done
"$d/screen"
"$d/erase" 0
"$d/erase" 1
"$d/words"
"$d/wordloss" 0
"$d/wordloss" 1
python3 -B "$s/shared.py"
"$d/lengths"
"$d/closure"
python3 -B "$s/independent.py"
for index in 0 1
do
  "$d/damage" "$index"
  "$d/breaks" "$index"
  "$d/linebanks" "$index"
  "$d/couplets" "$index"
  "$d/pieces" "$index"
done
"$d/reorder"
"$d/tilingcheck"
"$d/transposition"
python3 -B "$s/audit.py"
python3 -B "$s/finish.py"
python3 -B "$s/tables.py"
```

Preparation took 11.65 s, the primary scan and full mapping replay 2.64 s. The position-loss scans took 460.60 s EN and 363.02 s FI. These timings refer to completed runs. The initial local-control failures are described above. An overlapping FI launch also picked up the previous binary during compilation and stopped at that old control. The corrected FI run started after compilation.

All 14 C++ programs passed `-Wall -Wextra -Werror -fsyntax-only` under C++17. For a final check I recompiled screen, words, closure and linebanks with `-O2 -fsanitize=undefined -fno-sanitize-recover=all` and repeated them against copies of the generated inputs. All 988 data rows agreed after normalizing delimiters and ignoring runtime (6.99, 52.70, 2.28 and 24.90/5.22 s respectively). The table audit caught one copied FI f word-loss total, corrected below to 70 / 66. All ten tables now agree with their receipts. finish.py verifies the 29 compact results directly (178,246 bytes total, largest 61,733). The repository's staged budget check had no staged files. Nothing was staged or committed.

## Results

Both carriers and physical triangles agreed. K has 583,584 English letters in 129,821 words (28 letter types, including È and É) and 450,747 Finnish letters in 68,189 words (20 types). Each edition has 50 runos. Only the exact specified vowel set qualifies, so È and É fall in the complement. All receipts below are under results/work/W639. finish.py writes tab-separated tables. Coordinates use one-based runos, zero-based letter starts and zero-based payload offsets throughout. Main controls use the SHA-256 seeds above, consuming draws in prepare639.py order. Auxiliary deterministic controls use C++ mt19937 seeds 639 and 63902, 63903, 63905, 63906, 63908–63913 by follow-up and 639110 for the tiling check, or Python Random(63904) in shared.py. Damage reuses the 63906 checks.

### Literal windows

There were 5,201,806 English and 4,006,273 Finnish comparisons per arm. Of those, 257,556 and 93,112 respectively had two word breaks. No complete matches among 36,832,316 comparisons, including the 1,402,672 aligned comparisons. No panel is feasible under any of the four original rules. All 16 C tails are one by construction. No random books or N sets were needed. No text was selected for reading.

The table gives the longest prefix for each payload in natural order. The aligned column restricts both ends of the **full candidate** to breaks, even when the prefix ends sooner.

| Edition | Edge | All starts | Aligned |
|---|---|---|---|
| EN | I | 20 20 20 22 14 18 23 19 21 | 19 19 19 22 12 18 18 17 18 |
| EN | F | 20 20 20 23 14 22 23 19 21 | 19 19 19 21 12 18 17 19 17 |
| EN | i | 20 20 20 21 15 21 22 19 21 | 19 19 19 20 14 18 18 17 17 |
| EN | f | 20 20 20 21 14 19 20 19 20 | 19 19 19 20 13 18 17 17 17 |
| FI | I | 19 19 19 21 15 18 23 19 21 | 12 12 16 21 11 18 17 17 17 |
| FI | F | 19 19 19 21 15 18 19 19 19 | 16 16 15 21 11 18 17 17 19 |
| FI | i | 19 19 19 21 15 18 20 19 20 | 15 12 12 16 12 17 17 17 15 |
| FI | f | 19 19 19 22 15 18 18 18 18 | 15 15 15 18 11 18 17 17 17 |

screen.tsv lists all tied starts. For example EN F W2 reaches 23 at runo 15, offset 13711. Source offsets 2 and 23 have the same flagged token but the ranks differ. audit.py re-read raw base-5 CSV digits and compared sets of position masks for every tied prefix (8.59 s). failures.tsv gives the first contradictory pair for each. The tie counts include 1,890 first conflicts where the rank repeats and 148 where the source token repeats. Plant identities in plants.tsv use the seed replicate as ID. All 192 injections passed at the planted locations and all 192 alterations failed exactly at the altered cell. Overlapping control counts include 89 crops clipped inside words on both sides, 35 entering with the flag set and 46 with both ends aligned. The independent tokenizer walked to word boundaries at each letter and counted preceding equal pairs directly. At every start, two-way binding returned the same prefix as the previous-distance scan. For all 2,038 tied maxima including the nested report, first-occurrence indices and explicit pair comparisons also agreed.

### Position loss

Each number sums nine independent minima out of 1,018 positions, over unrestricted starts. “Local” reuses ranks across banks. The two sides of an assignment are distinct flagged source tokens and either ranks (global) or bank–rank pairs (local). For any matching, retaining its paired occurrences gives that many consistent cells. Conversely any consistent subset selects disjoint pairs, so the optimum has this exact interpretation. The price check uses the inequality that the sum of endpoint prices covers the count on each pair. A matching can charge each endpoint only once. The total price equalled the retained count on every window in both scans, without pruning. This concerns erasures after flagging, not changes to spelling or shifts.

| Edition | I global / local | F global / local | i global / local | f global / local |
|---|---:|---:|---:|---:|
| EN | 422 / 130 | 426 / 152 | 589 / 581 | 582 / 570 |
| FI | 429 / 203 | 449 / 292 | 598 / 585 | 584 / 575 |

Even the easiest single local comparison needs nine ignored positions (EN I E1 at 30:12369, tied). See eraseEN.tsv and eraseFI.tsv for minima, ties and first witnesses. All 2,000 tiny instances under each of two conventions agree with subset enumeration. Every full-width plant gave zero loss and each forced same-bank error gave one. For the original one-cell changes, merging across banks can be harmless locally. This was checked against the presence of a conflicting occurrence in that bank.

### What fails inside words

Both implementations agreed at every start. The first uses unary and pairwise compatibility of choices with propagation and dominance pruning. The second builds forbidden choices by actually binding visible letter–flag and rank pairs in both directions, then branches on a single choice or its exclusion. A contradiction under either two-way rule always has a one-word or two-word witness for fixed choices. The table counts accepted English windows, with the number of panels represented in parentheses. Under “choice”, each word may choose its initial or its final with distinct direction banks. Its first visible word has free incoming phase in both columns. The last two columns allow a free phase per word.

| Context | Exact seams | Aligned | Free phases | Aligned |
|---|---:|---:|---:|---:|
| Both edges | 12 (3) | 0 (0) | 30 (4) | 2 (1) |
| Full spelling | 17 (3) | 1 (1) | 92 (6) | 8 (5) |
| Individual occurrence | 5,744 (9) | 278 (9) | 23,825 (9) | 1,214 (9) |
| Choice | 22 (5) | 2 (2) | 519 (8) | 26 (5) |

All Finnish counts are zero. Even the within-word comparisons by themselves suffice in Finnish. In English, arbitrary reuse of signs between different word occurrences can give all-panel coverage. Such a fresh alphabet at each word discards all repeated-word constraints. No decoding follows. If spelling determines the alphabet, two copies of a spelling must share one, even if other spellings may also share it. Giving each spelling a separate bank with arbitrary incoming phases therefore relaxes **any** such rule. It still fails on E3, W3 and W4. E3 also fails for free choice of either edge in every word. See words.tsv for counts and first locations. These are exploratory necessary conditions outside the four C arms, without positive statistical claims.

The final replay took 22.53 s. Controls included 500 tiny cases × eight comparisons against direct enumeration and 800 full-width injected comparisons with 800 forced internal contradictions, covering all 100 runos. Earlier incomplete implementations were stopped during the first English runo. On the 28-word E1 crop at offset 1317, explicit backtracking was spending over 100,000 branches on equivalent or incompatible choices. The revised solvers prune earlier. No earlier partial result was counted.

### Exceptional words

The local and global tests allow independent incoming phases at each retained word. A single bank conflict can involve many letters in a word. The table gives lower bounds on the **number of exceptional word occurrences**, summed over independently chosen starts. No missing or extra letters, shifts or resegmentation in this test.

| Edition | I global / local | F global / local | i global / local | f global / local |
|---|---:|---:|---:|---:|
| EN | 89 / 41 | 96 / 62 | 107 / 104 | 109 / 104 |
| FI | 57 / 51 | 70 / 61 | 71 / 71 | 70 / 66 |

Every global comparison needs at least five exceptional words. See wordlossEN.tsv and wordlossFI.tsv for all counts and first witnesses. Two conflict constructions (binding tables and equality pairs) agreed. Ranks shared across different edges were checked both by rank masks and by previous word occurrences. Each cover clique admits at most one retained vertex. Unresolved covers were tightened by exact independent set optimization with a second branch check for strict improvement. A dominated phase can be exchanged for the other phase of its word if the latter forbids a subset of its remaining neighbors. All 1,000 tiny instances under both conventions agreed with enumeration of three decisions per word (two phases or skip). The 192 planted crops passed, and the 192 internal errors cost one word each in each convention. ABA against three distinct ranks additionally requires an incoming flag. Runtime 575.74 s EN and 187.58 s FI.

### No verse source assumed, one shared inventory

Even if the author could choose every word, the nine payloads cannot share **any fixed grouping of initials or finals** on at most 29 letters under C. Every rank has at least two observed predecessors, so none can be an even-copy flag. For the ungrouped edge, closing an interior rank under predecessor steps (successor steps for F) with one allowed stop forces all 83 ranks into that bank, for every distinct interior and stop. Singleton banks alone would need 83 different edge letters.

For arbitrary grouping, at least 54 ranks would have to be non-edge ranks at L=29. Minimum costs in bank slots to house 1, 2, … such ranks in one bank of size at most 29 were 3, 8, 13, 18, 22, 26 for I and 3, 8, 13, 17, 21, 25, 29 for F. No larger subsets fit. Every feasible cost is at least three times the number of non-edge ranks. Even allowing repeated use of the most favorable neighborhoods and ignoring collisions across banks gives at most 27 such ranks in 83 slots. This rejects the whole grouping family under that sharing assumption.

shared.json gives the full histograms. Two neighborhood constructions and subset orders agreed, as did maximizing covered non-edges versus minimizing slots. The 250 tiny graphs match exhaustive subsets. Controls use all unequal two-letter words, L=3–9 and 1 through L groups, in both directions (84 sets). An initial control run was stopped during enumeration of the larger, very sparse synthetic graphs. The final control verifies all known bank witnesses and exhausts all neighborhood subsets for L through 6. The actual two directions are both exhaustive to 29. Runtime 27.78 s.

### Only the break positions retained

All spellings can change. If two ranks appear in one word they share a bank. Overlapping such sets of ranks must also share one. A component with D ranks can save at most one letter per disjoint flag pair. The table shows the minimum over windows of the largest D−M across components. Each panel can choose different banks. A single candidate must pass before any bank sharing or actual letter assignment is considered.

| Edition | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| EN | 28 | 29 | 36 | 24 | 38 | 36 | 34 | 36 | 30 |
| FI | 32 | 33 | 38 | 32 | 42 | 42 | 39 | 39 | 39 |

At 29 letters only 12 E1, 3 W1 and 85 W2 English starts survive size alone. Requiring at most one preflag edge token per component kills all 100 for both literal directions. The weaker check on total visible edge tokens leaves those 100. At 28 letters only one E1 and 40 W2 English starts survive size, at 26 just four W2, and at 20 none. No Finnish starts fit even at 29. See lengths.tsv. Rank unions and reverse overlapping-word sets agree. The two W581 matching approaches are adapted to induced subsets with predecessor constraints taken from the full panel. All 600 generated controls pass. The first scan took 39.22 s. Factoring out the matching routines and repeating gave identical results in 40.22 s.

### Neither wording nor breaks fixed

For literal I, crossing into a bank from a different bank requires an unflagged word initial. There can be only one such rank per bank. For F, crossing out of a bank requires a final, with up to two ranks forming a flag pair. A bank with no observed crossing may use any of its members as the permitted stop. For a pair of ranks to share a bank, some permitted stop set must allow both closures to fit. Taking a subset of an actual bank cannot increase the number of preflag tokens needed, and the optimized matching lower bound is monotone too (one extra rank increases the matching by at most one). Thus failing even on these closures proves incompatibility.

Each set of mutually incompatible ranks requires at least that many banks. There are at most L literal edge letters. With a 29-letter cap the following are certified lower bounds on the number of banks, conditional on no bank exceeding 29 preflag tokens. They need not be tight.

| Edge | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| I | 27 | 31 | 37 | 23 | 38 | 36 | 33 | 36 | 33 |
| F | 29 | 30 | 36 | 22 | 35 | 34 | 32 | 34 | 31 |

Seven panels therefore fail individually regardless of wording or word lengths. At 20 letters all nine fail. All 36 pairs under a shared convention require at least 51 banks for I and 50 for F at 29 letters. No triples were needed. This is stronger than the all-nine argument for literal edge letters. Merged edge groups can have more than one edge letter per bank, so this last proof does not transfer to them.

closure.tsv identifies panel subsets by bit mask (E1 low bit), with incompatible ranks in the ascending chart. Two algorithms agree on stopped paths and flag savings, including 160 synthetic sets of 1–3 panels and 200 tiny comparisons to exhaustive single-bank subsets. Runtime 2.06 s. independent.py separately checked the 90 distinct certificates against raw CSV at the strongest (largest) stated cap for each list. This covered 11,863,180 pair and stop combinations in 18.55 s (independent.json). No choice of a particular lettering or segmentation was necessary.

### Sensitivity to transcription

With the 29-letter cap, the table gives how many single-position erasures still certify impossibility in the left pair of columns and how many cuts of a single adjacency do so in the right pair. A cut models one missing glyph between two observed neighbors. An erasure also breaks the transitions touching the erased cell. Both sides retain the same inventory.

| Panel | Erase I | Erase F | Cut I | Cut F |
|---|---:|---:|---:|---:|
| E1 | 0/97 | 0/97 | 0/96 | 0/96 |
| W1 | 76/101 | 18/101 | 98/100 | 29/100 |
| E2 | 116/116 | 116/116 | 115/115 | 115/115 |
| W2 | 0/100 | 0/100 | 0/99 | 0/99 |
| E3 | 135/135 | 135/135 | 134/134 | 134/134 |
| W3 | 122/122 | 122/122 | 121/121 | 121/121 |
| E4 | 117/117 | 112/117 | 116/116 | 114/116 |
| W4 | 118/118 | 118/118 | 117/117 | 117/117 |
| E5 | 112/112 | 77/112 | 111/111 | 99/111 |

E2, E3, W3 and W4 resist any one substitution, extra glyph or missing glyph in either direction of qualification. For I they also resist every pair of erasures (6,670, 9,045, 7,381 and 6,903 pairs respectively). E4 and E5 reached unproved I pairs at (0,29) and (1,47). F reached unproved pairs at (32,107), (18,105), (17,53), (3,13) for E2, E3, W3, W4. Coordinates are zero-based payload positions. Searches stopped as declared at those first uncertified pairs. No acceptance or exclusion for the remaining pairs follows. See damageI.tsv and damageF.tsv (gap index is the right cell, −1 means absent). For every tested placement a separate traversal verified each reported set against all allowed stops. In total 32,212 I trials took 313.78 s and 9,947 F trials took 142.79 s.

Fragmenting a panel can create several ranks seen only at starts. An initial run was interrupted in the single-erasure phase because direct branching on those vertices was costly. The revised leaf recursion matches those universal vertices to exposed vertices first, then to one another as in W581. The independent split recursion still uses ordinary matching. The revised scans restarted at the beginning. No two-erasure trials were spent in that pilot.

### Additional breaks

These are minima of the component size requirement, with up to the indicated number of extra breaks in each crop and arbitrary spelling. Zero-budget rows replayed the earlier table.

| Edition | Extra breaks | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| EN | 1 | 22 | 26 | 24 | 15 | 35 | 34 | 32 | 33 | 26 |
| EN | 2 | 18 | 22 | 21 | 14 | 33 | 30 | 30 | 24 | 22 |
| FI | 1 | 29 | 30 | 35 | 27 | 40 | 39 | 37 | 37 | 32 |
| FI | 2 | 27 | 28 | 33 | 23 | 39 | 37 | 35 | 35 | 26 |

Even at 29 letters, E3, W3 and E4 fail in English after two extra breaks. E2, E3, W3, E4 and W4 fail in Finnish. At the printed Finnish alphabet size of 20 every panel still fails. Removing any existing breaks cannot weaken the component constraint, so the bound also covers merging words and moving up to two breaks.

Each spanning forest gives one bit per non-tree edge. A tree edge is marked by the cycles using it. A zero column marks a bridge. Equal nonzero columns mark a cut pair because every cycle then uses both edges or neither. Conversely if two nonbridges disconnect the graph, no cycle could have used just one. The separated side is the symmetric difference of their rooted subtree sides (empty for a non-tree edge). Two bridges are handled directly, including nested sides. An independent reverse forest with explicit path marking reproduced the same bridge sides and cut equivalence classes, including differences relative to each class representative. An independent set of the flag-pair graph bounds required letters from below. Every improving split was checked by rebuilding connectivity directly. Both runs passed 2,000 tiny graphs with exhaustive one- and two-gap deletions. See breaksEN.tsv and breaksFI.tsv (169.44 s and 118.07 s). Cut indices denote the cell to the right, with −1 unused.

### Rearranging Finnish words

The Finnish edition has 22,795 word-bearing lines. For each panel the table counts crops passing within-word comparisons only, out of the same starts as the primary scan. Every word can have its own alphabet. Modes 2 and 3 pair lines from line 1 or 2, leaving unpaired lines alone.

| Mode | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 printed | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| 1 one line | 3 | 3 | 0 | 3 | 0 | 0 | 0 | 0 | 0 |
| 2 first pairing | 94 | 80 | 8 | 67 | 0 | 0 | 6 | 8 | 8 |
| 3 second pairing | 73 | 40 | 1 | 30 | 0 | 0 | 0 | 0 | 0 |

E3 and W3 still fail under both pairings. Their best remaining losses are one word apiece. The first pairing gives E3 a minimum at 11:2318 and W3 at 5:312. Every start's cost is additive across independent blocks. Prefix and suffix subset recurrences gave identical minima by placing the final or initial word of each subset. Full permutation enumeration agreed at all single lines, and the 300 clipped reorder controls and 300 forced failures passed. Runtime 193.13 s. reorder.tsv includes minima, ties and first witnesses.

### Reordered lines with shared edge alphabets inside E3

At the 135-rank E3 width, 14,260 of 576,884 English starts pass the individual-word check with within-line permutations. None survive either consistent initial or consistent final banks. For Finnish zero of 444,047 starts pass even the individual-word test, independently agreeing with mode 1. Thus this wider reading fails for both editions, even with separate inventories per edge, any coarsening of the edge classes and arbitrary incoming phases. It needs only the contradiction on E3.

A word position is allowed when the other words can fill the prefix and suffix of its line. Forward and reverse subset tests agree on line feasibility. Each surviving word has a finite set of full intervals and incoming phases. Intervals include any invisible portions. Disjoint intervals of lengths summing to the line length tile the line. The programs compared bindings with pair constraints, then used two propagation orders (removing unsupported choices versus unioning supports from the opposite domain) and opposite tie breaks. All 300 tiny controls passed against explicit permutations and phase enumeration, including 100 shuffled plants and a forced conflict check per test. See linebanksEN.tsv and linebanksFI.tsv, 13.58 s and 2.16 s.

### Paired English lines

All 576,884 E3 starts were examined in both alignments. Pairing from the first line gives 53,215 starts passing internal feasibility. Pairing from the second gives 52,046. Neither direction has a complete solution in either pairing. See couplets0.tsv and couplets1.tsv. Together with the Finnish results this excludes both paired-line readings, including unrestricted local alphabets per edge. A word must stay inside its line pair, even when clipped by the window.

Paired blocks contain up to 18 words. Naive branching was expensive. Both initial searches and a subsequent version were interrupted to improve propagation. A line order can be constructed one word at a time with the remaining subset determining the next free position. The revised solver checks existence of such a tiling, retains only choices participating in a full tiling on long searches and splits a domain at a violated pair. These checks do not change the feasible set. Each new solver still verifies the two branch orders. Both passed 150 additional tiny merged cases in both directions. tilingcheck.cpp forced the tiling path from the root on 400 two-block tests in both directions, including 200 known injections. All 800 comparisons against direct enumeration agreed, with 282 entering the tiling routines after preliminary checks (0.075 s).

The 900-second per-alignment clock started at 2026-12-14T00:05:49Z and never reset. The last restart at 00:11:59Z set a remaining limit of 527 seconds per alignment. Both finished within it. checkpoints.tsv contains the earlier cumulative receipts. Use rows through runo 19 for pairing 0 (231,861 starts, 21,874 internally feasible) and through runo 13 for pairing 1 (141,985 starts, 13,720 internally feasible). Both directions continued counting on the subsequent complete runo, verifying that neither had stopped with a hit at the checkpoint. Those subsequent runos were repeated on resume and gave identical subtotals. The final segments took 185.20 and 233.06 s respectively. The regeneration commands use the final solver from the beginning. The exact final segment invocations were `couplets 0 527 19 231861 21874` and `couplets 1 527 13 141985 13720`.

### Arbitrary transposition after clipping

An arbitrary permutation of the already encoded positions still cannot cover E2 or W3. The following counts are windows with the right multiset of class sizes, ignoring order entirely. Neither lowercase arm matches any panel in either edition.

| Edition and edge | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| EN I | 8 | 1 | 0 | 53 | 1 | 0 | 8 | 8 | 2 |
| EN F | 5 | 0 | 0 | 34 | 0 | 0 | 2 | 2 | 5 |
| FI I | 28 | 0 | 0 | 92 | 0 | 0 | 8 | 3 | 10 |
| FI F | 5 | 0 | 0 | 0 | 2 | 0 | 0 | 0 | 0 |

In all 277 matching profiles, at least one letter must move 24 positions or more. That minimum is attained for EN W2 under I at 49:6327 and F at 22:351. For a fixed pair of equal-sized classes, swapping two crossed assignments into sorted order cannot raise their maximum absolute displacement. Thus the sorted comparison suffices. At each reported optimum a disjoint pairing covers every position, and at one less a subset has fewer available partners than members. This is a feasibility calculation. No transposition key or proposed text was selected. Rolling histograms matched independent frequency counts via occurrence lists at all 36,832,316 starts. All 200 exhaustive tiny checks, 192 original plants and 192 shuffled versions passed. Runtime 37.26 s. See transposition.tsv.

### Moving the visible word pieces before flagging

E2 and W3 give 577,834 and 577,534 starts in English and 444,997 and 444,697 in Finnish per rule. Across the four arms that is 8,180,248 comparisons. Arbitrary incoming phases restore the right frequency profile for 32/45 English I starts, 41/72 Finnish I starts and 0/6 Finnish F starts (E2/W3). Every other count is zero. **All 196 fail** when each individual piece must be able to fit somewhere using ranks of compatible frequency. Even allowing the different placements to overlap is insufficient. Thus simply permuting these visible pieces cannot help. This test preserves their original edge qualifiers. Choosing a different pair of clipped words after permuting a larger block is outside it.

One recursion splits token totals to fill the target frequency bins. The second takes the largest unfilled part and tries all possible complementary parts. Both agree on every window. The intact-piece checks compare a direct tally over other pieces against the range with the current piece's phase fixed, including consistency between both flags of a token. The 1,000 tiny cases agree with all phase choices. All 192 planted crops and their piece permutations passed. Runtime 48.50 s EN and 30.03 s FI. See piecesEN.tsv and piecesFI.tsv.

## Limits

- The primary negative is for two printed editions and four fixed tokenizations. A rank and a flagged token must determine each other within a placement. Positions are read forward and letter for letter, excluding the frame and common head. Other alphabets, nonletter tokens, extra signs, unrelated books and state-dependent rules need separate tests.
- The seven-panel source-independent exclusion uses at most 29 letters and literal first or last letters, with disjoint inventories and the stated double rule. The grouped-edge proof for arbitrary text assumes a common inventory across all nine. Reused glyphs with bank-dependent meanings evade both graph arguments. E1 and W2 are not certified feasible.
- All windows, choices and reorderings are conditional compatibility checks. Counts describe a finite menu with overlapping windows. There is no fresh holdout or statistical claim from a short match. None of the exploratory partial passes is a decipherment. No fitted Eye key search, planted recovery gate or readable output.

The W639 menu is exhausted. The local bank relaxations already cover every fixed grouping of a single edge on the printed words. The open questions below change either the allowed wording or which word fragments are in the crop and need distinct searches.

## Next

1. Test whether a two-class edge convention with independent inventories per panel can be excluded for arbitrary word lengths on the expanded 29-letter alphabet, using the separate nine-vowel and twenty-consonant limits on bank crossings. Estimate 1–2 CPU hours.
2. Allow the two clipped words themselves to change after arbitrary permutation of a continuous larger word block. Reuse the frequency and intact-piece tests on E2 and W3, indexing possible end fragments first. Estimate 2–4 CPU hours.

WORK_SUMMARY id=W639 verdict=NOTHING readable=no gate=none eye_data=yes minutes=56
