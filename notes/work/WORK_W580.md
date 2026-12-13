# W580 — Decide whether a missing end marker restores sorted rotations (Codex worker, GPT-6, 2026-12-12 23:52:20–2026-12-13 00:33:20 UTC)

## Result
A missing marker does not restore sorted rotations across all nine panels. E3 alone fails at every gap in all eight modes.
The best common mode, forward body with a high marker, admits six panels. Only W1 accepts its raw first value as the gap.
Neither maximum is enriched against the 199 matched packets after correction. The adjusted probabilities are .220 and .495.
This rules out the specified one-block construction. It neither identifies the cipher nor rules out other transformations before display.

## Test as fixed before running

Use only the two E files in data/derived (messages.json and trigrams.csv), reconciled by W117 read_eyes and corpus.py plus a separate CSV read for raw cell 0. Natural order, batch 28 lengths and ascending chart. This is a whole-frame exact family test on previously exposed panels, with no withheld panel or fitted key. A54/A56 (notes/IDEAS.md, scripts/tier1_bwt.py for A54) test cyclic columns without a sentinel, including different trims. I2297-4 concerns a boundary echo. Targeted Burrows/BWT/sorted rotations lookup in data/research-map.json yielded no matching test.

In listed product order body/payload (drop raw 0 / drop raw 0 and body 0), forward/reversed after trimming, fresh minimum/maximum sentinel, test every zero-based gap 0..n in the directed last column. Require a single stable LF orbit of length n+1. Independently invert and rebuild sorted rotations for successes. Keep all gaps, and separately require gap equal to the original first raw value, unchanged even on reversal, no wrapping or ranking. Empty intersection of modes across nine excludes this family even with independent indices. Otherwise report compatibility. The raw rule needs its own common mode. No language interpretation of recovered ranks.

For 199 N1 packets fix body 0, uniformly shuffle each tail independently rejecting adjacent equalities including the join. Keep raw values. Compare (1) maximum panels with any valid gap in one mode and (2) maximum panels with raw hit in one mode, repeating all eight modes per packet, inclusive plus-one upper tails, Holm .05 over both. Evidence requires common coverage and corrected enrichment for the corresponding endpoint. Ties in menu order. Seed Python Random with big-endian SHA256(W580|arm|replicate), zero based, panels in natural order. N1 arm for main controls.

Exhaust ternary source and candidate words of lengths 0..7 at both extremes against direct rotation sorting. For 24 independent nine-panel positives cycle through the eight modes, sample N1 per panel conditional on a successful gap, choose uniformly among successes, invert and forward encode with marker, transmit deleted column with synthetic raw gap. This conditions on admissible wires to match histograms and joins. Also check direct random-source forward plants. For 24 negatives draw independent N1 with original raw values. Calibrate each endpoint with 199 fresh N1 surrogates per packet, same raw vector, Holm as above. Require >=18 positive and <=2 negative calls per endpoint for statistical interpretation. Exact obstructions stand independently of power. Arms positive, negative, positive-i and negative-i for case i surrogates, source for direct plants. Independently replay all Eye gaps. Verification failure leaves affected result UNKNOWN.

### Follow-up 1 — all marker orders and the A56 stage

Keep ascending symbol order and the four directed frames. Exhaust the 84 possible cuts for a fresh sentinel among 83 values, including the two extremes. Also try the fixed A56 move-to-front (MTF) inverse with an ascending or descending initial 83-list, reset per panel after orienting ranks and before insertion. Thus 3 × 4 × 84 modes including the original eight. Require the same pipeline, directed frame and cut across all panels, first allowing any gap, then using only raw 0 as gap. Also report the necessary condition allowing the cut to differ per panel. Record all allowed indices. These are exact compatibility checks only, no statistical promotion. Independently reproduce via sorted positions, replay MTF and check direct extremes against primary. Test ternary words at all four cuts and 24 positive packets spanning pipelines. No fitted chart, language search or revision to primary tests.

