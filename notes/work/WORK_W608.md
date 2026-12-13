# W608 — Gate block rotations controlled by the preceding plaintext (Codex worker, GPT-6, 2026-12-13T06:08:17Z–2026-12-13T07:07:38Z UTC)

## Result

The frozen block-rotation solver passed all four synthetic plants. It recovered every payload letter, including the clipped ends.
Two texts were exact. The other two had 1,018 of 1,027 correct, with only the common initial changed. Both versions re-encrypt exactly.
None of eight uniform matched controls read. Six produced broken text and two tied and abstained.
This qualifies one later frozen run. It gives no evidence that the Eyes use this cipher. No Eye data were accessed.

## Test as fixed before running

Synthetic only. Batch 30 G specifies [W594](../../results/work/W594/protocol.md), descended from W574. Reuse its primary gate and scripts. Targeted searches of notes/IDEAS.md and data/research-map.json for I2147-3, block rotations and preceding-block control found displacement under rectangular readout and powers of two-block permutations under shared naming, no identical test. Here each panel has feedback from its own preceding unrotated block.

- Use W372 K, Gutenberg 5186 English A–Z and 7000 Finnish A–ZÅÄÖ, uppercase NFC letters within each runo. Train I–XVI separately. Development XVII–XX and XXI–XXV per language with salt development. Fresh XXVI–XXXVII and XXXVIII–L per language once. W372 rng_for with W608 namespace and new 256-bit secret salt after freeze. Draw uniform w in 5..12 then independent uniform a in 1..8 per packet. Draw common h weighted by eligible length-136 starts. Hold key through 256 packet proposals, disjoint same-h windows sampled by uniform rejection in natural panel order, 10,000 attempts per panel. Take first full support. Two distinct uniform directed Euler twins per parent on [24,end) fixing both endpoints in each panel and preserving prefix, directed pairs and counts. Require ≥199 of 793 mutable cells changed per packet, ≤256 proposals per twin. Exhaustion fails without replacement.
- E1,W1,E2,W2,E3,W3,E4,W4,E5 lengths 98,102,117,101,136,123,118,119,113. No external raw 0. Require union 0..82, no within-panel doubles. Alphabet A–ZÅÄÖ, space, then remaining printable ASCII ascending to total 82. Initial h in 0..28 emits 66, no feedback. Reset s=a per payload. Split into width w, rotate each block left by s modulo actual length. Replace s with a plus sum of (j+1)x_j on the unrotated current block, j from zero. Keep the integer until next block length known. Use a as the additive term per W608's formula. Add 17t mod 82 at one-based tick before indexing ascending 0..82 excluding previous wire symbol. Internal 66 ordinary. Undo deletion and clock, rotate right with known s then recompute s inductively. Each block thus has a unique inverse given the pair. All 29 h give the same wire for fixed suffix, so plaintext is never unique under cipher legality.
- Exhaust 1,856 (w,a,h) even with nonletters. Mean of 1,000 within-body conditional add-one tetragram log probabilities by math.fsum with log(1e-9) outside alphabet. Maximize over EN26 and FI29, EN first for a language tie. Abstain on distinct-text best ties, lexicographically first key for duplicate best text, no threshold. Limit 180 CPU seconds per ticket. Any cap fails qualification and leaves the search UNKNOWN.
- Before freeze demonstrate every remainder with all shifts, full-support walk from 66, malformed frames, ties, development recovery and rejection controls. Independent index scattering and explicit deletion lists, separate counts. Pin protocol, input rules, counts, code and budget before drawing. Hold answers in evaluator memory, commit by hash, shuffle 12 anonymous wires, send only one wire and training counts per isolated child. Seal all outputs and read every selection before answer reveal. Readable requires sustained English or Finnish in two bodies with coherent continuation through at least a sentence or several clauses in a third. Fragments or preserved starts alone fail.
- Require complete tickets and independent replay, ≥3/4 plants with ≥1,007/1,027 correct, exact for unique plaintexts, every difference certified by both legal keys re-encrypting both respective texts exactly on all nine bodies and no readable twin. Pass earns TOOL for one separately assigned frozen run and ends this task. No Eye data. Summary readability concerns an actual Eye reading. Independently audit all 3,712 scores by exact products and enumerate alias classes and residual coordinates after reading without changing any selection.

Development census on the four drawn texts. For each of 64 generating pairs compare every rival suffix by full Hamming distance, packet equivalence and panel equivalence, before and after a single change at payload start of E1 (+1 cyclically in source alphabet), re-encoding the perturbed text. Also inject the same change into the unclocked rotated stream alone to test propagation under the original pair and all rivals. Check all by scatter. Count incomplete support separately, no credit. For all supported clean packets run the complete selector including both languages and independently replay. Separate exact suffix, head, alias, abstention and 20-error outcomes. No development data selects settings.

