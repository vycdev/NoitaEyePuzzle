# W526 — Try the sauna problem as a bilingual clause template (Codex worker, GPT-6, 2026-12-12 09:07:08–09:37:00 UTC)

## Result

Neither placement of ONGELMAT followed by SAUNA SYSTEM ON ONGELMA fits any panel under either letter rule.
The best trial predicts one of seven final letters correctly. All 36 trials already fail inside SAUNA.
Even allowing arbitrary skipped signs, the four N cells and four A cells cannot both repeat at the required distances on one forward panel.
All 96 planted templates passed both comparisons and all 96 one-sign corruptions failed. Both Eye p values were 1.
This rules out the specified template under these rules. It gives no plaintext and leaves other encodings open.

## Test as fixed before running

GATHER_2218 F2218-11 and CHECK_2218 confirm the two strings on the envelope. They do not predict an encoding. Searches for sauna, ongelma, word-initial and joint bijection in notes/IDEAS.md and data/research-map.json found no such joint test. The Sauna update and CASESTENCIL are different subjects. Adapt W516's physical checks and linked-crib logic, replacing its atlas, parity and verse pair with native layout and one same-panel heading and clause. Use only Batch 25 E and native LAYOUT.json, all nine already studied, no holdout or key recovery.

Reconcile corpus.triangles, JSON, CSV and row-pair boundaries. Drop raw 0, rank all body values together in ascending order, keep body 0 = value 66. Start ONGELMAT at body 1 and SAUNA SYSTEM ON ONGELMA (letters only) at body 9 or the first triangle of physical pair index 1. Ignore the gap. Test one alphabet for all letters or one tag per letter and word-initial bit throughout. For each of 9 × 2 × 2 trials a single bijection on observed types must cover all 28 cells, with ≥5 final cells forecast from heading alone (both modes predict seven). Check both directions including all middle repeats. Score distinct exact panels, then sum over them of their best number of post-heading cells bound by the heading, breaking ties in listed order. Empty score (0,0). Record direct stem agreements even on failures, without testing their significance.

Use Python Random seeded by big-endian SHA256(W526|arm|case), cases 0..998. N independently shuffles each panel payload in natural panel order, restarting from original each retry until no adjacent equality including the 66 join. T pools the 13 middle letters, shuffles once per packet and splits 5/6/2, keeping heading and final word fixed. Recompute tags and rescan all 36 in each replicate. Require ≥1 exact panel and both inclusive plus-one upper tails passing Holm .05 over two contrasts. No exact panel closes only this template, a nonsignificant survivor is inconclusive. Replay by independent equality signatures. Require complete synthetic positives for all trials and rejection of a changed last stem letter against each. Also break a middle repeat and violate injectivity. No plaintext inference from crib compatibility.

### Follow-up 1 — remove location assumptions

The primary result is zero. Before scanning elsewhere, allow the heading and clause to occupy any two ordered nonoverlapping contiguous payload windows of one panel with arbitrary gap. Also allow different panels, either assignment, under the same alphabet. Count exact hits and unrestricted matches of the mandatory seven aligned cells, and test the clause in isolation anywhere. Report a structural upper bound even when intervening words vary by enumerating every nonoverlapping pair of seven-cell payload windows, either order, across all panels. Record longest common contiguous run and maximum aligned agreements. An exact match here only reopens compatibility outside the fixed starts. Independently replay with signatures and occurrence lists. Test a synthetic separated pair and a broken prediction. No new significance claim.

As a stricter control for the original middle shuffle, permute letters inside each of the three middle words independently in reading order (arm I, same seeds and count). Report the same score. Check analytically if the fixed stem forces the result for every such permutation, even arbitrary replacement of all three middle words at fixed lengths.

### Follow-up 2 — arbitrary intervening glyphs

Location freedom alone failed. Allow each of the 28 letters to occupy any strictly increasing payload position on one panel, leaving every other glyph unconstrained, including between letters. This subsumes separators, unused cells and arbitrary heading and clause gaps. Test a necessary condition first. With ≥14 cells between the two stems (T and 13 middle letters), a common ordered subsequence of length seven must fit on opposite sides. Compute its maximum by LCS and independently by increasing chains of equal positions. This bound ignores distinctness. Also compute with zero gap. For the full template use all positions of every repeated type, choosing increasing tuples of equal signs and checking distances to already placed positions. If those fit, verify singleton placements and all inequalities by exhaustive ordered extension. Independently enumerate by scanning letters in order, filtering by future counts. Test the final clause alone under the same freedoms. Test both initial modes, positive with interleaved filler and negative with one required sign missing. Report existence only, no free plaintext or extension to a key, no promotion for a relaxed match.

