# W098 — Hold out whole runs in the affine quotation test (Codex worker, GPT-6.2 Sol, 2026-12-03 12:46:04–13:25:32 UTC)

## Result

The frozen 96-transition test gave the predictor just one connecting glyph. At 32 anchors, 1/8 plants reached eight correct predictions and the procedure caught 1,207/15,523 continuation-active swaps (7.78%). At 16 anchors no plant emitted a prediction.
Every 32-anchor stop allowed a different next glyph under a legal affine key or chart with the same training. Even a supplied full chart left six packets short of eight glyphs.
A separate replication with 384 training transitions and 48 anchors qualified on fresh synthetic packets, including an independently reset second run. Pooling four short bodies also qualified under a common chart and common letter maps.
These results concern known quotations and correct chart supervision. The Eye Messages and the owner's recovery gate were outside the experiment.

## Test as fixed before running

Fixed at 2026-12-03T12:47:53Z before drawing any packet. I2145-4 motivated the original test. Targeted searches of the idea ledger and research map found the related affine chart constraints and no record of this whole-run protocol. W017 used Rune I and controls that failed during training. W032 used overlapping Rune II windows and training-matched controls, but gave each withheld query its true source glyph. Here the solver must generate the sources for a contiguous suffix. The historical quotation alignments stay closed. [Idea ledger](../IDEAS.md) · [Research map](../../data/research-map.json) · [W017](WORK_W017.md) · [W032](WORK_W032.md) · [Affine coordinate constraints](../AFFINE_COORDINATES.md)

- Use the pinned local Crawford English Kalevala, `data/reference_texts/kalevala_english_pg5186.txt` (SHA-256 `e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017`). In each standalone Rune III through X, skip the first nonblank line after the heading, then uppercase and keep ASCII A–Z. In rune order choose one start uniformly among nonempty verse-line starts with 128 normalized letters remaining in that rune, and take those 128 letters. The eight source ranges are physically disjoint. No redraws or language scoring.
- Use Python `random.Random(20261203098)` to draw five consecutive 64-bit seeds per rune via `getrandbits(64)`, in window, chart, affine, anchor and shuffle order. Use the window seed for one `randrange` draw. Reuse W032's plant draw and field conventions. Shuffle glyphs 0–82 and then draw a start coordinate with the chart RNG. Sample distinct slopes in 1–82 for the sorted quotation alphabet and one uniform offset per letter with the affine RNG. Require a slope outside ±1. With the anchor RNG, sample 32 ordered coordinates without replacement from 0–82 before tracing any path. Give their glyph assignments to the larger dose, and the first 16 to the smaller dose. Coordinates are sampled across the chart including labels absent from training.
- Use the first 96 transitions for training and the last 32 as a contiguous suffix. The predictor receives the sorted distinct training triples, in no trajectory order, and the 32 suffix letters plus the one connecting glyph at state index 96, along with the dose's coordinates. The chart, generating maps, ordered training path and withheld glyphs stay in a separate evaluator artifact until the predictions have been sealed. The prediction process reads the input packet only. This is procedural separation without an operating-system isolation claim.
- Run the W017 training closure and its forced-glyph rule independently at each dose. Feed each forced glyph back as the sole next source. Stop at the first missing map, coordinate or glyph, or after 32 transitions. A forced coordinate whose glyph name is unresolved ends the consecutive glyph run. No fallback to a directly observed training pair, restart within the suffix, or guessed move or label. Record the entire predicted prefix and first stop.
- In each dose's menu, for every letter whose affine move was learned, enumerate all unordered pairs of distinct inputs absent from that letter's training, and swap their destinations in the planted map while leaving every other cell and map unchanged. Both destinations are unused in training by bijectivity. An active swap touches at least one original suffix (letter, input) event. Detection is any mismatch between the resulting trajectory and the forced plant prefix. Stop at the first mismatch for the detection decision. Enumerate dormant swaps too, with their input sets retained so every dormant pair can be reconstructed. Count all pairs, active pairs and detections overall and among active pairs, pooled and per packet. Pool over swaps for the primary fraction. First divergence must occur at the first touched planted event, since the paths agree before that event. Independently trace all 128 steps for every candidate in the union of the two menus, check exact training agreement, and verify divergence and detection. A transposition of two outputs is nonaffine in the generating chart.
- Use W032's uniform shuffle of all currently unassigned destinations per letter, with one counterkey per packet. Trace from the original start and confirm all 96 training edges before grading it against the same forced prefix, including ties on empty prefixes. Check and report accidental affine tables. Independently replay the full affine and shuffled paths and compare the learned closure by enumerating compatible two-point affine tables. The eight shuffles are a descriptive control with no additional decision threshold.
- The menu is one field, one split, one key law and one near-affine swap law, with two anchor doses and one shuffled completion per packet. Qualify at 32 anchors if at least 6/8 plants force eight consecutive correct glyphs, there are zero forced plant errors at either dose, and at least 75% of continuation-active swaps in the 32-anchor menu are detected. A zero denominator fails the detection rule. The 16-anchor dose is descriptive. Report TOOL on qualification or NOTHING for a valid complete run missing the frozen rule. Incomplete computation or a replay discrepancy leaves qualification UNCLEAR. Use one process per stage and a 300-second limit per stage. The quotes are given, so plaintext recovery, the owner gate and Eye input are outside this experiment.

