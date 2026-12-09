# W439 — Check whether short complete products can carry the atlas transports (Codex worker, GPT-6.2 Sol, 2026-12-09 20:10:02–20:36:00 UTC)

## Result

None of the 18 registered transports extends to a complete product of eight rank-at-most-two moves in the ascending F83 chart.
All 18 miss the affine agreement bound. Seventeen also repeat a shifted sum, which rules out completeness at any length.
P05 is the exception for completeness alone. Its complete extension requires exactly 20 moves, and seven of its arrows already prove that eight are insufficient.
An eight-move complete map can retain at most nine of P05’s 20 arrows. This requires at least 11 deletions, and a checked product attains that bound.
The common-label shuffle gives no evidence that the ascending chart favors either property. These restrictions concern the specified transport model, with the cipher and plaintext still unknown.

## Test as fixed before running

Fixed 2026-12-09T20:11:05Z, before opening or scoring target arrows or generating W439 controls. The menu is exactly the 18 registered forward partial maps in `results/eye_passage_context_atlas_20261029/ATLAS.json`. Read the derived JSON and CSV independently in natural order E1,W1,E2,W2,E3,W3,E4,W4,E5. Both use `values[1:]` and the registered zero-based half-open spans. Verify every aligned pair against the atlas, retaining sites for certificates. Use the ascending chart, label (x) denoting residue (x) in F83. No alternate conjugacy, direction, span or inferred plaintext is tested.

Explicit joint hypothesis. Every registered arrow map is a restriction of a complete mapping P, so both P and `x+P(x)` are permutations, and each map is a product of at most eight rank-at-most-two primitives. Use W408 finite inversion, J(0)=0 and J(x)=1/x elsewhere. The numeric chart is shared. Each map may use its own affine representative. The window length gives only exposure. The product has Carlitz rank at most 16. W408 proves that a complete map this short has an affine representative A with at least 68 agreements and a residual cost `t+c`, moved points plus nontrivial cycles, at most 16. The admissible slopes are 1–81. Conversely an admissible affine residual of that cost reconstructs a finite word, which can be split into pairs of inversions with affines absorbed into the factors.

In order, (1) count observed agreements for every admissible affine and keep those with at most 15 observed disagreements. (2) Require distinct observed shifted sums modulo 83 and count the vertices forced to move in (h=A^{-1}P) and (j(x)=(x+P(x)-b)/(1+a)), which have the same support for (A(x)=ax+b). Each nonidentity arrow forces (x,h(x),j(x)) into that support. Forced vertices cannot also be observed fixed sites. Reject any nonempty forced support of size at least 16. (3) Add the already closed nontrivial (h) cycles and one further cycle if any forced vertex lies outside those cycles. This is a lower bound. If a lone unmatched required vertex needs a second vertex, leave it to the exact brancher. Keep counts before and after each stage. The overall cheap decision is the first empty stage, with a shifted-sum collision recorded separately.

For each residual target survivor run the W408 compelled-support complete-mapping brancher. Give each map the same up-to-140-CPU-second process allowance, with W408's one-million-node cap, in registered order. Unresolved cases remain UNKNOWN. A positive requires an actual product of at most eight verified primitives, matching every arrow and both complete permutations. An exclusion requires independent proof covering every admissible affine. Reconstruct the support in output coordinates from the original arrows; where a chart survives its cycle lower bound, enumerate explicit supports and the remaining image and sum assignments, and count cycles at the leaves. Shared affine counts alone cannot certify an exact negative. A repeated shifted sum provides a direct contradiction for every support and chart. The independent replay and controls share an aggregate 800 CPU seconds. If it caps, an unchecked exclusion stays UNKNOWN.

