# W538 — Test the exhibition question as a closing refrain (Codex worker, GPT-6, 2026-12-12T11:16:55Z–2026-12-12T11:35:44Z UTC)

## Result

Neither order of the exhibition quotation fits any of the nine panels. Each clause also fails on its own.
The shortest proof uses the letter A. The predecessor rule needs eight copies of one rank and the word-initial rule needs nine. No payload contains any rank more than six times.
Even rearranging the entire payload cannot fix this shortage. Giving each letter unlimited signs also fails for the question in ordinary reading order.
Two isolated words fit W3 under separate word alphabets, a result common in shuffled panels. The test gives no plaintext and leaves other wording and stateful encoders open.

## Test as fixed before running

Frozen 2026-12-12T11:18:05Z. Tier 1 conditional crib only. F2218-30 in notes/gather/GATHER_2218.md and notes/check/CHECK_2218.md documents the exhibition wording. F2216-19/20 and I2259-10 in notes/IDEAS.md supply wording and register context. Targeted searches for the stem, exhibition question, bookends and token tags there and in data/research-map.json found no identical test. W506 uses a related phrase as key material and W532 tests vowel clocks on verse. Here the quotation is a modern proxy with an unconstrained gap, with no claim about the original author or date.

* Use Batch 26 E, compare scripts/corpus.py triangles, direct digit extraction and CSV via W532 prepare.eyes. Verify R (results/rowlayout_1824_20261126/LAYOUT.json) against native rows. Raw 0 external, body clock 0 fixed 66, payload starts at 1. Ascending body ranks. All spans half-open in body clocks. Nine panels in natural order. All have prior exposure.
* A = NOITA ON TÄYNNÄ SALAISUUKSIA, B = ONKO KAIKKI SALAISUUDET JO PALJASTETTU. Uppercase letters only. V tags by previous letter across spaces (AEIOUYÄÖ vs other, separate start per phrase). I tags word-initial versus interior. Compare A then B and B then A. First starts at 1. Second ends at body length or end of second-last full 39+39 pair (26 triangles). Reject overlaps. Also report the alternate reading of penultimate physical pair counting a shorter terminal pair as complete, separately. No partial credit.
* Require token equality iff rank equality across the union, with no key construction. Record first contradiction by increasing later then earlier concatenated index, check independently by canonical first occurrences. Count both single-clause compatibilities with ties across settings and panels, unique spans and cross-clause equality ties including SALAISUU. Report overlap exclusions separately. Word initials force adjacent identical interior letters such as NN, impossible on a legal body.
* Primary statistic per order counts distinct panels with any joint survivor across both tags and endpoints. Compare with 999 N1 packets, SHA-256 big-endian W538|N1|case (1…999), Python Random, shuffle each payload multiset uniformly with rejection of doubles including head join. Repeat selection. Inclusive plus-one upper tails, Holm .05 over both orders and both geometry readings. A survivor gives compatibility only. Require forward excess and strictly more panels than reversed for attribution. Zero survivors closes that menu. No decoding, fitted key or gate.
* Require agreement on at least 24 legal injected placements and 24 forced violations per feasible tag, testing both orders, exact abutment, one-cell overlap rejection and gaps. For I use double-free surrogate wording as legal positives and the actual forced doubles as impossibility controls. Include split and merged equality classes, cross-only violations. Failed checks leave affected inference unclear.

### Follow-up 1 — Remove the anchors and isolate the refrain

Fixed 2026-12-12T11:19:27Z after all primary and single-clause counts were zero. Scan every nonoverlapping pair of full payload windows on the same panel, both orders and tags. Count single hits, joint hits and stem-only hits. At the original anchors and at free placements compute the histogram of how many of the eight corresponding stem ranks agree (all eight required), plus longest consecutive equal suffix of the stem. Also allow any two disjoint eight-cell spans, with all surrounding wording discarded. Check independently via literal substring occurrences and canonical patterns. For legal V plants require recovery of planted free coordinates. Save compact failure witnesses by single window, using the earlier failed clause as certificate of joint failure if applicable.