Runner and independent replay pinned at 2026-12-03T12:50:57Z with SHA-256 `0e06672ea2c90e06a340bc866e8ef573116426fb3979dd9a9b422c1e2fab7688` and `9ac24027ca7deb24c700d1e4d9194c58f58bbf1190acd181518a4c4fe866f582`.

Packet and evaluator files were generated separately. The predictor closed its output at 2026-12-03T12:51:07Z. Recorded prediction SHA-256 `a172e1bcc7a012ee3eceb0c4356762d6b878560d4cafa7ac1f36c00a93731d5f` before grading.

### Follow-up 1 — Prove or bypass the first stop

Fixed at 2026-12-03T12:52:19Z after the main run and before the follow-up. Use the same eight packets and two doses. Keep the primary rule and results. The stronger predictor uses only new deductions that are forced by training. Check a direct observed letter–source pair before requiring its affine map. For each learned affine map, propagate chart coordinates within each connected component of its training edges. Represent every glyph coordinate there as an affine function of one root. Try all 83 root values against the component edges, supplied chart assignments and injectivity within the component and against all fixed labels. Repeat with any newly forced coordinates and newly determined two-point moves. Carry the W017 stop rule for the consecutive glyph run. Separately report how far the field-coordinate run could continue even across an unnamed output. Count stronger-method gain only if the predicted glyph prefix extends the original with zero added errors. Validate the component calculation independently by tracing root values directly over the training graph.

After sealing the stronger predictions, test first-stop ambiguity and an exact full-chart oracle. At each stronger-method stop, try these two witness moves in sequence, with the original reset glyph retained. Swap two names absent from the training and supplied anchors, with one of them the blocked true target, leaving all affine maps intact. If that fails, enumerate replacement affine maps for the blocked letter in the true chart at slopes unused by the other planted maps, fixing all its training edges. Accept a witness only after an independent 128-transition replay fits the full training path, the supplied coordinates and the entire forced prefix, then differs at the first stopped glyph. A witnessed stop is a bound on any sound predictor for that packet and dose. An unfound witness under these two moves is UNKNOWN. In the full-chart oracle, filter all per-letter affine permutations by the supplied training. Enforce the planted distinct-slope prior by removing slopes fixed by other letters, which is exact here because all underdetermined letters admit all slopes before this removal and can take any remaining injective assignment. Run until the first non-singleton target. Report the reason, the number of possible targets and an explicit alternative. Treat the oracle only as a diagnostic ceiling, with no qualification credit.

On the frozen 32-anchor swap menu calculate the detection rate at each hypothetical correct prefix length 0–32 and under the stronger and full-chart prefix lengths. Verify each total by the complement binomial count over untrained inputs untouched within the specified prefix. Report the smallest common prefix length reaching 75%, without adding a decision threshold. One process and 300 seconds per stage.

Follow-up 1 runner pinned at 2026-12-03T12:54:10Z with SHA-256 `4a74e528abb51c8afeba304c905890f361e725f50c09d6972d43ae738671c8ed`.

Follow-up 1 predictions sealed at 2026-12-03T12:54:22Z with SHA-256 `3c190961526829c48ef2a500e356c4335296ec9fcbce39c94b60cbeb83056bdf`.

### Follow-up 2 — Fresh nested training lengths

Fixed at 2026-12-03T12:55:48Z before creating the fresh cohort. The first stops at 32 anchors all have legal affine alternatives, and the complete chart often runs out of identified letter maps. Test whether a longer training block remedies that limit. In each of runes III–X, discard the eight main-packet line ranges where applicable. Divide each rune's post-subtitle physical verse region into eight equal contiguous physical-line bins using floor boundaries, before discarding the main ranges. Within each bin choose a uniform eligible line start supporting 416 normalized characters before crossing a bin end or any removed line. Window draws and plants use master seed 20261203198. For each bin in rune and line order draw seven 64-bit seeds for window, chart, affine maps, anchors and one shuffled completion at each of the 96, 192 and 384 training lengths. Use one fresh plant per bin. A bin with no eligible line is retained as a shortfall, with no redraw or replacement. For each plant, the 32 suffix letters and connection glyph are fixed across all settings. Take the immediately preceding 96, 192 or 384 transitions from the same trajectory, and sample the first 16, 32, 48, 64 or 83 chart entries from one permutation drawn before tracing. This 15-setting menu has a fixed W017 predictor, no restart and no direct training pair fallback. Public predictions precede grading.

