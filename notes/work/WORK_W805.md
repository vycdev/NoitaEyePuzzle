# W805 — Which parts of a shifted match can be trusted as copied letters? (Codex worker, GPT-6, 2026-12-15 01:26:14–02:23:05 UTC)

## Result

**UNCLEAR.** The filter kept 71 proposed letter ties in seven Eye runs, all within the published repair.
It retained a genuine eight-letter stretch in 3,839 of 4,000 interrupted practice packets, yet 3,089 of 3,865 nonempty packets still had a wrong tie.
With uninterrupted copies, only 36 of 3,966 nonempty packets had an error. A single substitution can hide inside a perfect 44-position relabelling.
Stricter repeat cutoffs alone failed on fresh packets. Using the exact practice design cut errors sharply, but the eyes cannot support four such disjoint 44-letter copies under the assumed deck actions.
No specific Eye tie is established as true. No text was decoded.

## Test as fixed before running

All nine panels and the published windows were already exposed. This is a Tier 1 test of a rule for choosing direct letter ties. It neither fits a key nor tries to read text. The W805 queue and batch 53 specify the screen. The job owns only this note, scripts/work/W805, results/work/W805 and generated/work_W805.

Targeted checks of notes/IDEAS.md and data/research-map.json for shifted matches, interrupted copies, repeat-rich windows, trimming, WINDOWIMPLY, SCHEDPRICE and the named jobs found earlier precision and end-trim tests including 1311 TIETRIM, 1760 COPYTRIM and 1969. W785 follow-ups 9–11 measured repeated holes and four-place trimming on prescribed source geometries. Here both rules rediscover matches after **random, disjoint, interrupted inserts**. A diagonal means a panel pair and a fixed difference between their position numbers. We test two repeats spanning a cell and veto inconsistent overlaps, with the packet as the error unit.

* Use W785 inputs.py checks on data/derived/messages.json and trigrams.csv, the two full Kalevala books under data/reference_texts (English PG5186 and Finnish PG7000), results/work/W671/deck.json, results/eye_passage_context_atlas_20261029/ATLAS.json and results/schedprice_2027_20261128/TIES.json. Replay rounded descending swaps from 234899046, verify D9 and D, the singleton, dealt c0, 66,5 and shared openings. Natural E1 W1 E2 W2 E3 W3 E4 W4 E5 order. c0 stays external. Reset D at c1 for every panel. This item fixes that start and uses existing encoders.
* In each of EN27/FI30 × NC50/NC100 generate 1,000 independent matched triplets. Use Python Random streams labelled 805, arm, language, law and index. In a triplet share a fresh W773 N text packet (opening and fork rules, no atlas), W767 key and placements. Sample eight of nine panels in order without replacement, pair successive entries and copy from first to second. For each draw independent uniform raw starts c50 through last c minus 43 inclusive, redrawing **both** if equal. Leave N intact in the no-insert arm. In the uninterrupted arm copy all 44 letters. In the interrupted arm also replace one target per pair at a uniform zero-based offset 10..33 by a uniform different letter, including space in the alphabet. Check N before insertion. Allow an insert to change the c50 parting, with no conditioning after insertion. Verify 25 full encodings per arm and cell by independent card positions, and check all lengths and no adjacent repeats.
* W785 scan.cpp on every pair and nonzero offset from c1, both signs. Take every inclusion-maximal bijective interval with length ≥25, length minus distinct labels ≥3 and ≥1 unequal glyph pair. Compare complete lists including repeat counts to seed.cpp on every packet. Plain retains a four-place trim on both ends. Interior additionally requires two **distinct ordered pairs** of glyphs each occurring strictly before and after the position within that same untrimmed hit. Combine by union per panel pair and signed shift. For interior remove every cell under ≥2 original hits on that diagonal whose combined forward or inverse assignment conflicts, even if a covering hit did not itself nominate the cell. For each rule discard remaining contiguous runs shorter than eight. No bridging, implied links or other removals. Check filtering by a separate implementation and the pre-length plain totals by W785 endpoints.py.
* Count each retained pair once against literal letters. Useful means some eight consecutive true retained cells wholly within one planted interval on its diagonal. Count false pairs, packets with any false pair, paired losses of useful, clean and nonempty packets, and where errors arise (changed cell, outside interval on its diagonal, other diagonal). For W785 selection.py report repeated holes anywhere, on original hit diagonals and on retained diagonals, also at retained centers and with the full 29+5 flanks retained. Check both hole searches, compare actual flank letters when available. Run 99 W773 N3 no-double opening/fork controls, then eyes, also eight global body relabellings and eight deck head shuffles preserving dealt cards. Compare direct runs to trim_edges only, converting coordinates by +1. Two fixed rules, descriptive counts, no discovery claim.
* **Decision fixed for interior.** For each language and activity require ≥200 useful interrupted packets, ≤5% of nonempty packets with any error separately interrupted and uninterrupted (empty denominators fail), interrupted packets with errors ≤half the plain count, and ≤10 nonempty no-insert packets. TOOL only if all checks pass and at least one interior Eye run remains. NOTHING if none remains. Otherwise UNCLEAR. No tie is certified by these frequencies. An incomplete check stays UNKNOWN. Follow-ups cannot change this decision.

### Follow-up 1 — which errors are invisible to the relabelling?

Fixed after the first practice cell suggested most failed packets retain the changed letter. Independently regenerate all 4,000 triplets with W785 source_replay.py, saving and rewinding the pre-key random state for its position-based encoder. Match the concatenated text and glyph digests, independently regenerate N3 and recheck all counts driving the decision from the seed index. On these same packets separate the two interventions in a 2 × 2 comparison (neither, overlap veto alone, spanning repeats alone, both). Keep trim four and length eight throughout. Record whether each inserted change is inside a fully bijective 44, whether its removal alone restores that map, and whether its glyph pair occurs elsewhere in the 44. Also check how often the changed cell survives inside a run even when the map on 44 fails. Compare the same locations on uninterrupted mates. Give a literal counterexample if one survives, verifying its framing and glyphs. This diagnoses the original errors, with no second chance at calibration.

### Follow-up 2 — keep only cells common to all possible insert placements

The replay found whole 44-letter maps hiding a substitution. Test whether the known insert design itself supplies enough information. This is a new, conditional diagnostic. It does not change the W805 rules. Fix it before computing any candidate placement.

On each diagonal found by the W785 scan, try **all** starts permitted by both lengths and c50, without requiring the candidate to overlap the hit. Allow no edit if the full 44 is bijective. Allow each offset 10..33 if both flanks separately admit bijections and the ordered glyph pair at the gap did not occur on its left. With a fixed distinct reader for each letter, after identical earlier letters the two decks are related by a fixed relabelling. An already observed pair at the change would imply identical reads. These are necessary tests only. For each admitted placement mark its cells except a possible edit, intersect the marks over every placement, return nothing for no candidates, then intersect separately with plain and with interior. Keep consecutive runs of ≥8. If this diagonal really contains an insert of the specified form, every surviving mark must be true. Different diagonals are a separate risk. Do not assume the planted pairing, locations, arm or letters when choosing. Do not complete other ties.

Test the two variants on 1,000 **fresh** matched triplets per cell, stream 'placements', and 99 new N3 packets. Compare the same checks to the paired plain baseline. Count placement alternatives, retention and any errors on and off inserted diagonals. Require every true placement admitted even when it did not supply a hit. Check the placement list by independent pairwise conflict intervals and direct maps. Check both scans throughout and 25 physical packet replays per arm and cell. Apply both variants to eyes only as an illustration of dependence on the 44/10 design. Use the same descriptive thresholds. Even a pass cannot certify the design on the eyes.