### Follow-up 3 — isolate the necessary repeats

A pair of equal seven-letter subsequences can in principle occur with skips. To separate that fact from evidence for this wording, test every subset of repeated letter classes in the 28-cell arbitrary-skip model. Keep the 28 ordered slots. Require equality within the selected classes, leaving other slots free and allowing different classes to coincide. For initial tags, S requires only the two initials and s is free. Count feasible subsets for each panel by size, the largest feasible subsets, and all inclusion-minimal sets impossible on every panel. In particular ask if any five of ONGELMA's seven heading-to-final ties can coexist with all middle obligations. For that last test release only the two other final cells and keep every other required equality. Enumerate the 21 choices per mode per panel. A universal obstruction still excludes even a many-to-one deterministic code with the specified tags, under these freedoms. Replay with a second decision procedure. Verify against brute force on tiny packets. No inference about encoders that change output on repeated types.

### Follow-up 4 — sensitivity to damaged cells

Measure contradictions without fitting a key. On all 36 fixed trials, and all ordered placements of both blocks within one payload from Follow-up 1, form a graph on the 28 observed cells. Join a pair iff equality of their types disagrees with equality of their signs. The minimum number of cells to ignore is the minimum vertex cover. Report minimum and histogram per mode, and separately for the clause in isolation anywhere. Verify by a distinct grouping DP that never selects a substitution alphabet. For comparison allow merges of unlike types (only split edges) and allow splits of like types (only merge edges). For the fixed placements also forbid ignoring the heading, then count minimum omissions among the remaining 20. A positive minimum rules out that many minus one damaged cells in the stated observation model. No decoder or post hoc significance. Test clean and damaged controls and brute-force small graphs.

### Follow-up 5 — calibrate clause-only coincidences

The relaxed standalone clause matched three panels. This was selected after seeing those results, so it cannot earn a signal. To gauge how often such coincidences arise, allow the same unconstrained subsequence placement of the 20-letter clause alone. Count distinct panels admitting either exact mode, with no union across packets. Report descriptive inclusive upper ranks for the panel count against the same 999 N, T and I draws, using both modes anew in every packet. Check observed decisions against Follow-up 2 and a fresh subset of null decisions by a second method. For the actual matches measure minimum inclusive span, fewest breaks inside words (a jump >1), and smallest possible maximum jump, each optimized separately. Independently validate optima and example coordinates. A within-word break count of zero would allow the entire clause as intact words separated by arbitrary gaps. Even this would leave the heading unverified.

### Follow-up 6 — direct certificate for N and A

Follow-up 3 found N and A alone suffice. Enumerate every four-occurrence subset of every rank, then every ordered pair of such subsets, even permitting a common rank if disjoint. Check the eight slots 1,6,9,11,12,20,22,27 of the 28-letter string in zero-based text coordinates. Record counts surviving the order NAANANNA, then minimum separations, then edge margins. Recheck by matching the eight positions greedily for every ordered pair of labels. Also test reversed payloads (order reversal exchanges the two labels but does not preserve all separations). Determine how many of the 13 middle letters could be deleted, preserving order of all other slots, before the N/A obstruction disappears. Retain all four N and four A cells for this deletion diagnostic. If even pure order fails, the same obstruction applies to arbitrary positive spacing, independently of length. Use planted minimal witnesses and an independent count of all slot subsets. Report necessary conditions only.

### Follow-up 7 — reorder the middle freely

Only E3 retains the N/A order. Two E3 reverse matches make it worth checking whether the obstruction merely reflects word order or direction. Keep the two stems and heading T. Let the 13 middle letters appear in *any* order, with arbitrary unused cells between every pair of letters, on the same panel, both forward and reverse. First enumerate increasing pairs of equal ranks spelling two seven-cell subsequences with at least 14 free cells between and seven distinct ranks. For literal letters require room between them for T followed by the middle multiset. The six types O,N,E,M,A,T require respectively 1,2,1,1,2,1 middle copies in addition to heading T. For a superset covering either mode drop the S,U,Y constraints and allow those five cells to be arbitrary. The six required middle types are all noninitial except O in the supplied text. For initial tags this relaxed check covers word reorderings preserving which letters are initial, including all six whole-word permutations, and any reordering retaining those same tags. It need not cover arbitrary letters retagged after moving. Also check the complete original on reversed payloads and the one-letter deletion suggested by E3 (U at slot 10) forward, by the two skip procedures. Require a fully compatible placement for any reopening, no promotion. Replay chain counts at every cut using a separately oriented enumeration and test a planted reordered middle.