Predeclare 384 training transitions and 32 anchors as the one rescue rung, with the original 96-transition/32-anchor setting as the paired baseline. Apply the analogous threshold of at least 48/64 eight-glyph runs, zero errors and at least 75% detection among active swaps in that rung. An incomplete cohort cannot pass. All other cells are descriptive, with no post hoc setting selection. For each rung report the whole prefix length distribution and swap detection both across the currently learned moves and, separately, against the same all-quotation-letter menu to show effects of changing which maps are learned. Reuse W032's one shuffle per plant and training length. Replay every positive and shuffled whole trajectory. Independently recompute forecasts by a finite table census, and verify swap counts by an explicit first-touch enumeration with independent whole training-plus-suffix replays of a dormant, detected and missed-active witness wherever that category exists. Use one process per stage with a 300-second limit.

Follow-up 2 runner pinned at 2026-12-03T12:57:47Z with SHA-256 `e683e9dc46b35daa54a2c5c27f3a64e5080a9c2bd83ddc775d6a07077d037630`.

Follow-up 2 predictions sealed at 2026-12-03T12:58:03Z with SHA-256 `f12bc1edbdfe12da94e00d6f3e4bc48ed5f0a309e823660aedf81a1df83909d4`.

### Follow-up 3 — Cycle-preserving counterkeys

Fixed at 2026-12-03T13:00:24Z before evaluating this counterkey family. Reuse the sealed 32-anchor forecasts on the eight original packets and the 32-/48-anchor forecasts for 384 training transitions on the 64 fresh packets. For each learned letter map T, enumerate unordered pairs of names absent both from its trained sources and its trained destinations. Conjugate only T by that name transposition, producing tau ∘ T ∘ tau. Remove identity outcomes and count unique modified tables per letter and packet, keeping duplicates and unchanged settings in separate totals. This changes at most four source cells, preserves all training and the complete cycle structure of the altered letter map, and yields a nonaffine map in the planted chart. Any nonidentity change agrees with T at more than one field point, which two distinct affine maps cannot do. For every unique rival, verify that its first changed planted suffix event determines detection. Independently build the physical labelled table and replay every original-cohort rival through all 128 steps. Check cycle signatures and replay at least one member of each nonempty outcome category per fresh packet and dose.

On the original cohort, also compute the signature of the composition with the lexicographically first other learned letter map, applying that reference map first. Record how often this composition fails the possible F83 affine cycle signatures. Treat this as a diagnostic with access to full tables. The predictions use only training and anchors. Report active and dormant counts and detection fractions, alongside the original single swaps. Use 75% only as a comparison benchmark on these already seen forecasts, with no change to the original qualification rule. One process and 300 seconds maximum.

Follow-up 3 runner pinned at 2026-12-03T13:01:26Z with SHA-256 `6c8554707cf9be574064a0a540adc7d08c4a77908711e55337c616021f2519fd`.

### Follow-up 4 — Search exact nearby affine alternatives at 16 anchors

Fixed at 2026-12-03T13:02:20Z before the search. Use just the five original 16-anchor packets whose first glyph still lacks a witness after Follow-up 1. This is an evaluator diagnostic with the generating keys supplied. In the coordinate frame fixed by the anchors, enumerate choices of zero, one or two letter maps allowed to change, in size and lexical order. Hold all other maps at their planted values. Within each choice, build a graph on the training glyphs and supplied anchors, keeping every training edge whose letter map is fixed. Each component's coordinates are affine functions of a single root coordinate. A cycle or anchor can pin the root. Exhaust the 83 roots subject to the edges and anchors, then exhaust all pairwise disjoint component assignments. Unseen names can use the unused coordinates. Refit the mutable letter maps with all nonzero slopes distinct, and check if any legal completion changes the first suffix glyph. Keep one witness per packet and stop that packet on its first witness. Fully exhausted neighborhoods without a witness only bound the number of letter maps that must change on these inputs. Use 40,000 component-assignment trials per mutable-letter set and a 45-second per-packet deadline; any unfinished set remains UNKNOWN. The primary verdict and rules stay fixed.

Independently verify every root domain by literal propagation, and every returned witness by tracing all 128 steps and checking the supplied chart assignments and all 96 training edges. Before the F83 run, compare the search with independent enumeration of mutable map tuples on 48 tiny seeded packets, 32 over F5 and 16 over F7, with three letters, 3–10 training moves, and 0–3 supplied coordinates. Tiny controls must show both ambiguity and no ambiguity and agree on every zero-, one- and two-letter neighborhood. Use one process and at most 300 seconds overall.

Follow-up 4 runner pinned at 2026-12-03T13:04:45Z with SHA-256 `a621c3ef5b3919835b87345db8ae0ef0930f322d88da78cbd2bbcb917ae8b60b`.

### Follow-up 4b — Finish the five capped neighborhoods