### Follow-up 3 — can the placement assumptions hold together?

The common-cell test passed the numerical checks on the specified practice cases. Before trusting its transfer, test a necessary condition of that design on **all** diagonals, including ones missed by the hit finder. On the eyes and 99 new N3 packets (stream 'matching'), list every pair of panels that admits at least one 44-letter placement with starts ≥c50, nonzero shift and zero or one change with ten protected letters on both sides. Compute maximum disjoint pairing. Cross-check by testing all 945 pairings of eight of nine panels. Report both the permissive union and the two separate arms. Fewer than four disjoint pairs excludes this particular joint template under distinct readers and fixed actions. Four only passes a necessary test. Verify all inserted cases on 25 fresh triplets per cell, test relabellings, and independently enumerate Eye edges by direct scan of starts and flanks.

Vary the minimum length over 25..48 inclusive, with zero or ten protected letters per end and first possible start c1 or c50. Use the same change test. Report the longest minimum compatible with four disjoint pairs and marks surviving on plain trims per menu, no significance test. Longer placements add no marks to the intersection and cannot invalidate any forced mark under these assumptions. A longer feasible placement contains a feasible minimum-length window with at most one change, either unchanged or with the required padding on both sides. A mark required by all such windows must belong to that longer placement and cannot be its change. The weaker menu tests sensitivity only.

### Follow-up 4 — remove supplied shifts and test variable lengths

With starts after c49, 36 was the largest minimum length allowing four disjoint placements on these eyes. This selection is retrospective. Fix the following stress test. Take 2,000 new matched triplets per cell, stream 'variable', otherwise as above but length independently uniform 36..48 for each copy and the single change anywhere in it, including either end. Require no supplied pairing, starts, length above 36 or arm. For a known minimum and at most one change, the window argument in follow-up 3 lets us test only length 36. Apply two filters to the same plain trim (≥8 after filtering).

1. Local keeps cells common to all candidates on that diagonal (starts ≥c50, minimum 36, no protected ends).
2. Global additionally requires the panel pair in **every** feasible matching of four pairs and the shift to be its only feasible shift. No feasible matching means abstain. A full inserted packet satisfying the assumptions must have all global marks correct. This argument makes no claim on the no-insert control. Count local marks on unsupported shifts, mandatory pairs and surviving runs. Independently check mandatory edges by deleting one and testing maximum size. Compare both scans on all packets, physically verify 25 per arm and cell and check direct placement lists on samples. Use the same descriptive thresholds scaled to sample size and show exact eye runs. Enumerate globally forced plain-trim runs across the entire retrospective 96-setting menu on eyes. A contradiction or absence of forced ties only concerns that premise or this necessary test, respectively.

### Follow-up 5 — can the wrong tie be changed without changing what the filter sees?

The example above is a single failure. On the original 4,000 interrupted practice packets try **every** allowed substitution at every allowed offset, one target panel at a time with all else (including its uninterrupted mate and key) fixed. There are 24 × 26 or 24 × 29 choices per copy, including the draw itself. Keep alternatives with the same full within-panel equality pattern from c1, and require the original and alternative target to have no literal 25-glyph substring shared with another panel at unequal clocks. This additional sufficient precaution prevents a change to the unequal-glyph condition. The other tests use only within-panel equality and therefore have identical results. If the literal check fails, skip that alternative. This tests ambiguity in the filter's input. The enciphered messages themselves can differ.

Count copies and packets where the inserted error can move to another offset, where that toggles a retained tie, and where the draw can cross from clean to wrong or vice versa in one such move. Distinguish plain and interior, checking actual letter changes on all incident retained edges, including unrelated alignments. Use two derivations, one from the slot permutations and one from a new physical pass or label transport through the common suffix. Re-scan one alternative per packet where a whole interior decision toggles. Only report certified instances, with no universal frequency bound. No eye fit.

### Follow-up 6 — test the premise behind the 19 surviving W1/E2 pairs

Only four of the 96 retrospective settings forced a plain-trim run. All four gave W1 c64..82 against E2 c74..92. Before treating this as a possible conditional implication, recheck the necessary matching premise with the W785 two-swap bound for NC. For each window of minimum length 34, 35 or 36 with starts ≥c50, no or ten protected letters per end, enumerate every allowed placement on the eyes and require the pre- and post-change partial maps to extend to permutations at distance ≤2 transpositions, with the old map disagreeing at the proposed edit. An unchanged placement still requires one bijection. A single edit cancels the shared shuffle, leaving a product of the two letter swaps up to relabelling. Use W785 gaps.py direct and exhaustive tests, including tiny exact controls. Repeat on 25 fresh variable-length interrupted and uninterrupted cases per cell ('swaps'), verifying each actual insert has a valid subwindow and every global mark is true. Recompute the disjoint matchings and forced plain runs. A zero rules out only this particular source assumption for NC. A surviving mark is conditional on the assumption, selected on these eyes.

### Follow-up 7 — true repeated holes as a positive control

None of the primary letter packets supplied a true W785 repeated hole. A logical obstruction predicts the interior filter can never retain both entire flanks. Verify it by proof and by positive controls. In each language and activity use new W773 N packets and four copies as in W805, but condition the first change offset to 29..33 to fit the 29+5 flanks. Independently sample W767 keys, replacing only the two first-gap letters' actions as in W785 conditional_replay.py. One of the two, chosen at random, exchanges the two slots to which the common shuffle sends their read cards. The other exchanges two uniform slots outside that pair. Both actions are legal and active, even in NC50. Keep keys giving the W785 event at that actual change. Screen using the common suffix and a relabelled local reset, then check at D on the full bodies. Use stream 'positive', 32 keys per text, stop at 400 accepted examples per cell or 1,000,000 attempted keys per cell. A cap is UNKNOWN for quota. Do not treat these selected cases as ordinary samples or estimate unconditional rates.

Compare each positive with the same conditional key and all four uninterrupted copies, and the same interrupted texts with the original unconditioned draw before the two actions were replaced. Check both scans, both W785 event searches, physical encodings and both filters. Count retained centers, both full flanks, any on both sides, whole packets wrong and successful detection of the planted diagonal. The positive tests measure whether a real repeated-hole copy could be kept, independently of its frequency.

### Follow-up 8 — could a stricter repeat cutoff rescue the rule?

Replace threshold tuning with a finite lower bound on packet errors. Fix the W785 hits, four-place trim, original overlap veto and minimum run length ≥8. Allow **any** one common monotone cell rule on these features of its hit and position, with any final minimum run length ≥8. Features are hit length, repeat count, distinct repeated pairs, number of unequal pairs (with multiplicity), distances from left and right ends separately and number of pairs spanning the cell. Also try the larger class adding two bits for whether the current pair itself occurs strictly earlier or strictly later. Monotone means that accepting a feature vector accepts any vector at least as large in every coordinate. This includes arbitrary increases of both trims, repeat thresholds and their combinations, with the original veto fixed.

Enumerate every contiguous Eye subrun of length ≥8 after only trim and veto. For each block B, require only the upward closure of its vectors and require length |B|. A rule retaining B as an entire qualifying run must accept that closure and use a length threshold ≤|B|. Therefore every practice error retained by the minimal rule also survives that rule. Compute the minimum such error count over all blocks per cell on 2,000 new interrupted packets per cell, stream 'dominance'. A minimum >100 makes a 5% nonempty-packet error rate impossible on that sample, since even the largest denominator is 2,000. A smaller minimum would not establish calibration. Replay using separate vector comparisons and direct runs, with two hit scans and 25 physical checks per cell. These are simultaneous finite implications on the tested packets. No inferential p-values or tuning the original verdict.

