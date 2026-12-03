# W090 — Check whether one physical seam changes a quartet tree (Codex worker, GPT-6.2 Sol, 2026-12-03 12:05:05–12:29:03 UTC)

## Result

The raw-glyph quartet screen flagged 7 of 8 known one-move splices, 0 of 8 fixed trees and 2 of 8 distant-tree controls. The distant arm exceeded the allowed one flag.
In both false positives, the same observed unrooted trees admitted different root placements that made them one move apart. Even complete quartet data and one supplied flank root fell short of the population discrimination benchmarks.
Synthetic splices between physical seams also passed the suffix-rotation test. A control that kept the bodies aligned reduced that error and missed more true seam switches.
The Eye stage stayed closed. W090 supplies no Eye seam measurement, plaintext or recovery-gate result.

## Test as fixed before running

Protocol recorded 2026-12-03T12:06:46Z. W090 tests I2133-4 on the first six canonical bodies (E1, W1, E2, W2, E3, W3). The Lab already found crossing raw-glyph quartets and rejected a single opening-compatible tree for the full tail. Step 1824 tested whether copy ends and header forks clustered at physical seams. Neither test imposed two compatible blocks linked by one rooted subtree prune-and-regraft (rSPR) at one common seam ordinal. The targeted ledger and map check turned up no exact earlier test. W090 adds that finite joint condition. [Idea check](../check/CHECK_2133.md) · [Layout study](../ROWLAYOUT_20261126.md) · [Lab report](https://noita-research-lab.cee.wtf/evidence/files/885bd821f6f10f702c706d913d57e7341fcebc1bfe4d098c53ad6d0fdea489f3.txt)

At an equal zero-based body clock, a quartet contributes only when its four raw labels consist of two disjoint pairs of equal labels with different values between pairs. Restrict its sites to those with all four cells present and on the same side of the tested cut. Deduplicate `(clock, split)` incidences, and count distinct canonical quartet splits on each side. Enumerate all 945 rooted binary six-leaf trees. A tree supports a side if every observed quartet equals the unrooted split it induces on those leaves. A seam qualifies when both sides have at least four distinct splits and each has a supporting tree, the combined splits share zero supporting trees, and some ordered pair of side-supporting rooted trees is connected by exactly one rSPR. A move prunes a proper subtree, suppresses the unary parent, and reattaches to an edge of the remaining tree, including the edge above its root. Identity moves are ignored. Record both distinct clocks and distinct splits to show where evidence repeats. [rSPR convention](https://arxiv.org/abs/0901.1598)

**Synthetic qualification.** Draw eight packets each from three arms, with the `random.Random` seed 9002133. The left tree is uniform over the rooted catalogue. For the one-move arm, select the right tree uniformly from its nonidentity rSPR neighbours, including neighbours with unchanged unrooted topology. For the fixed arm use the same tree. For the distant arm draw independent uniform endpoints conditioned on distinct trees with no one-move connection. Use 60 aligned sites on each side of the supplied cut. Independently choose one of the generating tree's 15 displayed quartets per site. Sample four distinct labels from 0–82 for the two pairs and two singleton leaves, redrawing labels until none repeats the previous label in its body. The primary method qualifies with at least 6/8 one-move packets and at most 1/8 packets in each control arm meeting the seam rule. Replay the rooted catalogue, split signatures, directed moves, and all 24 decisions independently before accessing Eye inputs. If qualification fails, keep the target closed.

**Three Eye seam ordinals.** Use `data/derived/trigrams.csv` (ordinal from `row_pair`). Remove leading frame glyph 66 from each panel, keeping the native row-pair membership of the remaining cells. The three cuts follow native row pairs 0, 1, and 2. At a given cut, place a quartet on a side only when all four cells lie on that side in their respective panels. Retain the first 25 body cells (body clocks 0 through 24) in all null packets. Independently rotate each body's suffix, uniformly over valid integer rotations including zero, rejecting rotations that produce adjacent equal labels at either newly joined edge. Keep physical cuts fixed and compare with 199 independently drawn packets using seed 9002134. The score for a qualifying seam is the smaller number of distinct splits on its two sides, and zero otherwise. The score for a packet is the maximum over its three seams. Require a replayed witness and an inclusive upper tail `(1 + number of null maxima >= observed maximum) / 200 ≤ .05` for a lead. If no seam has four distinct splits on both sides, report UNCLEAR for insufficient evidence. If at least one seam has adequate splits but none qualifies, report NOTHING for the finite rule at the adequately observed seams and report the underpowered seams separately. A witness above the tail cutoff is UNCLEAR. The independent physical replay uses the public `data/derived/messages.json` rendered rows and the exact six body names. No decryption or key recovery is part of the test.

## What was run

All commands used Python 3.9.6 with `-B`, from the repository root. Runs used one process each. Generation seeds, complete primary decisions, hashes and UTC run intervals are in the receipts. The time column is wall time for the script, including its catalogue build and replay where applicable.

| Command after `python3 -B` | Count | Seconds |
| --- | ---: | ---: |
| `scripts/work/W090/quartet_screen.py synthetic` | 24 six-body packets, 2,880 clocks | 1.07 |
| `scripts/work/W090/replay.py synthetic` | 945 rooted trees, 44,640 directed move certificates, 24 packet decisions | 5.59 |
| `scripts/work/W090/root_census.py` | 893,025 ordered rooted tree pairs | 8.50 |
| `scripts/work/W090/side_density.py` | 65,536 subsets from both six-leaf shapes | 2.95 |
| `scripts/work/W090/rooted_support.py` | 18,900 triplet checks, 378,000 direct two-draw checks, 3,255 projected move-pair cells | 2.68 |
| `scripts/work/W090/seam_placement.py` | 896 packets, 22,288 rotations, 5,488 phase menus | 110.90 |
| `scripts/work/W090/chance_collisions.py` | 768 paired controls and exact six-position collision census | 19.28 |
| `scripts/work/W090/seam_resolution.py` | Six exact oracle settings and 4,096 toy masks | 10.38 |
| `scripts/work/W090/one_flank_root.py` | Three oracle observation regimes over the rooted catalogue | 19.69 |

The primary code uses nested binary trees and subtree leaf sets. The replay inserts labelled leaves into an explicit graph with a root marker, derives quartet splits by pairwise path lengths, and moves subtrees by editing graph edges. It replays each saved split against the generated cells. The `eye` command remained uncalled. Neither derived Eye input was opened or hashed for W090.

Closeout confirmed all nine script and frozen-protocol hashes. The two extractors also agreed on 512 synthetic packets with unequal body lengths and mixed per-body cuts (seed 9002141). The nine receipts total 787,091 bytes, with a 415,026-byte maximum.

## Follow-up 1 — Exact census of rooted ambiguity

Fixed 2026-12-03T12:11:36Z after qualification returned 7/8 one-move, 0/8 fixed and 2/8 distant flags. The Eye stage stays closed. Exhaustively count ordered rooted pairs by their pair of complete unrooted split signatures. For each of the 105 × 105 observed pairs, record equal rooted trees, actual one-move relations, and distinct rooted pairs with no one-move relation. The key certificate is a pair of different unrooted signatures with both a one-move and a distant realization. Check how many such signatures exist and reproduce the two flagged control packets by comparing their exact generating trees with the alternative roots in their accepted witnesses. A failed one-move packet with equal complete signatures is evidence for a root-only miss. A failed packet with unequal signatures needs a different diagnosis. Independently build the same census from the edge-graph catalogue and verify the alternative and true root assignments.

For the ideal observation of both complete signatures, compute the population one-move detection rate and distant false-positive rate of the original existential rule. Use the same sampling laws as qualification, including weighting each positive rooted edge by the inverse first-tree degree and conditioning the two independent distant draws on no move and distinct roots. Refuse equal signatures, as the original combined-compatibility rule does. Using exact rational arithmetic, rank different-signature pairs by the positive-to-distant probability ratio and allow fractional acceptance at the boundary. Report the lowest possible distant rate at 75% one-move sensitivity and the greatest sensitivity under a 12.5% distant rate. These are population bounds under the generator even when the complete signature is supplied. The 8-packet thresholds remain the original decision, with no reinterpretation of that result. The finite menu is 893,025 ordered rooted pairs, including 945 equal pairs.

## Follow-up 2 — How many informative sites identify a side?

Fixed 2026-12-03T12:13:47Z. Root placement was ambiguous even for complete quartets. Check the separate possibility that the four-split minimum also leaves the *unrooted* topology undetermined. Classify the 105 unrooted six-leaf topologies by unlabeled shape using all relabelings, and exhaust every subset of the 15 displayed quartets for one canonical representative of each orbit. Independently compare exact survivor counts with direct set containment over all 105 unrooted signatures. Report the smallest decisive subset, the largest subset that can still be ambiguous, and, for each subset size, how many identify the true topology uniquely.

Convert the counts to exact probabilities when generation provides 4, 8, 12, 16, 24, 40, or 60 independent informative sites per side. The draw is uniform among the 15 displayed quartets, with replacement as in qualification. For an idealized sparse control at the first natural cut, also report a 25-site flank with independent informative-site probability 1, 1/4 or 1/8, with the remaining sites carrying only distinct labels. The finite menus are all subsets for both shapes and seven fixed informative counts plus three fixed 25-site rates. Compute occupancy weights by inclusion–exclusion and replay them by an independent recurrence. A subset of four splits with more than one surviving topology demonstrates that the minimum is a support threshold only. These are synthetic data-density bounds, with no inference about Eye split counts or a changed qualification rule.

## Follow-up 3 — Test how much genuine root information would help

Fixed 2026-12-03T12:15:26Z. Supply both complete unrooted signatures and `k = 0, 1, 2, 4, 8` genuine rooted triplets per side, independently and uniformly chosen with replacement among the 20 three-leaf subsets. A true outgroup, if known from independent evidence, supplies such a triplet as an ordinary 2+2 quartet with its extra leaf. The rooted triplet describes which pair shares a more recent common ancestor. Compare the original packet arms using the same probability weights as the exact census. Require that both sides admit a rooted tree, share no rooted tree, and have a one-move pair. Compute the exact probability of all admissible root sets under each triplet dose by finite recurrence and sum over ordered tree pairs, using joint leaf relabeling to reduce repetitions. The fixed-tree control must have zero flags. The `k=0` row must equal Follow-up 1, and all 20 triplets across a side must recover its root uniquely. Independently derive every triplet via graph distances to an explicit outgroup and directly enumerate all ordered one- and two-draw cases for root-support masks. Report the first tested dose, if any, reaching at least 75% one-move detection and at most 12.5% distant false positives. This decision measures a supplied-information remedy. There is no assigned or justified outgroup in the Eye item.

## Follow-up 4 — Distinguish a seam switch from an off-seam switch

Fixed 2026-12-03T12:17:40Z. Use wholly synthetic six-body, 120-clock packets with the nominal W090 cut menu `(25, 51, 77)` from the public layout convention. Let the actual cut be `51` for the positive arm and `38, 47, 50, 52, 55, 64` for the offset controls. For each cut and each informative-site probability `1` and `1/4`, generate 64 packets with seed 9002136. Sample the left root uniformly, then the right uniformly among its rSPR neighbours with different full unrooted signatures. Informative sites use the primary labels. At other sites draw six distinct labels, redrawing until there is no adjacent double. Apply the same four-split threshold, tree witness and three-seam maximum as W090. Count unique nominal winners, ties and no-calls. As a location oracle, supply the true side topologies and count whether all split incidences at 51 fit their assigned side. Conditional on overlap `s` of the 15-split signatures, the exact probability is `(1 - p + p*s/15)^abs(actual_cut - 51)` for the clean generator, with `p` the informative-site probability. Replay the scores and compare empirical frequencies to the oracle calculation as descriptive diagnostics.

For the first eight packets of each cell, also apply 199 no-double bodywise suffix rotations with seed 9002137, exactly as in the main three-seam null. A false localization is an off-menu plant with a unique nominal winner, a valid move witness and an inclusive rotation tail ≤.05. As a second, alignment-preserving control, at the same dose enumerate all 49 common displacements from -24 to +24 of the three seams, leaving all bodies aligned. Use the fraction of these 49 menu maxima at least as large as the nominal maximum, including phase zero, as the inclusive phase-placebo tail. This reference asks how special the declared geometry is among those displacements. Verify the three-seam scores by a second splitter and the rotation and phase-placebo tails independently for every null-screened plant. Report the complete menu (14 cells × 64 packets, and 14 × 8 packets with both nulls), including missed on-seam plants. Synthetic off-seam counterexamples limit the localization interpretation even when the trees themselves are known to be one move apart. They do not change the main qualification or open the Eye stage.

## Follow-up 5 — Stress the exact split rule with chance collisions

Fixed 2026-12-03T12:20:51Z. At the supplied cut 60, pair the 60+60 synthetic screens on their generating tree pair, informative-clock mask and selected planted quartet at each informative site. Draw 256 pairs for each of the one-move, fixed and distant arms by the original tree sampler. Use seed 9002138 for trees and masks, 9002139 and 9002140 for independent label streams. Each clock is informative with probability 1/4. The clean member draws six distinct labels at the remaining sites. Its matched control draws each leaf's label independently and uniformly from its previous-label-excluding alphabet at those sites. Active sites retain the declared two pairs and two distinct singletons in both members. Use the same decision at cut 60, count flips in either direction and report when extra quartets break side compatibility or create a false change. Replay all incidences and decisions using both extractors. As an exact single-site reference, count probability of at least one 2+2 split and mean split multiplicity for six IID uniform glyphs on 83 labels, using both integer multiplicity profiles and the set partitions of the six positions. The single-site reference has no temporal independence assumption and is a comparison for the history-conditioned simulation. Finally use exact binomial weights from the complete-signature oracle in Follow-up 1 to report the probability that a fresh ideal eight-packet-per-arm qualification happens to pass despite the underlying distant false-positive rate. This is a finite-sample calibration calculation, not a basis to draw more baseline seeds or open the Eye file.

## Follow-up 6 — Bound exact seam localization with supplied trees

Fixed 2026-12-03T12:23:25Z. Use the clean model and tree-pair sampling law of Follow-up 4, with both true side signatures supplied and exactly one switch somewhere in the tested menu. Calculate the best exact-cut success rate under uniform placement for each of three menus, `(50, 51, 52)`, `(38, 47, 50, 51, 52, 55, 64)` and all integers 27 through 75, at informative rates 1 and 1/4. A side-exclusive quartet bounds the cut. Inactive sites and quartets shared by both signatures have the same probabilities on both sides. The likelihood is therefore tied over all candidate cuts between the last left-exclusive and first right-exclusive sites. Enumerate the probabilities of all feasible candidate intervals using the independent draws at each clock, and replay the optimal exact-cut success via the expected number of intervals induced by exclusive sites. Then treat nominal cut 51 as the positive and the other positions, equally weighted, as the off-seam control. Report the lowest possible off-seam acceptance at 75% on-seam sensitivity over randomized decisions in this known-tree model, including the probability of uniquely identifying 51 when it is the actual cut. Verify the interval probabilities by enumerating every exclusive-site mask on an eight-clock toy layout and verify the full-menu false rate at 100% sensitivity from the probability of zero exclusive sites between the nominal cut and the true cut. These exact bounds address whether extra quartet observations away from a seam can rescue the clock-level claim under the generator.

## Follow-up 7 — Grant the exact root on just one flank

Fixed 2026-12-03T12:25:43Z. A securely established opening genealogy could in principle supply orientation to the early flank alone. Using the full-signature oracle in both flanks, give either the left rooted tree alone or the right rooted tree alone, with the original synthetic sampling weights. Compare the qualifier's existential rule and the best population tradeoff at the same 75% sensitivity and 12.5% distant false-positive benchmarks, retaining the ban on equal unrooted signatures. For a stronger baseline, also compute the best tradeoff when neither root is supplied and even cases with equal signatures may be accepted, optimistically dropping the fixed-tree false-positive constraint. Count all 893,025 ordered rooted pairs for every observation regime, replay their masses against explicit graph reattachments, and leave the direction-specific results separate because positive draws normalize by the left tree's move degree. This isolates what one-flank root evidence could contribute without assuming that any Eye panel supplies it.

## Results

### Qualification and rooting

| Synthetic arm | Flags | Required |
| --- | ---: | ---: |
| True one-move switch | 7/8 | ≥6/8 |
| Fixed tree | 0/8 | ≤1/8 |
| Distant rooted trees | 2/8 | ≤1/8 |

Distant packets 3 and 4 were flagged with the correct pair of unrooted topologies. Each pair had 11 legal one-move root assignments and 70 distant assignments among its 81 possible ordered root assignments. For packet 3, using leaves `0` through `5` in canonical body order, the generating roots were `((((0,1),5),3),(2,4))` and `(0,((((1,2),4),3),5))`. The accepted witness used `(((((0,1),5),3),2),4)` and `((((0,5),3),(1,2)),4)`. It moves leaf `1` onto the edge above leaf `2`. The only missed positive, packet 3 of the one-move arm, changed the rooting while displaying all 15 of the same unrooted quartet splits. [Qualification](../../results/work/W090/qualification.json) · [Independent replay](../../results/work/W090/qualification_replay.json)

There are 105 unrooted signatures with nine rootings each. Every one of the 3,150 ordered distinct-signature pairs admitting a rooted move also admits distant rootings. The dense existential rule has 94.44% one-move sensitivity and 25.14% distant false positives. Randomized decisions based on the complete unrooted signatures need at least 17.99% distant false positives to reach 75% sensitivity under the original decision's ban on equal signatures. At a 12.5% false-positive limit, their best sensitivity is 58.58%. Even if equal signatures are eligible and fixed-tree errors are ignored, the lower bound is 16.71%. Giving the exact left root lowers it to 15.65%, and giving the exact right root lowers it to 15.77% under the original ban. Under the primary generator, a raw label packet's distribution depends on the underlying trees only through their displayed unrooted quartets. The complete-signature benchmarks therefore give the raw test extra information. [Root census](../../results/work/W090/root_census.json) · [One-flank bounds](../../results/work/W090/one_flank_root.json)

### Support on one flank

Of the 1,365 four-split subsets for each shape, 306 for a labelled caterpillar tree and 480 for a labelled three-cherry tree identify that topology uniquely. A suitable set of three splits can already identify a topology. Some sets of as many as 12 and 11 splits, respectively, still admit alternatives. At 1/4 informative density on a 25-clock flank, 84.18% of plants achieve the four-split minimum. Only 40.96% of caterpillar flanks and 53.00% of three-cherry flanks both reach that minimum and identify their unrooted topology. [Subset and sampling census](../../results/work/W090/side_density.json)

With complete unrooted signatures supplied, two true rooted-triplet draws per side first reached the population benchmarks, at 95.51% sensitivity and 12.40% distant flags. Four triplets reduced distant flags to 6.26%, and eight reduced them to 2.03%. The fixed arm stayed at zero at all doses. These measurements rely on genuine rooting information. [Rooted-triplet census](../../results/work/W090/rooted_support.json)

### Seam placement

| True switch | Informative density | Unique winner at nominal cut 51 / 64 | Unique rotation leads / 8 | Unique phase-control leads / 8 |
| ---: | ---: | ---: | ---: | ---: |
| 38 | 1 | 0 | 1 | 0 |
| 47 | 1 | 5 | 0 | 0 |
| 50 | 1 | 37 | 4 | 1 |
| 51 | 1 | 64 | 8 | 5 |
| 52 | 1 | 38 | 4 | 0 |
| 55 | 1 | 16 | 4 | 0 |
| 64 | 1 | 0 | 0 | 0 |
| 38 | 1/4 | 18 | 5 | 0 |
| 47 | 1/4 | 42 | 7 | 0 |
| 50 | 1/4 | 51 | 5 | 0 |
| 51 | 1/4 | 62 | 8 | 0 |
| 52 | 1/4 | 56 | 7 | 0 |
| 55 | 1/4 | 37 | 7 | 0 |
| 64 | 1/4 | 9 | 2 | 0 |

The tail-based columns count unique winners anywhere in the three-seam menu. Among the 96 off-seam cases screened with both controls, 46 pass the rotation criterion and one passes the aligned phase criterion. The latter was also a rotation lead. Its true cut was 50, its unique nominal winner was 51, and the inclusive tails were 1/200 and 2/49. Among the 16 on-seam cases, 16 passed rotation and five passed the phase criterion. All positive claims refer to planted evidence, with the layout-inspired menu only. [Placement results and raw synthetic witnesses](../../results/work/W090/seam_placement.json)

Even with the true trees supplied, the best exact cut accuracy under uniform choice among `(50, 51, 52)` is 61.68% at full informative density and 40.42% at 1/4 density. If the task is binary, accepting cut 51 at 75% sensitivity still accepts 32.47% and 64.37% of the adjacent off-seam controls, respectively. A shared split carries equal likelihood at either side of the breakpoint. In this generator, exact localization therefore depends on observing side-exclusive splits nearby. [Exact location bounds](../../results/work/W090/seam_resolution.json)

### Chance equalities

| Planted arm | Clean flags / 256 | Chance-collision flags / 256 | Clean flags lost | New flags |
| --- | ---: | ---: | ---: | ---: |
| True one-move switch | 227 | 167 | 60 | 0 |
| Fixed tree | 0 | 3 | 0 | 3 |
| Distant rooted trees | 82 | 47 | 35 | 0 |

The chance-collision arms had 72, 80 and 90 incompatible flanks respectively. On one clock with six independent uniform glyphs, the exact probability of any 2+2 split is 0.6197%. Under the complete-signature version of the original existential rule, the eight-packet-per-arm qualification happens to pass with probability 36.08% despite the 25.14% underlying distant flag rate. [Paired collision results and exact counts](../../results/work/W090/chance_collisions.json)

## Limits

The qualification decision concerns the declared six-leaf, 83-label generator and literal exact-equality rule. The exact bounds depend on its tree priors, placement menus and split sampling law. The placement controls assume a clean switch between distinct unrooted topologies. The sparse calibration uses synthetic informative rates. The chance control models independent previous-label-excluding background draws. Native Eye split rates, rooting, off-seam alternatives and the truth of a physical splice all remain unknown. No outgroup or rooted observations were assigned to the Eye panels. Neither plaintext nor candidate decipherment was generated or inspected.

## Next

The seven follow-ups address root ambiguity, support density, chance collisions and exact placement. Further work on the stated Eye claim needs independent evidence fixing rooting and placement, so this item ended below the hour without starting another cipher trial.

- If independent evidence yields genuine root observations for both flanks, run a fresh synthetic qualification under sparse clocks and collision controls before considering any Eye comparison. About 60 minutes.
- If independent evidence specifies an exact candidate seam, calibrate against the two adjacent off-seam switches with the panels kept aligned. About 45–60 minutes.

WORK_SUMMARY id=W090 verdict=UNCLEAR readable=no gate=none eye_data=no minutes=24