Fixed at 2026-12-03T13:06:09Z after Follow-up 4 and before this refinement. Revisit only the five capped mutable-letter sets. Collect singleton component assignments and add any mutable map determined by two fully assigned training pairs, checking every other fully assigned pair. Iterate until no new map is determined. Join the remaining components in increasing domain size and reject a partial chart as soon as its fully assigned pairs force an inconsistent move or a slope already used by another fixed map. Repeat the same tiny comparison against exhaustive mutable map tuples before applying the refinement. Use the same 40,000-join and 45-second per-set limits. A disagreement, remaining cap or nonexhausted set stays UNKNOWN. Preserve the earlier capped rows.

Follow-up 4b runner pinned at 2026-12-03T13:07:22Z with SHA-256 `38f42776d6df5eae780c7543d88490b7f9d6027556edcaa26ae5b110cd07855e`.

### Follow-up 5 — Prospective 48-anchor replication and reset transfer

Fixed at 2026-12-03T13:06:09Z before creating the cohort. The 48-anchor cell with 384 training transitions cleared both descriptive 75% benchmarks. Give this one cell a new prospective test. Draw 64 more disjoint windows, eight from each of runes XI–XVIII, using the same physical-bin rule without exclusions and 448 letters per window. Use master seed 20261203299, drawing six 64-bit seeds per bin in window, chart, affine, anchors, independent reset and shuffle order. The first 384 letters drive training. The next 32 are run A, contiguous from the training connector. The final 32 are run B, from an independently drawn uniform chart coordinate using the same per-letter maps. The independent starting glyph is supplied for B. Train once. Seal both runs' forecasts from their separate connectors, with no suffix glyphs supplied. Use 32 anchors as a paired descriptive baseline and 48 as the prospective setting, drawn before either trajectory, with the same W017 stopping rule.

Qualify the prospective setting if at least 48/64 packets force eight consecutive correct glyphs in A, with zero plant errors across all conditions, and at least 75% of A-active near-affine rivals detected in both the single-swap and cycle-preserving menus. Separately test transfer with at least 48/64 packets forcing eight in both runs and at least 75% detection among rivals active in at least one, in both menus. There is one cycle-preserving and one single-swap law and one shuffled completion per packet, shared across the paired runs. The cycle-preserving menu retains the unique nonidentity conjugations from Follow-up 3. Count a joint detection when either prefix contradicts the rival. A shortfall fails qualification. Independently reconstruct the fresh inputs and both full trajectories, and verify forecasts through the table-based independent closure. Check every single-swap count by complements and every count under cycle-preserving conjugation through an independent build of the modified table's affected cells. Replay all shuffled controls and at least one counterkey witness in each active/dormant detection category wherever available. One process and 300 seconds maximum per stage. This is a more heavily supplied synthetic qualification. It cannot change W098's primary result or give recovery-gate credit.

Follow-up 5 runner pinned at 2026-12-03T13:09:27Z with SHA-256 `57a83935d2df0cea5783bf6ba401d2eb64133c9e94db3a59220a5a7e3e1174ec`.

Follow-up 5 predictions sealed at 2026-12-03T13:09:50Z with SHA-256 `aa8dc7196f6b710089c3945a2ae247e5f40e771196904b021b3c8acb50aaa57e`.

### Follow-up 6 — Pool four short training fragments

Fixed at 2026-12-03T13:12:02Z after the prospective replication and before generating new reset trajectories. Reuse its 64 source windows, key, chart, and anchor order. Encode the four consecutive 96-letter source fragments as separate training bodies. Retain the original first reset, then sample three uniform reset coordinates per packet from new seeds drawn in packet order via getrandbits(64) from Random(20261203398). The per-packet RNG draws the three resets first, then two 64-bit shuffle seeds in pooled, last-only order. Use the same first 32-letter holdout as run A, continuing after the fourth fragment. Retain the independent second run B unchanged. Provide only the union of sorted distinct training triples and the two separate connecting glyphs. Grade the same W017 rule at 32 and 48 anchors. The last-fragment-only 96-transition arm uses identical test trajectories and anchors, with just the fourth fragment's triples. This matched arm isolates the additional training evidence. The 48-anchor pooled arm retains the at-least-48/64 eight-glyph and 75%-active single-swap thresholds for A and separately for both runs together. Zero plant errors are required. The previously observed single-body condition stays descriptive here.

Use one training-matched W032 shuffle for each packet and training arm. Retain single-swap counterkeys from the learned maps and explicitly check both detection rates with and without restricting the denominator to those maps. Grade jointly when either predicted prefix disagrees. Replay the independent closure and all plant and shuffled trajectories, and independently check the swap census by pair enumeration plus full reset-aware replays of a witness in each active/dormant detection category. One process and 300 seconds maximum per stage. This synthetic test conditions on the same chart and moves across bodies.

Follow-up 6 runner pinned at 2026-12-03T13:13:36Z with SHA-256 `026489fb228170d1a5ea2156a793c35d1176c4030c56a71b7973fae174151fa8`.