### Follow-up A — Can distinct keys genuinely coincide?

Group keys by (w,a mod w). For distinct groups, test every overlapping 98-character development start, all ordered group pairs. Decode the first 90 payload positions by the rival, with full blocks (last required rank at most 101, so instead use the first 86 and include complete blocks touching these positions up to tick 97). Count survivors at ≤2 differences, retaining the smallest distance up to truncation at 3. Bound a packet by nine times this minimum. Check equality independently by comparing forward rotations of the same text through tick 86, and recheck all survivors physically. For the independent test use only whole emitted blocks, i.e. compute the 86 rotated ranks of the source under both keys. A zero-error prefix decoding could depend on later ranks in a split block, so also check the implication through tick 75. Distinct groups cannot alias on any longer development window if no exact survivors.

Within one group a difference d in a matters only at a clipped tail of length r. Exact equality needs invariance under rotation by d there, equivalently periodicity with period gcd(d,r). Enumerate all development starts of all nine lengths for these pairs. Test whether all nine such windows can have one h and be disjoint using earliest-finish subset scheduling, independently latest-start in reverse. For each feasible width and stratum try earliest schedules by head and all group pairs, checking full support and both physical codecs. Witnesses suffice for existence, unsupported schedules alone cannot prove impossibility. For the first supported witness at each width/stratum run both selectors and record alias handling. For each width compute the deterministic maximum number of suffix errors from a same-group substitution, separating head errors. No changes to the selector.

A refinement before execution. Also compute exact minimum 86-prefix distance per ordered group pair and stratum by stopping only after exceeding the running minimum (or two, whichever is larger). Replay every minimizing witness. Distinct groups use representatives a=1..min(8,w). All blocks needed for 86 end by tick 97, independent of clipping. The separate forward check will report the longest common rotated prefix capped at 86. For same-group pairs also minimize tail distance over disjoint schedules with common h, using a Pareto frontier of end positions for each subset and cost. Independently solve the reverse schedule, verify minima by physical replay and test full support for the minimizing witnesses.

Correction before running A. For inverse comparisons two block roundings are needed, first the rival width then the generating width. At 86 these can reach 100. Keep 86 for exactly length 98, also compute 80 for all lengths (maximum doubly rounded 96). Forward equality through 86 still needs only one rounding. Use the 80 result for packet bounds.

### Follow-up B — When does one substitution disappear?

For every development runo start of each of the nine lengths, each w, change one unclocked rotated first-block letter to every other letter of the source alphabet. Decode at the correct pair. Count error histograms, one-error cases, final full-block and clipped-tail damage, and cases where the final untruncated shift difference is divisible by w but still changes the clip. Record maximal spread witnesses. Count once per width because varying a permutes the edited site and cancels in later shift differences. Compare by literal block inversion for each possible second-block offset at the original 36 panels for all a, and on all maxima. Verify each recurrence step also by weighted differences. This conditions on a substitution after undoing the wire layer. It does not assert that a one-rank wire edit changes only one letter.

### Follow-up C — One actual wire edit

On each supported development text under each generating pair, try every single substitution of a first-block wire rank that leaves the frame legal, including full support. Count changed unclocked cells, nonletter decodes, total plaintext errors at the true key, fraction within 20 errors, and worst cases by width. Compare B's one-letter law to two-rank disturbances, checking the predecessor dependence and block boundary separately. Replay each maximum independently by the physical codec. This is a fixed-key sensitivity test only.

### Follow-up D — Can a rival that changes only tails defeat the gate threshold?

For each development stratum and each of the six directed same-residue shifts (±w for w=5,6,7), construct a deliberately adverse example. Require maximum possible tail damage in every panel. Rank candidate windows per panel by true-language log gain of rival over planted tails plus best individual improvement from a changed h. For each eligible common head in numeric order greedily choose disjoint windows, trying the most constrained length first. Try generating offsets in increasing order for full support. For each stratum/shift run the complete selector and independent replay on the first supported example and continue by head only until the first maximum-damage win including nine wrong heads or exhaustion. Verify exact products for witnesses. Report misses as unresolved. These selected examples test existence, never frequency.

### Follow-up E — How frequent are close-rival mistakes on ordinary development draws?

Sample 2,048 packets per stratum with W372 rng_for namespace W608, salt 'risk', language, band.start, replicate, using the same head and window laws, first proposal only. Compare the true suffix with its six possible one-group alternatives. This diagnostic conditions on group and source language, ignoring full-support rejection. Maximize over all h, use the same score and ties. Record h errors, wrong-tail wins, tied texts and over-20 outcomes by direction. Check the first supported example per direction/stratum, and the first supported over-20 outcome if any, in the full selector plus independent audit. Record failed draws and unsupported examples. No population inference or change to the gate.