For the fully retagged middle also test a necessary weaker bound. Of the seven non-O middle occurrences just listed, at most three can change to initial, so at least four must be supported. If any survive, test exact feasibility by enumerating the three initials as an ordered triple and checking multiset capacity at the remaining ten slots in runs of 4,5,1. For a required proof of nonexistence it suffices to show a necessary relaxation fails. Treat arbitrary survivors as unresolved unless exact.

### Follow-up 8 — check power of the full two-tail rule

Both primary scores tie every shuffle. Confirm that the complete decision rule detects a true placement. For each of the four mode/start combinations draw 24 fresh nine-panel synthetic packets with the same lengths, leading head and 83-rank range. Fill by uniform steps excluding the previous rank, except for one panel (case mod 9) with an injected uniform distinct encoding of the 28 slots and conditioned adjoining filler. For each, change just the final sign to a previously absent sign (negative). Keep all panels in the search. Re-run both tails at 999 draws for positives. For negatives an empty score forces both inclusive tails to 1 without enumeration, otherwise run both. Require ≥18/24 positives, ≤2/24 negative calls per combination. Seeds as above with serial case 0..95 (literal then initial, 9 then 25, case 0..23), arms P, PN{serial}, PT{serial}. Check T analytically as well by counting all distinct middle strings preserving each planted equality signature, with both test modes and unchanged heading and last word. Validate by exhaustive within-word permutations. These are calibration controls, no recovery credit.

### Follow-up 9 — preserve the two stems and bound middle damage

The negative with arbitrary gaps and the survivors after scrambling and retagging leave a sensitivity question. Keep all eight heading and seven final cells exact. Allow arbitrary unused glyphs anywhere in forward payload order. Keep 13 ordered slots in between but ignore the constraints on any subset of them, including all their ties. Preserve the original letters and tags on all retained cells. For each panel and mode compute the maximum number of retained middle cells, or report impossible if even the two anchors and slot capacity fail. This tests damage to intermediate material with tags fixed, not a reconstruction. Bound the maximum with a subsequence DP on heading-bound middle slots, granting every other slot free credit, then check attainability by exact equality conditions. Independently validate the extremum by testing subsets of middle positions. No promotion or significance test.

## What was run

Run from the root with `python3 -B scripts/work/W526/<name>.py`, using Python 3.9.6 standard library. Run in table order for dependencies. The receipts are under `results/work/W526/` with corresponding names except for screen → primary. Durations are elapsed seconds measured inside completed scripts, including checks. They overlap where two jobs ran together. The final verify.py check passed, including coordinates and receipt comparisons. The 14 results files total 313,933 bytes, largest 241,407.

| Script | Work | Seconds |
|---|---|---:|
| screen | physical and layout check, controls, 36 actual trials, 1,998 packets | 4.25 |
| replay | independent triangle decoder, signatures, N/T/I | 5.91 |
| locations | full window enumeration and equality joins | 4.36 |
| skips | ordered positions, LCS, equality chains, two searches | 23.47 |
| obstructions | subset tests and 2,816 tiny searches | 16.37 |
| damage | graph checks and 7,776 tiny instances | 33.49 |
| clause | clause-only search and calibration | 302.08 |
| null_replay | independent bitset tests on the same 2,997 clause packets | 136.80 |
| certificate | N/A quadruples and deletion subsets | 0.35 |
| reorder | forward and backward anchor chains and capacities | 5.49 |
| retag | redivide scrambled letters into 5/6/2 | 28.71 |
| check_clause | independent placement counts, metrics and retag witnesses | 14.20 |
| power | 96 positive/negative pairs | 426.84 |
| middle | damaged middle positions | 12.74 |

The first setup attempt used an unavailable Python command and then an unsupported strict zip option. The pre-run calculation of 15 bound cells corrected an initial placeholder in the plant assertion before scoring. Two slow preliminary skip and subset searches were interrupted after partial results. The completed reruns prune a branch when even the earliest remaining copies of already constrained letters cannot fit. A tuple-count syntax error in the re-tagging control was corrected before the Eye sweep. The first clause-only run completed the actual counts and N before being interrupted during T. For the complete rerun, singleton slots in nulls are checked in order of tightest available range, with all positional constraints enforced. No change to decision thresholds or inputs.

## Results

