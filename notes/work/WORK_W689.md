# W689 — Decode with Poro’s history-weighted random draw (Codex worker, GPT-6, 2026-12-14 08:07:40–09:43:44 UTC)

## Result

None of the 672 named settings decoded a full panel. Every nine-panel setting failed by its second payload draw, before any earlier card could affect the weights.
With the prescribed stream, E1 alone rules out every fixed bank of up to 37 rotations at all 74 shuffle stops, even if prior use increases the weight.
With the requested banks and suppression, even arbitrary synchronized draws fail across the nine panels.
These checks leave other deck updates and ways of using the generator open. They provide no readable text or evidence that the author used this routine.

## Test as fixed before running

Tier 1 literal trial, [batch 35](IDEA_QUEUE.md#batch-35-2026-12-14t073741z-ranking-job-by-worker-6). The deal, common 66,5 and repeated openings are already public. The new prediction is legal letters throughout the payload under one program and sustained English or Finnish. No fitted key, holdout, statistical test, seed inference or gate. Work only in this note, `scripts/work/W689/`, `results/work/W689/`, and ignored `generated/work_W689/`.

Targeted searches of `notes/IDEAS.md` and `data/research-map.json` for CreateWeightedRandom, Poro, LGM, weighted draws/sampling, homophones and 234899046 found related pools (including IDEAS G01/A51 and the map's cyclic-pool bound), no exact test. [W676](WORK_W676.md) checks fixed face intervals. [W672 G](WORK_W672.md) allocates candidate cards per letter. Here a letter changes the starting point for a draw among **all** remaining cards with visible history penalties. Compare W672 E's `scripts/work/W672/suppress.py` separately, especially addition in the deck chart with the previous position skipped. Do not count aliases as new.

* Inputs are `data/derived/messages.json` in E1 W1 E2 W2 E3 W3 E4 W4 E5 order and independent base-5 reconstruction from `data/derived/trigrams.csv`. Rebuild `results/work/W671/deck.json` with integer modular arithmetic and separately via quotient/remainder stepping and independent slot arithmetic. From 234899046 advance by 16807 mod p = 2147483647 before use. Descending swaps on identity from i=82 with floor((i s + floor(p/2))/p). Stop after 9 (D9) or 82 (D, state 278659395). Both must deal c0 at slots 74..82. Reset deck, stream at its stop and empty payload history per panel. Start c1 or c3, keeping earlier fields verbatim. No frame draws.
* For A=27,30 use A–Z with optional ÅÄÖ, space first or last. For x=0..A−1 rotate the original deck left by x or floor(83x/A), then remove the preceding label (initially the last frame label). Keep the last H **surviving** payload occurrences, H=2,9,27,all. Map them to reduced indices, preserving repeats. Also test the other reading of the window in a separate stratum, taking the last H payload events **before** filtering, with all-history shared. Restore the deck after every event. Primary 2 stops × 2 starts × 2 sizes × 2 orders × 2 rotations × 4 spans × 3 constants = 384 named settings, plus 288 declarations for the second convention. No extra credit for repeated names or uniform histories.
* Use the default global path in Poro [random.cpp](https://github.com/gummikana/poro/blob/d8290a6b95ffae729b41512a7da6cd2def098af9/source/utils/random/random.cpp) and [random.h](https://github.com/gummikana/poro/blob/d8290a6b95ffae729b41512a7da6cd2def098af9/source/utils/random/random.h), as text only. Start each slot at float32(1/82), multiply by .5, 0 or 1 once per occurrence. Sum left to right, multiply by rounded reciprocal, use one shared draw per event float32(s × 4.656612875e−10) with binary64 product. Round every float operation, return first weight ≥ residual, subtract on misses and fall back to slot zero on exhaustion. For zero total use IEEE infinity and NaNs with unordered comparisons. Report constant 1 on its own. This is a hypothetical composition.
* Separate native float and explicitly rounded Python ports must agree on every event's forward image, including after any failure. Retain the full Cartesian inverse as rank masks, with exact multiplicities and first failures per panel and packet. A zero mask kills the product, since all state is visible. Verify first on boundary and fallback vectors, repeated labels, forced missing outputs and uppercase prose from `data/reference_texts/kalevala_english_pg5186.txt` and `data/reference_texts/kalevala_finnish_pg7000.txt` with nonletters collapsed to spaces. Use Python Random(689) for independent draws. Check planted membership and forward replay, including framing. Treat disagreements as unresolved until diagnosed.
* Read each complete packet and each isolated complete panel, first 32 lexical alternatives per ambiguous case (Unicode order), mark the rest open. Flag sustained coherent English or Finnish even in a single panel and stop widening for independent replay if credible. Success requires one fixed program for all nine, readable text and exact independent re-encryption including framing. A prefix, legal inverse or numerical round trip alone fails. An empty cell excludes just the corresponding program. Caps or unread alternatives stay UNKNOWN.

### Follow-up 1 — all rotation alphabets and every suppression strength, fixed before running

A different short alphabet could assign arbitrary rotations to letters. Instead of fitting one, test a necessary condition using only ranges. Keep D9 and D and both reset frames. Allow a common real-valued suppression parameter rounded to **any binary32 in [0,1]**, a common integer history length from zero through the longest possible history (including unbounded), and either window convention. For each event, bound which of all 83 origins could give that label. In each parameter box, if one event has no possible origin even at full width, reject. Otherwise any collection of m events with pairwise disjoint origin sets requires at least m distinct rotations. Reject a bank of ≤37 if m≥38. The bank may include unused entries and arbitrary repeated assignments. No bank or text estimation. Try each panel separately as well as the shared case. Report uncovered boxes as UNKNOWN. For the named primary constants and spans report exact full-width empty cells and disjoint-set bounds separately.

Subdivide the parameter range as needed, covering closed endpoints. Use monotonic binary32 operations on nonnegative weights. Retain every possibly selected target including fallback to zero and special-case zero total. For soundness allow history endpoints to vary independently within a box. Greedy disjoint counts are lower bounds only. Independently validate successful exclusions with a second route to the witnesses, direct native samples at endpoints and interiors, supplied small banks and degenerate cases. No statistics, no widening on readable output, no credit for matching the already public opening.

### Follow-up 2 — can any common draw stream work? Fixed before running

Follow-up 1 still takes the stream as given. Relax it to an **arbitrary binary32 in [0,1] per payload clock shared across panels**, independent between clocks. This includes every synchronized stream with one common draw per event and any warmup. Keep a common constant in [0,1], integer lookback (zero to all), both conventions and reset frames. Test every partial posted shuffle stop 9 through 82, with primary stops reported separately. Use the fixed banks for A=27,30 and both rotations. Also enlarge the unit bank to slots 0..36. There is no inference of any stream or letter values. If a box of parameters has a clock at which the nine unions of possible draw values have empty intersection, reject that box. Reject a setting only on a complete cover. A retained interval or uncovered box stays UNKNOWN.

Use the first 48 payload events, sufficient if a conflict occurs. Search by subdivision, including endpoints, with outward bounds on ordered normalization and subtraction. Verify proposed contradictions independently by a second interval calculation. Validate inclusion on known synthetic packets, including common arbitrary draws, different languages, repeated histories, endpoint draws, and a deliberately incompatible clock. Retain compact counts by bank, stop and start. This is a feasibility test, with no ranking or automatic text claim.

### Follow-up 3 — exact threshold refinement, fixed before running

Some spread-bank cells hit the subdivision limit in Follow-up 2. Keep the same 48 clocks, decks, starts, banks and success rule. Recheck spread banks with a sharper independent calculation. For each reduced list and selection prefix, bound the largest float draw accepted somewhere through that prefix. Invert each rounded subtraction by monotonicity on binary32 values, verify its cutoff and next value, then verify the resulting prefix boundary by forward subtraction. Include slot-zero fallback as a separate interval. Combine closed ranges by an integer bit-pattern sweep, allowing the full [0,1] binary32 interval. Only empty common intersections count. Subdivide on binary32 constants and integer history as necessary. Singletons with nonempty intersections at every clock are only compatible, never readings or fitted streams. Count any remaining caps as UNKNOWN. Test the sharper inverse on generated positive packets and exact endpoint controls first.

### Follow-up 4 — all intermediate decks and positive reinforcement, fixed before running

The linked routine multiplies by a float without enforcing suppression. Test the other direction of the same model, every **finite** binary32 factor above 1. Also extend the arbitrary-bank test through the intermediate deck stops. Use E1 alone, under its own continuing stream, c1 and c3, both windows and all history lengths. One contradiction here suffices for nine panels, even with serial stream carry after E1. Retain the ≤37 rejection and independent verification of Follow-up 1. Give no additional credit to repeated suppression cases or to reinforcement with no surviving history, which is exactly uniform.

For growth, lower weights come from the shortest history and smallest factor, upper from the longest and largest. At the third payload event only one prior item can have weight increased, so a large factor may force that item independently of all later calculations. Check this first, with outward ranges for the entire positive tail. Ignore events with nonfinite bounds for purposes of exclusion. Validate increasing boxes and large finite factors on synthetic lists, with the literal sampler as oracle. Unresolved regions remain UNKNOWN. Exclude negative, infinite or NaN inputs.

### Follow-up 5 — resolve residual clocks without the padded screen

The D9 and D refinements finished. Some intermediate stops (including 31 and 34) reached the 6,000-node cap. Their retained clock counts point repeatedly to c3. A preliminary rotation calculation for the known c3 split suggests an exact first-draw conflict in 26 of 74 stops for FI30 spread and 40 for EN27 spread. Verify that observation directly by physical deletion for every rotation and all 82 possible uniform slots. For c1 the corresponding clock has at most one surviving occurrence, of label 66. Test it directly with discrete cutoffs, bypassing padded screening. Where still needed, extend from 48 to the first 96 payload clocks (present in all nine). Apply only to combinations still unresolved by both previous tests. Use the same common-draw criterion. Check retained contradictions with forward cutoff verification, include a positive shared-slot control and test the extended histories on synthetic packets. No parameter estimate. Never count an incomplete cover as a rejection.

## What was run

Reproduce from the repository root with Python 3 (standard library), clang++ and IEEE round-to-nearest binary32. The shell's `python` and NumPy were unavailable. No installation or external corpus was needed. C++ is original offline code, with contraction and fast math disabled. Native files and compiler temporary storage go under the ignored work directory. All receipts below are in [results/work/W689](../../results/work/W689/). Timings are elapsed seconds per job and overlap.

```sh
w=scripts/work/W689
sh "$w/build.sh"
for job in check trial openings aliases width cover shared tight reinforce residual verify
do
    python3 -B "$w/$job.py" || exit 1
done
```

* `ports.py` and `physical.cpp` are the two scalar implementations. Python uses explicitly rounded float values, counts by label and an origin correction on the once-reduced deck. Native code rotates, deletes, maps the actual surviving history to indices and scans weights. The two reductions of the window are kept separate. The deck check uses modular multiplication and a direct modular jump with inverse card positions, and continuing draws use quotient/remainder and modular multiplication. The CSV replay evaluates each digit triple as 25a+5b+c.
* `check.py` took 57.41 s. `trial.py` took 571.90 s, `openings.py` 0.79 s and `aliases.py` 7.46 s. `width.py` took 10.37 s. `cover.py` with `proof.cpp` and `stress.cpp` took 15.25 s for controls and 40.73 s for the continuous suppression cover.
* `shared.py` with `shared.cpp` and `probe.cpp` tests arbitrary common draws. `tight.py` with `tight.cpp` and `limits.cpp` refines float thresholds. `reinforce.py` with `reinforce.cpp` extends the bank certificate.

## Results

### Literal result and a two-draw check

All 82 swap partners and raw states match W671. D9 stops at 1465118639, D at 278659395. Slots 74–82 give 50,80,36,76,63,34,27,77,33 under both. JSON and CSV agree on 1,036 labels. There are 1,027 payload events at c1 and 1,009 at c3.

**Every packet fails before the weights can change.** The first history is empty. The only previous payload card at the second event has just been deleted. If the missing card is at original slot p and the proposed rotation is r, its origin on the reduced ring is (r−[r>p]) mod 82. The observed reduced slot minus the uniform draw index modulo 82 must equal that origin. Inverting it gives the following required original rotations. Each row needs every listed rotation in the same bank.

| Deck | Start | Uniform draw slots | First rotations | Second rotations |
|---|---|---|---|---|
| D9 | c1 | 45, 11 | 21 | 77 |
| D | c1 | 73, 38 | 63 | 29 |
| D9 | c3 | 45, 11 | 2 / 3 | 51 / 16 |
| D | c3 | 73, 38 | 58 / 15 | 60 / 9 |

At c3 the slash separates the first three panels from the other six. For instance D9 at c3 needs both 2 and 3. Neither spread bank has both, and the consecutive banks then miss 51. The two-draw obstruction extends to any penalty on earlier surviving payload cards with the same initially empty history and uniform unvisited cards.

**No full panel, no full packet, no text to read, zero unread alternatives.** Individual panels lasted at most two payload events. Even away from the prefix, the longest unbroken stretch with nonempty masks was 11. The following counts are numerical settings before the two space placements. Each row counts both starts and both stops. The slice rows omit the shared all-history setting.

| Window | Constant | Settings | Empty cells | One choice | Multiple |
|---|---:|---:|---:|---:|---:|
| Last surviving | .5 | 64 | 43,365 | 20,798 | 989 |
| Last surviving | 0 | 64 | 45,393 | 17,931 | 1,828 |
| Last surviving, uniform control | 1 | 64 | 42,304 | 22,748 | 100 |
| Slice then filter | .5 | 48 | 32,150 | 16,217 | 497 |
| Slice then filter | 0 | 48 | 32,921 | 15,048 | 895 |
| Slice then filter, uniform control | 1 | 48 | 31,728 | 17,061 | 75 |

`choices9.json` and `choices82.json` record each numeric setting as stop/start/span/window/constant/size/rotation. Span 0 there means all. In natural panel order, bit x in each `choices` integer permits rank x. Its popcount is the multiplicity. Multiply the counts to get `paths`, including zero. `first` is the first impossible absolute c index. `openings.json` checks the masks, counts, first failures and the early arithmetic. Of 336 numeric declarations, 224 have individual mask arrays and 16 distinct constant-1 arrays each occur seven times. Spaces change only their rendering. Across the 342,048 projected cells, every one of the 7,097,496 underlying rotation probes agreed between ports, with zero fallbacks on these data (`trial.json`).

### Controls and W672 overlap

* Every one of 336 English and 336 Finnish prose-plus-alphabet plants retained its input and re-encrypted with its frame, 83,664 events total. There were 398 nonunique plants. Taking the least permitted rank at each event also replayed the same ciphertext. The repeated-history tests include 84 forced collisions and 168 deliberately absent nonprevious outputs. All 126 test rows agree, 62 differ from uniform. All 11 directed vectors, 246 uniform boundary probes and 4,096 random probes pass. With two equal surviving masses, the first normalizes to 0.4999999701976776. That exact draw selects the first, the next float 0.5 selects the second. Both positive-total exhaustion and a zero total reach slot zero. During synthetic development the zero-total case exposed overflow in **my diagnostic byte**. Switching the flag stride from 100 to 83 fits all three statuses. Controls were rerun successfully before the Eye trial (`controls.json`).
* In W672 E's inverse-deck chart, positive skip with a floor draw deletes the previous slot **before** adding x. For constant 1 the Poro scan agreed with floor(82s/p) on every used draw. With unit rotations the two programs agree locally for x≤p. Above p, W689 loses one slot. At c1 and EN27 they agree on all letters at 697/1,027 D9 events and 684/1,027 D events. These are local aliases only. C3 was outside W672 E.
* `aliases.py` reuses the actual W672 `emit` function. Compare all 74×3×3×2×4 = 5,328 operations per size at c1 on the first E1 event, using each letter, both new space conventions and both rotation rules. Only space-last unit banks match any whole first-event image. There are 4, 2, 1, 1 matches for D9/27, D9/30, D/27, D/30. For every history variant of each match a run of rank zeros and one test rank distinguishes them within five events (`aliases.json`). There is no whole-program alias in that intersection.

### Follow-up 1 results

At .5 the 16 primary packet declarations for stop/start/window, even with all 83 origins, have **6–206 empty cells**. At 0 they have **14–469**. Slice-first ranges are 1–121 and 5–249. With constant 1 there are no empty cells at full width, but all 83 rotations are required across nine panels, and each individual panel needs at least 51. `width.json` gives zero-based flattened payload witness indices and separate panel counts. The disjoint-set bounds need no choice of alphabet.

The continuous test rejects every ≤37-rotation bank in **each panel separately**. All 72 combinations of two decks, two starts, two history conventions and nine panels closed, with zero uncovered regions. Of 30,856 certified regions, 15,532 have an impossible event and 15,324 have 38 pairwise disjoint nonempty rotation sets. These counts describe the subdivision, not probabilities. They include the zero-length history and histories longer than a panel, which truncate to all available occurrences.

The first calculation walks backwards around the deck from the target with padded cumulative masses. It only proposes witnesses. To credit one, the second calculation rebuilds the two endpoint histories and all physical orders. For k≤1 the longest history at the lowest k gives lower weights, the opposite corner upper weights. Bound each ordered sum, then each reciprocal in reverse order. Multiply lower weight by lower reciprocal for a lower probability, upper by upper for an upper probability. For residual [a,b] and mass [l,h], allow acceptance if h≥a. If l≥b no later slot can be taken. Otherwise propagate [max(0,fl(a−h)),fl(b−l)] on misses. Admit fallback at slot zero unless a comparison must have succeeded. Conservative indeterminate sums cannot prove an exclusion. The verifier checks disjointness again with these outer sets.

`cover.json` records 640,985 event verifications, maximum subdivision depth 14 and per-panel traversal fingerprints. Limits of depth 30 or 60,000 nodes per cell were never binding. Tests cover 16,220 interval queries, 1,115,769 point comparisons, 43,264 required inclusions including 1,886 fallbacks, and 16,640 membership checks on 80 further prose plants.

### Follow-ups 2 and 3 results

Consider any common draw at time t. In each panel take the union of draws capable of emitting its observed label from any permitted rotation. If even the **outer bounds** on those unions have empty intersection across panels, every common draw fails at t. Different parameter regions may fail at different times. This checks a necessary condition without constructing a stream.

For the first 48 clocks `shared.json` has 74 stops × 2 starts × 2 window conventions × 5 banks = 1,480 declarations. The cumulative screen is conservative about which contradictions to try. The verifier works backwards from the acceptance interval, expanding residuals one float outward before adding back probability bounds. It also checks missing every slot when the first label is targeted. A sweep counts overlapping panels, processing closed starts before ends. Of 627,077 proposed contradictions, 30,895 lacked confirmation with these bounds and received no credit. The other 596,182 regional contradictions close 1,204 whole declarations. The remaining 276 declarations reach depth 22 or the 5,000-node budget with at least one uncovered region, all in spread FI30. Controls took 6.41 s, testing 4,007.62 s.

* **Unit rotations**, including the full 0–36 bank, fail for all stops, frames and windows. All 888 declarations close in one box by c9. D9 fails the 37-slot test at c9 from c1 or c5 from c3. D fails at c3 from either start. These root checks allow each previously used card any mass between zero and the base weight, even independently. No finer assumption about how suppression varies is needed there.
* **Spread rotations** close in all 296 EN27 declarations and 20/296 FI30 declarations in this first pass. The positive controls use 50 shared-draw packets, 21,600 emissions and 4,800 membership checks including both endpoints. A deliberately disjoint two-panel clock fails as required.

The refinement uses that success somewhere in a prefix is monotone in the draw. For normalized probabilities p, start at the last mass in the prefix. Given suffix cutoff z, the preceding cutoff is the largest binary32 u satisfying fl(u−p)≤z. This includes immediate success at u≤p. Walk backward, checking the cutoff and its next float. Replay each resulting prefix from both boundary values. A target requires a draw strictly above the cutoff before the target, at most the cutoff through the target. For a first-slot target also include draws above the full-list cutoff. Lower masses give a lower cutoff, upper masses an upper one. Intersect the resulting nonnegative float bit ranges exactly. At a single parameter point this gives exact preimages, on boxes it is an outer bound. The fast screen only prioritizes checks. The new thresholds passed 2,048 independent binary searches and the same packet controls.

`tight.json` reports 7.65 s of controls and 4,081.21 s for 592 spread declarations, including repeat coverage of previously verified cells. The discrete method checked 2,980,634 clock boxes and certified 614,609 regions. Of the 276 declarations left open, 219 now close, including both D9 and D at both starts. The 57 still open have 435 uncovered boxes, all from the 6,000-node cap. None reached depth 45. The preliminary screen omitted some real contradictions around uniform boundaries. This loss of precision affects completeness only. A rejection always needs the separate proof.

### Follow-up 4 results

**E1 alone excludes every fixed bank with at most 37 rotations at every stop 9–82, for the prescribed continuing stream, with any finite nonnegative float32 multiplier.** This includes boosting the most recent eligible labels. There is no claim about dialing an arbitrary stream and an arbitrary bank simultaneously.

`reinforce.json` covers 296 E1 cases (74 stops × two starts × two windows) per direction. The suppression half reproduces the eight original E1 traversal fingerprints and all their counts. Of 180,912 suppression regions, 93,504 have no legal origin at some event. Of 497,316 growth regions, 411,896 do. The rest contain disjoint sets requiring at least 38 rotations. No uncovered region, maximum depths 14 and 16. The growth half starts with 128 power-of-two intervals from one through the largest finite float. It tests the third event first because it can already force a different label before any products overflow. Where growth histories would make a bound nonfinite, the affected event supplies no rejection. An empty history (also a one-event slice before deletion) is uniformly weighted for all constants. Controls took 6.45 s, tests 543.09 s. The increasing-weight check passes 13,548 synthetic boxes, 782,607 point comparisons and 418,910 required inclusions.

### Follow-up 5 results

At c3 after a fresh start the only prior label is the excluded 5. Physically generating each reduced list and checking all 82 common indices verifies the first-draw conflict for 48 versus 49 at 40/74 EN27 spread stops and 26/74 FI30 spread stops. A pair of deliberately shared-slot outputs at each stop passes. This settles both c3 window conventions at stops 31 and 34 in one region each.

`residual.py` and `residual.cpp` retest exactly the remaining 57 FI30 spread declarations, over 96 clocks. Each box gets a direct c3 check, with the c3 fresh-start check reusable for every subdivision. Further contradictions use the same verified discrete thresholds. All 57 close in 82,303 regions and 209,232 clock checks, maximum depth 29. None hit depth 50 or 30,000 nodes. In 53 declarations at least one certificate uses a clock beyond the first 48, as late as c97. This does not prove that the extra clocks were necessary. Controls on 50 longer packets pass 9,600 checks covering 43,200 emissions, including 218 fallbacks. `residual.json` records 17.20 s for controls and 479.89 s for testing.

Together the three passes reject all 1,480 synchronized-draw declarations. `verify.py` checks the parameter grids and that every declaration left unresolved by both shorter passes was addressed. It also checks all saved panel products and the result size limits. The extended calculations took the run about six minutes past the 90-minute target. At most two calculations used CPU concurrently.

## Limits

These are deterministic contradictions for a fixed reset deck, deletion of the previous label, empty starting payload history and the given rotation rule. The two extensions relax **different** assumptions. Unknown fixed rotation banks of width ≤37 were tested with the specified stream. Unknown synchronized draws were tested with the specified banks and attenuation in [0,1]. We did not allow both freedoms together. Variable draw consumption across panels, weights on unseen cards, interleaved metadata and persistent deck edits remain open. The public source specifies a sampler, with no evidence here of a connection to the actual encoder. No fitted key, gate or statistical inference.

## Next

One bounded follow-up would process c1 through c15 as unscored events, carrying their weights into c16, and test the remaining payload with arbitrary synchronized draws and the same short banks. This would ask whether an externally generated header supplies the missing history. Estimated cost 45–75 minutes with the interval verifier.

WORK_SUMMARY id=W689 verdict=NOTHING readable=no gate=none eye_data=yes minutes=96