### Follow-up F — Can matched twins ever remain alphabetic?

All keys permute the same unclocked multiset per panel. Thus one out-of-alphabet rank suffices to rule out a fully alphabetic decoding in that alphabet under every key. For all supported development combinations (four texts × 64 pairs), enumerate every directed Euler rearrangement in the G support conditional on every unclocked letter staying below 29, and separately the source size. Track exact Hamming histograms per panel, convolve across panels, count eligible packets and maximum distances. Cross-check forward and backward traversals with different rank implementations, and brute force tiny cases. Use a ten-million node cap per direction per panel, mark caps unknown. For each of the four original development parents run the full selector on a maximum-distance example per distinct feasible alphabet if it reaches 199. Diagnostic only.

### Follow-up G — Controls preserving letters

On each of the four original development parents, permute the unclocked payload after tick 24, either all single letters or only whole aligned complete w-blocks fully after 24 (hold incomplete and split blocks fixed). Uniform shuffles by W372 rng_for('W608','letters',parent index from zero, unit size), panels in order, first of 256 packet proposals retaining full support with at least 199 changed wire cells. Reapply clock and deletion. Check prefix and letter counts and replay all selections independently. Read every offer with the gate criterion. These controls give up the directed wire histogram to retain all letters, and in the second arm within-block order. They are outside the gate.

### Follow-up H — Does separation in letters imply separation in score?

For each of A's 58 generating groups per stratum choose the other group with smallest observed 80-letter distance (first by group order on ties). Check every original pair in both groups, all within-runo development windows at each of the nine lengths, including clipped endings. Compare each rival language against the source language with true h. For an upper bound give the rival opening term log score 0, allow windows to overlap and drop the common-head and support constraints. Maximize separately by length, then sum at fixed key pair and scoring language. A negative upper difference by >.002 log units proves that rival cannot win on any such packet. Nonnegative is inconclusive. Use integer logs rounded to millionths, independent physical replay of maximizing examples and independent 80-letter minima on the selected pairs. This targets the nearest rival by prefix errors, with no assertion that it is the strongest language competitor.

### Follow-up F2 — Pruned Euler comparison

The Python Euler scan is expensive even on its first stratum. For incomplete traversals implement the same histogram and node cap in C++ with necessary last-use tests. A remaining edge needs a still-available tick satisfying the alphabet constraint, irrespective of connectivity. At the final allowed tick for an edge it must be placed, and no two remaining copies can share that tick. Compare both directions, require equality on completed panels against original traversal where available and independent exhaustive tiny checks. Keep incomplete F results separate and distinguish any F2 cap.

### Follow-up H2 — Restore the shared initial where H is inconclusive

For each H comparison within .002 of zero or positive, require a common true h and a common rival h′. Maximize the actual rival-minus-true score by length within each (h,h′), retaining overlap relaxation. Check all 29 rival initials, source initials with eligible starts only. Same .002 clearance. For any nonnegative or borderline packet bound check support and disjointness of maximizing witnesses, run the full selector on legal witnesses, otherwise leave unresolved. Recheck maxima by direct physical replay. No diagnostic modifies gate scoring.

### Follow-up F3 — Constructive lower bounds without completing the count

A direct F2 check on the first development parent hit the cap on both directions on several panels, with many completed trails seen. Use up to 100,000 nodes per direction and panel on all 256 parents, collecting actual witnesses even on a partial traversal. Permit the original trail as a fallback. Choose maximum distance, lexicographically largest on a tie, among these paths per panel for the source alphabet and FI29. Require literal equality of all directed-edge counts, prefix, endpoints and wire replay for every chosen example. Count parents with distance ≥199 as constructive existence results only. On the four original parents run the full selector plus independent verification for distinct eligible witnesses and read in full. Compare partial histograms to F2 wherever F2 is complete and independently check F's unpruned traversal against the small completed cases. These deliberately selected development controls give no gate credit.

### Follow-up E2 — Exact check on ordinary near misses

Repeat E's conditional comparisons by direct integer products of the affected probabilities. All terms outside the tail and opening cancel in a fixed language. Maximize the initial separately, verify all head, win, alias and tie counts without floating logs and all over-20 coordinates. Physically reproduce both rival wires on every over-20 case. Keep E's support diagnostic separate from this conditional comparison.

### Follow-up H3 — Are the high-scoring windows disjoint?