### Fixed screen

The physical rows, CSV, JSON and native cuts agree for all 1,036 triangles. Each second pair starts at raw index 26, body 25. The two sets of body spans were [1,9) with [9,29) or [25,45). The initial tag only splits the third S in SYSTEM from the two word-initial S occurrences. All other repeated letters keep the same initial status. Both modes bind 8 middle and 7 final cells from the heading.

| Clause start | Distinct panels fitting heading | Through middle | Exact | Correct final forecasts out of 63 per mode |
|---|---:|---:|---:|---:|
| 9 | 9 | 0 | 0 | 2 |
| 25 | 9 | 0 | 0 | 0 |

At start 9, E4, W4 and E5 already merge L (5) with S (9). In the other six, A at 7 disagrees with A at 10. At start 25, A at 7 disagrees with A at 26 on all nine. The only correct final forecasts are W2 N (2,23) and E3 M (6,27), both in the immediate placement. Each comparison appears in both modes. No panel reaches five. See primary.json for every first conflicting pair.

The panel score was (0,0). All 999 N and 999 T packets tied, so both raw and Holm-adjusted p values are 1. N used 34,954 panel shuffle attempts for 8,991 accepted shuffles. The replay matched packet and score digests. All 999 I scores also tied. The statistic is at its minimum in every draw. Once the stems disagree, **every** fixed-length middle replacement fails. Thus the shuffles do not rank the wording among competing phrases. All 36 full-length panel plants passed and all 36 each of final changes (ONGELME), broken middle A repeats and G/N mergers failed.

### Follow-ups 1–3 and 6 — why moving the text fails

- Of 34,348 ordered same-panel block placements per mode none works, with at most three aligned stem agreements. Even ignoring block edges, the 46,143 unordered disjoint seven-cell pairs within panels have at most three agreements and no contiguous agreement longer than two. Across panels, 38 of 717,824 ordered block placements match the seven cells, but none matches the template. The clause alone fails all 847 contiguous payload windows per mode.
- Permitting skips, maximum shared subsequence lengths with 14 reserved cells are 7,7,10,6,10,10,8,8,8 in natural order, ignoring distinctness. These are upper bounds for the repeated stem. Neither mode fits the joint sequence anywhere. This holds even allowing different types to coincide. None of 378 tests retaining five of seven final ties and all earlier repeats succeeds.
- Across nine panels and 512 subsets of nine repeated classes per mode, the largest feasible subsets have six literal or seven tagged classes. The only two-class obstruction common to all panels in either mode is **N and A**. This means their combined demands fail everywhere. Individual panels can have additional simpler failures. The full minimal lists are in obstructions.json. The replay checked maximal passes and minimal failures, which determine all smaller passes and larger failures by monotonicity.
- The eight required text positions spell NAANANNA, with successive minimum distances 5,3,2,1,8,2,5. Among 1,464 ordered pairs of four-occurrence subsets per direction (including overlapping candidates before order filtering), just nine have the required order, all on E3. None has the forward distances. A separate subsequence count and earliest-position scan agree. Removing U at slot 10 is the only one-slot deletion among the nine non-N/A middle cells that suffices for that pair. For example E3 body positions 5,11,15,16,27,35,40,55 leave no room for U between 15 and 16. All 512 deletion masks were tested per panel and direction. Dropping U still fails the full forward template. Two reversed E3 placements meet the N/A constraints, but no full reversed template works.

### Follow-up 4 — minimum cells to ignore

| Minimum omitted cells | Literal | Initial tags |
|---|---:|---:|
| Fixed 28 cells, best of 18 placements | 15 | 14 |
| Fixed with all heading cells protected | 16 | 15 |
| Any ordered same-panel pair of contiguous blocks | 12 | 11 |
| Any contiguous clause alone, out of 20 | 7 | 6 |

Minimum vertex covers count only the positions needed to remove all conflicting pairs. A separate DP groups cells by type and tracks only signs shared between groups. Even allowing distinct types to merge gives the same unrestricted block minima of 12 and 11. Allowing one type to split into arbitrarily many signs instead gives zero omissions on 318 block placements per mode, but still requires at least one omission at the fixed starts. These figures concern the observed cells alone.

### Follow-up 5 — separating the clause from its heading

With arbitrary skipped signs the 20-letter clause alone has many embeddings. Each optimum below is measured separately. The jump is the difference of consecutive clocks. A word break here means a jump greater than one *inside* a word.