### Follow-up 2 — what if raw 0 controls the marker order?

Because the direct forward body can pass with panel-specific cuts, test the actual excluded trigram as the marker's sort value. A fresh copy sorts just before or just after that value, uniformly across all panels (24 modes). Also check literal untagged use requiring the symbol absent from that panel's column. Test the stronger relaxation of any nondecreasing or nonincreasing relation between raw and cut, allowing arbitrary gap per panel, by reachability over the 84 cuts in raw order. Finally test a fixed gap shared across panels with independent cuts and compute the minimum number of distinct cuts necessary to cover nine if gaps also vary. Use bit masks of covered panels and union DP, replay via brute combinations up to the minimum. These are deterministic necessary conditions, no enrichment or fitted decoding. Cross-check flexible feasibility via greedy monotone traversal and set intersection.

### Follow-up 3 — deletion after move-to-front

A56's order of operations matters. For each of the four directed frames, each of 84 sentinel cuts and both initial MTF lists (ascending, descending, including the marker in its sorted slot), omit only the MTF token representing the unique marker, leaving its effect on the list. At each gap the absent rank is forced by the list. Require no other marker occurrences, then test the full stable LF orbit, independently invert and rebuild sorted rotations and forward MTF, remove the rank and check the wire. Test any gap, raw as gap and raw as omitted rank separately, requiring nine panels in a common mode. Exact checks only. Verify against forward generated tiny ternary columns through length five, 24 full-size planted packets and a separate decoded-list and LF implementation for every Eye gap. No fitted initial list or statistical promotion.

### Follow-up 4 — opening and historical frame sensitivity

A54 and A56 trimmed 0 or 16 raw cells. Check every fixed start at raw 0 and body 0 through 24 inclusive (26 choices ending at the known opening boundary), retain to panel end, both orientations. Use all 84 cuts and direct, ascending and descending A56 pre-deletion MTF inversions as in Follow-up 1 (marker removed before rank coding). Require same mode across all nine with arbitrary gaps or raw gaps, and separate extremes. For raw start 0 the raw-gap test reuses a column input. Exact compatibility only. Replay all gaps via independent inverse-permutation traversal, compare overlaps to Follow-up 1. No language interpretation or selection for promotion.

### Follow-up 5 — preserve repeats and openings

N1 breaks the observed cross-panel equality structure. As a sensitivity control, permute the global body alphabet uniformly fixing 66, preserving all equality locations, counts up to label names, every opening and join. Leave raw values untouched as numeric side information. Use 999 draws (arm chart), same eight-mode maxima and inclusive tails. Also exhaust all 9! reallocations of the nine distinct raw values, keeping the Eye grid fixed, for the raw-gap maximum. Descriptive only, no additional decision or revised primary threshold. Cross-check chart maxima by inverse LF and raw distribution by subset counting.

### Follow-up 6 — restart at block boundaries

Keep Follow-up 1's 1,008 modes. Test the next family with several consecutive BWT blocks on any common boundary schedule, measured from the beginning of each directed frame. Each transmitted block has length at least two except that a panel ending inside a scheduled block simply truncates it (even to one). Also allow the final scheduled block to be length one. Single-cell unrestricted blocks would always pass. Omit a separate sentinel per block, permit arbitrary independent gaps, reset any MTF list per block. A schedule is possible iff 0 reaches the longest length by edges i to j such that every nonempty directed slice [i,j) across panels passes. This includes all fixed widths >=2. Use exact DAG reachability, replay by reverse recursion testing inverse permutations and an independent MTF decode. Report compatibility only. Check with 24 synthetic multi-block packets and brute-force tiny schedule enumeration.

### Follow-up 7 — physical raw-value calibration