### Follow-up 9 — close the shorter-length transfer check

The two-swap test removed the premise of all four surviving settings. For each of the four start/padding choices in follow-up 3, step down from the longest minimum compatible before that test. Use the same two independent distance checks. Find the largest minimum length still admitting four disjoint pairs, then all minimum lengths down to 25 that could possibly force an Eye run. If no pair is mandatory at some length, stop that branch. Reducing the minimum by one preserves every feasible edge by shortening a witness at an end, so the intersection of feasible matchings cannot gain a pair. When a pair is mandatory check every nonzero shift and intersect marks only for unique shifts. Limit this additional computation to 900 seconds, with unfinished cells UNKNOWN. Give explicit placements for a surviving maximum, and verify any threshold independently by deleting edges or listing matchings. No new rule applied to the primary verdict.

### Follow-up 10 — include the choice of copy length in the calibration

Post-c49 starts and the longest compatible minimum under the two-swap bound still gave a W1/E2 run for either padding convention. This length was chosen on the eyes. Repeat that **entire choice** on fresh practice cases. For each packet and each padding (0 or 10), find the longest minimum in 25..48 admitting four disjoint pairs, with unchanged copies or one edit permitted. Abstain if none. Intersect over all matchings and allowed placements at that length, retaining only plain-trim runs of ≥8. Test the original interior subset as a nested diagnostic. There is no supplied length or pairing. An overestimate of the shortest actual copy can invalidate the reasoning about forced marks.

Use 1,000 fresh sets per language and activity ('adaptive'). Match the N source, key and eight ordered panels across five arms. Include the W805 interrupted, uninterrupted and no-insert arms and both insert arms with four independently uniform lengths 25..48. For the latter draw new unequal starts after c49 and change at one uniform offset from 10 through length minus 11 in the interrupted arm. Keep ten real protected letters at each end in both designs. Count useful packets, errors, no-insert outputs, overestimates versus actual minimum, and all errors when the chosen minimum does not exceed it (expected zero). Report the fixed numerical requirements separately per design and padding. No threshold selection. Compare 99 additional N3 packets. Cross-check all decisions using two directions of the permutation calculation, independent matching and length checks, both W785 scans and 25 physical checks per arm and cell. Compare to W785 gaps.py at the Eye thresholds and on practice samples. Limit the experiment to 1,500 elapsed seconds. An unfinished comparison stays UNKNOWN. No reassignment of the W805 verdict or specific Eye truth.

### Follow-up 11 — can selecting only one stretch avoid the accumulation of errors?

The monotonicity bound does not apply when the best eight cells compete against the others, and choosing one minimum for a whole packet overestimated many true lengths in the first adaptive cell. Fix a single local ranking without using any letters, assumed number of inserts or supplied shifts. Consider every length-eight subrun of the original interior. On its diagonal enumerate all placements of minimum length 25..48 as before, starts ≥c50, ten protected end positions, with the two-swap bound. For each minimum require both existence and agreement of **every** allowed placement on all eight ties. The passing minimum lengths must form an interval. Rank blocks by the number of lengths passing, then lower first passing minimum, then natural (p,a,q,b) order. Abstain on zero. Also report the conservative subset requiring at least eight different passing lengths, one per position as a fixed numerical threshold only. A packet can supply at most one block. No second-pair requirement. These are two diagnostics, no retuning or new primary verdict.

Use 2,000 new matched sets in each cell, 'single', the same five arms as follow-up 10, plus one substitution anywhere in the variable copies and a second independent change in each original 44 at a distinct uniform offset 10..33. The latter two stress the source assumptions. Keep the 5% and half-error checks, 400 useful and 20 no-insert thresholds, and count specific causes of error. Also require zero errors for a correctly chosen planted diagonal with true length at least the first passing minimum under the assumed edit model. Use direct dictionaries and conflict bounds in opposite orientations, both full scans and 25 physical checks per arm and cell. Independently check the chosen eight against W785 gap tests on eyes and a practice sample. Run 99 N3. This conditional exercise is about a smaller subset, never a proof of a copied Eye letter.

### Follow-up 12 — fresh confirmation and transfer of the one-stretch result

The first single-stretch group showed few errors under the strict rule but very few uninterrupted outputs. Before the full table and the Eye rank, fix a final independent comparison of **both** single-stretch cutoffs from follow-up 11. Use 10,000 fresh matched sets per cell, stream 'confirm', eight arms. Test the original 44 interrupted, uninterrupted and no-insert arms, then keep just the first pair in each insert arm. Also test four 25..48 copies as above with one edit each, those variable copies with only the first two interrupted, and the original four interrupted copies with an extra distinct edit in only the first. Keep 10 positions protected on both ends. Use the same supplied-key generator, two scans, 25 physical checks per arm and cell and an independent score comparison. Do not change the selector.

Report raw counts against the same criteria scaled to 10,000, with the mixed and single-pair arms as transfer tests. For each of two cutoffs, four cells and seven insert arms report a one-sided exact binomial upper limit on error conditional on nonempty and a lower limit on useful probability over packets. For the eight no-insert rows bound the nonempty probability above. Use tail .05/120 for simultaneous ≥95% coverage across all 120 statements by the union bound. Take upper 1 on zero denominator. Check inversion independently. A conservative confirmation of the original calibration would require all corresponding bounds to clear .05 error, .20 interrupted usefulness, .01 no-insert and the observed halving check. No language pooling, no threshold changes, no proof about the eyes and no promotion of the primary verdict. End this confirmation after 1,800 elapsed seconds if incomplete, leaving those comparisons UNKNOWN.

### Follow-up 13 — what does support from 28 through 33 actually cover?

The liberal one-block selector picked W1 c71–78 with E2 c81–88, supported for minimum lengths 28 through 33 inclusive. Its stricter version abstained. Before counting explanations, fix the final transfer audit. On the observed +10 diagonal enumerate every necessary-test placement of length 25..48 after c49 with ten protected letters per end. Report separately those omitting part of the block, changing a letter within it or requiring it intact. Cross-check both directions and W785's two distance tests, and exhibit any short contrary placements. Do not select or fit a key. Under this model a true 44 on that diagonal would imply support for existence at 44, so ordinary 44-copy accuracy need not transfer to this selected range.

In each cell take 10,000 fresh N texts and keys ('range'), with one planted W1/E2 +10 copy, equally likely directions and uniform possible first starts at raw c≥50. Match six arms within each draw. Use one protected change at length uniform 25..27, one and two protected changes at length uniform 28..33, uninterrupted at that same length, one protected change at 44, and no insert. In the two-change arm add a second uniform distinct edit, leaving ten protected positions at each end. Select by the fixed liberal rule across all panels. Count how often the winner uses that diagonal with the exact same support range, how often it then has an error, and how often the exact c71 start recurs. Record marginal results for that diagonal too. Verify every scan by both finders, all marks by the same direct/reversed checks and 25 physical checks per arm and cell. No rates transferred to the eyes. These are conditional stress tests at a chosen position. Allow 950 elapsed seconds for the comparisons. Mark unfinished cells UNKNOWN.

### Follow-up 14 — independently replay the rare exact-range events