For I and H2 positive or borderline common-head bounds, deduplicate by stratum, width, signed difference and scoring language. Scan all starts by true head. First retain only (h,h′) and individual intervals that can reach −.002 with independent length maxima. Optimize the remaining disjoint intervals exactly by subset scheduling with scores, cross-check in reverse time. Cap at 5 million retained intervals per difference, mark any excess unknown. Verify retained values physically on every best disjoint schedule reaching threshold, try all offsets at that difference for support, run the full selector plus independent replay on supported witnesses (one winning schedule per difference suffices). Same rounding clearance. A miss after necessary filtering can certify separation, no proof from unsupported witnesses alone.

### Follow-up F4 — Positive finite checks and a uniform comparison

The original 120 tiny brute-force controls produced only zero admissible trails. Add positive checks using eight directed steps after cut 24 in every original development panel and the first eight-step slice per parent with a nonidentity alphabetic trail if available. Compare literal permutations with both directions and both implementations. For each of the four original parents, bound the pre-acceptance chance of a wholly FI29 twin by multiplying exact completed panel fractions, treating any cap as one. Count unrestricted trails by W372 and check against brute force on tiny groups. Separately count chance that at least three panels keep the entire initial 36, 48, 60 or 72 ticks, by exact remaining-trail counts. Compare 1,024 independent uniform proposals per parent (W372 rng_for W608, uniform, parent index) and report rejections. Neither event defines readability.

### Follow-up I — Every offset rival at the correct width

The first examples of inconclusive H comparisons had equal widths. Correction on full tabulation, 48 of 49 have equal widths. For a fixed width, the decoded competitor depends only on δ=a′−a, including clipping. Start with difference δ and rotate each true block right by the current difference. The next difference is δ plus the difference in weighted sums, hence independent of the two absolute offsets. Test all 112 signed nonzero differences by width, separating the six tail-only cases. Compute H's optimistic bound by the relative recurrence, both languages, for every development start at every length. Also compute a tighter bound using a common true h, and the maximum opening probability over all rival heads per individual panel. If needed, use one fixed shared rival h′ as in H2 for remaining borderline or positive different-group cases. Same .002 clearance. Require agreement with H on overlapping integer maxima, and independent physical replay of the optimizing windows. Any legal nonnegative maximizing witness gets full selection and replay. No extension to all differing widths.

### Follow-up J — Does feedback damage change which key wins?

Run the full selector plus independent scoring and scatter on both single-change development arms already fixed in the census, using every generating pair and the four original texts. For the unclocked injection reapply deletion and clock, require full support, record changed wire cells, compare every candidate distance against census.json and use the unmodified text as reference. For re-encoding compare with the edited text. Count changed groups, changed pairs, h errors, abstentions, and residuals over 20. Report separately the oracle error at the generating key and any difference caused by selection. This is a development sensitivity check, no extra gate. Store one compact per-pair result for each arm.

## What was run

Scripts under scripts/work/W608, receipts under results/work/W608. Run from repository root with installed python3 -B. The W594 derivatives running.py, draws.py, gate.py, replay608.py and certificate.py plus pinned dependencies are the only gate code. The evaluator's separate children use -I -B and a working directory under generated/work_W608. Same user, no claim of OS isolation. No install or download. No Eye data, historical answers or private fixtures used.

Development reproduction on clean paths (sequential commands shown, at most two heavy processes used). Compiled files and bulk data stay under generated/work_W608. The eight ASCII group tables are indexed by language, first runo and prefix length, pinned in groups.json.

```sh
src=scripts/work/W608
mkdir -p generated/work_W608 results/work/W608
export TMPDIR="$PWD/generated/work_W608"
clt=/Library/Developer/CommandLineTools
for name in groups spread bound shared relative compatible prune fast partial
do
  file=$name
  flags=
  if [ "$name" = partial ]; then file=fast; flags=-DLIMIT=100000; fi
  "$clt/usr/bin/clang++" -isysroot "$clt/SDKs/MacOSX.sdk" -std=c++17 -O3 $flags \
    -fmodules-cache-path="$TMPDIR/cache" "$src/$file.cpp" -o "$TMPDIR/$name"
done
python3 -B "$src/develop.py"
python3 -B "$src/gate.py" rehearse
python3 -B "$src/check.py"
for name in census groups schedule spread wire letters bound shared relative compatible fast witnesses verify_hist uniform
do
  python3 -B "$src/$name.py"
done
python3 -B "$src/tails.py" stress
python3 -B "$src/tails.py" risk
python3 -B "$src/exact.py"
python3 -B "$src/sensitivity.py" 1
python3 -B "$src/sensitivity.py" 2
python3 -B "$src/summarize.py" census spread wire stress risk bound fast sensitivity1 sensitivity2
```

