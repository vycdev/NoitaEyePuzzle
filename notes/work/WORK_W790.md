# W790 — Can the Finnish row alphabet satisfy every transition? (Codex worker, GPT-6, 2026-12-14 23:23:40–2026-12-15 00:17:30 UTC)

## Result
Two independent searches ruled out every row alphabet in all 12 remaining FI30 settings with supplied digits.
Each of the five opening splits has legal rows. No single permutation connects all the required transitions.
The prefix through raw c32 already suffices. Separately, every set of eight complete panels also fails in these 12 settings.
Together with W756’s split exclusions this closes its 48-setting supplied-digit arm.
Free digits and other tables remain open. No text was recovered or scored.

## Test as fixed before running

Tier 1, W790 only. All nine panels are exposed. The question is whether any one bijection permits every transition in each remaining supplied-digit setting. No fitted recovery, inferred text, language test, selection of an Eye key or gate. Only feasibility counts and contradiction checks. Keep any anonymous witness in memory and require physical regeneration of all panels with their frames. Compatibility alone is UNCLEAR. NOTHING requires two checked exhaustive negatives for **each** of the twelve cells. A cap, failed check or unresolved disagreement leaves the affected result UNKNOWN.

[W756](WORK_W756.md) eliminated 36 settings at the splits and capped twice at five million extensions on the remaining twelve. Its named orders are a strict subset. [W772](WORK_W772.md) used history counts and [W782](WORK_W782.md) used supplied passages. Targeted searches of notes/IDEAS.md and data/research-map.json for these IDs, row alphabet, shuffled rows, previous letter, FI30 and clock digit found no completed version of this test. Use W756's split.json, w756lib.py and plants.py, with its dfs.cpp and layer.cpp as reference checks. The change here is to constrain interior transitions from both ends, including distant occurrences of the same letter or image, without assuming a verse.

Use batch 51 and 46 conventions. Rebuild data/derived/messages.json from the digits in data/derived/trigrams.csv in E1 W1 E2 W2 E3 W3 E4 W4 E5 order. Verify c0 by slots 74..82, then 66,5 and the opening tree through the two triple splits. Replay results/work/W671/deck.json starting at 234899046, multiplying by 16807 mod 2147483647 before each nearest-integer draw R(n) on 0..n−1. Use D9 after nine descending swaps or D after 82, also D with a singleton draw. Keep the earlier fields, reset at c1 or c3, use SD rank y after deleting the preceding glyph from B, initially B[0] at c1 or the panel's c2 at c3. Reject forbidden first glyphs separately.

Menu in W756 order **6,7,12,13,20,21,22,23,38,39,46,47**, S only. From each matched stop shuffle 31 fresh lists of 0..81 with 81 descending swaps each, use the specified direct or inverse orientation Q, then R(30) once per body clock including the skipped k[0]. FI30 indices A–Z, ÅÄÖ, space, C(x) = x or floor(82x/30). Keep row a at t iff Q[a]⁻¹(y[t]) = C(x). The common reset row is 0..30, subsequent rows 0..29. An edge to b requires π(x) = (b−k[t+1]) mod 30. One permutation for all panels. No successor across boundaries.

Route A merges equal histories and decides one row per layer, propagating both ways with shared permutation restrictions, matching unused images and learning conflicts from dead layers. Route B independently decides by partial permutation search, checking explicit transition support. Either may refute a subset as a necessary condition, but acceptance needs the whole packet. Run in order with each route's remaining 1,800 CPU seconds divided equally among remaining cells. No recycling time to earlier caps. Null limit per route is 30 CPU seconds **per packet**, shared in the same way. Report first obstructions, aliases and coverage. No p-value.