Follow-up 6 predictions sealed at 2026-12-03T13:13:49Z with SHA-256 `3b0590da10d4eb04d9c472f6d6f4653adea74254e486807d73b8d353854f0bf4`.

### Follow-up 7 — Choose which chart entries to request

Fixed at 2026-12-03T13:14:36Z before choosing any requests. The main test and the training-length test sampled chart positions beforehand. Compare a different supervision schedule on the same eight 96-transition packets and the 64 fresh 384-transition packets, with doses nested at 16/32. The request planner sees only the training triples and suffix letters. It sees neither the chart coordinates nor the connecting glyph. Calculate which chart labels could be reached symbolically if selected names were anchored. Two distinct observed source pairs with all endpoints known determine a map, and its training edges propagate coordinates across its connected components. Plan each 16-request block with four randomized requests followed by 12 greedy requests. For the randomized requests, use a per-case glyph order shuffled by a master Random(20261203498) stream, preferring not-yet-reachable names. For the greedy requests compare singleton unknown training labels and, for each unlearned letter, the minimum missing-name bundle that would reveal two training pairs. Tie the latter by ascending bitmask. Choose the greatest gain in reachable suffix-letter occurrences per new anchor, then reachable chart labels per new anchor, then fewer requests and smaller bitmask. Count a letter as reachable when its map would be learned. If no informative candidate fits, use the randomized order. Keep the first 16 requests as the smaller dose. Seal all requests before the evaluator returns any coordinates.

Use the same W017 predictor after revealing only requested coordinates and the one connecting glyph. Seal predictions before preparing the grades. Compare against the original randomly sampled anchors on the identical packets, using the same all-quotation-letter single-swap denominator in both arms. Report zero-error coverage and the percentage-point changes in detection with the training-matched W032 shuffle retained. Call this change a practical improvement only if the 384-transition/32-anchor dose gains at least five percentage points on all-letter active detection and retains at least 48/64 eight-glyph claims. The 96-transition cohort is descriptive with its exact full-chart ceilings retained. Independently reconstruct the graph reachability from the revealed training assignments, and audit all counts by explicit swap enumeration and a reset-to-suffix replay of representatives. One process and at most 300 seconds per stage.

Follow-up 7 runner pinned at 2026-12-03T13:16:36Z with SHA-256 `e376085b13064773489554cdcd1dd99c276f941df70b4adee155740731863ded`.

Follow-up 7 chart requests sealed at 2026-12-03T13:17:50Z with SHA-256 `320cc9542252dfb0cb83fe22370ca73da62ae1fa06018c2b9a6bf0731118ce35`.

Follow-up 7 predictions sealed at 2026-12-03T13:18:27Z with SHA-256 `493ff3eb81185a8fbef68101839c43c86fc3db7bf91ef7459fa01ac41d7c8bf8`.

### Follow-up 8 — Training-matched wrong suffixes under the true key

Fixed at 2026-12-03T13:18:19Z after the 48-anchor replication. Targeted ledger, map and queue searches found no record of this affine wrong-quote control. Use both runs of the prospective 64-packet cohort at 384 training transitions and 48 anchors. Keep the chart, every key map, training sequence, training evidence and connection glyph unchanged. Enumerate two fixed menus per run. In the first, change one suffix letter to any other letter in that packet's full keyed alphabet. In the second, swap any two unequal suffix letters, preserving the suffix letter counts. Seal all competing-quote prefixes from the same W017 rule before grading. Call a wrong quote a prefix pass if it has at least eight forced glyphs and every forced glyph matches the original path. Report the fractions among all edits and among edits whose first changed position lies inside the original forced prefix. Separately count active prefix passes even when the variant predicts through every edited position. There is no new qualification threshold and no language scoring.

With access to the true key, independently replay every edited quote from its one connector. Call it ciphertext-equivalent only if all 32 destination glyphs agree. For single edits the two maps must coincide at the original source coordinate. For a swap they must coincide at both edited positions, because a match at the first preserves the state up to the second. Verify both claims against the full traces, and compute the exact number of all ciphertext-equivalent suffix strings over the keyed alphabet as the product of matching letter choices at each transition. This last number ignores any language or quotation prior. Validate that every predicted glyph also agrees with the rival's independently generated path. Use one process and at most 300 seconds per stage.

Follow-up 8 runner pinned at 2026-12-03T13:19:47Z with SHA-256 `553475a6ad00d18d863901928ec75ac883dfa58dce0a618a28b9cf0ac71bf571`.

Follow-up 8 rival predictions sealed at 2026-12-03T13:20:18Z with SHA-256 `3d8cd9d74c1ed9095657a414a7b418800b14c3993f3af0e214514fe6d9d43451`.

## What was run