Use paired restrictions of 16 different legal short complete words and 16 different longer complete words. Choose the first registered row of each distinct exposure size, fill to 16 with the earliest other registered rows, and sort these 16 rows in registration order. At each row expose exactly its original domain for one word of each class. Use seeded input affine conjugations and independent output translations of W408's published `sharpness.json` witnesses, using the single-cycle sharpness row for each sampled even rank. Each of four short strata (ranks 0, 8, 12, 16) supplies four words, shuffled in the fixed stream. Draw each long rank independently and uniformly from 18,20,…,40 before scoring any exposure. Resample only an exactly duplicated full permutation within a cohort. Seed Python's `Random` separately for short, long, shuffles and tiny cases with `43920261209 + 0, 1, 2, 3` respectively. All 32 partials get the same cheap bounds, with the brancher and separate cover replay used on survivors and negatives, respectively. A long plant can still admit a short completion of its restriction. Draw 39 independent uniform injections per distinct exposure size, by independently sampling ordered distinct input and output labels from 0–82 and pairing in sample order. These shuffles get cheap bounds only. Report descriptive cohort counts by size and stage, with no tail probability or inference from a post-selection comparison.

Qualify the exact affine branch against exhaustive full-permutation completion at F5 and F7, where the test concerns the admissible-affine (t+c) branch directly. Include all 1,546 F5 partial injections and 24 seeded F7 draws per exposure size 0–7, deduplicated. Compare exact feasibility from cap 0 through the field-specific maximum admissible-affine cost over full complete permutations. Replay every positive word and every negative against the exhaustive oracle. Also check the published W408 compact boundary receipt against the brancher at one of its original rank-16 SAT cases and one published rank-12 or rank-14 UNSAT case, choosing the first eligible entry of each type in receipt order. Use the published exposure ordering and independently cover both decisions. These controls are checks on the method, with no owner-gate credit.

Control disagreement blocks the corresponding certificate. One independently verified impossible extension is enough to exclude the stated joint 18-map model. If all 18 have verified products, report compatibility only. Unresolved maps cannot exclude the model. The ledger entries I2243-5 and I2247-7 name the conditional length issue. W408 reconstructed the atlas but did not score the eye arrows because it lacked the length and completeness premises. The November nonabelian screen ruled out a different joint law requiring affine transports, including under conjugacy. W439 specifically imposes completeness and the eight-move cap as model hypotheses and tests their joint prediction in the fixed chart.

### Follow-up 1 — Separate the two requirements

Fixed 2026-12-09T20:16:12Z after the main decisions and before the following measurements. Keep all 18 rows, the forward direction and the numeric chart. Drop the completeness conjunct and leave the eight-move limit. Compute minimum rank over arbitrary permutation extensions using W408's full 571,704-projectivity menu. Independently test rank at most 16 by interpolating every triple of observed arrows. A map at that rank must agree with at least d−16 observations, so with d≥20 it appears among the triples. For every candidate reaching that agreement, include the infinity edge, construct the cheapest residual by preserving closed cycles and joining all open paths, and count its swap cost. Replay the product for any compatible row. Qualify against the supplied 32 matched complete words and the W408 tiny ranks, and include 16 fresh noncomplete words of inversion lengths 14, 15, 16 and 17 (four each, seed SEED+4, alternating between the original 20-arrow domains in order). Verify all supplied words independently. A longer supplied word can still leave a short extension. W051 scored four atlas maps for the different one-move deficit rule; the present follow-up tests eight with an exact rank-completion rule on all 18 maps.

Next drop the length limit and keep completeness. For the 17 rows with an observed sum collision, retain one two-arrow contradiction with both original cell coordinates and replay it over the integers and mod 83. For P05 try a direct extension by unused input, image and shifted-sum exact cover, stopping after the first valid full mapping, 1,000,000 nodes, or 35 CPU seconds. Candidate order is increasing residue, MRV ties are input, image, sum and then site, and assignments prefer the smallest input then image. Seed-free. Exhaustion would rule out completeness; a cap means UNKNOWN. Verify any full extension in a separate implementation and compare against exhaustive small-field feasibility and the 32 supplied complete words.