Bound all deterministic encoders emitting one rank per letter based only on the current and preceding d letters, with no injectivity assumption. A common substring of length k>d forces its last k−d ranks to match. For each free and anchored placement find the least d avoiding every such contradiction within or across the clauses, treating unobserved history as distinct and allowing separate starts. Use full letters and separately the shared eight letters only. Verify by direct suffix groups and by matching runs. Smaller d than the minimum is impossible. No positive statistical inference or key search.

### Follow-up 2 — Encoding length and surrounding language

Fixed 2026-12-12T11:20:36Z. Keep just the two literal stems, no anchors or surrounding text. A stationary deterministic rule depending on current and previous d letters, with each step emitting at least one contiguous rank, forces a disjoint repeated substring of length at least 8−d for d<8. Find the longest such repeat anywhere within each panel, verify via suffix comparisons and overlapping occurrence lists. For parsers allowing silent steps bound how many of the 8−d shared steps must be silent. This is a necessary condition only.

Also allow every printed word boundary to independently emit zero or one arbitrary cell, with tag resets optional. Test the stronger relaxation of any one-rank-per-letter rule where an equal rank must at least denote the same letter, forgetting tags, permitting unlimited homophones and ignoring separator ranks. Test all masks at the prescribed anchors, including one optional terminal punctuation cell per clause. Independently count conflicts by partitioning indices versus comparing equal-rank pairs. Separately test the deterministic stem requirement even if homophones are allowed elsewhere. Report both tests and intersection, counts by order and endpoint. Include legal planted tests. No attribution from relaxed survivors.

### Follow-up 3 — How many aligned spelling changes are necessary?

Fixed 2026-12-12T11:21:56Z. Keep printed spacing and anchors. For every unequal-token equal-rank pair with *different letters*, at least one of the two letters must change. For any other conflict some letter affecting either token must change, meaning either current position or (V only) a within-clause predecessor. Compute exact minimum hitting sizes for these necessary conditions by branching, certify optimality independently by a second solver or matching lower/upper certificates. Also report the minimum under equality-only (same token implies same rank) for non-injective encodings. Cover sizes are lower bounds on actual spelling changes. Verify tiny cases exhaustively and inject controlled changes. Never propose a corrected text or mapping.

### Follow-up 4 — Insertions and deletions

Fixed 2026-12-12T11:21:56Z. Include arbitrary single-letter insertion, deletion and substitution, with V phrase resets and I preserving each printed word as a nonempty word. Also include I with single boundary insertions/removals counted as edits. For every possible pair of edited lengths, at any fixed or free placement, require the number of distinct target ranks to be no larger than source token support plus an upper bound on gains due to edits. Each insertion or substitution adds at most two new tokens (one for I substitution), deletion at most one. Boundary edits add at most one in I. Use both clauses jointly and separately, and check independently with explicit enumeration of length/edit budgets. Count a minimum required number of edits, ignoring actual feasibility. Test small explicit edits. These bounds are descriptive only.

### Follow-up 5 — Can unrestricted homophones rescue free placements?

Fixed 2026-12-12T11:25:23Z after the anchored masks failed. Test both orders with every start and arbitrary gap in one payload, allowing 0/1 independent separators at all seven interior word breaks. Terminal punctuation is redundant for free placements since an untested cell can join the gap or unused suffix. Require equal ranks only at equal letters, ignoring tags and separators. This also covers any injective letter-plus-context tag system, regardless of state size, and many nondeterministic emissions. Count exact hits per single and pair, with and without separators, and location ties. For any hits also check equality of the two stems. Compare by equal-rank pairs and separately by rank groups. Test 24 legal injected patterns and 24 forced collisions. This is a feasibility question only. No ranking or attribution.

### Follow-up 6 — Does the question survive a change of spelling under homophony?