Six of 216 synthetic indices in the first calibration exceeded even the base-5 trigram range. Address this by keeping all nine actual raw values attached to their own panels. Cycle the eight modes three times and draw independent N1 columns conditioned on the exact raw gap (arm fixed, case index, natural order). Require independent forward encoding at the requested gap. Use fresh fixed-i surrogates, otherwise identical 24-positive decision and existing 24 fixed-raw negatives. Cap at 50,000 legal draws per panel, treat a cap as UNKNOWN for that control.

### Follow-up 8 — nontrivial block schedules

The positive schedule counts in Follow-up 6 may come from very short blocks. For each graph derive the fewest blocks, largest possible minimum scheduled nonfinal length and all passing constant widths from 2 through the longest panel (larger widths are equivalent). Exempt only the final scheduled block from the lower bound. Independently test reachability after deleting edges under each threshold, and verify constant widths against a second slicing loop. As a physical control check the actual row-pair blocks from trigrams.csv even where boundaries differ, clipped after trim, reversed with frame direction. Enumerate all ternary words of lengths 1..3 for both extremes to distinguish universal short-block behavior. No statistical credit for compatible partitions.

### Follow-up 9 — a disguised marker in place

Finally test an alternative to deletion that also removes the sentinel from the visible alphabet. The marker is overwritten in situ with an ordinary label in the last column, preserving length. In the 1,008 modes of Follow-up 1 replace each directed column position in turn with the marker, after undoing any MTF. Require one orbit and independent sorted-rotation replay. Compare arbitrary overwritten values to a common filler (all 83), raw as filler, and raw as overwritten position. Require all nine in one mode. Check by independent inverse permutation, 24 planted packets and exhaustive ternary substitution through length five. Exact only. This does not allow relocating another cell or changing two labels.

### Follow-up 10 — checkable E3 obstruction

For each E3 mode, cover every gap by intervals on which a specific proper LF cycle survives. A cycle avoiding g stays fixed as g varies between its neighboring cycle rows because no symbol or occurrence count on those rows changes. Greedily take the longest available interval from the first uncovered gap, breaking ties by shorter then lexical cycle. Verify each edge by direct counts at both endpoints. Also check the raw-gap rule independently by the necessary permutation sign from strict inversions. These are certificates for the existing negative, with no new decision.

## What was run

From repository root, Apple clang 21, Python 3.9.6 standard library. The compiler launcher reported a blocked external xcrun cache write but produced working libraries under generated/work_W580. No package install. Run in this order.

```sh
bash scripts/work/W580/build.sh
for job in test replay extend order post trim sensitivity blocks fixed widths replace certificate
do
  python3 -B "scripts/work/W580/$job.py" || exit 1
done
```

All receipts below live under results/work/W580. The main test took 106.63 s for controls including calibration and 2.23 s for Eye and N1. replay.py took 16.27 s. Follow-ups 1–5 took 24.58, 0.16, 87.43, 14.75 and 24.72 s respectively. The actual-raw calibration took 76.67 s. The initial blocks and widths passes took 1,549.52 and 80.77 s. Reusing the prefix of each reset decode reduced them to 145.27 and 10.48 s, with identical receipts after removing elapsed times. Times are elapsed per script, with at most two heavy jobs at once.

## Results

A marker sorts at F row 0 or n. Starting from its row g in L, LF goes to that F row, then repeatedly goes to the first-column row for the current symbol and its occurrence number. The unique marker makes all rotations distinct. Moving each rotation back one place must visit all n+1 rows before returning. Conversely, following one full cycle gives the marked source up to rotation, fixed by putting the marker last. Stable occurrence order then recovers the sorted rows. This is why the periodic multi-cycle exception for unmarked cyclic BWT does not apply here.

scan.cpp computes stable ranks by cumulative counts. For each success it separately sorts positions, reads forward using the inverse permutation and lexicographically sorts all rotations of the recovered marked string, checking both L and the primary row. replay.py reconstructs from CSV digits, partitions all rows into cycles using position queues and separately rebuilds successful tables by repeated prepend-and-sort. It checks all 199 N1 maxima by moving the marker one row at a time in the inverse map. Moving one gap transposes two images, so the number of cycles must change by exactly one. This check also passed throughout.