For P05 only, also check whether a complete product can be certified at a cap above the original eight moves while the affine theorem still applies. Calculate cheap bounds at every even rank cap 18–40, then test each surviving cap in ascending order, with up to 60 CPU seconds and the original million-node cap per exact call, stopping at the first positive. Replay only the largest returned exact UNSAT above the last cheap exclusion, falling back through smaller exact UNSATs if the independent cover caps. A verified higher-cap positive or negative bounds P05's minimum length only. A capped call has no evidentiary value for exclusion. The isolated-conditions follow-up shares up to 480 CPU seconds inside the original control and replay allowance.

Control budget clarification at 2026-12-09T20:20:21Z, before running the separate target measurement. Give each unrestricted F83 control five CPU seconds under the same one-million-node cap. Verify its supplied complete extension in every case. A separate exact-cover cap is UNKNOWN and a returned UNSAT on a supplied legal witness fails qualification. The first development attempt stopped at a capped supplied control before it ran the separate target measurement. Neither the solver rule nor the P05 budget changes.

### Follow-up 2 — Preserve every atlas label relation under the null

Fixed 2026-12-09T20:16:12Z before these comparisons. Draw 999 uniform bijections of all 83 labels using seed SEED+5. Apply each bijection on both sides of all 18 maps together. This keeps all fixed points, partial components and inter-map equality dependencies. Score exactly two atlas statistics in this menu of one chart and 18 maps: the number of rows with distinct shifted sums, and the sum of the 18 maximum admissible-affine agreements. Each statistic gets an inclusive upper-tail Monte Carlo rank, with Holm correction across the two. A chart-specific favorable lead needs adjusted p≤.05. These directions measure compatibility with completeness and shortness. They do not measure error rates of the exact certificates. Independently replay both statistics on the observed chart and on draws 0 through 38 and the last draw. Require the observed scores to be invariant under all 6,806 common affine renamings, proved algebraically and verified on a deterministic group-covering sample: all 83 translations and all 82 nonzero scalings. This follow-up shares up to 60 CPU seconds inside the original control and replay allowance.

### Follow-up 3 — Compact P05's eight-move contradiction

Fixed 2026-12-09T20:20:21Z before subset tests. P05 is the only row without a shifted-sum collision. Start from its original arrows and test single-arrow deletions in ascending input order. Retain a deletion only if the resulting subset remains UNSAT at rank 16 and the independent support cover verifies it. Use the same cheap bounds, then the native brancher when needed, with 20 CPU seconds and one million native nodes per call. Give the independent cover the same fixed per-call time and its original support and node caps. Reuse an already verified product or an exclusion on a literal subset when monotonicity applies. After the first pass, check every remaining single deletion under the same rules, restarting only on a further certified deletion. Claim inclusion-minimality only if every deletion has a replayed complete product. Report all unresolved deletions. The parallel known-short P05 control and the known exact UNSAT long P07 control exercise the two decisions. As a sensitivity check on the final subset, seek an ordinary eight-move completion without the completeness condition using the full projectivity menu and independently replay any positive word. This is a fixed deterministic restriction search with a bound of at most 60 target subsets (one per checked deletion) and 180 CPU seconds, including controls and replay, within the original aggregate budget. No inference about minimum cardinality.

### Follow-up 4 — Bound P05's tolerance to bad arrows