Fixed 2026-12-12T11:25:23Z. For the anchored masks compute the minimum number of **aligned letter substitutions** required to leave no unequal letters under a shared rank, with all spaces as in Follow-up 2. At each rank at most its modal count of letters can stay. This gives an exact conflict deletion cost and lower bound on actual edits. No letter choices retained. Cross-check via maximum size of a same-letter subset in each rank group. Compare the minimum across all panels, masks, and ends for forward order and swapped order separately with 999 N1 packets and a second 999 preserving each panel's payload multiset in each native row pair independently (reject doubles across all seams by whole-body rejection, arm row, cases 1…999). Smaller is better. Repeat selection, inclusive plus-one tails, Holm across these four and primary four. Require both adjusted forward tails ≤.05 and strictly better forward than swapped for exploratory interest. No relaxed score rescues the literal wording.

### Follow-up 7 — If the alphabet changes periodically

Fixed 2026-12-12T11:28:06Z after even unrestricted homophony failed for the question. Return to the unspaced printed words, both original tags and orders, all three ends. Let each residue of a periodic clock have its own alphabet, requiring iff only within residue. The clock either runs through the gap at one tick per cell or restarts at each clause. Absolute phase is irrelevant. Enumerate periods 1…135 (no new distinctions above 135). For each failed placement, any conflicting pair with clock difference divisible by the period certifies failure, including zero difference. Check by independent first-occurrence patterns in each residue. For each order take minimum feasible period across all settings, recording ties and counts. Use the same N1 and row packets, repeat selection, inclusive plus-one lower tails and Holm with all other tails (12 total). For exploratory interest require both forward tails after correction, strictly lower period than swapped and positive replay. Even a significant result is conditional. Test 24 legal periodic plants across both tags and clocks, split a within-state equality or force a collision to reject each. No phase or letter inference.

### Follow-up 8 — Could rearranging the entire panel hide the repeated tokens?

Fixed 2026-12-12T11:29:42Z. Forget order, all anchors, gap contents and all separation between the two clauses after encoding. Permit any transposition within a payload. If each token always produces the same rank then the k most frequent tokens consume at most the combined capacity of the k most frequent ranks in the entire payload. This is necessary even without injectivity. If injective, sorted individual demands must fit sorted capacities componentwise. Check joint token frequencies and the weaker case of separate token names per clause, V and I. Also report single-clause bounds. Verify via counts of ranks above each multiplicity threshold and independently sum top-k capacities using level sets. Use arbitrary permutations of legal control multisets and tiny exhaustive injections. No chart construction. A positive deficit excludes that deterministic model. Absence of deficit does not establish a fit.

### Follow-up 9 — What survives as a wording proxy?

Fixed 2026-12-12T11:30:55Z. Keep just one printed word at a time anywhere in a payload. Test V with each possible first-letter predecessor tag (start, vowel, other) and I. Compare all single-window equality pairs and canonical patterns. For each of the two inflected secret words and the isolated stem, require at least one full placement for compatibility under each model. Test 24 synthetic placements and 24 corruptions where legal. Also compute a conservative lower bound on words needing replacement, allowing arbitrary surrounding wording. Keep the nine original words in source order or with clauses swapped, arbitrary omissions and arbitrary gaps including zero. For each word take the union of single-word hits over its possible predecessors. Allow fresh alphabets per word, even if adjacent. Maximize retained words and, separately, total retained letters subject to disjoint ordered hits. Verify by enumerating all 512 subsets with earliest-finish placement versus interval dynamic programming. Failure even in this relaxation applies to paraphrases retaining those literal words in order, not to the underlying idea of secrets.

### Follow-up 10 — Are the isolated word overlaps unusual?

Fixed 2026-12-12T11:31:51Z after seeing that W3 alone can take two disjoint inflected words with fresh alphabets and first-letter resets. This is post hoc. Require V with word reset and fresh charts for SALAISUUKSIA and SALAISUUDET. At all disjoint starts count ordered pairs satisfying each word independently, across both orders and all panels, using the sum. Also count placements where both inflections fit the same start, summing over panels. Compare both against 999 N1 and 999 row shuffles, inclusive upper tails after Holm over 16 total contrasts. Both diagnostics must pass both nulls to warrant even exploratory attention. Verify by canonical patterns and independent required equalities plus rank distinctness. Report the actual predecessor assumption explicitly. A double placement cannot restore shared equality constraints. Keep both null ensembles fixed throughout.