The first two groups gave only a few winners at exactly 28..33, so verify their classification on all four streams instead of estimating a conditional success rate. Regenerate the same draws by W785's independent source and card-position code. Test W1/E2 +10 first. Matching the exact range requires an eligible interior block, existence at 33 and no placement at 34. On every potential match recheck the full-packet ranking by enumerating minimum lengths directly with W785's source-side exhaustive permutation test, separately from the fast width calculation. Retain the indices, block starts and error positions for all matching cases. Compare all counts affecting this comparison to follow-up 13, with no new packets or selector. Stop the replay at 900 seconds with any incomplete checks marked UNKNOWN.

### Follow-up 15 — conditional coverage of the original 71 pairs

Finish by applying the local necessary tests directly to each of the seven W805 runs, without selecting a new run or adding ties. Suppose, separately on each diagonal, that it contains at least one NC copy of length ≥25 with at most one change. Compare raw starts from c1 or c50 and either zero or ten protected positions at each end. For all 71 pairs distinguish absence of any compatible placement, possible omission from the copy, possible edit within it, and inclusion without change under every placement. A pair may have both a possible omission and a possible edit. Use exact 25-cell subwindows by the earlier argument. Independently check all placement lists with both gap tests and interval and map enumeration. On 25 new matched triplets per cell ('coverage') check these conditional assertions at all known inserted diagonals for both insert types, ignoring the no-insert arm where the premise is absent. This is a coverage audit conditional on an independent premise per diagonal. It cannot certify any actual tie or revise the seven runs.

## What was run

For a quick independent check of the primary Eye runs, repair comparison and decision arithmetic, run `python3 -B scripts/work/W805/verify.py`. It enumerates conflicting columns directly from the two input transcriptions and reads the four compact practice count files. It does not rerun the simulations.

Run from the repository root with Python 3.9.6, assertions enabled, and clang++ in C++17 mode. Scripts and compact results are in `scripts/work/W805/` and `results/work/W805/`. No bulk packets are required. The build products and a local copy of the input adapter's flat module layout stay under `generated/work_W805/`. The builder only compiles local sources. The commands below use at most two workers, one per language for the final comparisons.

```sh
sh scripts/work/W805/build.sh
for name in main diagnose placements matching global_check alternative swaps positive dominance shorter adaptive single n3
do
  python3 -B "scripts/work/W805/$name.py"
done
for name in confirm range_check range_replay coverage
do
  python3 -B "scripts/work/W805/$name.py" EN &
  en_pid=$!
  python3 -B "scripts/work/W805/$name.py" FI
  wait "$en_pid"
done
python3 -B scripts/work/W805/range_check.py eye
python3 -B scripts/work/W805/coverage.py eye
```

`common.py` redirects W785's output paths in memory. It uses W785's `experiment.py` and `replay.py` wrappers for the original C++ scans. The seed format is Python Random of `805:<batch>:<language>:<law>:<zero-based index>`, with 'main' as the primary batch. Within a matched triplet only the inserted text changes. N3 uses separate streams. The positive controls also accept EN or FI separately. For the larger runs the second language used the remaining common time allowance. The different start times have no effect on a completed stream. Times are elapsed seconds per successful script, including checks. Some jobs ran concurrently, never more than two CPU-heavy processes.

| Script | Work | Output | Seconds |
|---|---|---|---:|
| main | 12,000 practice packets, 99 N3, eyes and 16 invariance checks | inputs, four language/law files, decision | 57.30 |
| diagnose | Independent regeneration and four-way comparison | diagnose | 16.70 |
| placements | 12,000 new packets, 99 N3, eyes and invariances | placements | 68.41 |
| matching | 300 practice packets, 99 N3 and 96 Eye settings | matching | 13.88 |
| global_check | 24,000 variable-length packets, independent replay of the 96 settings | global | 150.88 |
| alternative | 10,560,000 single-target choices, all 4,000 original interrupted packets | alternative | 28.25 |
| swaps | 200 positive packets, 6 Eye settings | swaps | 320.41 |
| positive | 1,885,908 key draws, 1,600 selected positive cases and 3,200 mates | positive by cell | 711.52 summed |
| dominance | 8,000 new interrupted packets, 784 blocks, 2 feature sets | dominance | 71.47 |
| shorter | Four length searches, maximum and mandatory pairs | shorter | 9.91 |
| adaptive | 20,000 packets, 99 N3, two padding choices | adaptive and four cells | 481.78 |
| single | 56,000 packets, 99 N3, two cutoffs | single | 251.86 |
| confirm | 320,000 packets, 120 simultaneous bounds | confirm by cell | 637.83 EN, 638.18 FI |
| range_check | 240,000 packets at the selected shift, 24 Eye lengths | range by cell and range-eye | 349.98 EN, 347.61 FI |
| range_replay | Regenerate all 40,000 matched sets, check 135 possible matches | replay by cell | 134.34 EN, 132.77 FI |
| coverage | 200 practice packets and 28 run/assumption combinations | coverage by cell and coverage-eye | 48.79 EN, 48.38 FI |
| n3 | Independent direct scan of all 99 original N3 packets and comparison of the matching controls | n3 | 61.31 |

Two interface checks stopped early development runs. W785's replay expects a list of counts, and the independent no-insert tally initially omitted two zero fields that Python 3.9 distinguishes from explicit zeros. I fixed those representations and restarted the same streams. All interval lists, including repeat counts, agree. The standalone verifier also reproduced the primary decision. The 43 compact JSON files total 782,517 bytes. The largest is 295,044 bytes. The second input implementation rebuilt the keys and texts, matched all four concatenated glyph/text digests and reproduced the decision counts. It also reproduced all 99 N3 packets. Input hashes, book lengths, deck and body lengths are in `inputs.json`. All 64 N fork settings passed preflight, along with eight small scanner examples and 500 random checks. The first 25 encodings per cell and arm gave 300 physical replays in the main test. The changed c50 parting occurred in 30 matched triplets. All prescribed earlier shared openings remained intact.

## Results

The fixed test and Eye table below determine the verdict. Follow-ups 1, 5 and 8 explain the errors and bound what stricter filters can achieve. Follow-up 7 tests genuine repeated holes. The remaining follow-ups examine how much reliability comes from specifying the source of the copies. The final table maps the conditional results back to the original seven runs.

### Fixed test

A tie is a proposed equality of the two letters at a shifted pair of positions. The plain rule trims four at both ends. The interior rule also asks for two distinct glyph pairs spanning the position and drops conflicting overlaps. Both keep runs of at least eight. Each packet has nine bodies and, when seeded with copies, four of those copies. A useful packet may also have an error, even in the same stretch. Each row has 1,000 packets per arm. EN and FI refer to the English and Finnish books. The number gives the activation probability in percent for each letter in the W767 key law. Each letter has its own read slot and uses a common shuffle followed by one fixed swap if active. W767 checks that the just-read card cannot be read again immediately.

| Interrupted | Useful plain → interior | Plain packets wrong / nonempty | Interior packets wrong / nonempty | Interior useful and clean | False pairs plain → interior | Total pairs plain → interior |
|---|---:|---:|---:|---:|---:|---:|
| EN50 | 1000 → 962 | 993/1000 | 788/966 (81.6%) | 178 | 3812 → 1399 | 120960 → 49510 |
| EN100 | 1000 → 952 | 990/1000 | 746/962 (77.5%) | 216 | 3457 → 1226 | 117005 → 46050 |
| FI50 | 1000 → 965 | 991/1000 | 799/971 (82.3%) | 172 | 3545 → 1410 | 120240 → 49552 |
| FI100 | 1000 → 960 | 989/1000 | 756/966 (78.3%) | 210 | 3537 → 1245 | 118917 → 45500 |