Controls before Eye decisions, labelled Python Random streams rooted at 790. Compare with exhaustive enumeration of all first rows and permutations on tiny alphabets. Generate three full practice packets per cell (36 total) with W756-style shared openings, varied permutations and resets including 30, using batch-normalized Finnish Kalevala or synthetic letters. Check true paths with both routes, physical encoding and forward letter trials even if unrestricted trials cap. Include impossible joins with individually working paths and a common legal reset. Run eight common uniform relabellings of c1 onward retaining c0, and eight uniform deck-head shuffles of slots 0..73 keeping the tail and generator instructions fixed. Reuse the same decision code. This is W756's existing encoder, no new fork-length prediction. Only notes/work/WORK_W790.md, scripts/work/W790/, results/work/W790/ and generated/work_W790/ are owned here.

Implementation details fixed on practice cases before target access. Use 162 complete toy inputs, 5,000 further tiny cases and W756's two older solvers only as controls. For each of 36 full cases test the true reset and all entries, 20 supplied entries with free reset, then nothing supplied (one CPU second in this last diagnostic). In each of 12 joins, distinct letters at reset would need the same image. All true-path and contradiction checks must pass. Caps in unrestricted practice runs never count as rejection. Route A uses incremental bit masks for layer choices, tracks forced edges and checks both matching projections. It retains short lists of entries covering dead layers. Route B cuts at splits, searches between cuts from both ends, defers a common two-clock lead-in and checks triple support separately. Budget covers construction and decision in each compiled route. Count equal input descriptions by the table, tape and trace together. Reset c3 in a relabelled packet uses its relabelled c2. Use the same slot permutation for D and D9 in each deck control.

Input check correction before any decisions. W756's practice lengths sum to 1,027 but differ by panel from the public bodies. The adapter stopped at its length assertion. Check the actual c1 lengths 98/102/117/101/136/123/118/119/113, retain the W756 practice lengths and the unchanged rule.

### Follow-up 1 — Can the decisions detect a bad join at the very last glyph?

Fixed after the one-second unrestricted practice trials, before fresh draws. Make a fresh pair for each setting using actual panel lengths, uniform synthetic letters, the five opening splits, a uniform row permutation and a random reset (force 30 for c1). Accept the first draw with at most 128 combinations of legal rows across the five forks, to keep these positive controls computationally useful. The product does not include the one-branch c1 reset. Reserve two indices on W2. Use one only at its penultimate position and the other nowhere on W2, and use both as predecessors on at least one other panel. Swap their images on W2 alone. Require a changed last rank and verify both physical packets, including the unchanged openings. All nine panels still work individually, eight together, and all nine through the penultimate W2 position. An alternative common permutation could exist, so the changed case is a challenge, not an assumed negative. Give each unrestricted decision 20 CPU seconds per route and case, with no supplied entries. Check the true paths and require no false rejection. Only a paired exhaustive negative establishes a contradiction. No changes to the main test or verdict.

### Follow-up 1a — Distinguish a changed letter from a changed order

At least one changed practice packet is feasible. Before comparing its rows, predict compatibility under the **original** setting by checking whether the changed final rank is among the 30 ranks of the original W2 final row. Verify by trying each final letter through physical SD with the original reset and permutation. Count changed packets needing another setting separately. Do not equate any compatible observation with evidence for a new order.

### Follow-up 2 — Are the tails or any one panel essential?

Both main routes exhausted all cells. Fix two independent relaxations, always using the same tables, clocks and S, with the original reset and permutation ranges. (a) Keep all nine only through raw c64 inclusive. This leaves 576 or 558 body observations. If every setting is still impossible, arbitrary replacements after c64 cannot help. (b) Omit one whole panel at a time, keeping the other eight in full, for 108 decisions per route. All 108 paired negatives would rule out repairs confined to any one panel. This claim would cover only these twelve cells. Check positives for both projections on the fresh unmodified practice packets first. No additional statistical test. These are weaker necessary conditions on the same inputs. Require two complete negatives on the **same** projection for every exclusion. A projection cap stays UNKNOWN without affecting the original. Use 240 CPU seconds per route on (a), then the balance of 1,790 seconds minus that route's main and (a) cost on (b), in addition to the separate null and practice budgets. In (a) visit in W756 order. In (b) visit in increasing product of legal row counts at remaining forks, breaking ties by W756 order then panel. Allow each remaining test up to three times the current equal share, bounded by the balance. Check feasible projections in memory by physical replay. No fitting.