## What was run

From the repository root, Python 3.9.6 standard library and Apple command-line C++17 tools. The scripts use one thread each, at most two at once. The letter Q in the C++ input represents Ä, which is unambiguous in these clauses. Compact JSON receipts are in `results/work/W538/`. The two text inputs for replay are regenerated under `generated/work_W538/` and pinned by size and SHA-256 in `audit.json`.

```sh
S=scripts/work/W538
D=generated/work_W538
R=results/work/W538
mkdir -p "$D" "$R"
export TMPDIR="$PWD/$D"
for s in screen free length spelling edits capacity words
do
    python3 -B "$S/$s.py"
done
python3 -B "$S/homophones.py" write
C=/Library/Developer/CommandLineTools
for s in homophones replay
do
    "$C/usr/bin/clang++" -isysroot "$C/SDKs/MacOSX.sdk" -O3 -std=c++17 "$S/$s.cpp" -o "$D/$s"
done
"$D/homophones" < "$D/inputs.txt" > "$R/hom.json"
python3 -B "$S/homophones.py" check
"$D/replay" < "$D/inputs.txt" > "$D/check.txt"
for s in period isolated audit
do
    python3 -B "$S/$s.py"
done
```

Measured seconds for completed runs, some overlapping. Screen 9.23, free 1.89, length 1.94, spelling 204.77, edits 8.92, capacity 0.72, words 0.75, packet generation 10.58, homophones 22.16 plus 3.59 for the Python check, replay 18.67, period 181.10, isolated 21.82, audit 2.61. An earlier spelling verification was interrupted during I because the generic branching was slow. The final run uses a vertex-versus-all-neighbors recurrence on two-cell constraints and an independent uncovered-edge recurrence. It completed every case. Early development fixes included correcting packet argument order, a C++ name collision and a synthetic corruption that could leave ONKO unchanged. None changed the test rule.

## Results

### Exact screen

All 1,036 raw triangles reconciled, leaving 1,027 body cells and 1,018 payload cells. Every panel has a shorter final row pair. Body cuts for the two readings of the penultimate end were as follows.

| Panel | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Last |98|102|117|101|136|123|118|119|113|
| Penultimate full-width |51|51|77|51|103|77|77|77|77|
| Penultimate physical |77|77|103|77|129|103|103|103|103|
| Largest payload multiplicity |4|5|4|4|6|6|5|5|5|

The clauses use 25 and 34 letters. Cut 51 leaves only 50 payload cells. The main 9 × 2 ends × 2 orders × 2 tags give 72 trials, 12 overlaps and **0/60 hits**. The alternative physical cut adds 0/36, counting the last-cell trials only once. All four panel-count statistics were zero in E and every N1 packet, inclusive p = 1. The null necessarily ties because it preserves the multiplicity obstruction. This is a deterministic rejection, with no power to distinguish E from N1 on this statistic.

**Leave one clause out.** Each order and tag has 24 valid anchor combinations. Dropping the right clause gives 0/9 unique left matches. Dropping the left gives 0/24 right matches. Thus no successful placement ties or conditional predictions survive. Even including omitted overlap endpoints for single clauses would give zero by the free scan. For clarity the table includes ties for longest compatible initial segment of the retained clause and the number of cross-clause equalities actually observed. Cross counts sum over the 24 placements, with repeated starts, and are descriptive.

| Order | Tag | Left length, tied starts | Right length, tied ends | Cross equalities met / required |
|---|---|---|---|---:|
| AB | V | 10, 6 | 7, 16 | 7 / 984 |
| AB | I | 10, 6 | 7, 16 | 13 / 1,320 |
| BA | V | 7, 9 | 10, 11 | 12 / 984 |
| BA | I | 7, 9 | 10, 11 | 21 / 1,320 |