| Control | Uninterrupted wrong / nonempty, plain → interior | Uninterrupted false pairs | No insert nonempty | No insert wrong packets | No insert false pairs |
|---|---:|---:|---:|---:|---:|
| EN50 | 322/1000 → 13/991 | 1258 → 122 | 63 → 27 | 47 → 14 | 588 → 132 |
| EN100 | 318/1000 → 6/993 | 1024 → 65 | 48 → 21 | 32 → 5 | 388 → 69 |
| FI50 | 327/1000 → 10/990 | 962 → 76 | 84 → 43 | 43 → 8 | 325 → 78 |
| FI100 | 348/1000 → 7/992 | 1015 → 47 | 90 → 46 | 38 → 7 | 258 → 46 |

Every cell passed the interrupted usefulness and uninterrupted error requirements. **Every cell failed** the 5% interrupted limit, halving the number of interrupted packets with errors and the 10/1,000 no-insert limit. No denominator was empty. These measurements give UNCLEAR because some Eye runs remain. All pooling below describes the samples only.

* Of 3,963 interrupted packets with errors under the plain rule, 742 became clean and nonempty, 132 became empty and 3,089 still had errors. Three clean packets became empty. Of 4,000 originally useful packets, 161 lost their last useful stretch, including 135 that became empty. The number of individual inserts retaining an eight-letter true stretch fell from 14,706 to 8,930 out of 16,000. Correct ties inside inserts fell from 457,358 to 183,657. The fraction wrong among **all** retained ties changed little, from 14,351/477,122 (3.01%) to 5,280/190,612 (2.77%).
* On uninterrupted copies 1,262 packets with errors became clean and nonempty, 17 became empty and 36 still had errors. Another 17 clean packets became empty. Useful packets fell from 4,000 to 3,963. Errors outside the insert on its own diagonal fell from 2,836 pairs to six. On interrupted copies that same error fell from 2,243 to 17, but 4,979 changed letters and 284 errors on other diagonals survived. The actual change accounted for 94.3% of the remaining false ties.
* With no inserts, 20 packets with errors became clean and nonempty, 106 became empty and 34 still had errors. Another 42 clean packets became empty. Literal equalities can occur naturally in both books. N3 has no underlying letters. One of 99 N3 packets yielded a run. At zero-based packet 61, W3 c76–96 aligned with E5 c26–46 under plain trimming, shrinking to c83–95 against c33–45 under interior. Neither run shares a direct pair with the repair. Direct comparison of conflicting columns confirmed all 99 scans. The two controls address different risks.

### Eye runs and the published repair

The full scans recovered all 18 original windows on 12 nonzero diagonals. After plain trimming, all 12 runs passed length eight. All 246 direct repaired pairs are present among the 269 plain pairs. The six extra fragments are E3/E4 c67→76 for 15, E4/W4 c90→93 for one and c102→105 for two, E4/E5 c74→75 and c90→91 for one each and c93→94 for three. No implied links were added.

Of the 269, 145 had at least two spanning pairs. The veto removed 61 of these and the minimum length removed 13 more. Each row below gives inclusive raw c. The arrows go from the first panel to the second. The last column counts surviving interior pairs in the repair.

| Panel pair | Shift | Plain stretches on first panel | Interior first → second | In repair |
|---|---:|---|---|---:|
| E1/E2 | +12 | 57–73 | — | 0 |
| W1/E2 | −25 | 66–82 | 71–79 → 46–54 | 9 |
| W1/E2 | +5 | 33–52 | 33–49 → 38–54 | 17 |
| W1/E2 | +10 | 64–82 | 71–79 → 81–89 | 9 |
| W1/E2 | +40 | 36–52 | 41–49 → 81–89 | 9 |
| E3/E4 | +9 | 67–86 | — | 0 |
| E3/W4 | +12 | 67–86 | — | 0 |
| E3/E5 | +10 | 67–86 | — | 0 |
| E4/W4 | +3 | 72–103 | 72–81 → 75–84 | 10 |
| E4/E5 | +1 | 61–95 | — | 0 |
| W4/E5 | −2 | 72–98 | — | 0 |
| W4/E5 | −1 | 38–62 | 42–49 → 41–48 and 54–62 → 53–61 | 17 |

All 71 interior pairs are in the repair, leaving 175 repaired pairs out. The four W1/E2 shifts reuse coordinates, so counts of direct pairs do not measure independent evidence. Both methods, including hole locations, were invariant in all eight label and eight deck-head replays. The screen assigns no letters and produced no candidate text to read.

### Follow-ups 1 and 5 — why a change slips through

On the interrupted draws, separating the tests gives the following counts. The veto alone helped more than requiring two spanning pairs alone. The tests together still admitted changes.

| After four-place trim, length ≥8 | Useful packets | Wrong packets / nonempty | All false ties | Of which actual edits | Eye pairs |
|---|---:|---:|---:|---:|---:|
| Neither | 4000 | 3963/4000 | 14351 | 10738 | 269 |
| Spanning repeats only | 3996 | 3824/3996 | 9080 | 8698 | 133 |
| Overlap veto only | 3978 | 3604/3982 | 8456 | 6821 | 185 |
| Both | 3839 | 3089/3865 | 5280 | 4979 | 71 |

For 4,392 of the 16,000 changed passages (27.45%), **all 44 positions** still fit a single relabelling. The changed glyph pair had no occurrence earlier in the insert and in these 4,392 cases none later either. Surrounding repeats can span a unique pair with no constraint on the letter it represents.

| Map test on the 44 | Copies | Changed cell kept plain | Kept interior | Same position kept on uninterrupted mate, interior |
|---|---:|---:|---:|---:|
| Whole map works | 4392 | 4389 | 2364 | 2362 |
| Works only after omitting the change | 8170 | 4420 | 2111 | 4341 |
| Even the two flanks disagree | 3438 | 1929 | 504 | 1889 |

For example, EN50 index 0 aligns E2 c55 with W2 c58. At offset 14 the letters at E2 c69 and W2 c72 are B and O, printing 73 and 42. The glyph pairs 58→64, 60→71 and 75→65 each appear on both sides. The filtered 25-cell run starts at c63→66. Physical regeneration confirmed this error.

The exhaustive single-target check kept 44,425/10,560,000 choices with identical full-panel equality patterns, including the 16,000 originals. None of these failed the literal-25 precaution. A change could move to a different position in 768 copies from 724 packets. This could flip a retained tie in 689 packets under the plain rule and **418** under the interior rule. In 35 packets an entirely clean interior output could become wrong, and in 20 a wrong one could become clean. No plain packet flipped as a whole by this test. Each of the 55 interior flips was re-encoded physically and rescanned. In EN50 index 8, changing W2's edit from offset 10 to offset 33 with M in its copy from E3 changed only two glyphs. All three interior runs stayed fixed and the wrong count rose from zero to one. The two glyph strings are distinguishable. The filter ignores the distinguishing information.

### Follow-up 8 — a bound covering more than the chosen cutoffs

If two distinct maximal hits on one diagonal overlap, a consistent union would extend both, contradicting maximality. Thus every cell under more than one such hit is vetoed. Each remaining position has an unambiguous original hit. There were 784 possible Eye blocks of length ≥8 after the plain trim and veto. For every block the script computed the least monotone rule keeping all its positions and used the longest length threshold compatible with retaining it. Any qualifying run in a different monotone rule contains at least the same obligations for that block. Direct prefix counts in C++ and position sets in Python agreed on every practice packet and block.