### Follow-up 3 — Does the contradiction need transitions after the last split?

The last divergence from a shared opening occurs at c25. At c25 all three distinct ranks have to be legal in one row. Only at c26 do those three emissions constrain three later rows. Test raw prefixes ending at **c32, c26 and c25**, in that order. The first is a short check with seven transitions after the split. Report per depth and setting, with no claim that an observed upper bound is the earliest possible failure. Same twelve cells, SD, S, unrestricted bijection, two decisions, all nine panels, no language test. Check each projection of the unmodified synthetic pairs with true paths first. Only two checked exhaustive negatives at a depth imply an upper bound there. A feasible prefix must physically replay and gives no positive evidence for the full input. Caps stay UNKNOWN. Use only remaining decision time within the original 1,800 CPU seconds per route after the main and Follow-up 2, reserving 1 second for rounding. Divide the balance equally among remaining depths and then among remaining settings in W756 order. Skip a whole depth with less than 1.2 CPU seconds available per route for the depth. The use of a shorter prefix can make the decision harder by removing constraints.

### Follow-up 4 — Do the other observations force the final row in practice?

Follow-up 1a classified four compatible one-glyph changes, all explainable by changing just the last letter. A stronger question is whether *any* of the 82 final ranks outside the original row's 30 can be made legal by changing the common permutation. Use only the 12 synthetic packets from Follow-up 1. Hold out the last W2 rank. Add a temporary terminal symbol numbered 82 to the decision alphabet, allowed exactly on ordinary rows different from the original final row. Its dummy letter is immaterial because no successor uses it. No other history reaches this W2 position with the same prefix. Check that the ordinary rows have distinct sets of 30 ranks. A paired exhaustive negative proves the original final row is forced given the other observations. Then physically test every rank through that row and count the exact set. A positive requires an actual new rank outside the original set and exact physical regeneration of the amended packet. Check the encoding first with the original row permitted alone, and again with the original row forbidden under the supplied true permutation and reset. Require YES then NO. Remove all supplied entries for the decision with 20 CPU seconds per route and packet. A cap cannot establish uniqueness. No new Eye test or claim of plaintext recovery.

## What was run

From the repository root with Python 3.9.6 and Apple clang 21, at most two single-threaded decisions at once. All new code is in `scripts/work/W790/` and compact receipts in `results/work/W790/`. The practice source is the public Finnish Kalevala, `data/reference_texts/kalevala_finnish_pg7000.txt`, uppercased after NFC normalization with runs outside A–ZÅÄÖ collapsed to spaces and outer spaces removed. The book includes its front and back matter. The temporary executables and input copies were removed after verification and are reproducible locally. Their sizes and SHA-256 values, source versions and result file hashes are in `manifest.json`. Recreate local copies and executables under `generated/work_W790/` with the commands below. Counts for completed decisions are deterministic. CPU deadlines can change which cases finish on other machines.

```sh
w=scripts/work/W790
sh "$w/build.sh"
python3 -B "$w/controls.py" tiny rows segments dfs layer
python3 -B "$w/controls.py" 1 rows segments
python3 -B "$w/run.py"
python3 -B "$w/last.py"
python3 -B "$w/project.py"
python3 -B "$w/fork.py" rows
python3 -B "$w/fork.py" segments
python3 -B "$w/terminal.py"
python3 -B "$w/audit.py" prefix omit fork32 fork26 fork25
python3 -B "$w/manifest.py"
```