V shares 12 token types across clauses at 17 A positions and 25 B positions, yielding 41 required equal pairs. I shares 11 types at 20 and 27 positions, yielding 55 pairs. Both require all eight corresponding stem cells at offsets 13 in A and 10 in B. In AB only four of 24 placements matched even one corresponding cell, none more. In BA every placement missed all eight. For example, E1 AB fails V already at A offsets 6 and 10, both N after vowels, with different ranks 24 and 66. I forces adjacent equalities ending at A offsets 11 and 20 and B offsets 8, 17 and 32.

`screen.json` records each start/end, overlap, first failed pair for each clause locally and for the concatenation, joint body clocks and ranks. Pair comparison, first-occurrence patterns and an independent CSV previous-occurrence replay agree. Both tags passed 24 legal positives and 72 damaged trials each, including 24 cross-only splits per tag. I positives use collapsed doubles because literal I positives cannot be legal on the no-double carrier. No rank decoding or readable output was produced.

### Follow-ups 1, 2 and 8 — Why moving the clauses fails

* Across all starts per tag, A failed 802/802 windows and B failed 721/721. Both orders each have 14,508 disjoint placements, or 58,032 joint tests including both tags. All fail. The single-window witnesses in `free.json` cover every pair. Among the 29,016 placements before duplicating tags, only 109 agree at two stem offsets, none at more. Even among 44,350 disjoint pairs of eight-cell windows ignoring all other words, the maximum is three of eight. All 24 legal free-placement controls passed.
* With arbitrary preceding context, equal length-(d+1) source strings must end in equal ranks for a stationary d-letter history rule. The largest common suffix length ending at unequal ranks gives the minimum d escaping these contradictions. At free full placements the minimum was six in both orders, attained by six AB and two BA placements. It was seven for anchored AB and eight for anchored BA. This permits unrelated histories before each clause.
* Even if a step emits several ranks, the last 8−d steps in the two stems must emit identical blocks for d below eight. The longest repeated disjoint payload blocks have lengths 1,1,1,2,2,1,2,2,2 in natural order. Thus nonempty emission requires at least six previous letters on every panel, seven on four. With silence allowed, at least max(0,8−d−L) of those common steps must be silent when the panel maximum is L. This says nothing about hidden state carried from earlier text.
* Optional spaces and punctuation give 512 masks per anchor, 24,576 legal ordered tests and 3,072 overlaps. Zero meet even the letter-only reverse implication and zero copy the literal stem. All 24 inserted controls and damaged stems passed their expected checks.
* The frequency proof works even with arbitrary transposition. A after a nonvowel occurs eight times in V. Interior A occurs nine times in I. Neither demand fits any payload. Summing the k largest demands versus the k largest capacities gives peak shortages of 2–7 occurrences in V and 6–14 in I. The same proof allows distinct tokens to share a rank. With separate clause alphabets, the top-k test rejects only E1, E2 and W2 for both tags. A alone fits all capacity tests, B alone fails those same three panels. These are necessary tests. See `capacity.json` for componentwise deficits and `length.json` for the repeat coordinates. All 120 tiny capacity checks and 120 permuted positives passed.

### Follow-ups 3–6 — Sensitivity to the exact wording

The table gives the **smallest necessary edit counts** over panels, with both interpretations of the row cut included. Columns use different relaxations. None asserts that a change of that size suffices.

| Order, tag | Aligned substitutions | Aligned, same token ⇒ same rank only | Unit edits, anchored | Unit edits, anywhere |
|---|---:|---:|---:|---:|
| AB V | 19 | 17 | 7 | 5 |
| AB I | 36 | 35 | 11 | 9 |
| BA V | 18 | 16 | 8 | 5 |
| BA I | 35 | 35 | 10 | 9 |