For the fresh run, gate.py freeze copies this pre-draw note to protocol.md and commits hashes. Then gate.py fresh waits for all flags after sealing. Use gate.py inspect separately, record Y/N decisions in ticket order in the waiting process, then gate.py verify. With existing receipts use only inspect or verify. A later authorized Eye task must first check freeze_data against freeze.json and use running.solve(wire,running.tables_for(counts)) once with draws.sources() counts, unchanged framing, menu, ties and budget. Seal before reading and replay by replay608.verify. No development routines have selection rights.

## Results

### Pre-freeze controls

Development uses four strata in order EN XVII, EN XXI, FI XVII, FI XXI. Times here are CPU seconds unless stated. All 2,752 tests of a clipped second block and forced shift passed with direct rotations and index scattering, including full lengths. All 64 keys carried the reset walk through 65,728 cells with full support. Incorrect head, length, double, range and missing support rejected. Constant payloads gave 29 tied texts with abstention. A unique best text with 64 keys chose (5,1,2). All 12 development tickets completed, four plants exact with keys (12,7,7), (10,3,17), (10,6,14), (11,1,10). The eight matched controls had 308–473 unclocked nonletters under every key. develop.py took 22.61 seconds. check.py, 12.52 seconds, independently agreed on all 12 development winners by exact products. All 12 had 1,856 distinct texts. The verifier retains explicit alias lists where present. Gate rehearsal rejected a corrupted digest, missing ticket, altered key, cap and simulated readable twin.

census.py took 422.69 seconds. All 256 clean and 256 re-encoded perturbed packets had full support. All 256 clean selections recovered the exact pair and h, no ties. On each of the three arms there were 16,128 directed rival comparisons, zero duplicate suffix packets among any of the 64 inversions per wire. Clean and re-encoded arms each had 190 exact individual panel matches across rivals, up to five panels at once. Nearest distances were 11, 8, 11, 11 in both arms. With the injected rotated-letter change compared to original text they were 15, 20, 33, 26 among wrong keys. The true-key distance ranged from 1 to 88, with 20 of 256 changing only that site. In census.json keys and array indices follow width then offset. Arms are clean, re-encoded and injected. Mask bit j means panel j's suffix matched exactly.

### A — Distinguishing the keys

There are 58 groups. For distinct groups, groups.cpp and groups.py took 677.08 native plus 10.06 Python seconds. Each column of distance minima covers 824,509,788 ordered comparisons at 249,398 starts. Complete generating blocks required for the first 80 recovered letters end by tick 96 even with two different widths. The 86 column uses exactly 97 payload letters. Each search only prunes after the distance exceeds both the incumbent and two. Independent physical replay of all pair minima and a forward same-text comparison agree on absence of aliases. The longest same-text rotated prefix has length 33. At least 22 errors per panel, hence 198 per packet, are forced for any different group on these development windows. This does not imply a lower language score.

| Stratum | Starts | Min distance 80 / 86 | Max forward agreement | Min tail errors w=5 / 6 / 7 | Heads permitting w=5 alias |
|---|---:|---:|---:|---:|---:|
| EN XVII | 63,874 | 24 / 26 | 30 | 0 / 2 / 10 | 5 of 26 |
| EN XXI | 76,765 | 26 / 28 | 30 | 0 / 2 / 9 | 10 of 26 |
| FI XVII | 48,567 | 22 / 24 | 30 | 0 / 2 / 9 | 6 of 20 |
| FI XXI | 60,192 | 22 / 26 | 33 | 0 / 2 / 10 | 8 of 20 |

Same-group rivals are (1,6), (2,7), (3,8) at w=5, (1,7), (2,8) at w=6, and (1,8) at w=7, either direction. On every full block identical rotation preserves the same plaintext and hence the same weighted sum. The difference in the next shift remains exactly ±w. The tail differs only by rotation through ±w modulo r. Thus all lengths and all possible content give at most 11, 17, 31 tail errors respectively, summing only r that do not divide w. Adding nine head errors gives 20, 26, 40. These are counts of differences from a legal plaintext, not a guarantee of how the selector ranks them.

schedule.py, 98.24 seconds. The forward program retains the earliest finish for each subset and cost, pruning a later finish of no lower cost. The reverse program maximizes feasible start on a single line with gaps between runos. Both agree on every head and width, and full-support witnesses attain the minima. The 29 zero-cost heads all have supported examples. In each stratum the first width-5 witness produced one winning text with keys at offsets 1 and 6. The chosen h was wrong in both English witnesses. The distinction between matching ciphertext and matching the generator's settings matters even on natural disjoint windows.

### B and C — Propagation