| Minimum wrong packets across all 784 blocks | EN50 | EN100 | FI50 | FI100 |
|---|---:|---:|---:|---:|
| Seven features | 554 | 533 | 556 | 454 |
| Add earlier/later repeat of current pair | 551 | 498 | 553 | 453 |
| Maximum allowed even with no abstentions | 100 | 100 | 100 | 100 |

Thus **no monotone rule in either class could meet the error target on these fresh packets while retaining an Eye run**. This includes changing the trim or asking for more spanning pairs under the original overlap veto. It does not cover rejecting overly long hits, choosing one best run, comparing distant contexts or using a different scan. The bound is deterministic on this finite sample.

### Repeated holes in the fixed test

W785's event has 29 positions fitting one map, a hole, and five fitting a second map. Both panels repeat the hole glyph at the same lag in 1..5. In at least one direction the hole glyph has a changed partner from left to right and another glyph changes with four distinct old and new partners across the two changes. This test is performed on the original bodies. Filtering concerns whether the proposed ties needed to interpret the event are still present.

| Arm | Events (packets) | On hit diagonals | On plain diagonals | On interior diagonals | Hole itself retained, plain / interior | Both complete flanks, plain / interior |
|---|---:|---:|---:|---:|---:|---:|
| Interrupted | 30 (28) | 23 | 23 | 9 | 11 / 1 | 1 / 0 |
| Uninterrupted | 12 (11) | 5 | 5 | 4 | 4 / 1 | 0 / 0 |
| No insert | 6 (6) | 0 | 0 | 0 | 0 / 0 | 0 / 0 |
| N3 | 0 | 0 | 0 | 0 | 0 / 0 | 0 / 0 |
| Eyes | 1 (1) | 1 | 1 | 0 | 1 / 0 | 1 / 0 |

All 48 practice events had some unequal letters on their flanks. E4 c90 against E5 c91 was the sole Eye event. Plain retained the full 29+1+5, interior none of those 35 direct pairs. A diagonal count alone need not include the flanks.

**Why interior must lose at least one flank position.** Every retained cell is four or more places inside a hit. Two retained cells at distance ≤4 must belong to the same hit. Otherwise each would also be covered by the other's hit and the overlap veto would remove it. Consecutive cells within a flank and the last left and first right cells (two apart) therefore all belong to one original hit if both flanks are complete. One bijection on that hit cannot give a changed partner across the hole. This applies even when the hole itself is omitted. Losing this event is inevitable under the rule and cannot count against the existence of a genuine interruption.

### Follow-ups 2–4 — what extra knowledge about placements buys

For fixed readers and per-letter slot permutations, applying the same letters to two decks transports a single map of their card labels throughout. At a different letter the reads must be at distinct slots. This gives the two flank tests and the restriction on the proposed change. Given a real insert on a particular diagonal, the set of allowable placements contains the true one. Retaining only marks common to all these placements protects against uncertainty within that diagonal. It cannot choose the right diagonal.

The placement test tried assigning every allowed edit even when the full map fit. One implementation used direct prefix and suffix maps. Independently, every conflicting pair of columns at i and j needs a gap in [i,j]. Intersecting these intervals and removing earlier repeated pairs produced identical lists. In the 16,000 fresh interrupted copies 14,673 were on discovered diagonals and just 534 had a unique admissible placement. All actual positions passed.

| Design known, 1,000 per arm | Interrupted useful, plain / interior with common marks | Interrupted error packets | Uninterrupted error / nonempty, plain | Uninterrupted error / nonempty, interior | No insert nonempty, plain / interior |
|---|---:|---:|---:|---:|---:|
| EN50 | 963 / 790 | 0 / 0 | 0/274 | 0/72 | 0 / 0 |
| EN100 | 970 / 809 | 0 / 0 | 0/277 | 0/77 | 1 / 1 |
| FI50 | 975 / 797 | 0 / 0 | 1/268 | 0/66 | 4 / 4 |
| FI100 | 973 / 809 | 1 / 1 | 0/285 | 0/66 | 2 / 0 |

Both variants passed the numerical requirements on these fresh packets. All errors were off the planted diagonals. None of the 99 new N3 packets retained ties. Applied separately per diagonal to the eyes, these tests gave 53 plain pairs (50 repaired) or nine interior pairs, E4 c72–80 with W4 c75–83. Their assumptions fail as a joint description.

**Joint check.** Even allowing shifts missed by W785, the only panel pairs admitting an interrupted 44 after c49 are E1/E4, E3/E5, E4/W4 and E4/E5. No pair admits an uninterrupted 44. At most two pairs are disjoint. Recursion over unused panels and enumeration of the 945 possible groups of four agree. All 100 interrupted and 100 uninterrupted fresh positive checks admitted their four plant pairs. None of 100 no-insert or 99 fresh N3 packets admitted four. The 16 relabelling and deck controls gave the same Eye decisions.

For minimum lengths 25..48, allowing up to one change, the largest minimum compatible with four disjoint pairs before testing the swap limit was 36 after c49, or 39 from c1, in both padding settings. Distinct shifts on the same pair cannot share a direct tie. Only a mandatory pair with one feasible shift can force any of these ties. Of the 96 settings, only post-c49 minima 35 and 36, each with either padding, forced any qualifying plain run. The same 19 positions appeared each time, W1 c64–82 with E2 c74–92. They depend on that selected premise.

| Variable 36–48, 2,000 per arm | Local interrupted useful | Local errors / nonempty | Global interrupted useful | Global uninterrupted nonempty | Global no-insert nonempty |
|---|---:|---:|---:|---:|---:|
| EN50 | 1140 | 8/1142 | 774 | 0 | 0 |
| EN100 | 1164 | 7/1167 | 799 | 0 | 2 |
| FI50 | 1127 | 6/1132 | 805 | 1 | 2 |
| FI100 | 1182 | 6/1190 | 815 | 0 | 3 |

Local decisions retained 963 ties on unplanted diagonals across these interrupted groups. Global decisions had zero wrong ties on all eight thousand interrupted packets, as required by the true-placement argument. On uninterrupted packets local decisions had 27 errors in 49 nonempty packets. Global decisions kept just one nonempty packet, correct in that case, leaving three groups with empty denominators. An apparently clean window often admits too many possible edits. The no-insert arm also gave a wrong global result in one EN100 packet. Neither comparison validates unconditional transfer.

### Follow-up 7 — retaining true holes

The conditioned generator reached all four quotas of 400 after 474,192 / 439,256 / 435,470 / 536,990 key attempts on 58,936 text sets in total. This uses the order EN50 / EN100 / FI50 / FI100 throughout. Both event searches found all 1,600 selected sites on the full bodies. All 4,800 selected and paired control encodings passed physical replay. The quick screen tracked visits to the common post-read slot and the second exchange. Starting the short segment at D only relabels cards independently within each panel, which preserves the within-panel repeats used by the event.

| At the planted site, 1,600 cases per row | Hit diagonal, plain / interior | Center retained | Some on both sides | Both flanks complete | Wrong packets overall |
|---|---:|---:|---:|---:|---:|
| True event | 1494 / 876 | 413 / 73 | 378 / 45 | 134 / 0 | 1564 / 1073 |
| Same key, uninterrupted | 1600 / 1112 | 1600 / 928 | 1600 / 922 | 679 / 79 | 510 / 13 |
| Interrupted, before replacing the swaps | 1478 / 866 | 79 / 13 | 16 / 3 | 5 / 0 | 1556 / 1070 |