Commands below used Python 3.9.6 with `-B`, one child per stage, and the 300-second limits above. Run in empty W098 output directories for regeneration. Run each script from the repository root as `python3 -B scripts/work/W098/<script>.py [stage]`. Use the recorded SHA-256 for each `grade --seal`; `anchor_requests.py reveal --seal` takes the request hash instead.

| Script | Stages in order | Runtime by stage in seconds |
|---|---|---:|
| [experiment.py](../../scripts/work/W098/experiment.py) | generate, predict, grade | 0.071, 0.059, 1.153 |
| [replay.py](../../scripts/work/W098/replay.py) | independent main audit | 25.177 |
| [frontier.py](../../scripts/work/W098/frontier.py) | predict, grade | 0.119, 2.586 |
| [training_length.py](../../scripts/work/W098/training_length.py) | generate, predict, grade | 1.031, 1.370, 25.850 |
| [cycle_preserving.py](../../scripts/work/W098/cycle_preserving.py) | cycle-preserving controls | 144.082 |
| [nearby_affine.py](../../scripts/work/W098/nearby_affine.py) | tiny oracle, synthetic 16-anchor search | 13.706 |
| [resolve_nearby.py](../../scripts/work/W098/resolve_nearby.py) | tiny oracle, the five capped sets | 1.429 |
| [paired_runs.py](../../scripts/work/W098/paired_runs.py) | generate, predict, grade | 0.447, 0.313, 39.524 |
| [pooled_training.py](../../scripts/work/W098/pooled_training.py) | generate, predict, grade | 0.498, 0.460, 11.205 |
| [anchor_requests.py](../../scripts/work/W098/anchor_requests.py) | prepare, plan, reveal, predict, grade | 0.267, 2.164, 0.284, 0.358, 7.955 |
| [wrong_suffixes.py](../../scripts/work/W098/wrong_suffixes.py) | predict, grade | 6.873, 4.392 |

There were 8 primary cases, 64 fresh training-length cases and 64 further fresh replication cases. The pooling, anchor-request and wrong-quotation tests reuse specified cases under paired comparisons. Both fresh draws filled every physical bin. The sealed stages ran separately from grading. The compact receipts retain generation seeds, stage hashes and the exact reconstruction counts. The only source text read for the experiment was the pinned local English Kalevala. No decoding was attempted, so there were no purported plaintext outputs to read.

The 11 retained receipts total 2,053,332 bytes. The largest is 474,105 bytes. Final verification matched every retained runner hash and all eight prediction or request seals. It also recomputed the primary counts and replayed every 32-anchor first-stop witness directly from its chart and field equations.

The generated staging files are reproducible from the command order above. The bulk files had the following sizes and SHA-256 digests.

| File under `generated/work_W098/` | Bytes | SHA-256 | Producing stage |
|---|---:|---|---|
| `anchor_planner_inputs.json` | 1,162,237 | `e06b28c93955da6401d88e1524885e13100a76e6adf8d5121208ee562dc8664c` | `anchor_requests.py prepare` |
| `anchor_request_packets.json` | 1,495,652 | `d35b60cd0daaa95c8d0ba62cd1775cb720d4eb9e2464be85eb223f9aff0b41ad` | `anchor_requests.py reveal --seal` |
| `fresh_packets.json` | 3,068,692 | `c1493a46b5ea3c932b7f414a8da7b76037d5c4242864f198d5fb099779cda190` | `training_length.py generate` |
| `fresh_predictions.json` | 1,504,031 | `f12bc1edbdfe12da94e00d6f3e4bc48ed5f0a309e823660aedf81a1df83909d4` | `training_length.py predict` |
| `paired_packets.json` | 1,493,551 | `7a35eb34d61b32fbd4c4f7b5fbdf56010c0fb3fd9071db84fbd54ce2d58aca2d` | `paired_runs.py generate` |
| `pooled_packets.json` | 1,840,076 | `0067cd6c0cbb9d6efa93f343ecb6e9074edb4ee304381b35d6550f51ea831a9d` | `pooled_training.py generate` |
| `wrong_suffix_predictions.bin` | 4,172,855 | `3d8cd9d74c1ed9095657a414a7b418800b14c3993f3af0e214514fe6d9d43451` | `wrong_suffixes.py predict` |

## Results

### Frozen 96-transition test

| Rune and verse lines | Forced glyphs / 32 at 32 anchors | Single swaps | Active | Detected | Dormant |
|---|---:|---:|---:|---:|---:|
| III · 2439–2443 | 3 | 54,194 | 2,189 | 231 | 52,005 |
| IV · 3177–3181 | 9 | 47,565 | 1,935 | 672 | 45,630 |
| V · 3496–3501 | 1 | 51,116 | 1,993 | 76 | 49,123 |
| VI · 3794–3799 | 0 | 57,382 | 2,036 | 0 | 55,346 |
| VII · 3994–4004 | 1 | 40,764 | 1,615 | 77 | 39,149 |
| VIII · 4528–4533 | 0 | 40,790 | 1,745 | 0 | 39,045 |
| IX · 5088–5093 | 2 | 50,835 | 1,987 | 151 | 48,848 |
| X · 5579–5583 | 0 | 47,493 | 2,023 | 0 | 45,470 |
| **Total** | **16** | **390,139** | **15,523** | **1,207** | **374,616** |