For one substitution aligned at first-block source index j, the next shift difference is (j+1) times the letter change. Write d for the difference reduced modulo w. The next recovered full block is the true block rotated right d. Its weighted sum changes by d times the whole block sum minus w times the sum of its last d letters. This proves the product recurrence modulo w. The unreduced difference matters at a clip, even if it is zero modulo w. spread.cpp checked against direct weighted differences. spread.py checked 19,584 original-panel cases across all offsets plus each stratum/length/width maximum, in 26.52 native plus 6.98 Python seconds. The 4,010,767,704 trials count each width once since a only permutes the edited site.

| Width | Substitutions | Only one wrong | Final full block damaged | Clip damaged despite zero next difference mod w | Max errors | Wire edits within 20 / legal |
|---|---:|---:|---:|---:|---:|---:|
| 5 | 294909390 | 98529872 | 2451803 | 139284 | 131 | 71790 / 115200 |
| 6 | 353891268 | 140282810 | 296933 | 34723 | 129 | 110923 / 138240 |
| 7 | 412873146 | 98741720 | 39596890 | 3596984 | 129 | 78005 / 161280 |
| 8 | 471855024 | 136022853 | 1513668 | 194354 | 128 | 103393 / 184320 |
| 9 | 530836902 | 123671304 | 21738517 | 3038228 | 127 | 105889 / 207360 |
| 10 | 589818780 | 142593577 | 56923239 | 4379505 | 126 | 111479 / 230400 |
| 11 | 648800658 | 91876682 | 265233028 | 13608902 | 125 | 42098 / 253440 |
| 12 | 707782536 | 178484787 | 29318971 | 3522468 | 124 | 96137 / 276480 |

wire.py, 18.02 seconds. The last column changes the actual wire, on the four sampled texts only. Of 1,605,888 edits, 39,168 create doubles. Zero support losses. Among 1,566,720 legal edits, 1,030,501 affect one rank and 536,219 affect two. The latter include 67,218 crossing the block boundary. In all 1,062,614 edits introduce nonletters relative to the source alphabet. Maximum damage was 128. Direct replay checks include 19,282 adjacent-value probes and each category maximum per width and stratum. An initial assertion omitted the possible wrap 0↔81 on the following rank. Fixed to check modulo 82 before completing the census. These are fixed-key sensitivities, with no error correction in the solver.

### G — Letter-preserving controls

letters.py took 14.18 seconds and completed all eight packets at proposal one. I read all eight full selections in letters.json. The single-letter shuffles changed 740–754 wire cells. The complete-block shuffles changed 563–595. Every offer used the parent key, even though no control sustained the required reading. The English block shuffles kept pieces about the smithy and salmon waters, the Finnish ones parts about a ship and a well. They lose clause continuity beyond the preserved openings. The high-scoring key can survive destruction of most message order.

### D — Maximum damage is attainable

tails.py stress, 304.91 seconds. Each of the 24 directed stratum/width/sign combinations produced a supported maximum-error example at the first qualifying head. The full selector chose the wrong rotation and h with 20, 26, 40 errors respectively at widths 5, 6, 7. Exact likelihood products agree in all cases. For instance EN XVII (7,1,0) lost to (7,8,18), 987/1,027 correct despite perfect replay. stress.json gives windows for each selection. The first implementation of the analytical comparison used a−d for the rival while rotating the tail right by d. Independent forward replay rejected it in both D and E. Corrected the sign to a+d for both directions and restarted those diagnostics. The physical selector and gate were unchanged.

### H — Nearest group by prefix distance

bound.py took 11.92 Python and 301.96 native seconds. At each of 58 groups per stratum choose its nearest distinct group from A, then expand the original offsets. The 276 ordered pairs counted across strata produce 154,845,225 window comparisons times two rival languages. At fixed pair and language, summing the nine individual maxima bounds the joint difference even when the maximizing windows start with different letters or overlap. Giving the rival zero cost for h is also favorable. In stratum order the largest upper differences in log units before dividing by 1,000 are −13.473, +45.020, +45.249, +53.364. Of 552 comparisons, 503 clear the .002 allowance for rounded logs. The other 49 include 48 at the generator width and one at width 11 versus 10. A positive upper bound does not certify a win.

### E and E2 — Ordinary draws

tails.py risk, 300.53 seconds. All 8,192 first proposals drew successfully. Source-language head errors were 260, 363, 413, 584 respectively out of 2,048, with no ties. The six directed tail comparisons reuse each packet. There were 49,152 comparisons, including 29 without full support at the diagnostic representative offset. No aliases or ties. Counts below include both directions.

| Stratum | Width 5 rival wins | Width 6 rival wins | Width 7 rival wins | Over 20 |
|---|---:|---:|---:|---:|
| EN XVII | 3 | 1 | 0 | 1 |
| EN XXI | 4 | 1 | 0 | 1 |
| FI XVII | 14 | 5 | 0 | 0 |
| FI XXI | 45 | 12 | 0 | 2 |