`inputs.py` adapts W756 imports to local storage and omits the unused NumPy imports, absent on this PATH. It uses W720 and W721 plus an independent jump to each row draw to compare forward emission against inverse lookup. The deck, rows and digits also pass W756's swap-pop and modular checks. The two W756 reference programs run only on tiny inputs. On this compiler the unqualified call to `bind` in W756's layered checker picked the standard library function and failed the tiny comparison. The build renames that helper in a generated copy. No historical receipt is regraded. A preliminary full-size control also caught an undersized active-edge list in the new rows solver. The corrected list holds every edge of these packets. Tests below use the corrected programs. `run_sources.json` pins the code present for the main run.

### Why these searches cover the family

**A, rows.cpp.** Use a node for the history *before* each glyph. Every outgoing glyph at that node must be legal from the same row. This is necessary by induction from the common reset because a row and SD rank determine at most one letter. Store a noninitial row as its unshifted image u. On each edge the parent's chosen row emits x and the child's choice must equal π(x). Conversely any assignment obeying every edge spells a legal path. Final glyphs constrain their row but introduce no extra edge.

When x maps to u, delete every parent choice emitting x if u is impossible at the child. In reverse delete u at the child if no parent choice emits x. Apply these masks at every layer. If they empty a layer, retain a list of the specific entries whose masks cover all its alternatives. Checking the exact list later is sufficient for rejection. Fixed rows impose restrictions in both directions. Intersect all uses of each letter and image and remove conflicting pairs before branching. The two matching checks cover the restricted letters and the restricted images. Indeed two matchings covering those respective sets can be combined along alternating paths and cycles to cover both sets. On an odd path take the larger matching. On an even alternating path both endpoints lie on the same side and at most one needs coverage, since the matching for that side already covers all required vertices there. Unrestricted leftovers pair freely. Failure of either check is therefore conclusive. Branch over every remaining choice at a selected node, preferring small sets. A complete assignment fills unused entries arbitrarily.

**B, segments.cpp.** Find divergences by direct pairwise comparison. Enumerate legal row choices there and at reset. On stretches between them, advance through known images, retreat through known inverse images and keep all predecessor alternatives when the reverse step is ambiguous. A shared two-clock stretch before the first split may be checked last, trying every allowed reset. Branch on every remaining value of a constrained letter or inverse image. As an independent early check, each consecutive triple needs a middle image v decoding letter x, a preceding letter h and a following image w with π(h)=v and π(x)=w. Thus h=x iff v=w. For each assigned entry intersect the middle choices admitting such a pair consistent with it. An empty set refutes that branch. Triples wider than 16 skip this extra check. The full path test still includes them. Neither solver needs an assumption about the language of the path. They share input handling, time accounting and final witness checks in `common.h`, with separate decision code.

## Results

All 1,036 glyphs agree with the base-five digits. Frame c1 has 1,027 observations and 910 distinct histories before observations. Frame c3 has 1,009 and 908. Deck slots 74–82 match the nine c0 glyphs in order. All 12 input descriptions differ. None fails a first glyph or single split. In order of IDs the table pairs are D9 direct spread, D9 inverse identity, D direct identity, D direct spread, D with singleton direct spread, D with singleton inverse spread. Even IDs use c1. For the six tables, the minimum number of legal ordinary rows over all 82 possible ranks is 5, 4, 5, 5, 5 and 6 respectively. So no isolated rank is missing. Even the five forks can be satisfied simultaneously if the row choice at every distinct history is independent. Each row below is **impossible in both searches**. Fork counts are legal rows at raw c3/6/10/21/25 before connecting the transitions. A search node is one recursive call, with forced steps inside it. The routes count different objects.