Fixed 2026-12-09T20:22:45Z after obtaining the seven-arrow contradiction and the full P05 rank frontier. Across all 6,723 admissible affines and all subsets of the original 20 arrows, find the maximum number of arrows that can be retained using only the 15-site compulsory support bound. A retained mismatch costs its three forced sites. An affine agreement can be retained exactly when its input is outside the forced support. Branch over subsets of the mismatches and count every compatible agreement. This relaxation gives an upper bound on the number of observed arrows any legal eight-move complete map can match. Independently enumerate fixed-cardinality subsets in two halves, on output support coordinates, for that maximum and the next cardinality. Verify the complete tie set and absence of any subset at the next size. Check 24 cases each at F5 and F7 against a third brute-force subset enumeration using seed SEED+6, and the same 20-arrow supplied short P05 control against its full known witness. Run the exact brancher at rank 16 on up to 64 lexicographically first maximizing restrictions, stopping at the first independently replayable complete product. If those calls yield no product, try the first 64 unique one-arrow deletions of those same restrictions in lexicographic order, stopping at a replayable product. A verified product attaining the relaxed maximum closes the minimum-deletion count. Otherwise report an interval, using every replayed full product scored on all 20 arrows as a lower bound. Only use direct exact negatives for tool diagnostics in this stage. On the compact seven-arrow certificate run one cap-18 query and report whether nine moves suffice, with full replay. Use up to 180 aggregate CPU seconds within the original 800-second allowance, with an equal five CPU seconds and the original node cap per exact subset. Unfinished optimization is UNKNOWN wherever the retained bounds fail to meet.

### Follow-up 5 — Try to close the P05 deletion interval

Fixed 2026-12-09T20:25:58Z after the support relaxation left a ten-to-thirteen deletion interval. In descending cardinalities 10, 9 and 8, enumerate every P05 subset that meets the 15-site relaxation. Use both the ascending-chart support search and the separately implemented meet-in-the-middle replay. Within each cardinality use ascending input tuples, with a five-CPU-second process allowance and the same million-node cap for the exact brancher per residual subset. Apply the cheap cycle bound first. Independently reconstruct the fixed-cardinality support cover and cycle bounds for all rejected subsets. For native UNSAT, enumerate static support sets and completions in the different assignment order. A cap in either route leaves that subset UNKNOWN. Stop at the first replayed complete product in each cardinality. Stop the descent once lower and upper bounds meet, or once the 360 aggregate CPU seconds expire within the 800 CPU seconds for replay and controls. Retain the verified seven-arrow feasible lower end from Follow-up 4 if all size-eight subsets are excluded or unresolved. Recheck all requested cardinalities on 12 of each of the already specified F5/F7 tiny control cases against direct support-set enumeration. This closes only the repair count of the registered P05 arrows in this chart.

### Follow-up 6 — Batch the replay of any unresolved repair tier

Fixed 2026-12-09T20:29:58Z while Follow-up 5 was running. If one of its cardinalities remains unproved, independently emit the full chart/subset incidence instead of only the projected subset menu. Require both C++ support enumerators to agree on every chart/subset pair. At each surviving chart reconstruct explicit static supports and independently assign images and shifted sums as before. Use the same cycle budget and static caps. A legal witness can terminate its cardinality. Skip any tier already closed by Follow-up 5. Recheck the per-chart cover on both published W408 boundary controls and the compact P05 contradiction before using it as a decision. For the two known affine-rank brackets also check the intervening odd caps, rank 17 on the compact certificate and rank 39 on full P05. Give each original brancher up to 20 CPU seconds, and independently replay SAT or cover UNSAT. This can settle the inversion count while the already proved move counts stay the same. Apply a single 180 CPU budget for this follow-up within the original cumulative allowance.

## What was run

From the repository root, create `generated/work_W439/` and compile with the existing `clang++ -std=c++17 -O3 -Wall -Wextra -Wpedantic`. Set `TMPDIR` to that directory. Compile `scripts/work/W408/grow_cover.cpp` and `scripts/work/W408/menu.cpp` to `grow_cover` and `menu` there. Compile `scripts/work/W439/support.cpp` to `support` and `support_charts`. Then run these commands with the existing `python3 -B`. The two independent readings use `corpus.triangles` and the CSV digit column directly. Running `scripts/corpus.py` as a command would rewrite the carriers, so only its read-only triangle function was used.