exact.py, 20.94 seconds, agrees by integer products after cancelling all common terms. The four misses are three packets. EN XVII draw 144 lost 24 letters, EN XXI draw 332 lost 23, and FI XXI draw 760 lost 26 in each direction. All are supported width 6. All 28 full-menu checks including these four agree with the conditional error count. The conditional counts do not estimate the success probability of the full selector or the frequency of any real cipher.

### F through F4 — Alphabetic Euler trails

The unpruned Python traversal in trails.py was stopped after about 13 minutes within the first stratum. No complete count is claimed from that attempt. fast.cpp prunes at the last tick available to each remaining edge. If two copies need the same last tick or the required edge cannot be placed, no completion exists. fast.py took 803.27 native plus 11.63 Python seconds. Of 2,304 panels, 1,299 completed in both directions and agreed. The other 1,005 had a cap in at least one direction. Every packet has an incomplete panel. All 256 joint counts and exact maxima remain UNKNOWN.

witnesses.py took 26.69 native plus 17.52 Python seconds. Truncating at 100,000 nodes per direction still gives a legal alphabetic twin for every one of the 256 parents. Verified distances are 445–766 with FI29 and 270–720 with the source alphabet. verify_hist.py confirmed histogram inclusion for all 2,598 directions on finished F2 panels and equality for the 1,072 directions already complete at the smaller limit. Six unpruned direction checks agree too. The partial histograms are pinned in witnesses.json.

I read all six distinct selected controls on the original parents in witnesses.json (records 62, 106, 173, 240, zero-based). In record order and FI29 then source where distinct, my conservative flags are N,Y,N,Y,Y,N. The two English source-alphabet cases at distances 392 and 496 retain long passages on the courtyard, baking and mittens, or playmates, platters and fishing. The latter is borderline, counted against readability safety. The first Finnish packet at distance 524 preserves descriptions of birch, pine and the copper roof. In the last, one long farewell survives but no sustained third passage. These are deliberately selected, damaged development copies. They illustrate a risk of conditioning controls on letters. They are outside the frozen uniform draw. No such output is an Eye reading.

uniform.py, 28.42 seconds. All 36 positive eight-step tiny checks and three additional multiple-trail examples agree with literal permutations, both traversals and the directed tree count (W372 euler_support.py with modular verification). Before rejection, upper bounds on wholly FI29 twin probability are 1.413e−15, 1.529e−15, 1.556e−45 and 1.131e−23, using probability one on every incomplete panel. For one panel the probability of retaining the exact wire through t is the number of trails starting at t on the residual original edges divided by the total starting at 24. Multiply the nine linear count polynomials and sum coefficients of degree ≥3 for at least three panels. Largest probabilities across parents are 1.247e−5, 1.437e−11, 4.079e−16 and 2.885e−18 at t=36,48,60,72. No hit on these events or wholly FI29 among 4,096 proposals. None failed the distance check. These events are neither necessary nor sufficient for reading.

### H2, I and H3 — All rivals at the correct width

shared.py took 48.96 native plus 6.06 Python seconds. Enforcing the two common initials clears 34 of H's 49 uncertain bounds, including the sole different-width case (11,5) versus (10,4) in FI XXI. The 15 positive maxima all overlap internally.

relative.py took 111.33 native plus 24.61 Python seconds. Suppose the rival changes the offset by δ. Relative to the true plaintext the first rival block is rotated right by δ. Thereafter the next shift difference is δ plus the difference between the two weighted sums. This uses the full integer difference for clipped tails and depends on no absolute offset. All nine length maxima agreed with H on all 336 overlapping comparisons. The full relative menu is 112 signed differences by width, times four strata and two languages. Set aside the six tail-only differences per stratum and language. Among the remaining 848 comparisons, allowing per-panel rival initials but one true h leaves 43 unresolved. Requiring one rival h′ leaves 42. Every maximizing example uses overlapping windows.

compatible.py took 86.92 native plus 24.23 Python seconds. The 15 H2 cases are covered by these same 42. For each pair of heads, let U be the sum of the nine independent maxima. Each window costs the gap below its own length's maximum. A potential winning packet must have U ≥ −.002 and total cost ≤ U+.002. This filters to 2,920,562 intervals across 1,141 head pairs, no cap. Optimize by recording the cheapest cost for each subset of panels finished by a given coordinate. Skip an interval or add it to a subset finished by its start. Run in both directions. The original Python-only pass became slow and was stopped during FI XXI. The completed rerun uses prune.cpp keeping 138 successive end states since an interval spans at most 136 integer positions. Independent sparse Python schedules also run for pools up to 500 intervals or potential wins. Both time directions agree, zero disjoint schedules in budget. The maximum combined rounding error in a sum difference is .001 from 2,000 individually rounded log terms. The .002 allowance covers this and floating-point evaluation.

