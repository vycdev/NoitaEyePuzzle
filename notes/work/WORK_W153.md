# W153 — Repair two errors in a shared affine action crib (Codex worker, GPT-6.2 Sol, 2026-12-03T18:33:58Z–2026-12-03T19:22:51Z UTC)

## Result

Six extra right glyphs uniquely repaired 15 of 16 two-error cribs and excluded all 16 three-error controls.
Only 8 of 16 clean cribs were unique, below the frozen threshold of 12. All 110 unanimous withheld glyph names were correct.
Fresh tests qualified nearest-feasible selection and qualified whole-menu repair when the first two right action IDs were supplied as trustworthy.
Physical replay certified leading swaps that preserve both complete windows under different right resets, including cases with the same full chart. All tests were synthetic.

## Test as fixed before running

Fixed 2026-12-03T18:35:09Z before generating any packet. The targeted ledger and map check found I2142-1's common-chart proposal and W133 Follow-up 8's prospective one-error repair. W133 used a 61-candidate radius-one menu, drew input errors only in right positions 14–19, and used runes XXI–XXX. W153 tests a radius-two menu over all twenty eligible sites, with full-crib uniqueness and six separate held-out glyph forecasts. [Idea ledger](../IDEAS.md#L44802) · [W133](WORK_W133.md#follow-up-8--prospectively-verify-six-additional-glyphs-on-noisy-action-cribs) · [Research map](../../data/research-map.json)

- Use the W133 known-slope reset-deck model in F83. For each plant, draw a uniform permutation of 83 chart coordinates, four distinct uniform nonzero slopes, four distinct uniform nonzero selectors, and two independent uniform reset coordinates, in that order. Both reset multipliers are 1. Each action moves a card at position `x` to `a[j]*(x-r[j])` before emitting the card at zero. Supply the slopes, all 32 left action IDs and all 32 claimed right action IDs. Only the first 20 right IDs may be changed.
- Use the two local Kalevala editions pinned by W133 (Crawford English PG5186 and Finnish PG7000). NFC uppercase, modulo-four ranks in A–Z or A–Z Å Ä Ö, and W133's rules for headings and English titles. Use only runes XXXI–XL, disjoint from W133's XXI–XXX. Draw 16 within-rune windows of 32 actions per edition by successive uniform draws over remaining nonoverlapping starts, pair in draw order, and keep every pair. Use Python `random.Random` seeded by the big-endian integer SHA-256 of slash-delimited strings `W153/{EN|FI}/source`, `W153/{EN|FI}/{0..7}/key` and independently `W153/{EN|FI}/{0..7}/{one|two|three}` for damage. Sample distinct sites uniformly without replacement from 0–19. At each sampled site choose uniformly among the other three IDs. Keep the same plant across the clean, one-, two- and three-error arms. Three errors form the matched outside-menu control.
- For each of 64 presentations, disclose the first 20 left glyphs and either the first 20 or the first 26 right glyphs. Enumerate the no-edit branch, 60 single edits and 1,710 double edits in each disclosure, giving 1,771 distinct sequences and 226,688 full-size candidate tests. Use W133's exact common-chart feasibility and consensus solver. A unique sequence has exactly one feasible action string across the whole menu regardless of the number of admissible charts. At each zero-based right position 26–31, report a glyph only if every legal chart and every feasible candidate forces that name. With 46 or fewer disclosed glyph names in F83, a coordinate outside the partial chart always allows more than one unused name. An empty set produces no forecast. Compute forecasts at those same six positions for the paired baseline. Archive every candidate status, every survivor's forecasts and witnesses, and pooled forecasts, then seal with SHA-256 before opening evaluator answers.
- Run an independent F5 repair enumeration on 16 deterministic cases with 10-action windows, five repair sites and right disclosures of five and seven glyphs, across the same four corruption arms. Use distinct uniform nonzero selectors, nonzero slopes drawn with replacement, and uniform actions, chart and resets using `W153/F5/{0..15}/{key|actions|one|two|three}` seeds. The independent menu is the Cartesian product over the five sites filtered by Hamming distance, and the independent solver is W133's forward-map physical census. Compare full candidate sets, feasibility and consensus for names already disclosed, the convention shared by both W133 implementations. Compare an independent lexicographic recursion against the size-20 candidate menu too. For F83 materialize the deck and physically replay every saved witness for every survivor. Run the existing W133 physical census on all survivors and the six lexically first pruned sequences in each presentation at each disclosure, checking right consensus and feasibility. Count lexical order by the entire 32-action sequence. Combined solve and audit CPU budget is 2,400 seconds across parent and owned child. Any required incomplete menu, capped comparison or discrepancy makes qualification UNKNOWN.
- At 26 disclosures require all 16 true sequences to survive in each of clean, one-error and two-error arms, at least 12/16 correct unique sequences in each of those arms, at least 12/16 exclusions in the three-error arm and zero wrong unique sequences across all four arms. The 20-glyph baseline and the accuracy and coverage of unanimous forecasts are reported separately. Passing qualifies a synthetic component (TOOL), and a complete valid main screen missing a threshold fails the six-extra qualification. No owner-gate credit. Neither Eye file is an input.

Implementation fixed at 2026-12-03T18:37:34Z. Each presentation has a deterministic opaque ID. The solver receives sorted public packets with no language, source locations, error-count label or planted keys. It processes each packet individually. The sibling presentations share the same emissions by design. Separation is procedural. Code SHA-256 values are `f6ca19d0287b05cf2583e4cacbca388c5a7d5370195d42b1d0abc18bc0fb90be` for W153 `screen.py`, `089da18a7792a507a45ee3249efe4f3f93e269e159f7a6e7319b9fabbbf35633` for W133 `repair.py`, `e860d89f5539837044bceaa00181bcb37e11166f1dacb8a614751e9f670a746f` for W133 `exact.py` and `22e2e5a9f0a4c281efbae016a736fdaa29c9a5db08c70c9e53e40f065278af2a` for W133 `physical_census.cpp`.

### Follow-up 1 — Independent whole-menu replay and exhaustive sensitivity to error locations

Fixed 2026-12-03T18:39:40Z while the main solve was still running. Build a second search by enumerating the left-compatible physical selector books once per packet, then extending the right action prefix through every affordable edit and pruning an extension only at a chart-binding conflict. Enumerate all remaining right reset shifts. Compare every F83 and F5 repair branch at both disclosures, including survivor label forecasts, with the sealed main outputs. An independent mismatch at this stage also leaves the main result UNKNOWN until resolved. This uses the same component inputs and introduces no alternative selection rule.

On the base cohort, after sealing and grading, put the true action sequence at the center of the independent search and disclose 20 left and up to 32 right glyphs. Enumerate every feasible sequence within five edits of the true 20-action right prefix. For each candidate record its last consistent right disclosure and one physical chart witness there, then compute uniqueness and false uniqueness at each disclosure from 20 through 32 for all possible presentations with zero, one, two or three corruptions. The radius-five search covers these presentations since membership within two edits of a presentation that is at most three edits from truth implies at most five edits from truth. The same computation is also an independent check on the sampled main outcomes. Report clean/one/two robustness and three-error specificity separately for every cutoff. At 26, call a packet robust to two errors only if every 0-, 1- and 2-error presentation has the correct unique answer. At 32, report any remaining failure as an explicit finite limit, with a physically replayed wrong sequence where one exists. Compare the packed error-center tally against direct menu construction in F5, and physically replay one deepest certificate per surviving full-size sequence. The disclosure curve and universal-error counts are diagnostics on the exposed cohort. Keep all W153 solve and audit CPU use within the 2,400-second cap, including these follow-ups.

Independent search and sensitivity code sealed at 2026-12-03T18:42:42Z. SHA-256 `51ce2e414b66a137b1c6bce530155b4e6dd41892a901604c147f96346aa610d8` for `forward_search.cpp` and `cb45f25100b594a8d1d286179c090f92b4e835feeceff0cc598f49d8b329117a` for `sensitivity.py`.

Audit wrapper correction fixed 2026-12-03T18:46:00Z before any grade or independent result. The host's Python 3.9 lacks `zip(strict=True)`. The first trial had already sealed all outputs, so the incompatible audit process was interrupted while awaiting its census child. The corrected wrapper resumes the audit against those same files and checks comparison lengths explicitly. The W133 C++ joint census routine is unchanged. Its replay driver omits the two unused local-census calls. The conservative 330 CPU-second charge for the interrupted audit is bounded by the elapsed wall time from the forecasts write at 2026-12-03T18:39:47Z through the post-interrupt clock check at 2026-12-03T18:45:15Z. The resumed audit checked the original sealed outputs. Corrected SHA-256 values are `b9b83589d6ce69263d6daad451e4032f70193f0cac44a73c254f123d341fd721` for `screen.py`, `3d8010d7119432ca7b30f26bcc358c64c1726286cab37f75de6f2091a71b5570` for `sensitivity.py` and `d7c46ea4aa2bffe7524908f359fa37646d8d45212980d72454175cf4026cb29f` for the derived joint census source.

### Follow-up 2 — Trade left and right disclosures at the same six-glyph cost

Fixed 2026-12-03T18:48:09Z after seeing that some sealed 26-glyph menus still had multiple survivors, before grading them or generating fresh packets. Use 16 fresh 32-action pairs per language from the same runes, excluding every W153 main-source window and every overlapping fresh window. Use the same key law and planted errors, with seeds `W153/allocation/{EN|FI}/source` and `W153/allocation/{EN|FI}/{0..15}/{key|one|two|three}`. Test six disclosure allocations `(left,right) = (20,20),(20,26),(22,24),(24,22),(26,20),(26,26)` with the same radius-two candidates. Apply the original rule at the 32-case scale. Qualifying allocations retain every true sequence, give at least 24 correct unique sequences in each positive arm and at least 24 three-error exclusions, and give zero wrong unique sequences. A same-cost alternative improves on (20,26) only if it meets those thresholds and raises the two-error correct-unique count. Report all four 46-glyph allocations and paired wins/losses.

Add one matched chart control per pair when possible. Swap the first two distinct right-prefix glyph names that occur in the left 20-glyph prefix, in right chronological order, across the entire right trace. This changes neither window's equality partition nor the set of shared names at any tested cutoff. Both windows retain the true actions and a legal local chart. Score joint false fits and unique false fits, including whether the selected actions differ from the generating actions. If fewer than two names are shared in the baseline, report that unavailable control without replacement. This is diagnostic and independent of the qualification rule.

Run the forward search at each allocation and independently enumerate all 1,771 baseline candidates via W133's exact algebra. Independently recheck stronger allocations on every baseline survivor. Feasibility is monotone as either window reveals more glyphs, so this audits the entire menu at every allocation. Replay physical evidence for each forward survivor. Seal all menus before opening the answers. Keep combined W153 CPU usage within the original cap.

Code finalized for both follow-ups at 2026-12-03T18:50:05Z. Allowing left cutoffs above 20 changes only the forward wrapper's input bounds and certificate lengths. Main and Follow-up 1 still use left cutoffs of 20 in F83 and five in F5. SHA-256 `1e6bb432e2291ba2aeb6362c4e9ee293ad2b3b0af8a79b0d4b60f9ff9a02a1f5` for `forward_search.cpp`, `532e2f946d46b0a267b95888cd169aad52cdfa644f2dc6b16495f696d0b0c59f` for `sensitivity.py` and `664a7566a8798e983e64ee9c1a711add2bde98be35c8de7ebbf9bc30aa88b8b3` for `allocation.py`.

#### Follow-up 2 secondary selector

Fixed 2026-12-03T18:58:44Z after the main grade and before fresh generation. At each allocation, also select a sequence when it is the sole feasible candidate with the smallest Hamming distance to the presented crib. Ties abstain. Give this selector the same scaled 24-of-32 thresholds and zero wrong selections rule. Three-error exclusions still require an empty feasible set. Report it separately from whole-menu uniqueness and keep the original W153 verdict tied to its frozen rule. The clean-arm result motivates the test because some clean cribs had other feasible candidates at distances one or two.

Follow-up implementation amended at 2026-12-03T19:00:15Z before fresh generation or the full-disclosure test. When a shared name occurs in the editable right prefix, the new traversal derives the unique right reset from its first occurrence and the candidate prefix. Without a shared name it still tries all 83 resets. Different right cutoffs at one left cutoff reuse the same traversal, recording feasibility before trying the next disclosure. The whole-menu W133 audit still checks every candidate at the baseline and all baseline survivors at each stronger cutoff. The sealed whole-menu replay used the original explicit-reset mode. SHA-256 `997886cfb5b9506189499d62f8d8ae05aa52aaca902306f1e3758466236b12aa` for `forward_search.cpp`, `ef08cdc10e7cc958907ac28bb3f2e8f57f216995a411018e64b6bbe0d504be1f` for `sensitivity.py`, `8c911f2d3c9212a7c943b29d495e6a65f94684b47c447c331e2679f500f66f50` for `allocation.py` and `b7b2e2e253253ffc2c62263f1da212b9d46f4bbbb437e6e1341206ded6185df8` for `full_disclosure.py`.

### Follow-up 3 — Determine whether complete disclosures remove the deepest alternatives

Fixed 2026-12-03T18:53:09Z before the full-right sensitivity result. On the main cohort with all 32 right glyphs disclosed, add left glyphs to cutoffs 24, 28 and 32. For each cutoff, use the independent forward radius-five search and check its result against W133 exact algebra on all sequences viable at (20,32). Additional left labels can only reduce that set. Physically replay all reported survivors against both cutoff windows. For each wrong sequence surviving (32,32), test whether the original selectors and both original resets can still be used by comparing the joint coordinate equality partitions and completing the induced coordinate transport to a full chart. Compare the forward map at coordinates 0 and 1 immediately after the final changed action. A match proves that the planted-key maps agree on every position at that point. Count alternatives at distance at most four separately, because these can share a radius-two menu with the true sequence under a permitted corruption. This is a finite ambiguity diagnostic, with the original 2,400-second aggregate cap. SHA-256 `f8b80ef7cdcce6cbe0db2b37fe15b0c2556e79d87907cbd21e7badea3de4b07c` for `full_disclosure.py`.

### Follow-up 4 — Count certified partial repairs and the named-forecast ceiling

Fixed 2026-12-03T19:01:44Z after the main grade. In each already sealed menu, determine the first-20 action positions whose IDs are unanimous across all feasible sequences. Withhold an action when the menu is empty or the candidates disagree. Grade the unanimous corrections on deliberately damaged positions separately from consistent actions on unchanged positions. Count wrong forced edits on the out-of-menu controls. Compare the main cohort's right glyph forecasts with the number of true held-out glyphs already named in the disclosures, which is the ceiling imposed by the free chart. Report the main menus and the fresh (20,20), (20,26) and (26,26) menus separately. This diagnoses how much information remains when whole-crib uniqueness fails.

Partial-repair auditor sealed at 2026-12-03T19:02:19Z with SHA-256 `7ae07d24402ff554d41e38445e78a6807fde7ae152d067ca74cf501cfa8ffc2a` for `partial.py`.

Sensitivity restart fixed 2026-12-03T19:04:38Z. The explicit-reset radius-five subprocess was interrupted before any results were emitted to preserve CPU for the fresh comparison. The resumed run uses the first shared name to derive the reset, with the same radius, cutoffs, controls and reporting rule. Its budget charges 370 CPU seconds as an upper bound for the interrupted stage, which started after the 2026-12-03T18:58:19Z recount and stopped at 2026-12-03T19:04:12Z. SHA-256 `0923be09d327211fa1010c792aea884f58a1176890622e0c5deef4aa136794de` for the resumable `sensitivity.py`.

### Follow-up 5 — Construct a full-disclosure collision under commuting actions

Fixed 2026-12-03T19:05:40Z before generating this cohort. Draw 32 fresh nonoverlapping pairs from each language, excluding main and allocation samples, using `W153/commute/{EN|FI}/source` and `W153/commute/{EN|FI}/{0..31}/key`. Choose the first adjacent unequal pair inside the editable right prefix. If absent, record the case unavailable. Draw distinct slopes, with both chosen slopes unequal to one, and give the two chosen actions a common uniform nonzero fixed point `f` by setting `r[j] = f*(1-1/a[j])`. Draw the other selectors uniformly subject to the model's distinctness rule. Use one paired control with the same sources, chart, slopes and resets, changing only the second chosen action's selector to a different legal value.

Test the true and swapped action sequences at (20,26) and (32,32) in both arms. With the original selectors and resets, the commuting swap should change one emitted coordinate and return to the same deck state after the second action. At each cutoff the swapped sequence should re-encrypt under a relabelled chart exactly when neither affected coordinate recurs anywhere else in the two disclosed traces. In addition to this direct physical test, check both sequences by W133's exact unknown-chart and unknown-selector solver. Check the algebraic commutation condition against physical composition on every two-action pair with distinct nonzero selectors in F5 and F7. A single fully replayed case with both sequences legal demonstrates a counterexample to universal unique repair. Presenting the swapped sequence puts the generating sequence exactly two edits away and also tests the failure mode of the nearest selector. This is a deliberately conditioned stress control with a two-sequence menu and no population-rate claim.

### Follow-up 6 — Test the leading-swap reset equivalence

Fixed 2026-12-03T19:08:15Z after the full-right sensitivity found multiple leading swaps, before the complete-left results. If the first two actions are `A,B` with slopes `a,b` and selectors `r,s`, swap them and set the new right reset to `v' = v + r - s + s/a - r/b`. Both two-action forward position maps then agree, so the two right traces can differ only at the first glyph coordinate. That difference is `s/a - r/b`. In particular, if `b*s = a*r`, both action sequences generate exactly the same glyph sequence under the original full chart and selectors, using different right resets. If the first coordinates differ, a full-chart relabelling with the same selectors and compensated reset is possible precisely when neither coordinate appears elsewhere in the observed pair.

Test this condition by full physical replay and W133 exact feasibility on all main pairs with unequal first two actions. Add an independent ordinary key draw on each Follow-up 5 source pair with unequal first two actions, seeded `W153/reset-compensation/{EN|FI}/{0..31}/key`. In a matched control force `s = a*r/b`, changing only the second selector when the new value remains legal, and count unavailable controls. For each original and conditioned arm compare the unchanged-chart and relabelled-chart outcomes at full disclosure. Exhaust the reset formula in F5 and F7 by comparing physical movement for every pair of nonzero slopes, every ordered pair of distinct nonzero selectors, every reset and every deck coordinate. One supplied-chart witness proves a limit even if additional chart labels are disclosed. This is a fixed two-sequence stress menu and concerns finite synthetic pairs.

The constructive collision checks were sealed at 2026-12-03T19:09:40Z. SHA-256 `51c5d92543f7e87a304f3399add6a3a4deff2117d61de16ab5312c32c2d4cf2d` for `commuting.py` and `ec2a55b36f41d56e8b00df2cb5971ee22dbc4f185da4e24a0510c09afde5e154` for `reset_compensation.py`.

### Follow-up 7 — Price two hypothetical trusted action IDs

Fixed 2026-12-03T19:11:53Z after finding leading-swap alternatives. On the exposed main cohort, independently supply two true right action IDs and require that both the presentation and repaired sequence agree at those sites. Evaluate every one of the 190 position pairs at (20,20), (20,26), (20,32) and (32,32) using the already exhaustive radius-five support. Compare the leading and trailing pairs with the full menu of anchor placements. A plant has unique repair for all zero-to-two-error presentations when every anchor-compatible wrong sequence is at distance at least five. It excludes all three-error presentations when every such sequence is at distance at least six. Verify both claims by direct enumeration of F5 presentations for all ten pairs of trusted sites and three right cutoffs. Also find the minimum number of trusted positions that blocks every wrong sequence within four edits across all 16 plants under each disclosure. This retrospective diagnostic prices the extra information and does not change the main qualification.

The trusted-position audit was sealed at 2026-12-03T19:12:57Z with SHA-256 `349d42787b040447599a0dcc1d33b02d75a4872ab82ba81f5a6f9512dbfbf5fa`. Before the complete-left run, the driver was changed to reuse the existing (20,32) forward support and independently check it in algebra while solving the three stronger disclosures. The final `full_disclosure.py` SHA-256 at 2026-12-03T19:13:24Z was `eaa154987a5826e8aaa9dcf99362b270d421f9290f919b40d7581f186f5662b9`.

### Follow-up 8 — Prospectively test which trusted pair helps

Fixed 2026-12-03T19:14:55Z after the retrospective trusted-position test. Draw 16 fresh nonoverlapping action pairs per language from the same runes, excluding main, allocation and commuting-control excerpts. Use independent `W153/trusted/{EN|FI}/source`, `W153/trusted/{EN|FI}/{0..15}/{key|one|two|three}` seeds and the original ordinary key law. Use clean, one-, two- and three-error arms, with damage sites drawn uniformly over positions 2–17 so both the leading and trailing pairs are genuinely trusted in the same paired presentation. At left 20 and right 26, filter the same whole radius-two menu by agreement at the leading pair (0,1), trailing pair (18,19), or no trusted pair. Each trusted menu has 1,432 candidates. Require all true sequences retained in the first three arms, at least 24 of 32 correct unique in each, at least 24 of 32 three-error exclusions and zero wrong unique across all arms. To claim a leading-pair benefit, also require at least six more clean unique cases than the trailing-pair control. The original qualification stays fixed.

Seal both filtered menus and the unanchored menu before grading. Compare every unanchored status with independent W133 algebra, which also certifies each deterministic subset, and physically replay every retained sequence. The paired damage distribution conditions on the four outer IDs being correct. The result will characterize the added trusted input under that distribution. Use only remaining CPU from the original combined cap.

Trusted-pair run code sealed at 2026-12-03T19:16:17Z with SHA-256 `33fd4f962f0acfa60ca7c254ac321bae6ce06dc67e72d95ff667342a8ec75e4a` for `trusted.py`.

### Follow-up 9 — Isolate which supplied key component breaks the remaining ties

Fixed 2026-12-03T19:19:58Z after the independent radius-five census showed one gauge-fixed selector/reset/partial-chart model per survivor at 20/26 and 20/32. On those sealed main-cohort menus, and the 32/32 subset, supply each of three planted facts in the same gauge: the four selectors, the relative right reset displacement from the left, and the full chart. Compare all eight subsets of these supplies. A survivor is compatible exactly when its unique fitted model satisfies each supplied fact. For any supplied chart, compare all of the fitted partial bindings. Independently re-enumerate the fitted model in W133 algebra and physically replay it in each window before assigning a branch to a subset. Report the counts of plants robust to all zero-to-two-error centers and to all three-error controls. This is an exposed-cohort information audit. The supplies change the tested assumptions without changing W153's frozen grade.

Key-supply audit code sealed at 2026-12-03T19:20:47Z with SHA-256 `b27e137f99daefd8ba9173e5dddf8bc1590561d38e0df2945b3153238a58cc58` for `key_supplies.py`.

## What was run

The exact solver fixes the first two distinct chronological glyphs to coordinates zero and one, which preserves the allowed coordinate translations and scalings. Each emitted coordinate is linear in four selectors and its window's reset offset. Repeated names give equalities. Distinct names and selectors give inequalities, and any injective partial chart extends to a full chart. For each survivor, the solver checks possible counterexamples before naming a held-out position. It then intersects the forecasts across all surviving sequences.

The independent route sets the second action's selector equal to the first action's slope in that gauge. It can then enumerate up to `81 × 80 × 79 = 511,920` remaining F83 selector vectors. It binds the left window by composing the physical forward position maps, tries each right reset and walks the right sequence, undoing chart bindings when it backtracks. It prunes only on a binding conflict. Position-by-position deck placement provides a separate replay of saved certificates.

Reproduce from the repository root with Python 3.9.6 and Apple Clang 21. For a fresh reproduction, the joint-census build omits the two local-only output lines from the W133 driver. The `trial` command seals and audits in one invocation. The original run resumed that audit with `audit --prior-audit-seconds 330` using its existing seal.

```sh
mkdir -p generated/work_W153 results/work/W153
printf '*\n' > generated/work_W153/.gitignore
sed '/census(left, nullptr/d; /census(right, nullptr/d' scripts/work/W133/physical_census.cpp > generated/work_W153/physical_census_joint.cpp
TMPDIR="$PWD/generated/work_W153" clang++ -std=c++17 -O3 -Wall -Wextra -pedantic generated/work_W153/physical_census_joint.cpp -o generated/work_W153/physical_census
TMPDIR="$PWD/generated/work_W153" clang++ -std=c++17 -O3 -Wall -Wextra -pedantic scripts/work/W153/forward_search.cpp -o generated/work_W153/forward_search
python3 -B scripts/work/W153/screen.py generate
python3 -B scripts/work/W153/screen.py trial
python3 -B scripts/work/W153/sensitivity.py recount
python3 -B scripts/work/W153/screen.py grade
python3 -B scripts/work/W153/sensitivity.py stress --anchor
python3 -B scripts/work/W153/allocation.py generate
python3 -B scripts/work/W153/allocation.py trial
python3 -B scripts/work/W153/allocation.py grade
python3 -B scripts/work/W153/full_disclosure.py
python3 -B scripts/work/W153/partial.py main
python3 -B scripts/work/W153/partial.py fresh
python3 -B scripts/work/W153/commuting.py
python3 -B scripts/work/W153/reset_compensation.py
python3 -B scripts/work/W153/anchor_controls.py
python3 -B scripts/work/W153/trusted.py generate
python3 -B scripts/work/W153/trusted.py trial
python3 -B scripts/work/W153/trusted.py grade
python3 -B scripts/work/W153/key_supplies.py
```

## Results

### Main six-extra test

| Right glyphs | Clean unique / 16 | One-error unique / 16 | Two-error unique / 16 | Three-error excluded / 16 | Wrong unique |
|---:|---:|---:|---:|---:|---:|
| 20 | 3 | 8 | 11 | 15 | 1 |
| 26 | 8 | 15 | 15 | 16 | 0 |

All 16 true sequences survived in each of the three positive arms at both disclosures. The main rule failed because the clean arm needed 12 unique sequences. Its eight ambiguous clean menus retained two to five sequences each. Each of the one- and two-error arms had one ambiguous menu with two survivors. The wrong baseline singleton, EN3's three-error packet, forecast glyphs 41 and 72 at positions 26 and 27. The true glyphs were 15 and 65. At 26 disclosures that candidate was excluded. [Main receipt, including every unanimous named cell](../../results/work/W153/screen.json)

At 26 the clean, one-error and two-error arms made 35, 37 and 38 named glyph forecasts, respectively, and all 110 were correct. The counts at positions 26–31 were 17, 24, 15, 24, 13 and 17. These comprise 110 of the 114 positive-arm cells that the disclosed glyph names could identify with a supplied key. At 20 the positive arms made 61 correct forecasts out of a ceiling of 105. The partial action consensus at 26 correctly repairs 16 of 16 one-error sites and 31 of 32 two-error sites. At 20 it repairs 13 of 16 and 24 of 32, respectively. All positive-arm forced action IDs agreed with the generating strings. [Partial-repair receipt](../../results/work/W153/partial_main.json)

Main solving used 121.981 CPU seconds and 122.884 wall seconds. The resumed W133 census and replay used 471.163 CPU seconds and 534.033 wall seconds. The census agreed on 13,568 F5 branches and 1,086 F83 branches, including the 768 prespecified pruned branches and all 318 F83 survivors across both disclosures. Physical replay checked 20,352 synthetic emissions. The separate forward search agreed on all 226,688 F83 and 13,568 F5 statuses, all saved survivor forecasts over positions 26–31 in F83 and their F5 counterparts (positions 7–9), and all sampled census model counts. It used 164.837 CPU seconds and 187.130 wall seconds. [Whole-menu replay receipt](../../results/work/W153/recount.json)

### All allowed error placements

| Right glyphs | Plants uniquely repairable for every 0–2-error center / 16 | Correct unique one-error centers / 960 | Correct unique two-error centers / 27,360 | Excluded three-error centers / 492,480 | Wrong unique three-error centers |
|---:|---:|---:|---:|---:|---:|
| 20 | 2 | 419 | 21,112 | 425,131 | 42,466 |
| 24 | 8 | 820 | 25,283 | 484,206 | 6,677 |
| 26 | 8 | 825 | 25,420 | 485,227 | 6,072 |
| 32 | 9 | 900 | 26,021 | 489,181 | 2,837 |

At 26 glyphs, the exhaustive two-error success count was 25,420 of 27,360, or 92.91%, conditional on these 16 plants. All 16 sampled three-error packets were excluded, yet some other three-error centers admitted a unique incorrect sequence. Only seven plants excluded every three-error center at 26. The exact counts reuse the same 16 sources and keys across error centers.

A wrong feasible crib at distance at most four from the truth shares a radius-two menu with it under at least one permitted presentation. Conversely, if every wrong crib is five or more edits away, the truth is the sole feasible candidate for any presentation with at most two errors. The search compared the 6,016 tiny error centers with direct menu construction and physically replayed 4,475 deepest certificates across F5 and F83. The resumed search and audit used 124.425 CPU seconds and 134.362 wall seconds. [Complete sensitivity receipt](../../results/work/W153/sensitivity.json)

### Fresh disclosure allocations and nearest-feasible selection

All 32 generating sequences survived in each positive arm at every allocation. The whole-menu rule missed the clean threshold everywhere. Of the four equal-cost allocations, putting all six extra glyphs on the right gave the most whole-menu unique recoveries in each positive arm.

| Left/right glyphs | Whole-menu clean / 32 | Whole-menu one-error / 32 | Whole-menu two-error / 32 | Three-error excluded / 32 | Whole-menu wrong unique | Nearest clean/one/two | Nearest wrong |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| 20/20 | 5 | 12 | 20 | 26 | 2 | 32/28/20 | 7 |
| 20/26 | 16 | 27 | 28 | 31 | 0 | 32/30/28 | 0 |
| 22/24 | 13 | 25 | 27 | 31 | 0 | 32/30/27 | 0 |
| 24/22 | 10 | 21 | 23 | 30 | 1 | 32/30/23 | 2 |
| 26/20 | 7 | 14 | 21 | 29 | 2 | 32/29/21 | 7 |
| 26/26 | 18 | 28 | 28 | 31 | 0 | 32/31/28 | 0 |

Nearest-feasible selection met its separately fixed thresholds at 20/26, 22/24 and 26/26. The table counts errors over the four action-noise arms. Both 20/26 and 22/24 also excluded all 31 available shared-name swap controls, which replayed under separate local charts. The first 20 right glyphs excluded 30 of those 31 with left 20. The fresh 20/26 menus certified 60 of 64 deliberately damaged two-error IDs and all positive-arm forced IDs were correct. The 159 presentations used six allocations, 284,404 algebra checks and 1,452 physical certificate replays in 354.835 CPU seconds and 373.004 wall seconds. [Allocation receipt](../../results/work/W153/allocation.json) · [Fresh partial-repair receipt](../../results/work/W153/partial_fresh.json)

### Complete disclosures and exact swap certificates

With all 32 right glyphs, increasing the left cutoff from 20 to 24, 28 and 32 reduced the total number of wrong radius-five alternatives from 22 to 20, 18 and 17. Seven plants still admitted a wrong sequence within four edits at both ends of that range. Fourteen of the 17 final alternatives were within four edits, so a valid error placement can put one of them in the same repair menu as the truth. EN1 and FI0 each had an explicit alternative chart using the original slopes, selectors and both reset coordinates. The former changed two emitted coordinates before returning to the same physical position map. The latter was a commuting swap at positions 3 and 4 and changed only the first of those coordinates. [Complete-disclosure receipt](../../results/work/W153/full_disclosure.json)

In the conditioned commuting cohort, changing the chart while keeping selectors and resets admitted 17 of 64 swaps at (20,26) and 10 of 64 at (32,32). The corresponding planted-key chart counts were zero for all 64 noncommuting controls at both cutoffs. The exact search with unknown selectors and resets still admitted 17 and 10 noncommuting swaps at those cutoffs, with only 6 and 2 of those positives shared with the commuting cohort. The fixed-point criterion agreed with all 1,272 finite F5/F7 action-pair comparisons. [Commuting-action receipt](../../results/work/W153/commuting.json)

The leading-swap formula explained all six feasible first-pair swaps on the fully disclosed main pairs. The alternative key keeps the original selector book and changes the right reset and chart. In the independent ordinary-key companion, 11 of the 56 pairs with unequal initial actions admitted a compensated leading swap, including two with the original chart. All 52 legal equal-first-coordinate controls re-encrypted identically with the original chart. Four proposed controls had an unavailable replacement selector. The reset formula passed 57,720 finite coordinate checks. For a full certificate, EN00 exchanges IDs 3 and 0, with slopes 22 and 29 and selectors 4 and 66. Both right resets, 50 and 71, give the same entire right trace under the corresponding sequence and the same chart. Presenting the swapped sequence would make it the unique distance-zero choice even though the generating sequence is two edits away. [Reset compensation and full certificates](../../results/work/W153/reset_compensation.json)

### Retrospective trusted positions

At 20/26, trusting the first two right action IDs raised all-center robustness from 8 to 12 plants, while trusting the final two left it at 8. Of the 190 tested pairs, 20 reached 12 robust plants and 150 stayed at 8. With complete windows the leading pair gave 14 robust plants, the trailing pair gave 9, and the best two position pairs gave 15. The exposed cohort required at least seven trusted positions to cover every radius-four alternative at 20/26 or four at 32/32. The F5 comparison passed all 480 pair-by-cutoff checks against direct error centers. [Trusted-position menu receipt](../../results/work/W153/anchor_controls.json)

### Prospective trusted opening versus trusted trailing IDs

| Trusted positions | Clean unique / 32 | One-error unique / 32 | Two-error unique / 32 | Three-error excluded / 32 | Wrong unique |
|---|---:|---:|---:|---:|---:|
| None | 22 | 32 | 32 | 31 | 0 |
| First two | 29 | 32 | 32 | 31 | 0 |
| Last two editable IDs | 22 | 32 | 32 | 32 | 0 |

All true sequences survived. The leading trusted pair met the separately fixed thresholds and gained seven unique clean cases over the trailing control, with seven paired wins and zero losses. The result uses matched damage at positions 2–17 and two correct supplied IDs. The independent audit matched 226,688 algebraic branch tests and replayed 116 physical witnesses in 166.754 CPU seconds and 173.193 wall seconds. [Prospective trusted-pair receipt](../../results/work/W153/trusted.json)

### Which key facts remove the surviving variants

The two exact routes agreed on all 199 gauge-fixed model replays across the three cutoffs. The generating selector vector was already forced for every surviving sequence, including the wrong ones. At 20/26, supplying the true relative reset reduced the number of wrong radius-five alternatives from 112 to 12 and raised all-center two-error robustness from 8 to 13 of 16. With both windows complete, that same supply reduced 17 wrong alternatives to two and raised robustness from 9 to 14 of 16. A supplied full chart removed every wrong alternative in this main cohort. The separate equal-first-coordinate plants demonstrate leading swaps even with a supplied chart. [Key-supply receipt](../../results/work/W153/key_supplies.json)

## Limits

The reported counts condition on four-action projections of Kalevala windows, distinct supplied slopes, independent reset offsets, a common chart, and correct action IDs outside the editable portion of the right crib. The qualified nearest selector is a finite result under the fresh corruption law. The trusted-pair result adds two correct IDs and a paired damage law that leaves both edge pairs intact. The exhaustive center counts describe the planted keys in this item.

This Tier 1 item used synthetic F83 and F5 inputs throughout. Eye applicability and unknown-key recovery remain unknown. The independent audits completed every required menu. The combined charged solve-and-audit budget was 2,119.195 CPU seconds, including the two conservative interruption charges totaling 700 seconds. The 12 compact receipts total 749,690 bytes, with a largest file of 236,548 bytes. Final checks verified the sealed artifact hashes, the frozen thresholds and all 288 distinct source-window intervals.

The item ends with the original component threshold resolved, an exhaustive error-placement profile, certified ambiguity mechanisms, and prospective checks of the two repair variants. Extending the claim now requires a new information assumption or corruption law.

## Next

- Test a supplied relative reset displacement on fresh packets with no trusted action IDs and a matched wrong-displacement control. Compare it with the original whole-menu rule and report the surviving internal commuting swaps. About 60–80 minutes.

WORK_SUMMARY id=W153 verdict=UNCLEAR readable=no gate=none eye_data=no minutes=48