### Eight-mode decision

All 8,252 marked columns tested, 82 valid. The 72 panel-by-mode gap lists, in natural panel order, are in eye.json under gaps. replay.json gives the number of cycles at **every** gap and the cycle lengths at the raw index. Body includes 66. Payload starts just after it.

| Frame | Direction | Marker | Panels admitting a gap | Valid gaps | Raw hits | Minimum cycles on E3 |
|---|---|---|---|---:|---:|---:|
| Body | Forward | Low | E1 E4 W4 | 7 | 0 | 4 |
| Body | Forward | High | E1 W1 E2 W3 W4 E5 | 37 | 1 | 2 |
| Body | Reverse | Low | None | 0 | 0 | 4 |
| Body | Reverse | High | W4 | 6 | 0 | 2 |
| Payload | Forward | Low | E1 W1 W4 | 27 | 0 | 5 |
| Payload | Forward | High | E1 W1 W2 | 4 | 0 | 2 |
| Payload | Reverse | Low | E2 | 1 | 0 | 2 |
| Payload | Reverse | High | None | 0 | 0 | 3 |

E3 alone fails even if the eight choices vary by panel. Raw indices in natural order are 50, 80, 36, 76, 63, 34, 27, 77, 33. Only W1 at 80 works, one of 16 valid gaps there. No text was selected or claimed readable.

| Maximum over eight | Eye | N1 values and frequencies | At least Eye | Plus-one p | Holm |
|---|---:|---|---:|---:|---:|
| Panels with any gap | 6 | 2×2, 3×49, 4×74, 5×53, 6×19, 7×1, 8×1 | 21/199 | .110 | .220 |
| Panels with raw gap | 1 | 0×101, 1×92, 2×6 | 98/199 | .495 | .495 |

The ternary oracle checked 3,280 words per extreme and 49,208 total insertion trials, including empty and constant strings. All source-to-column and column-to-source dictionaries matched exactly. All 24 direct source plants recovered their original gap and source (controls.json). Both endpoints called 24/24 conditional positive packets and 0/24 negatives (positive.json, negative.json). Each packet had its own 199 controls. The detector requires all nine, so these calls measure the specified exact alternative, not sensitivity to a partial effect.

### Follow-up results

1. **All marker orders** (cuts.json). Of 1,008 modes, none passes all nine. Best direct result is 7/9, body forward with 19 alphabet values below the marker. Ascending MTF reaches 7/9 on reversed payload at cut 72, descending MTF at most 5/9. Across all modes the raw-gap maximum remains one. For each row the grid is indexed by cut then panel, with pipeline 0 direct, 1 ascending MTF, 2 descending MTF. All ternary words through seven at four cuts and all 216 forward plants passed.
2. **Panel-specific order** (order.json). Direct forward body, ascending MTF reversed payload and descending MTF forward body or payload can cover nine with independent cuts and gaps. Each needs at least three distinct cuts. No nondecreasing or nonincreasing cut assignment in raw-value order works. Tagged raw markers cover at most five panels and untagged markers at most three. No single gap works even allowing different cuts.
3. **Omit the MTF token after updating** (post.json). Among 672 modes at most six panels admit a gap, one admits the raw gap and two admit the raw omitted rank in their respective best modes. Of 693,168 insertions, 176,254 had exactly one marker after decoding and 1,605 rebuilt. All 10,920 tiny wires and 216 planted panels passed. Independent replay tracks the missing symbol's rank separately from the other 83 symbols.
4. **Opening trim** (trim0.json through trim2.json). No common pass among 13,104 modes including overlaps. Maxima for direct, ascending and descending MTF are 7/7/7 panels, or 6/7/6 at extreme cuts only. Raw maxima are 3/2/3 over all cuts. This includes both historical A54 starts.
5. **Preserve equality structure** (sensitivity.json). Chart shuffle upper tails were .083 and .472. Of 362,880 reallocations of raw values, 201,840 give zero hits at best, 138,720 give one, 20,880 give two and 1,440 give three. Exact tail for one or more is .44378. Subset DP agrees with enumeration.