| Script under `scripts/work/W439/` | Menu | CPU seconds |
| --- | --- | ---: |
| `run.py qualify` | F5/F7 complete-affine oracle, two historical F83 frontier cases | 10.75 |
| `run.py target` | 18 registered maps and independent replay | 0.46 |
| `run.py controls` | 32 paired complete-word restrictions, 312 shuffled injections | 7.76 |
| `separate.py` | 18 Eye rows and 48 controls for the separated premises, plus tiny checks | 71.23 |
| `relabel.py` | 999 common relabellings, 41 independent atlas replays, 165 affine replays | 25.40 |
| `shrink.py` | 20 distinct subsets, two matched controls | 11.51 |
| `robust.py` | full relaxed maximum, 128 exact attempts, one rank-18 check | 8.96 |
| `frontier.py` | 108 size-ten and 17,405 size-nine repair candidates, 857 independently checked | 359.06 |
| `batch_replay.py` | 18,251 chart/subset pairs, 10,022 nine-arrow checks, two odd rank caps | 39.73 |

The main code/input commitments and original budget are in [implementation.json](../../results/work/W439/implementation.json) and [atlas.json](../../results/work/W439/atlas.json). The brancher's target slot of up to 140 CPU seconds per unresolved row remained unused because no full atlas row survived the first test. The complete-extension control first stopped on an UNKNOWN. The rerun gave each control its fixed five-second slot and verified the supplied completions independently. The relabelling calculation uses the Python standard library. The interpreter lacks NumPy and `int.bit_count`; the latter uses integer population counting through the built-in binary representation on this interpreter.

The retained stages and final native witness check used 534.89 CPU seconds. All 10 result files parse as JSON and total 1,725,806 bytes. The largest file is 996,996 bytes. A final audit checked the frozen source and input digests, syntax, both carrier reconstructions, and the rank-17, rank-39 and nine-arrow words.

## Results

### Registered transports at eight moves

The derived JSON triangles and the CSV independently reconstructed all 1,027 framed cells used by the nine bodies. They agreed on the 515 aligned slot pairs and all 440 row-local distinct forward arrows across the 18 registered windows. Repeated occurrences within a window add no distinct arrow. The table gives the best observed agreement over all 6,723 admissible affines and the number of repeated shifted-sum residues. Every row has more than 15 observed disagreements. The last column gives the exact least rank over arbitrary permutation extensions from the full projective menu, as measured in Follow-up 1.

| Map | Distinct arrows | Best affine agreements | Minimum disagreements | Repeated sum residues | Ordinary rank minimum |
| --- | ---: | ---: | ---: | ---: | ---: |
| P01 | 22 | 4 | 18 | 3 | 28 |
| P02 | 20 | 3 | 17 | 1 | 25 |
| P03 | 21 | 3 | 18 | 3 | 27 |
| P04 | 22 | 3 | 19 | 2 | 29 |
| P05 | 20 | 3 | 17 | 0 | 26 |
| P06 | 25 | 6 | 19 | 3 | 33 |
| P07 | 25 | 4 | 21 | 2 | 32 |
| P08 | 25 | 3 | 22 | 3 | 32 |
| P09 | 27 | 4 | 23 | 3 | 34 |
| P10 | 23 | 3 | 20 | 3 | 29 |
| P11 | 30 | 4 | 26 | 4 | 37 |
| P12 | 25 | 4 | 21 | 4 | 32 |
| P13 | 25 | 4 | 21 | 3 | 31 |
| P14 | 25 | 4 | 21 | 2 | 31 |
| P15 | 28 | 5 | 23 | 4 | 36 |
| P16 | 25 | 4 | 21 | 4 | 32 |
| P17 | 25 | 4 | 21 | 3 | 32 |
| P18 | 27 | 4 | 23 | 3 | 34 |