Consequently, on these finite development strata a same-width rival outside the true rotation group cannot win even if it changes language and h. This applies to every eligible common-head packet, including the subset with full support. It does not exclude other widths as winners in general. Absolute tail aliases, high-scoring tail changes and h uncertainty remain as above.

### J — Was the damage caused by key selection?

sensitivity.py took 429.34 and 434.59 seconds. Every re-encoded one-letter change affected 5–14 wire sites. All 256 modified texts recovered exactly. Each unclocked substitution affected exactly one wire site in this sample. On those 256 packets, 137 had more than 20 differences from the original text, up to 88. Both arms retained full support, selected the original pair and h without abstaining and matched every census distance. The error was already present when using the supplied key. There was no selection loss.

Development ends here. The perturbation and alias questions are answered on the requested menu. The counts left unknown concern uniform-trail enumeration, with separate existence witnesses and probability bounds. No development parent, adversarial example, incomplete diagnostic or follow-up changes G. All choices remain frozen for one fresh synthetic gate only.


### Frozen fresh gate — passed

[Protocol](../../results/work/W608/protocol.md) and [pins](../../results/work/W608/freeze.json) frozen at 07:05:45 UTC on December 13. Freeze SHA-256 `4ba77a507258e42e2c80b87fffd13c38954afee7759eff37309d5c80dc425c77`. Draw and answer/wire commitments at 07:05:51. All 12 outputs [sealed](../../results/work/W608/sealed.json) at 07:06:07. I read all 90 selected bodies plus the two abstentions and entered **NYNNYNNNNYNY**. The evaluator wrote the reading record before revealing the salt, both at 07:06:19 to one-second resolution. Ticket 2 has the harp and the lost Sampo, 5 the banquet and Kullervo's labor, 10 the unending night and Ilmarinen, 12 silver and gold and Lemminkäinen's mother. Full synthetic text is available through gate.py inspect. No other offer sustained clauses beyond the openings.

| Ticket | Source runos | Planted (w,a,h) | Selected | Correct | Twin tickets (wire changes) |
|---|---|---|---|---:|---|
| 5 | EN XXVI–XXXVII | 8,6,4 | 8,6,4 | 1027 | 3 (760), 11 (743) |
| 2 | EN XXXVIII–L | 11,4,6 | 11,4,7 | 1018 | 7 (746), 9 (752) |
| 12 | FI XXVI–XXXVII | 8,6,21 | 8,6,11 | 1018 | 4 (750), 1 (735) |
| 10 | FI XXXVIII–L | 9,7,19 | 9,7,19 | 1027 | 6 (734), 8 (751) |

All plants and twins accepted on the first proposal. Every ticket completed, 0.526–0.642 CPU seconds, 6.993 total for 22,272 keys and 44,544 language scores. No caps. Exact product comparisons agreed on all winners including the 10-way and 2-way distinct-text ties at tickets 8 and 9. All 12 packets had 1,856 distinct texts with no duplicate pair inversions. Twin nonletter counts ranged from 329 to 447. gate.py verify reproduced the [grade](../../results/work/W608/grade.json) from the revealed seed, pins, two commitments, sealed outputs and flags.

**Equivalence certificate.** The only differences were G→H in ticket 2 and V→L in ticket 12, at letter zero of all nine panels in each. All four letters are legal in their source alphabets, emit 66 and never enter a block or shift. Both legal texts with their own keys emit identical wires in every position. The direct codec, independent index scattering with actual deletion lists and a separate deque implementation agree. The grade stores all residual coordinates, original window coordinates and panel hashes. Literal equality was checked before hashing. Exact re-encryption passed on all 36 plant bodies and all 90 offered bodies.

## Limits

This result concerns G's fresh, disjoint English and Finnish Kalevala windows, the fixed rotation menu and the specified uniform Euler controls. Fresh widths were 8, 11, 8 and 9. None exercised a same-residue offset rival. Development shows real tail ambiguity, score errors on unusual endings and high sensitivity to a single damaged rank. Some deliberately selected development controls preserve substantial source material. Their full counts remain unknown. The four fresh cases qualify the solver under the owner's rule without estimating a general success rate. No actual-input or cipher conclusion follows.

## Next

One separately assigned frozen Eye run only, unchanged protocol and 1,856-key selector, 180 CPU seconds plus about 10 minutes for pin checks, independent physical framing, sealing, reading and replay. No tuning or second run.

WORK_SUMMARY id=W608 verdict=TOOL readable=no gate=passed eye_data=no minutes=59