| Panel and mode | Embeddings | Shortest span | Fewest inside-word breaks | Smallest maximum jump |
|---|---:|---:|---:|---:|
| W2 initial | 341,720 | 91 | 7 | 25 |
| E4 literal | 92,685 | 105 | 10 | 15 |
| E4 initial | 687,075 | 105 | 9 | 15 |
| E5 initial | 28,191 | 98 | 7 | 16 |

The independent count and all optima agree. The second null implementation represents possible placements of each letter class by bits, intersecting permitted positions and forbidding reused ranks. No embedding preserves intact words. The observed three panels were equalled or exceeded in 968/999 N, 949/999 T and 939/999 I packets. The descriptive upper ranks are .969, .950 and .940. Both implementations matched all 53,946 binary decisions by digest. Clause-only compatibility with free skips is common in these controls.

### Follow-up 7 — changing the order

There are 6,620 distinct-rank paired stem placements per direction allowing 14 cells between them, before checking T and the middle. At most four of the seven non-O heading-bound middle occurrences can fit forward and five backward, even ignoring their order. This excludes every ordering of SAUNA, SYSTEM, ON, and all 259,459,200 distinct permutations of the 13 middle letters in literal mode with arbitrary skips. It also excludes permutations carrying original tags with the letters.

Reassigning initials after scrambling changes the constraints. Only 209 forward and 364 reverse anchor pairs pass the four-copy bound. For each distinct available T rank the first occurrence suffices because every later choice leaves a shorter suffix. Of 1,456 eligible anchor/T combinations, 6 forward on W3 and 42 reverse on E3 and W3 admit a re-tagged scrambling. These counts include related placements. The first examples, read as the forced 5/6/2 pieces, are `AUEYO MSATNS NS`, `AUYSN NOSTEM SA` and `AUASS MYOTNS NE`. These are permutations of the supplied letters. None reproduces the words or supplies a reading. The retained examples use zero-based directed payload indices in retag.json. A separate signature check verifies each.

### Follow-up 8 — calibration

In all four combinations 24/24 whole-packet positives scored (1,15) with p = .001 for each contrast, and 0/24 altered packets passed. All negatives had zero exact panels. Each plant uses synthetic rank 66 as its fixed head, without needing that rank to be the chart index of value 66. The 96 positive calibrations used 191,808 null packets. These controls demonstrate power for an exact local pattern under simple filler. They do not model general cryptographic recovery.

For a fixed successful window, prefix equality pruning over the middle multiset leaves only 2 of 259,459,200 distinct strings for a literal target and 6 for the tagged target, counting either test mode. With the three word inventories fixed this drops to 1 and 2 out of 43,200 by independent enumeration. U and Y have no repeats, and the tagged internal S is another singleton. Thus the literal wording cannot be identified uniquely even by a perfect local equality match.

### Follow-up 9 — intact anchors with a damaged middle

Maximum middle cells retained out of 13, with arbitrary skipped glyphs and all 15 anchor cells required, are below. The dash means even the anchors lack room or fail equality. The bounds use the longest nondecreasing sequence of position offsets among compatible heading repeats, with all five other cells granted as free successes. A forward search tests attainability and a backward subset search verifies the optimum and excludes one more retained position.

| Mode | E1 | W1 | E2 | W2 | E3 | W3 | E4 | W4 | E5 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Literal | 4 | 5 | 6 | — | 8 | 7 | 6 | 7 | 6 |
| Initial | 4 | 6 | 6 | — | 8 | 7 | 7 | 8 | 6 |

Even with this freedom, at least five middle cells must be disregarded. This lower bound is attained in both modes. Because N and A alone already conflict, a surviving set must relinquish at least one of their middle occurrences. Witness indices are in middle.json, with body clocks starting at 0 for the head and retained middle offsets starting at 0 for the first S.

## Limits

The negative concerns two repeated-type rules and the specified strings. The order and damage bounds require one forward panel, one glyph per retained letter and the same type producing the same label. Arbitrary skips are extra freedom in where to place the supplied letters. They give no evidence of real separators. The result leaves open other wording, contractions, changing alphabets and stateful encoders. No selected decryption, fitted Eye key, plaintext claim or recovery-gate run. All additional searches were exploratory. No additional p values qualify for promotion.

## Next

None within W526. The supplied text already fails a necessary eight-cell check even with arbitrary skips. More location or middle-shuffle trials cannot repair that contradiction. Testing a new encoding or changing the wording would need a separate hypothesis.

WORK_SUMMARY id=W526 verdict=NOTHING readable=no gate=none eye_data=yes minutes=30