| W756 ID | Fork counts | A nodes | A CPU s | B nodes | B CPU s |
|---:|:---|---:|---:|---:|---:|
| 6 | 2/4/1/1/2 | 324,817 | 0.291 | 3,504,062 | 0.446 |
| 7 | 2/4/1/1/2 | 875,359 | 0.747 | 12,362,401 | 1.456 |
| 12 | 2/3/5/2/1 | 1,537,083 | 1.379 | 14,749,554 | 2.049 |
| 13 | 2/3/5/2/1 | 2,973,901 | 2.617 | 36,801,573 | 4.464 |
| 20 | 8/1/3/1/2 | 625,219 | 0.554 | 6,330,271 | 0.774 |
| 21 | 8/1/3/1/2 | 469,813 | 0.407 | 5,278,597 | 0.594 |
| 22 | 2/2/4/1/1 | 619,715 | 0.602 | 5,983,387 | 0.769 |
| 23 | 2/2/4/1/1 | 335,107 | 0.306 | 3,873,480 | 0.469 |
| 38 | 7/1/6/1/2 | 110,885 | 0.095 | 1,586,281 | 0.194 |
| 39 | 7/1/6/1/2 | 85,946 | 0.073 | 2,220,339 | 0.264 |
| 46 | 3/1/1/3/2 | 437,711 | 0.417 | 4,428,101 | 0.513 |
| 47 | 3/1/1/3/2 | 329,190 | 0.304 | 5,245,402 | 0.606 |

Totals in `eyes_rows.json` and `eyes_segments.json` are 8,724,746 calls in 7.793 CPU seconds and 102,363,448 in 12.598. Route A reused a dead-layer conflict 313,077 times. No witness, literal panel or selected text to read. These searches decide the whole packet without locating its earliest impossible prefix.

**Practical checks.** All four programs agree with enumeration on 5,162 cases, including all 162 pairs of two-glyph panels and second digits on the fixed 2-letter toy. There were 2,530 feasible cases, 671 with a unique reset and permutation given any supplied entries. A zero allowance produced CAP in each new route. For each of the 12 settings, two Finnish book draws and a uniform-letter draw use the five shared openings, with resets 30, 0 and a random interior value. Both routes accepted 36/36 true paths, 36/36 with only 20 entries supplied and 24/24 join halves. Both rejected 12/12 joins. With nothing supplied, A solved 6 and capped on 30, B solved 4 and capped on 32 in the one-second diagnostic. Every returned full practice witness regenerated its glyphs including the frame. Full-size control decisions used 32.317 and 33.329 CPU seconds. See `tiny.json` and `controls_*.json`.

**Nulls.** Each group has 8 packets × 12 settings. A cap on either side keeps a case unknown. No null witness. The two forbidden first glyphs are H6 in IDs 6 and 12, where deletion removed the first required glyph. Raw c6, c21 and c25 account for all first fork failures. The rest needed the joint decision. These controls describe how often rejection occurs under these budgets. No significance claim.

| Group | Forbidden | First fork failure at c6/21/25 | Further paired rejection | Unknown | A/B CPU s |
|---|---:|:---|---:|---:|---:|
| R0–R7, body relabelling | 0 | 22/14/10 | 37 | 13 | 85.923 / 106.966 |
| H0–H7, deck head | 2 | 39/15/8 | 27 | 5 | 27.798 / 42.247 |

### Follow-up 1 and 1a results

Both searches found 11/12 unmodified packets without supplied entries. Both capped on 38, including its changed version. All 48 supplied paths per route worked. On changed packets, both rejected 6, 7, 12, 20, 23, 39 and 47. For 13, 21, 22 and 46, both found a path. All four changed ranks lie in the original final row's 30 possible outputs. Forward physical trials verified that changing only the final letter already suffices. No success required inferring a second order. The changed packet in 38 cannot use the original setting. Other settings there remain UNKNOWN. The 24 unrestricted trials used 88.764 and 130.992 CPU seconds. These are selected synthetic controls with at most 128 combinations across the five forks. See `last_*.json` and `projection_controls.json`.

### Follow-up 2 results

All 120 supplied practice projections worked in each route. Keeping only raw columns through c64 still gives 12/12 paired rejections, taking 10.653 and 21.468 CPU seconds (`prefix_*.json`). Even arbitrary changes to every panel after c64 leave a contradiction. Follow-up 3 tightens this bound.