6. **Restart schedules** (blocks.json). Forward path counts and independent backward recursion agree on all modes. 47/1,008 modes admit at least one schedule, with 1,536,419,202,542 mode/schedule pairs before choosing any gaps. These are highly dependent possibilities. All 24 multi-block packets passed. On 24 tiny packets, enumeration of all partitions agreed with both recursions.
7. **Actual raw values** (fixed.json). All 24 packets passed both endpoints with Holm .010 for each, no caps, maximum 503 legal draws for one panel. This removes the synthetic-index range limitation. Both positive suites intentionally condition on success per panel. The separate forward-source tests check that the implementation recognizes genuine BWT output without that conditioning.
8. **Short-block explanation** (widths.json). Among the passing schedules the fewest blocks is 12, for ascending MTF forward body at cut 11. Every solution needs at least one nonfinal scheduled block of length two. The only passing constant width is two, in exactly the 24 extreme modes. It has no diagnostic value. With a low marker any pair is the deleted-marker BWT of the reversed pair, and with a high marker it is the transform of itself. Sorting the three rotations verifies this for either strict order and ties. Ternary columns pass 3/3, 9/9 and 23/27 at lengths one, two and three respectively for each extreme. The actual row-pair scheme covers at most three panels.
9. **Marker overwritten in place** (replace.json). The maxima are seven panels with arbitrary filler, three with common filler, two with the raw value as filler and two with raw as position. All 1,452 ternary column/cut combinations and 216 planted panels passed. First attempt stalled before producing a result because its cumulative counts stopped at value 166, omitting the highest marker 167. The corrected library replace_fix.so includes 167 and bounds orbit length. A fresh complete run took 12.44 s and agreed with independent stable sorting on every position. No result from the stalled implementation is used. This code is specific to overwrite, separate from the deletion tests.
10. **E3 certificate** (certificate.json, 0.11 s). Just 21 intervals cover all 1,092 gaps in E3 across the eight modes. In the best common mode (forward body, high sentinel), gaps 0 through 31 leave the proper LF cycle 32 → 54 → 80 → 118 → 83 → 32. For gaps 32 through 136, row 5 maps to itself. For any proposed cycle edge j → k, count symbols smaller than L[j] in all of L and add earlier copies of L[j]. That must give k. The total counts are constant, and no listed row crosses the marker anywhere inside its interval, so checking the endpoints suffices. For a separate raw-index check, let I count strict inversions of the unmarked column. Stable LF has I+g inversions for a low marker or I+n−g for a high one. A full cycle needs the parity of n. This alone rejects 5, 4, 6, 5, 5, 5, 6, 4 panels respectively in table order.

## Limits

The exclusion assumes the specified ordering of ordinary symbols, standard stable sorting, the specified frame boundaries and a single fresh marker. The extra deterministic checks are scoped to their stated pipelines. Paired and overlapping modes are not independent trials. Neither the calibration nor the additional compatibility checks constitute a recovery gate. No fitted Eye key, plaintext claim or language score was used.

The sandbox denied termination of the original stalled overwrite process, and the command session had no remaining stdin control. PID 80655 was still mapping generated/work_W580/replace.so at closeout. Verify the mapping before stopping that process. The corrected run uses a separate library. The 17 JSON receipts total 1,677,420 bytes, each below 1 MiB.

## Next

No further W580 run recommended. The primary gaps and cuts are exhausted, the raw-index claim fails even by parity, and the only constant-width escape is universal for pairs. A new sorting alphabet or a different transmission model would need independent motivation. That is why this item ends before the hour.

WORK_SUMMARY id=W580 verdict=NOTHING readable=no gate=none eye_data=yes minutes=41