Independent interpolation reproduced all 18 agreement maxima. The static cover rejected P05 before forming any support sets because all admissible affines miss at least 17 observations. A direct two-arrow sum collision rules out every support for each of the other 17 rows. For example, P01 maps E1:57 to E2:69 with arrow 33→15 and E1:69 to E2:81 with arrow 74→57. The sums 48 and 131 give the same residue. Coordinates here and in the receipts are zero-based after the one-cell drop. [Main atlas proof](../../results/work/W439/atlas.json) · [Literal collision positions](../../results/work/W439/separation.json)

### Frozen controls

The exact branch matched every F5 and F7 oracle decision. At F5 the 15 complete maps are all affine, yielding 416 SAT and 1,130 UNSAT restrictions at the only necessary cap, zero. At F7 the 133 complete maps give 820 decisions over 164 partial maps and caps 0–4, with 223 SAT. The historical rank-12 UNSAT and rank-16 SAT controls also agreed with the independent static cover, including 93,375 and 131,391 assignment nodes respectively.

| Cohort | Agreement or sum rejection | Support or exact rejection | Replayed short products |
| --- | ---: | ---: | ---: |
| 16 supplied short complete words | 0 | 0 | 16 |
| 16 supplied long complete words | 0 | 12 | 4 |
| 312 shuffled injections | 312 | 0 | 0 |

Ten longer restrictions fail the support bound. Two more survive all cheap bounds, then have independently reproduced exact contradictions. Six reach the exact branch and four yield legal short complete products, even though their supplied full maps have more than 16 inversions. All 312 shuffles fail the cheap bounds, 311 at agreement and one at a sum collision after agreement. In total 302 shuffles collide in shifted sums. There were 39 per size at 20, 21, 22, 23, 25, 27, 28 and 30 arrows. [Exact qualification](../../results/work/W439/qualification.json) · [Complete controls and shuffles](../../results/work/W439/controls.json)

### The two requirements tested separately

The full projectivity menu found ordinary finite-inversion rank minima of 25–37. Independently, 97 distinct candidate projectivities across the 18 rows matched enough arrows to permit rank 16 on agreement alone. Residual replay eliminated all 97. The threshold replay agreed with the full menu on all 32 matched controls and all 16 fresh noncomplete controls. Full-map finite-inversion BFS agreed with the primary menu on all 120 F5 and 5,040 F7 permutations. To check unrestricted completeness, the direct cover agreed with all 1,546 F5 and 164 F7 partial completion decisions. On the 32 complete supplied words it found 27 direct completions and capped on five, whose supplied complete witnesses were then replayed.

P05 alone has distinct observed sums. Its unrestricted complete extension took 74 exact-cover nodes. In the complete affine branch the rank-36 cap fails the compulsory support bound. At rank 38 the sole surviving affine branch is exhausted, with 77,385 native nodes and 46 independently enumerated support sets. At rank 40 a product of 20 primitives matched all 20 arrows and passed both whole-field permutation checks and the independent finite-inverse replay. The odd-cap follow-up found and replayed a 39-inversion word. Thus 39 is the exact minimum complete rank for P05 and 20 is its exact minimum primitive count. [Rank certificates and full products](../../results/work/W439/separation.json) · [Odd-cap replay](../../results/work/W439/batch_replay.json)

### Shared-label null

Under 999 simultaneous relabellings, 385 draws had at least the observed one row with distinct shifted sums, and 614 drew at least the observed total of 69 maximum affine agreements. The inclusive ranks are .386 and .615. Both Holm-adjusted values are .772. Forty random atlases and the observed atlas were independently replayed. A common affine change (T(x)=u x+v) transports affine witnesses bijectively and sends each shifted sum to (u(x+P(x))+2v). This proves invariance for all 6,806 common affine changes. The 165 translation and scaling checks reproduced both statistics. [Relabelling receipt](../../results/work/W439/relabel.json)

### Seven-arrow, collision-free contradiction

P05 is W1:[31,56) → E2:[71,96). Its following seven arrows have distinct shifted sums and survive all cheap bounds, with 61 admissible affine charts left for exact support search.