Omitting a whole panel still leaves **108/108 paired rejections** across 12 settings × 9 choices. A used 495.743 and B used 1,194.539 CPU seconds. Thus at most seven of the nine bodies could be legal together in any of these settings. Even replacing an entire panel, including its length, cannot suffice with the deck, tables and timing of the others fixed. This is separate from the c64 bound. Their combination (eight truncated panels) was not tested. See `omit_rows.json` and `omit_segments.json`.

**Independent input audit.** `audit.py` imports none of the solver-side Python code. It reconstructs the messages from CSV digits, replays the deal, moves each legal column through the transpositions in orientation-dependent order, jumps directly to each digit and physically removes the prior card. Rebuilding the serialized decision inputs gives 202 distinct matching SHA-256 commitments out of 204 main and control descriptions, with two rejected before serialization. It also checks the projections. The audit checks the inputs and accounting. The independent permutation decision is route B.

### Follow-up 3 results

All 36 supplied prefix checks passed per route. Already at **c32**, both searches exhaust all 12 settings in 29.389 and 59.306 CPU seconds. That uses 288 observations for c1 or 270 for c3, with 171 or 169 distinct histories respectively. Every later glyph could change without removing this obstruction. At c26, A rejected all twelve in 191.701 CPU seconds, but B capped on all twelve in 255.543. Thus all c26 decisions remain UNKNOWN under the two-route rule.

At c25, A rejected ten and capped on IDs 7 and 13 in 810.140 seconds altogether. B capped on all twelve in 255.544 seconds. All c25 results therefore remain UNKNOWN too. Fewer observations remove constraints and can make exhaustion slower. No failure time earlier than c32 is claimed. See `fork{32,26,25}_*.json` and `audit.json`. Total Eye decision cost including all relaxations was 1,545.419 and 1,798.998 CPU seconds, each below 1,800. The controls have separate budgets. The 58 compact result files including the manifest total 265,650 bytes, with a maximum of 27,706 bytes.

### Follow-up 4 results

Both implementations accepted all 12 original-row checks and rejected all 12 forbidden-row checks with the true entries supplied. With nothing supplied, they independently ruled out every different final row in 10/12 synthetic packets, including all four that tolerated the one-glyph change. For each of those ten, exactly 30 of the 82 final ranks are possible. The original order realizes all 30 by varying only the last letter. A forced row still allows 30 choices for the last letter. This test does not determine whether the complete order is unique.

B capped on 12 and 38, A on 38. Those two row-uniqueness results remain UNKNOWN. In `terminal.json`, `forced=false` means unproved and the upper bound uses only this last test. Follow-up 1 separately excluded one rank in 12. The decisions used 89.394 and 132.208 CPU seconds. These synthetic checks carry no evidence of an Eye fit.

## Limits

The conclusion depends on the matched deck, deletion reader, reset, two column sets, row orientation, supplied stream and one fixed bijection used after one previous letter. Any fixed renaming of a legal column set by a permutation ρ is covered. With columns C(ρ(x)), rename letters by z=ρ(x) and use the order π∘ρ⁻¹ on z. Likewise a common additive constant on all used digits can be absorbed into the output of π modulo 30. Neither observation covers digits varying freely by clock.

W756's other 36 settings were rejected at the splits on the full packet. The shorter-prefix and panel-omission results here apply only to the 12 tested settings. No language assumption, plaintext estimate, gate attempt or general conclusion about Finnish. Null caps and incomplete practice searches remain unresolved. All 12 primary decisions have independent checks. The independent budget for tightening the prefix bound is spent, and widening the digit rule would leave W790.

## Next

For W756's free-digit arm, eliminate the shared digit by differencing row indices across panels at each clock. Use the resulting differences of permutation entries to test cycles of constraints at the forks before branching on the remaining images. Start with synthetic joins and two exact small-alphabet checks. Estimated cost 2–3 hours for a feasibility screen.

WORK_SUMMARY id=W790 verdict=NOTHING readable=no gate=none eye_data=yes minutes=54