There were zero forced errors. At 32 anchors the detected share was 0.309% over all swaps and 7.78% over active swaps. At 16 anchors there were zero predictions, three learned moves in Rune X and none elsewhere, and 0/513 active or 0/8,404 total swaps detected. All 7,891 other swaps were dormant. The receipt gives the untrained inputs and first suffix uses for each learned map. Pairing any two untrained inputs absent from those uses reconstructs each dormant swap, and a divergence index of 33 denotes dormancy. [Whole-suffix receipt](../../results/work/W098/whole_suffix.json)

All eight shuffled completions reproduced their 96 training edges. At 32 anchors, all five nonempty forecasts disagreed with the shuffled path at the first glyph and the three empty forecasts gave ties. All eight forecasts were empty at 16 anchors. None of the 166 shuffled letter tables was affine in the generating chart. Independent replay checked all 16 affine/shuffled trajectories, all 390,139 unique single-swap trajectories across the two doses and 49,939,840 transitions in total. The 96 transitions per positive packet contain 738 distinct training triples across the eight packets. [Independent replay](../../results/work/W098/replay.json)

I inspected the complete nine-glyph forecast in Rune IV. Connector glyph 79 led to `62 65 34 54 47 27 43 71 26`, all correct. Its shuffle emitted 77 on step one. The affine trace next emitted 69, but swapping two unanchored, training-absent chart names gave glyph 1 at step ten under the same affine moves and identical first 105 transitions. Neither alternative tenth glyph was revealed to the predictor. [First-stop witnesses](../../results/work/W098/frontier.json)

### Where the short runs stop

The stronger graph propagation and exact training-pair lookup added no consecutive glyphs. At 32 anchors all eight first stops had legal alternatives, four through a chart-name exchange and four through a different affine letter map. In Rune VI the predictor could carry a numeric coordinate for 24 steps while failing to name even the first output. With a complete chart and exact letter-map filtering, the eight prefix lengths were 4, 15, 1, 24, 1, 0, 2 and 0 in rune order. Only 2/8 reached eight, and those oracle prefix lengths would detect 3,191/15,523 (20.56%) active swaps in the original menu. A common prefix length of 24 would first reach 75% on that menu. [Frontier and coverage curve](../../results/work/W098/frontier.json)

At 16 anchors the local witness test found three immediate alternatives. In the remaining five packets, the exact search exhausted all 1,141 choices of zero, one or two mutable letter maps. The first pass capped five sets, and a second pass finished those five by fixing both purportedly mutable maps from singleton chart components. Both implementations agreed with 336 tiny exhaustive neighborhood checks, 83 allowing a different first glyph and 253 without one. A rival to those five first glyphs must change at least three letter maps in the anchored coordinate frame. Global first-glyph identifiability on those five remains open. [Neighborhood search](../../results/work/W098/nearby_affine.json) · [Completed sets](../../results/work/W098/resolved_nearby.json)

### More training and closer counterkeys

The 64 fresh cases gave this comparison table. The other cells in the 15-setting menu are retained in the receipt. The prospectively chosen 384/32 cell reached 56/64 eight-glyph runs and missed the learned-map swap threshold by 147 detections. With the common all-letter menu it detected 67,839/92,271 (73.52%). The longer training trajectory and additional anchors both helped coverage in this menu. [Nested training receipts](../../results/work/W098/training_length.json)

| Training transitions | Anchors | Eight correct / 64 | Full 32 / 64 | Detected / active learned-map swaps |
|---:|---:|---:|---:|---:|
| 96 | 16 | 0 | 0 | 0 / 11,826 |
| 96 | 32 | 4 | 0 | 11,753 / 112,053 |
| 96 | 83 | 33 | 1 | 43,097 / 124,321 |
| 192 | 32 | 28 | 4 | 35,677 / 114,581 |
| 192 | 83 | 51 | 24 | 71,015 / 114,581 |
| 384 | 16 | 52 | 33 | 61,705 / 85,250 |
| 384 | 32 | 56 | 38 | 67,839 / 90,648 |
| 384 | 48 | 56 | 41 | 70,117 / 90,648 |
| 384 | 83 | 59 | 50 | 77,616 / 90,648 |

The disjoint-window reproduction checked 26,624 positive and 49,152 shuffled transitions. It enumerated 12,110,899 all-letter swaps across training lengths and replayed 659 representative swapped trajectories from reset. The original cases detected 1,876/24,545 (7.64%) active cycle-preserving rivals, with 317,695 dormant among 342,240 distinct rivals. Of those 342,240, 276,524 (80.80%) gave a forbidden F83 affine cycle signature when composed with the preselected other letter map. This certifies the absence of a common affine chart for those full-map pairs. On the first fresh 384-transition cohort the corresponding cycle-preserving detection was 77,252/104,495 (73.93%) at 32 anchors and 79,964/104,495 (76.52%) at 48. [Cycle-preserving receipts](../../results/work/W098/cycle_preserving.json)