The aligned hitting sets cover conflicts among 59 positions. They keep the original nonoverlap requirement. All 192 minima verified, with 120 tiny exhaustive controls in both implication modes. The unit-edit bound allows changed lengths to fit even a 50-cell region. If net length change is Δ, the compulsory insertions or deletions add at most max(2Δ,−Δ) types. With r further edits, V gains at most 2r and I at most 3 floor(r/2) + (r mod 2), allowing paired insertions/deletions or substitutions. Apply separately and to the union of supports (originally 25 V or 21 I). Direct edit-budget enumeration agrees across all 144 rows, with 24 synthetic checks. This relaxes alignment and actual vocabulary.

Allow unlimited homophones and arbitrary starts, still requiring a rank to denote only one letter. Without spaces A has 17/802 hits and B 0/721. Allowing all internal separator masks gives 128/6,308 and 0/11,248 respectively, including the unspaced masks. No pairs survive among 1,640,864 per order. A joint hit would have to pass each single clause first. All 24 legal plants and 24 forced collisions classified correctly. The anchored homophone edit minimum was seven at E1 last in AB (six tied masks), six at W2 last in BA (two masks). Recomputing modal group sizes independently reproduced both null histograms.

### Follow-ups 7, 9 and 10 — Relaxing shared sign meanings

Under periodic alphabets there are 96 placements × 2 clocks × 135 periods = 25,920 tests. The earliest compatible AB period was 18, E2 last with V and clause reset. BA first fit at 21, E5 last with V and either clock. Minimum through/reset periods were 20/18 and 21/21 for V, 27/none and 29/none for I. All first contradictions are in `period.json`, with 136 denoting no success. The 24 periodic positives and 24 forced errors passed. Larger periods are permissive because few positions share a residue.

With fresh alphabets for each word, the best V subsets keep seven of nine words in AB and eight in BA, or at most 42 and 48 letters respectively. I keeps only four words and 13 letters in either order. PALJASTETTU has zero hits even alone in either tag. In V the two inflections and the stem each fit exactly the same four starts with phrase-start resets, W2 clock 19, E3 clock 25 and W3 clocks 24 and 92. Neither inflection fits anywhere with the printed preceding vowel. In I neither fits. All 48 word controls and 48 corruptions passed, substituting a longer test word for a corruption where two distinct letters admit no legal collision.

The reset V patterns for both inflections reduce to one equal pair at offsets 1 and 3 with all other classes distinct. Thus the four common starts and W3's two possible orders of disjoint matches are weak evidence even before calibration.

| Selected statistic | E | N1 p | Row p |
|---|---:|---:|---:|
| Minimum homophone changes AB | 7 | .488 | .163 |
| Minimum homophone changes BA | 6 | .178 | .061 |
| Minimum period AB | 18 | .395 | .359 |
| Minimum period BA | 21 | .946 | .951 |
| Disjoint reset word placements | 2 | .747 | .824 |
| Shared starts | 4 | .877 | .925 |

Both ensembles use 999 whole packets. The row null preserves the payload cells of each native row pair as a multiset and rejects an entire shuffled body on any double. Head joins, packet lengths and preserved counts were checked again against CSV. With four primary and twelve exploratory contrasts, the smallest Holm-adjusted p is .976 (swapped homophone score), all others 1. The later contrasts were chosen after earlier results and carry no independent confirmation.

## Limits

This rejects a specific modern Finnish quotation under the stated constraints. It does not reject the topic of secrets, paraphrases in general, alternative segmentation or a stateful cipher. No fitted key, recovery gate, decoded candidate or historical attribution was attempted. The frequency obstruction exhausts the original question even under unrestricted rearrangement, and the standalone question fails with every internal spacing mask even after dropping token determinism. The isolated word and periodic relaxations are common under controls. I stopped before an hour because further arbitrary wording or unrelated cipher menus would no longer test this prediction.

## Next

No further run on these exact bookends is warranted. A different contemporary source would need its own independently motivated words and framing.

WORK_SUMMARY id=W538 verdict=NOTHING readable=no gate=none eye_data=yes minutes=19