Neither control gave the event at the chosen site. The flank and center counts in the controls refer to the same coordinates. The conditioned rule can still keep the changed letter, but the overlap veto never retains all the flank evidence. The original keys were selected through the replacements, so this paired check cannot estimate unconditional rates.

### Follow-ups 6 and 9 — tightening the necessary copy test

An NC letter uses a fixed read position and a common shuffle followed by at most one swap. Between two otherwise identical stretches with different letters at one site, the common shuffle cancels in the relative map. Restoring a single map across the change costs at most two transpositions of labels. We tested extension of the two partial maps with this bound, also requiring a mismatch at the gap under the old map. W785's search by violated rows and its exhaustive enumeration by permutation type agreed. The tiny checks covered 324 cases. All 200 fresh positive packets (four cells, 25 of each insert type) admitted every true subwindow at 34, 35 and 36 with no padding, and every globally retained pair matched the practice letters.

With post-c49 starts and lengths 34–36, the two-swap check left **zero** matchings in all six settings. At 34 without padding, 1,000 candidate changes failed and 679 passed the two-swap bound. One unchanged placement also passed. All surviving pairs avoid E1 and W2, leaving at most seven panels. Thus the apparent 19-pair W1/E2 run cannot be justified from the four-copy assumption under NC at 35 or 36.

| First c | Protected positions per end | Largest minimum allowing four | Matchings there | Forced plain ties there | First lower minimum with no mandatory pair |
|---:|---:|---:|---:|---|---:|
| 50 | 0 | 32 | 2 | W1 69–81 → E2 79–91 | 31 |
| 50 | 10 | 31 | 2 | W1 69–82 → E2 79–92 | 30 |
| 1 | 0 | 34 | 2 | None | 32 |
| 1 | 10 | 34 | 1 | None | 32 |

The intermediate c1 minimum 33 gave no runs either. One concrete set of locally feasible 32s, with raw starts and zero-based change offsets, is E1 58 / E3 50 at 12, W1 50 / E2 60 at 9, W3 52 / E4 60 at 26 and W4 80 / E5 61 at 20. The tests allow a different local relabelling on each pair. They do not construct one common key. The file `shorter.json` gives the thresholds and one witness per feasible panel pair, with shift, first start, edit and swap distance after panel indices. Existence checks stop at the first witness. Establishing two shifts suffices to rule out a mandatory direct tie on that pair. Dropping the minimum by a single position after c49 removes even the need for W1/E2 to be among the four pairs. No evidence forces this choice of minimum.

### Follow-up 10 — inferring length anew

On each packet I searched the 24 lengths for the longest minimum compatible with four disjoint copies. The graph at the selected length and the next longer length (if in range) was independently checked with reversed panels and all 945 pairings. A common mark was retained only if the shift was unique on a mandatory pair. Reversing the direction of the permutation test gave the same marks. The implementation agreed with W785 on 1,000 arbitrary flank tests and on the sampled full graphs and Eye decisions.

| Protected ends | Insert length | Wrong / nonempty, plain common marks (EN50, EN100, FI50, FI100) | Same after requiring interior |
|---:|---|---|---|
| 0 | 44 | 363/991, 331/995, 360/993, 317/993 | 259/884, 199/880, 260/897, 208/880 |
| 10 | 44 | 256/993, 255/992, 275/989, 225/993 | 162/871, 130/867, 179/881, 138/867 |
| 0 | 25–48 | 418/670, 403/631, 435/666, 405/631 | 246/477, 244/417, 250/450, 217/429 |
| 10 | 25–48 | 278/595, 270/570, 309/608, 263/553 | 154/394, 148/342, 154/375, 128/342 |

Every interrupted cell failed the 5% requirement. In the 44-letter interrupted groups the selected minimum exceeded 44 in 623–650 of 1,000 packets with no padding and 566–600 with ten protected letters per end. On variable interrupted copies it exceeded the shortest true length in 966–987 per 1,000. **Every error on an inserted packet occurred after an overestimate.** On uninterrupted packets the interior subset had at most two errors per group, but this did not protect interrupted copies. At most six of 1,000 no-insert packets were nonempty. All 99 N3 packets admitted some four-pair placement for each padding choice, yet none retained a run. Both padding choices on the eyes reduced to W1 c71–79 with E2 c81–89 after requiring interior. The failed calibration leaves even these nine positions unverified.

### Follow-up 11 — selecting a single eight-letter stretch

For a fixed diagonal and block, if a minimum length is feasible, smaller minimum lengths are feasible too. If all feasible placements at one minimum contain the block unchanged, the same is true at any larger feasible minimum. Consequently each block has one interval of passing lengths or none. We checked this property at every step. The width counts possible **minimum lengths**. These share the same observations.

| 2,000 per group | Wrong / nonempty, 44 interrupted | 44 uninterrupted | No insert nonempty | 25..48 interrupted | Two changes per 44 |
|---|---:|---:|---:|---:|---:|
| EN50, best | 75/1860 | 2/1871 | 7 | 250/1577 | 533/1764 |
| EN100, best | 55/1864 | 2/1850 | 9 | 211/1567 | 519/1740 |
| FI50, best | 67/1874 | 1/1880 | 26 | 211/1618 | 583/1790 |
| FI100, best | 57/1880 | 0/1873 | 25 | 213/1586 | 508/1709 |
| EN50, width ≥8 | 0/1301 | 0/3 | 0 | 18/747 | 432/1377 |
| EN100, width ≥8 | 0/1386 | 0/2 | 0 | 16/772 | 401/1380 |
| FI50, width ≥8 | 0/1358 | 0/8 | 0 | 20/820 | 464/1408 |
| FI100, width ≥8 | 0/1378 | 0/5 | 1 | 17/794 | 411/1343 |

Under the original design the best block gave 1,785–1,821 useful interrupted packets per group, yet both Finnish no-insert counts exceeded 20. The stricter method gave 1,301–1,386 useful interrupted packets and passed the numerical checks, with only 18 nonempty uninterrupted cases across all four groups. With variable lengths, 879/885 errors under the best-block rule came from choosing a minimum longer than the actual copy on the correct diagonal. Allowing an edit anywhere gave 526/6,614 wrong outputs for best and 30/2,568 for width ≥8. A second change defeats even the latter rule. No N3 selection in 99 packets.

Only three Eye blocks met even one minimum. W1 c71–78 with E2 c81–88 and the block one position later tied at 28..33, so the first won by coordinate order. W4 c54–61 against E5 c53–60 had only 27..28. **The width-eight rule retained no Eye run.** The primary seven runs and verdict remain unchanged.

### Follow-up 12 — confirmation with abstentions counted

The table gives errors / nonempty packets in 10,000 fresh sets per row and group. The right column is the highest upper limit in the row, rounded up to 0.01 percentage points. For no insert it bounds **nonempty / 10,000**, the quantity used in the decision. For all other arms it bounds errors / nonempty. The files `confirm-*.json` also give useful counts and their lower limits by group. These are simultaneous one-sided Clopper–Pearson limits under independent packet draws within each cell. The 120 tails each used 1/2400. Dependence between paired arms and cutoffs does not affect the union bound. W767 binomial inversion and direct 45-digit decimal tail sums bracketed every nontrivial endpoint to within 10⁻⁹.