| W1 index | E2 index | Forward arrow |
| ---: | ---: | ---: |
| 48 | 88 | 49 → 18 |
| 34 | 74 | 54 → 37 |
| 51 | 91 | 59 → 5 |
| 53 | 93 | 64 → 26 |
| 38 | 78 | 70 → 11 |
| 52 | 92 | 77 → 3 |
| 55 | 95 | 79 → 8 |

The rank-16 brancher exhausted 13,183 nodes. Its independent replay exhausted 57,956 explicit supports and 62,419 assignment nodes. No completion meets the rank-16 cap. Each of the seven single-arrow deletions has a fully checked rank-16 product. The cap-18 and cap-17 runs both found legal complete extensions matching all seven arrows. Thus the exact minimum rank is 17 and the exact minimum primitive count is nine. The same seven arrows admit a three-primitive ordinary product whose completion fails the shifted-sum permutation. The seven-arrow certificate is inclusion-minimal. Other P05 subsets could have smaller certificates. [Static cover and deletion products](../../results/work/W439/compact.json) · [Rank-17 product](../../results/work/W439/batch_replay.json)

### Tolerance to bad arrows in P05

The 15-site support relaxation permits at most 10 of the 20 arrows, with 108 distinct subsets at that count. The input-side subset search and output-side meet-in-the-middle search produced the same tie set, and neither found an 11-arrow subset. The 48 tiny cases matched direct enumeration. The positive matched control retained all 20. The first fixed exact attempts found no complete product on the 64 tested ten-arrow restrictions or their first 64 unique tested nine-arrow deletions. The existing eight-move witness retains seven arrows. The relaxation and that witness initially bounded the number of P05 arrows to remove between 10 and 13. [Support census and product](../../results/work/W439/robustness.json)

The fixed-cardinality census verified exact failure on all 108 ten-arrow candidates. Of the 17,405 nine-arrow candidates, the first 749 had checked contradictions when the 360-second aggregate allowance stopped this route. That run certified at least 11 deletions. [Fixed-cardinality receipt](../../results/work/W439/repair_frontier.json)

The batched replay independently reproduced the 17,405 nine-arrow candidate masks. Both enumeration methods agreed on all 18,251 chart/subset pairs. The replay verified contradictions for the first 10,021 subsets in ascending order, then found a checked complete product. The product keeps 13→65, 19→23, 21→0, 26→42, 42→20, 47→41, 49→18, 70→11 and 77→3. Start with `9x+8`, then apply the centered inversions `I_c(z)=c+J(z−c)` in the following pairs and order, all modulo 83.

```text
(31,48) (34,35) (65,0) (42,75) (29,67) (22,81) (1,12) (60,0)
```

The independent finite replay checked the two complete permutations and exactly nine matches among all 20 observed arrows. The original compelled-support brancher independently found a legal product for those nine arrows. With every ten-arrow candidate ruled out, exactly 11 deletions are necessary and sufficient for an eight-move complete product on P05. [Batched replay and product](../../results/work/W439/batch_replay.json)

## Limits

The exclusions require the registered alignments to constrain individual forward transports in the declared chart. The conclusions apply to products of the stipulated length and to (x+P(x)) completeness where invoked. Longer ordinary products and different transport interpretations remain open. The common relabelling null describes chart alignment conditional on the registered partial-map structure. It supplies no probability model of how the Eye Messages were generated. No plaintext or key recovery was attempted.

Work closed after all 18 decisions, the two isolated requirements, both P05 rank boundaries and the P05 repair count had independently replayed certificates. The remaining shorter-core optimization could only shrink the printed certificate, whose every single-arrow deletion is already solved. It does not bear on the transport decision or how many P05 arrows would have to be discarded.

## Next

If an independent mechanism specifies a different glyph chart, run the two cheap conditions and exact replay on that one named chart, with the same registered intervals. Estimated cost 30–45 minutes.

WORK_SUMMARY id=W439 verdict=NOTHING readable=no gate=none eye_data=yes minutes=26