### Fresh qualification, pooled bodies and anchor selection

The prospective 48-anchor test on runes XI–XVIII qualified on both runs with zero plant errors and no missing packets. Run A alone reached eight glyphs in 59/64, and both runs reached eight in 56/64. A detected 78,092/92,924 (84.04%) active single swaps and 93,246/111,812 (83.40%) active cycle-preserving rivals. Across either reset the respective figures were 153,471/180,390 (85.08%) and 180,030/212,012 (84.92%). Two of 64 shuffled completions matched A's forced prefix, one matched B's and zero matched both. The paired 32-anchor baseline also cleared the 75% benchmarks on these 64 cases, after falling short on the first fresh cohort. [Prospective and reset-transfer results](../../results/work/W098/paired_runs.json)

With four reset fragments pooled at 48 anchors, A reached eight in 60/64 and both runs did in 54/64. Detection was 77,752/90,437 (85.97%) for A and 153,006/180,244 (84.89%) jointly on learned maps, or 85.13% and 84.02% with every letter eligible. The matched last-fragment-only arm reached eight in 10/64 for A and 2/64 jointly. It detected 12.26% and 11.76% on learned maps. No pooled shuffle matched both forced prefixes, compared with eight of the last-fragment controls at 48 anchors. Independent checks replayed 551 swap witnesses and 38,912 shuffle transitions. [Pooled training receipt](../../results/work/W098/pooled_training.json)

At the same 32-anchor budget on the first 64 long-training packets, choosing which names to request lifted detection on the identical all-letter menu from 67,839 to 77,616 of 92,271 active swaps, a gain of 10.60 percentage points. The eight-glyph count rose from 56/64 to 59/64. In that cohort the guided planner reached all 83 coordinates with 16 requested names in every packet. The 32-name dose produced the same prefixes. On the eight original short packets, guided 16 anchors gave five nonempty runs and only one of eight reached eight glyphs. Guided 32 still reached eight in only one case. [Anchor request receipt](../../results/work/W098/anchor_requests.json)

### Wrong quotations with the same key

| Menu | Variants | Any prefix pass | Active variants | Active prefix pass | Active pass forecasting every edit | Exactly equivalent over all 32 |
|---|---:|---:|---:|---:|---:|---:|
| One-letter substitution | 89,600 | 11,367 | 75,982 | 3,545 | 894 | 1,101 |
| Unequal-letter transposition | 59,375 | 2,922 | 53,252 | 331 | 8 | 8 |

An active pass without complete-path equivalence occurred 2,620 times for substitutions and 323 times for transpositions. In every such case the forecast stopped before it could check all changed positions. All 128 runs had at least one source coordinate where two letter maps gave the same destination. There were 972 such positions and up to 221,184 equivalent 32-letter strings per run over the keyed alphabet, counting the planted string. I checked the count-preserving example in Rune XIII, bin 3, run B. Exchanging A and N at steps 17 and 26 preserved the full glyph path. Both steps started at coordinate 81, the intersection of those maps. The independent physical lookup replay covered all 148,975 edited suffixes and 4,767,200 transitions. [Wrong-suffix receipt](../../results/work/W098/wrong_suffixes.json)

## Limits

The original rule judges an uninterrupted glyph prediction, so a wrong quote beyond the first stop remains untested. Exact alternative affine witnesses bound eight 32-anchor prefixes. For the five other 16-anchor cases the neighborhood result relies on the planted maps outside two named letters. The stronger supplied-training tests use the same deterministic visible-state family, one English edition, known normalized source letters and exact supplied coordinates. Their shared-chart and shared-key assumptions are required for pooling. The synthetic trajectories permit self-transitions. The equivalent suffix counts are algebraic, with no restriction to natural text or to attested quotations.

The original 96-transition qualification remains a scoped negative. The larger-training qualifications establish a conditional method for supplied coordinates and source text. They carry zero unknown-key recovery credit. No Eye data, private fixture or historical answer was read or hashed. No game, login, post, install, commit or push occurred.

## Next

The planned short-run question and its longer-training, reset, anchor-choice and wrong-quotation controls have finished. Widening this menu would repeat an identified supervision limit. Remaining questions require a different input or source prior.

- On fresh synthetic packets, compare the guided schedule with independently obtained chart-coordinate proposals, including a fixed error law for wrong coordinates. About 45 minutes.
- On a fixed menu of attested quotations, test whether the corpus prior separates the exact letter-collision alternatives. About 45 minutes.

WORK_SUMMARY id=W098 verdict=NOTHING readable=no gate=none eye_data=no minutes=39