| Selection and source | EN50 | EN100 | FI50 | FI100 | Highest upper limit |
|---|---:|---:|---:|---:|---:|
| Best, 4 interrupted | 309/9412 | 295/9351 | 315/9365 | 280/9289 | 4.04% |
| Best, 4 uninterrupted | 13/9308 | 16/9264 | 8/9316 | 8/9276 | 0.37% |
| Best, no insert | 13/44 | 14/41 | 6/119 | 13/119 | 1.60% |
| Best, 1 interrupted | 379/5022 | 357/5037 | 409/5101 | 331/5001 | 9.37% |
| Best, 1 uninterrupted | 14/4871 | 16/4835 | 5/4900 | 13/4970 | 0.71% |
| Best, variable lengths | 1113/8047 | 1008/7818 | 1060/7960 | 973/7869 | 15.16% |
| Best, mixed variable | 678/8279 | 570/8226 | 641/8265 | 618/8243 | 9.25% |
| Best, one extra edit | 938/9284 | 884/9207 | 929/9262 | 875/9156 | 11.19% |
| Width ≥8, 4 interrupted | 0/6790 | 0/6931 | 1/6746 | 1/6805 | 0.16% |
| Width ≥8, 4 uninterrupted | 0/21 | 0/14 | 1/21 | 0/17 | 42.65% |
| Width ≥8, no insert | 1/4 | 1/2 | 0/1 | 1/6 | 0.20% |
| Width ≥8, 1 interrupted | 0/2488 | 1/2595 | 0/2380 | 0/2558 | 0.40% |
| Width ≥8, 1 uninterrupted | 1/7 | 1/5 | 0/3 | 1/7 | 92.54% |
| Width ≥8, variable lengths | 84/3859 | 66/3948 | 68/3920 | 58/3987 | 3.08% |
| Width ≥8, mixed variable | 49/2361 | 32/2401 | 40/2403 | 30/2374 | 3.25% |
| Width ≥8, one extra edit | 559/6845 | 544/6917 | 530/6819 | 525/6784 | 9.33% |

For four interrupted 44s the lowest useful lower limits across groups were 88.98% and 65.86%, respectively. Both methods more than halved the observed plain error count in every group. Best passed the conservative comparison in both English groups. Each Finnish group had 119 nonempty no-insert packets, above 100. Width ≥8 passed the observed thresholds in all four but had too few uninterrupted outputs to confirm the error limit in **any** group. It retained only 73 such packets in 40,000. The extra-edit control defeats both methods. Neither result supports trusting a particular Eye tie.

### Follow-ups 13–14 — the exact support interval is ambiguous

For W1/E2 +10, with protected ends and post-c49 starts, the table counts admissible start/edit choices under the NC necessary tests. A proposed uninterrupted interval counts once. Different placements may put the same change at the same clock. No admissible interval omitted part of W1 c71–78.

| Length | 25 | 26 | 27 | 28 | 29 | 30 | 31 | 32 | 33 | 34–48 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Eight positions intact | 17 | 16 | 15 | 13 | 13 | 12 | 10 | 7 | 1 | 0 |
| Change inside the eight | 12 | 9 | 5 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

For example, length 27 starting W1 c60 / E2 c70 allows the change at offsets 11, 12, 13, 14 or 16. The possible changes at W1 c71, 72, 73, 74 and 76 all survive the necessary tests. The only length-33 placement starts at c63→73 with the change 21 positions later. The same eight pairs would have to be intact **if** the diagonal actually contains a copy satisfying the assumptions for minimum 28. No 44 on that diagonal satisfies them. This is why a good rate among artificial 44s cannot be applied to the selected block.

The final practice comparison deliberately placed one copy at +10 between these two panel lengths. All winners still competed against the rest of the packet. Each row pools 40,000 packets equally over the four groups for description. The last two columns further condition on the selector choosing this diagonal with exactly 28..33 support, then also the exact first position. A dash means no such output.

| Source | Errors / selections on +10 | Errors / same support | Errors / same support and W1 c71 |
|---|---:|---:|---:|
| 25–27, one change | 3158/5057 | 44/60 | 2/2 |
| 28–33, one change | 3502/8769 | 0/20 | 0/1 |
| 28–33, two changes | 3272/5043 | 12/22 | — |
| 28–33, uninterrupted | 9/14797 | 0/4 | 0/2 |
| 44, one change | 1478/19917 | — | — |
| No insert | — | — | — |

The independent replay regenerated all 40,000 matched sets. Of 135 cases with an eligible local candidate at this exact range, 106 won the full comparison, on 98 different draws. All six counts for each arm and group agreed. In `replay-*.json` each record gives draw index, arm, W1 start of the planted interval, planted length, winning W1 start and list of wrong W1 positions.

Only five winners also started at c71, from four draws. EN100 index 5288 had a wrong letter at c72. FI50 index 4270 had one at c77. EN100 index 4147 was clean, as were the two arms from FI100 index 6199. These five packets reproduced the **selection** with different glyphs. For example, the observed Eye map does not even admit c77 as the change under these short local tests. These counts depend on the imposed lengths, edits and shift. They do not measure a probability for W1/E2.

### Follow-up 15 — conditional coverage of the seven original runs

Suppose a diagonal has a copy of at least 25 letters with at most one substitution under NC. This is assumed separately on each diagonal, with unknown location. Entries give first-panel positions inside the original run that must remain equal under every locally admitted placement. A dash means some placements work but no cell in that run is compulsory. “Infeasible” means there is no such placement anywhere on that diagonal. The column headings give the earliest clock and the number of protected letters per end.

| Original interior | c1, 0 | c1, 10 | c50, 0 | c50, 10 |
|---|---|---|---|---|
| W1 71–79 / E2 46–54 | 75, 77–78 | 75, 77–79 | Infeasible | Infeasible |
| W1 33–49 / E2 38–54 | — | — | Infeasible | Infeasible |
| W1 71–79 / E2 81–89 | — | — | — | 75, 77–79 |
| W1 41–49 / E2 81–89 | — | — | Infeasible | Infeasible |
| E4 72–81 / W4 75–84 | — | — | — | — |
| W4 42–49 / E5 41–48 | — | — | — | — |
| W4 54–62 / E5 53–61 | — | — | — | — |

Under the c1 start with no protected ends, the three positions in the first row pair W1 c75, 77, 78 with E2 c50, 52, 53. They are conditional implications only. The c50 column with protected ends in the third row concerns a different E2 passage. No whole eight-cell run is forced. The output `coverage-eye.json` distinguishes a possible omission from a possible change. The two reasons can overlap across different placements. All 3,200 checks on the true diagonals of 200 new practice packets included a true subwindow and excluded every unequal pair from the compulsory set.

## Limits

The original test fails for interrupted copies even with a long true stretch in almost every packet. An extra tie can be enough to discard a correct explanation. For later work I would treat these seven runs as optional alignments, leaving substitutions and other shifts open. In particular, the disappearance of a repeated hole under the veto cannot settle the truth of that hole.

The source is one normalized book per language, with W773 openings and specified synthetic insert and key laws. The two-swap and matching arguments give necessary conditions. Local compatibility need not extend to an encoder for the whole packet. The 96 settings and W1/E2 comparisons use known all-nine information. The confidence statements describe follow-up 12 only. No unknown key was fitted to the eyes, no recovery gate was run and no readable text or independent Eye signal was found. All reported searches finished. The fixed filter and its monotone extensions fail the required error test. Additional draws under the same settings cannot establish the missing source premise.

## Next

1. Allow up to two changes inside a copy, requiring three consistent flanks and two feasible transitions. Recalibrate on hidden mixtures of clean, single-change and double-change copies before using any stretch for an exclusion. Estimate 2–3 CPU hours with compiled interval checks.

WORK_SUMMARY id=W805 verdict=UNCLEAR readable=no gate=none eye_data=yes minutes=57
