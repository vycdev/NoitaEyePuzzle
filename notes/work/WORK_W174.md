# W174 — Test whether relative resets resolve noisy affine cribs (Codex worker, GPT-6.2 Sol, 2026-12-03T20:56:08Z–2026-12-03T21:38:39Z UTC)

## Result

At 20 left and 26 right glyphs, the correct reset displacement raised unique two-error repairs from 31/32 to 32/32, short of the required eight-case gain.
It removed 27 of 30 wrong clean alternatives and raised clean uniqueness from 17/32 to 31/32.
Across every allowed error placement, the exact hint made 27/32 plants always repairable, up from 15/32 without the hint.
A fresh zero-overlap cohort met the three-glyph replacement rule. Two certified alternatives still reproduce both full windows at the same displacement.
Applicability to the Eye Messages remains unknown.

## Test as fixed before running

Fixed 2026-12-03T20:57:31Z before generating any W174 inputs. The ledger contains I2142-1's common-chart proposal. W133 Follow-up 8 prospectively tested radius-one repair with six extra right glyphs. W153 tested radius two and audited true reset displacement retrospectively on its exposed cohort. At 20 left and 26 right glyphs that audit reduced wrong radius-five neighbors from 112 to 12 and increased all-center two-error robustness from 8 to 13 of 16. W153 also demonstrated a compensated leading swap and an internal commutation with fixed resets. The new comparison supplies the relative reset prospectively on disjoint runes, pairs it with an incorrect value, and trusts no action IDs in the editable right prefix. [Idea ledger](../IDEAS.md#L44802) · [W133](WORK_W133.md) · [W153](WORK_W153.md#which-key-facts-remove-the-surviving-variants) · [Research map](../../data/research-map.json)

- Use the W153 F83 affine deck model. For each plant draw a uniform 83-slot chart, four distinct uniform nonzero slopes, four distinct uniform nonzero selectors, and two independent uniform reset coordinates, in that order. Both reset multipliers are 1. An action moves a card at slot `x` to `a[j]*(x-r[j])` and emits the new top. Use the existing pinned English and Finnish Kalevala editions, W153 heading and alphabet conventions, and only runes XLI–XLIX. Draw 32 nonoverlapping normalized 32-action windows per edition with W133's successive uniform draw, pair in draw order, and keep every pair. Use Python `random.Random` seeded by the big-endian integer SHA-256 of slash-delimited strings `W174/{EN|FI}/source`, `W174/{EN|FI}/{0..15}/key` and `W174/{EN|FI}/{0..15}/{two|three}`.
- Supply the four slopes, the full 32-action left word, the reported 32-action right word, and 20 left and 26 right glyphs. Use paired clean, two-error and three-error arms. Draw error sites uniformly without replacement from right positions 0–19 and choose each replacement uniformly among the other three IDs. All 20 positions are editable in every arm. Three errors place truth outside the radius-two menu. The comparison supplies no relative reset, the true relative reset, or the true relative reset plus one modulo 83. In the W153 gauge the first two left glyph coordinates are 0 and 1, so the supplied value is `(right_reset-left_reset)/(coord(left_glyph_1)-coord(left_glyph_0))` in the relevant field. These settings are evaluated independently for each packet.
- Enumerate the no-edit branch, 60 single edits and 1,710 double edits in each presentation, giving 1,771 words, 170,016 distinct full-size packet/word tests and 510,048 setting-specific membership tests. Use W133 exact equations and enumerate their legal gauge-fixed solutions. A word survives displacement filtering when at least one of its models does. A unique repair has one feasible word anywhere in the menu. Report a right glyph at positions 26–31 only when it has the same name across every legal completion of every feasible word. Absence of models produces no forecast. Seal all viable words, their model keys, and pooled forecasts by SHA-256 before opening evaluator answers.
- Whole-menu qualification requires all 32 true words in both the clean and two-error correct-offset arms, at least 24/32 exact unique two-error repairs, a net gain of at least eight correct unique two-error repairs over unknown offset, zero wrong unique clean or two-error repairs at the true offset, and at most two wrong unique two-error repairs at +1. Report the two languages and all control arms separately and give gains and losses on paired packets. A complete qualifying result is TOOL. A complete mixed result with a useful gain that misses a threshold is UNCLEAR. A complete result with no paired gain and no qualifying component is NOTHING. A required cap or unresolved disagreement is UNKNOWN for qualification. This is a supplied-component test, with no owner recovery-gate credit. Both Eye files stay closed.
- The independent control uses 16 F5 cases using `W174/F5/{0..15}/{actions|key|two|three}`, 10-action words, five editable positions, five left and seven right glyphs, four distinct nonzero selectors and slopes drawn with replacement. Compare the entire Cartesian-product radius-two menu, legal models, and forecast consensus using literal card motion with exhaustive selector and reset enumeration. Also run a forward position-map search independently across every full-size main menu and compare legal model keys, including wrong offsets where they survive. Materialize a legal chart for each finalist and replay both decks. For each surviving word that differs from truth by one unequal adjacent swap, replay every saved model and report the first two positions separately from internal swaps. Count compositions that commute under the planted selectors using the forward destinations of 0 and 1, and verify any purported fixed-key chart transport by matching the full joint partition and physically replaying its chart. The paired three-error arm and the shifted-reset arm are distinct controls.
- Aggregate CPU cap is 2,400 seconds across W174 solve, audit and follow-ups, with at most two CPU-heavy processes at once. Allowed new writes are this note and `scripts/work/W174/`, `results/work/W174/` and `generated/work_W174/`. The solver and independent auditor consume only public packets. The evaluator opens the separate answers file after seal verification. This is procedural separation.

Implementation fixed at 2026-12-03T21:01:02Z. SHA-256 `b855e420edf5ee80fe572d80229c9ef4c9b235a1372ae322541de716d7679c8b` for `reset_screen.py`, `57cd8d02ae54a2b7864e33e3f602c043e10763d3a5a711eee49b2bf4f9135214` for `forward.cpp`, `b9b83589d6ce69263d6daad451e4032f70193f0cac44a73c254f123d341fd721` for W153 `screen.py`, `ec2a55b36f41d56e8b00df2cb5971ee22dbc4f185da4e24a0510c09afde5e154` for W153 `reset_compensation.py`, and `e860d89f5539837044bceaa00181bcb37e11166f1dacb8a614751e9f670a746f` for W133 `exact.py`.

### Follow-up 1 — Measure the cost of reset uncertainty and calibration

Fixed 2026-12-03T21:02:16Z while the main solve was still running. Project the sealed model support onto each of the 83 offset values, including all 82 incorrect point hints per presentation. Report wrong unique repairs, empty menus, and true words compatible with an incorrect offset, per distance and language. Also use centered allowable-offset bands of circular radius 1, 2 and 4, with centers at the true offset and at true ±1. These bands always contain the generating offset. Compare correct uniqueness, retained alternatives and six-glyph consensus to the exact and no-offset arms. Count cases where the extra allowance reverses a correct unique call. Recompute all point decisions by an independent inversion of the word-to-offset support and compare the true and +1 entries to the main seal. This is a finite sensitivity analysis with 83 points and nine interval settings per presentation.

Test whether a nonzero reset displacement supplied in raw deck units can constrain repair before the chart scale has been calibrated. Predict that a raw value only distinguishes zero from nonzero gauge-normalized displacement. An affine coordinate map sends `chart[g]` and the two reset coordinates to `u*x+v` and multiplies each selector by `u`, for nonzero `u`. It preserves all emitted labels and maps the reset difference to `u*d`. Compare those projected repair menus on the same sealed F83 inputs. For every model class that admits the planted raw displacement, construct its scaled full chart and physically replay both decks at that raw value with a nonzero translation. Independently enumerate the unnormalized selector/reset models for all 48 F5 presentations and check the claim and the multiplicities of all 106 words under each of the five raw hints. Derive and verify the sufficient calibration supplied by measuring the selector for the second left action in the same units as the reset displacement. No change to the original qualification rule.

### Follow-up 2 — Exhaust every allowed corruption and measure the disclosure ceiling

Fixed 2026-12-03T21:02:16Z while the main solve was still running. On the main plants after the main grade, expand the search from the uncorrupted right word to every feasible word at radius at most five in positions 0–19. The triangle inequality covers every radius-two repair menu centered within three edits of the truth. Use the existing W153 anchored forward engine with the entire right trace and left cuts of 20 and 32. Report the independently supplied true displacement, the +1 control and the no-offset comparator at every right disclosure from 20 through 32. Compare every forward survivor's model count at every cutoff to W133 algebra at the minimum cutoff, computing each model's last compatible disclosure and replaying both decks there. Compare all sampled main cases at 20/26 against the seal. Run the F5 counterpart at left 5 and 10 (right cutoffs 5–10), with a direct recomputation across every center as a check on packed distance counting.

For each zero-, one-, two- and three-error center, record exact unique correct, wrong unique, empty and ambiguous menus. Count a plant as robust to all allowed errors only when every center of distance zero through two returns the true unique word. The robustness definition uses only the clean, one-error and two-error centers. Report three-error exclusions and false unique calls independently. At full disclosure, characterize all survivors at distance at most four under the true offset. Replay their fixed-selector coordinate transports and count internal commutations and other two-action or longer aliases. The finite disclosure result diagnoses whether the failures arise from particular sampled errors, residual equivalence, or a shortage of observed labels. These samples are exposed diagnostics, and the original thresholds stay fixed.

### Follow-up 3 — Test reset-top glyphs as a calibration-free component

Fixed 2026-12-03T21:06:08Z before generating any companion packet. Draw 16 fresh nonoverlapping pairs from each language, excluding the main W174 windows while retaining XLI–XLIX. Use successive uniform windows with `W174/probe/{EN|FI}/source`, and the ordinary key and corruption draws with an additional `probe` seed prefix. Keep the same slopes, disclosures, three corruption arms and 1,771-word menu. Compare unknown and correct normalized displacement with the following supplies. They are additional synthetic inputs.

- Two observed glyph IDs at the tops of the left and right reset decks immediately before their first actions. Bind these names to the model's respective reset coordinates in the same injective chart. A matched wrong-probe control keeps the left name and reads the right name at the neighboring physical slot +1. It is always a different glyph. The input supplies only the two IDs.
- The true normalized displacement plus the correct reset-top probes. Also include an imprecise normalized displacement: choose a center one unit above or below the true value with equal probability under `W174/probe/{EN|FI}/{0..15}/jitter` and supply the band of modular radius one around that center. The true value is always included.
- For both positive arms require true-word retention and zero wrong unique repairs with the correct probes. For the two-error arm require at least 24/32 correct unique repairs, at least four more than the no-hint arm, and at most two wrong unique repairs with the wrong probes. Report all paired arms and forecast coverage, including the imprecise displacement and the combined supply. Seal all menus and forecasts before reveal. Compare the unconstrained census with the independent forward engine, compare probe compatibility via exact coordinate forms and separately via literal deck motion, and replay every legal probe binding under a completed full chart. This tests whether two *independently observed* reset-top glyphs can help without a chart scale. No assumption is made that such observations exist for the Eye Messages.

Follow-up 1 implementation fixed at 2026-12-03T21:03:33Z, SHA-256 `ab9ab78f1e42cdf2d8a6794269354b4009a45cf4f0fa4b9f587cc400d574e3f2` for `calibration.py`. Follow-up 2 implementation fixed at 2026-12-03T21:04:52Z, SHA-256 `e6e12504d62bd255b57348cddf255ae5142ef29f42018fcdc3766ee505e7d919` for `robustness.py` and `997886cfb5b9506189499d62f8d8ae05aa52aaca902306f1e3758466236b12aa` for W153 `forward_search.cpp`. Follow-up 3 implementation fixed at 2026-12-03T21:07:26Z, SHA-256 `4eee37abd548eb634ae4276588dba3db48bd60a4c03d17bf86dd092d04832a7f` for `probe.py`.

### Follow-up 4 — Test whether an accurate reset measurement can replace six glyphs

Fixed 2026-12-03T21:09:38Z after the main grade and before the fresh probe cohort was generated or the exhaustive disclosure curves were examined. The main 20/26 baseline succeeds 31/32, leaving only one possible gain. On the same fresh companion plants, also solve with 20 right glyphs. Compare no hint, the correct chart-normalized displacement and the +1 point control with the full 26-glyph no-hint comparator. Keep the 20 left glyphs and all action and corruption settings. Forecast positions 20–25 and 26–31 separately. Seal the short and long outputs together before reveal. Reuse an independent forward pass through all 26 observations to audit the 20-glyph model census and both six-glyph forecast blocks.

Call the reset measurement a substitute for the six extra right glyphs on this sample only if the true 20/20 arm retains all planted clean and two-error words, makes no wrong unique clean or two-error call, makes at least 24/32 correct unique two-error repairs, gains at least eight over 20/20 without a hint, matches or exceeds 20/26 without a hint, and the short +1 control makes at most two wrong unique two-error calls. Report all three-error controls separately.

Follow-ups 3 and 4 share the companion packets and seal. The combined implementation was fixed at 2026-12-03T21:10:39Z before fresh generation, SHA-256 `d2fef3a2ff0b5d725dcbffecb3db4f8a773ce5d042be9890391f3dcaab173a71` for `probe.py`.

### Follow-up 5 — Account for leading and nonadjacent aliases by their forward maps

Fixed 2026-12-03T21:11:05Z after grading the main +1 example, before computing the alias classification. W153's compensation formula treats a leading two-action swap. Generalize it to any altered prefix ending at the last changed action. Let its forward map from unshifted positions be `A*x+B`, with the alternative `A'*x+B'`. A change of right reset cannot align the two maps when their slopes differ. With equal slopes the unique aligning reset change is `(B'-B)/A`. Matching maps force the same emitted coordinates from the last changed action onward. The candidate then has a legal chart with the planted selectors and compensated reset exactly when the two disclosed coordinate traces have the same joint equality partition. Compare against a literal per-card computation, and verify any chart transport with full named deck replay.

Exhaust the 56,672 clean-centered F83 candidate slots at 20/26, including the 32 true words. Record slopes that agree, compensated chart transports, and which transmissions remain legal at the unchanged right reset. Independently validate the formula in F5 and F7 by literal composition over all words of lengths two through four, all radius-two alternatives, all phase shifts and all slots on eight deterministic books per field, using `W174/map/{q}/{0..7}/book`. Then classify the known-offset and free-offset alternatives in the already fixed radius-five census at (20,26) and (32,32) by whether they preserve the planted selectors and match the forward map at the last changed action. A full-size counterexample under two equal offsets must carry an independently replayed full chart and both right action words. Report finite counts only.

Follow-up 5 implementation was fixed at 2026-12-03T21:12:17Z, SHA-256 `12510ca779a655822fc6a5ef1e4d58abbc3057a4b1169044f25e0c91846e0d96` for `map_aliases.py`.

### Follow-up 6 — Test shorter disclosures without shared glyph names

Fixed 2026-12-03T21:15:10Z after the exhaustive main-cohort curves. At 20/23, the exact hint gave 53,365 correct unique two-error centers on the main plants, versus 51,540 with no hint at 20/26. Test that three-glyph trade on 8 new nonoverlapping verse pairs per language, excluding main and probe windows. Also test whether the displacement helps with no shared names at all. For each source pair draw ordinary charts, slopes, selectors and left resets using `W174/overlap/{EN|FI}/{0..7}/{0..63}/key`. Compute the 20 left and 26 right coordinate sets at every right reset by literal card replay. Take the first draw with at least one eligible right reset in each arm. Select one uniformly in the zero-shared arm and one uniformly in an arm with four to seven shared names, using `W174/overlap/{EN|FI}/{0..7}/{0..63}/{none|shared}`. Exclude the equal-reset value in both arms. Record unavailable pairs without replacement if all 64 draws fail. Share action words, chart, slopes, selectors, left reset and clean/two/three error centers across the paired reset arms. Use independent damage seeds `W174/overlap/{EN|FI}/{0..7}/{two|three}` and the main corruption law.

At left 20 and right 23 or 26, use the same radius-two menu and correct, no-hint and +1 settings. Seal viable words and withheld forecasts before reveal. Compare the 23-glyph true-hint arm with both the 23-glyph no-hint arm and the 26-glyph no-hint arm in each overlap condition. For a finite replacement result require all correct words to survive in the clean and two-error arms, no wrong unique clean or two-error call at the true offset, at least 12/16 correct unique two-error repairs, a gain of at least four over the short no-hint arm, at least as many repairs as the long no-hint arm, and at most one wrong unique two-error call in the short +1 control. An unavailable source pair prevents qualification for the declared cohort. Report the two overlap conditions separately.

Independently replay every survivor using the anchored W153 search. For every surviving word and selector book, compute offset support directly from the cross-window coordinate sets. For unequal names, a coincidence forbids the corresponding coordinate difference. For each shared glyph, its two coordinate positions give a required difference. With zero shared names the legal reset set is the complement of the coordinate difference set. With a single shared name its required difference is the only possible reset and may still fail an injectivity constraint. Verify all offset supports against the exact and forward censuses. This conditional stress cohort makes no claim about how common zero cross-window sharing is.

Follow-up 6 implementation fixed at 2026-12-03T21:17:12Z, SHA-256 `fba7404fba4dcaf77b7c22d6784b9da516823a42d7ee82006ab28235b639b04a` for `overlap.py`.

### Follow-up 7 — Challenge a wrong hint with a physically legal competing offset

Fixed 2026-12-03T21:20:22Z after the map audit, before generating stress packets. The main +1 control is usually empty, so add a point hint chosen from an independently constructed wrong key. Draw eight new nonoverlapping verse pairs per language, excluding all earlier W174 windows. Draw successive uniform left windows and successive uniform right windows whose first two IDs differ, using `W174/stress/{EN|FI}/source`. For each pair inspect the first 64 ordinary key draws from `W174/stress/{EN|FI}/{0..7}/{0..63}/key`. Swap the first two right IDs and use W153's compensation and chart transport. Keep the first key for which the altered word with its compensated offset and legal alternate chart re-encrypts both full windows. Require its offset difference in the chart gauge to be neither 0 nor +1. Keep no replacement if all 64 draws fail. This condition is checked by explicit card replay before solving either word.

In the two-error arm replace both leading IDs independently with a uniform ID drawn from the other two IDs, so the planted and competing words are both exactly two edits from the report. In the three-error arm keep those two changes and add one uniform edit at positions 2–19. Use `W174/stress/{EN|FI}/{0..7}/{two|three}` for damage. Use the same 20/26 disclosures, slopes and complete 1,771-word menu. Compare no hint, the generating offset, true +1, and the compensated offset. Supply the two point hints as numbers without giving the competing words to the solver. Seal outputs before opening the evaluator answers. Replay the whole menus independently and both full-chart witnesses literally. If all 16 cases are available, count separation on this conditioned test only if every correct word survives the correct hint, at least 12/16 correct unique repairs occur with the true hint without a wrong unique call, at least 12/16 unique competing repairs occur with the deliberately wrong hint, and the +1 control makes at most two wrong unique two-error calls. The three-error controls remain out-of-menu under both planted words. No population error rate follows from this challenge.

Follow-up 7 implementation fixed at 2026-12-03T21:21:40Z, SHA-256 `f7bcfcffb6faa7d58f0e943f4006778f5883600fedc7a269b19517e0d64a1362` for `matched_hint.py`. The first launch stopped on a same-name import from W133 before generating packets. At 2026-12-03T21:34:36Z the script was pinned to the exact W174 paths, SHA-256 `5239d04fbdfb5409a73841b75b3e44a21a1e4ad172be755a2a318a90f8a94c9f`. The inputs, menu and success rule stayed as fixed.

## What was run

The solver fixes chart coordinates 0 and 1 at the first two displayed left glyphs. It computes the emitted positions as linear forms in the four selectors and the two reset coordinates. Same glyphs impose equality, different glyphs impose injectivity, and the selectors must be nonzero and distinct. Each viable model determines the chart on observed names. Unused names can fill unused positions in any order. Forecasts are the names shared by all chart completions and viable words. The main independent search composes forward position maps, enumerates legal selector books and right resets, and prunes a branch at its first conflicting chart binding. Literal card placement supplies a separate replay of each finalist.

Run in this order with Python 3.9.6 and Apple Clang 21 in a fresh W174 generated directory. Each command consumes only named files in the repository and writes bulk files under `generated/work_W174/`.

```sh
mkdir -p generated/work_W174 results/work/W174
printf '*\n' > generated/work_W174/.gitignore
export TMPDIR="$PWD/generated/work_W174"
python3 -B scripts/work/W174/reset_screen.py
python3 -B scripts/work/W174/calibration.py
python3 -B scripts/work/W174/robustness.py
python3 -B scripts/work/W174/probe.py
python3 -B scripts/work/W174/map_aliases.py
python3 -B scripts/work/W174/overlap.py
python3 -B scripts/work/W174/matched_hint.py
```

## Results

### Fixed W174 comparison

| Reset hint | Clean unique correct / 32 | Two-error unique correct / 32 | Two-error generating words retained / 32 | Three-error empty / 32 | Wrong unique clean / two / three |
|---|---:|---:|---:|---:|---:|
| None | 17 | 31 | 32 | 32 | 0 / 0 / 0 |
| True | 31 | 32 | 32 | 32 | 0 / 0 / 0 |
| True + 1 | 0 | 0 | 0 | 32 | 1 / 0 / 0 |

W174 missed the required gain of eight two-error repairs, with one gain and zero losses. English gained one repair, from 15/16 to 16/16, and Finnish was 16/16 without either reset hint. Correct clean uniqueness rose from 9/16 to 15/16 in English and from 8/16 to 16/16 in Finnish. Of 30 wrong words in the no-offset clean menus, the correct offset removed 27. In the sampled two-error menus it removed the sole wrong alternative. English EN01 retained three wrong two-edit words in its clean menu at the true offset. Those alternatives were outside its sampled two-error menu.

The no-hint and true-hint arms made 87 and 89 correct unanimous glyph forecasts on clean cribs, and 92 each on two-error cribs, with zero wrong forecasts. The +1 control gave one wrong unique clean word in EN07. It swapped actions at positions 0 and 3, and named four held-out glyphs, three correctly. There were no forecasts on the three-error packets. Outputs were four-action IDs and synthetic glyph labels.

The no-offset F83 clean menus admitted 12 leading adjacent swaps and five internal adjacent swaps. The leading-compensation replay accounted for all 12 with the planted selectors and a changed right reset. None of the five internal adjacent pairs commuted under the planted selectors, and no adjacent swap remained in the correct-offset menus. The independent census matched every full-size and tiny word status and model key. It replayed 95 F83 finalists and 72 F5 finalists, using 95 and 74 model keys respectively. The main pipeline took 291.656 CPU seconds and 334.839 wall seconds. [Main receipt](../../results/work/W174/main.json)

### All incorrect offsets and raw calibration

Across the 2,624 incorrect point hints per corruption arm, the clean presentations produced 27 wrong unique calls, the two-error presentations produced one, and all three-error presentations were empty. The two-error call occurred at offset true minus 13. No generating word survived any incorrect point hint. On these sampled two-error presentations all nine uncertainty bands retained 32/32 exact unique repairs. In the clean arm they retained 27 to 30 unique repairs, versus 31 at the exact displacement. Each lost call became ambiguous.

Measuring a raw right-minus-left reset difference with unknown chart scale can constrain only whether it is zero. For any compatible normalized difference `d != 0` and any prescribed raw nonzero value `D`, scaling by `D/d` preserves emissions and gives the prescribed difference. Zero stays zero. Supplying the raw value left the F83 repair counts identical to the no-hint arm here. All 95 admissible full-size lifts re-encrypted. The independent F5 census matched 25,440 exact word-and-hint multiplicities. Measuring the selector for the second left action in the same units suffices to calibrate the displacement. The physical distance between the first two emitted left glyphs is that selector divided by the first action's slope. The measured selector and displacement recovered the supplied normalized value on all 96 main F83 presentations. This follow-up took 23.092 CPU seconds and 23.274 wall seconds. [Calibration receipt](../../results/work/W174/calibration.json)

### Every corruption center and the disclosure ceiling

| Left/right disclosure | All-center robust pairs, no hint / 32 | All-center robust pairs, true hint / 32 | Two-error correct unique centers, no hint | Two-error correct unique centers, true hint |
|---|---:|---:|---:|---:|
| 20/20 | 4 | 10 | 40,624 | 45,043 |
| 20/23 | 13 | 22 | 50,130 | 53,365 |
| 20/26 | 15 | 27 | 51,540 | 54,337 |
| 20/32 | 18 | 28 | 52,421 | 54,672 |
| 32/32 | 23 | 30 | 53,625 | 54,699 |

Each line uses 54,720 two-error centers across 32 plants, and the robustness column also covers every clean and one-error center. At 20/26, the exact hint improves the fraction of correct unique two-error centers from 94.19% to 99.30%. At the same disclosure, the +1 control is wrong-unique on 117 two-error centers. Of 984,960 three-error centers, 973,389 were empty without a hint and 982,633 with the true hint. The true hint still admitted 1,863 wrong unique calls in that outside-menu arm. These counts reuse the same 32 plants across all error centers.

Even with both 32-glyph windows and the correct shift, FI02 and FI06 admit physically valid alternatives three and four edits away, respectively. Their forward maps return to the planted map at the last edit with the same selectors and resets. Each has a second complete chart that re-encrypts both full windows. The alternatives involve three and four substitutions. Since their radius-two menus intersect those of the generating words, a correct reset can leave action repair ambiguous even at full disclosure.

The exhaustive search replayed 13,804 F83 and 220 F5 models, checked 177,268 F83 and 1,314 F5 word/cutoff counts, and matched all 144 main menus. It took 340.626 CPU seconds and 357.483 wall seconds. [Robustness receipt](../../results/work/W174/robustness.json)

### Fresh reset-top probes and the six-glyph trade

| Left/right disclosure and hint | Clean correct unique / 32 | Two-error correct unique / 32 | Three-error empty / 32 | Wrong unique clean / two / three |
|---|---:|---:|---:|---:|
| 20/26, no hint | 16 | 32 | 32 | 0 / 0 / 0 |
| 20/26, correct offset | 29 | 32 | 32 | 0 / 0 / 0 |
| 20/26, correct reset-top probes | 23 | 32 | 32 | 0 / 0 / 0 |
| 20/26, wrong right probe | 4 | 6 | 32 | 2 / 0 / 0 |
| 20/26, correct offset and probes | 29 | 32 | 32 | 0 / 0 / 0 |
| 20/26, jittered radius-one band | 28 | 32 | 32 | 0 / 0 / 0 |
| 20/20, no hint | 4 | 26 | 28 | 0 / 0 / 1 |
| 20/20, correct offset | 10 | 27 | 29 | 0 / 0 / 1 |

The reset-top probes retained all positive truths and recovered seven additional clean cribs. They gained zero two-error repairs and missed their four-repair criterion. The neighboring right probe left six true two-error words legal, because a different chart can assign that name to the right reset coordinate. The two clean wrong unique calls show why the probe itself needs independent verification. Combining the accurate probes with the correct offset added no unique repairs over offset alone. In the two-error arm it added one correct named forecast, making 81/81.

The accurate offset at 20/20 gained one two-error repair over no hint and finished five short of the 20/26 no-hint arm. It missed both the gain and replacement criteria. The +1 controls at both cuts were empty in every arm. At 20/20 the true displacement made 62 correct and zero wrong unanimous two-error forecasts in each six-glyph block. It still made one wrong unique three-error repair, with three wrong predictions across the two blocks. The combined companion study checked 340,032 packet/word combinations, independently replayed 317 short and 95 long model keys, and checked 190 probe/model bindings by literal deck motion. It took 228.911 CPU seconds and 235.891 wall seconds. [Companion receipt](../../results/work/W174/probes.json)

### Forward-map explanation

Among the 56,672 clean-centered candidate slots, 27 wrong words admit an exactly compensating reset and a legal chart using the generating selector book. These include all 12 leading adjacent swaps, nine leading nonadjacent swaps, five internal adjacent swaps and one internal nonadjacent swap. Every one requires a changed reset. The wrong +1 clean survivor in EN07 is among the leading nonadjacent cases. The three clean EN01 alternatives at the correct offset have different forward maps at the last edit. All three disappear with both complete windows.

At 20/26, all 188 wrong radius-five neighbors with no hint admit the generating normalized selector book. Of these, 122 return to the generating forward map after their last edit under a suitable reset. The exact hint leaves 53 wrong neighbors, including 12 whose forward maps already return at the unchanged reset. With both 32-glyph windows, all 17 remaining wrong neighbors without a hint return to the generating forward map after the last edit. FI02 and FI06 are the two survivors at the exact hint. Their certified charts and complete words are in the receipt. Literal movement in F5 and F7 independently checked 316,416 word pairs across 1,898,496 shifts. The follow-up took 7.837 CPU seconds and 7.958 wall seconds. [Forward-map receipt](../../results/work/W174/map_aliases.json)

### Fresh zero-overlap comparison and the three-glyph trade

| Shared glyphs at 20/26 | 20/23 no hint, unique two-error | 20/23 exact hint, unique two-error | 20/26 no hint, unique two-error | 20/26 exact hint, unique two-error |
|---|---:|---:|---:|---:|
| Zero, 16 pairs | 6 | 12 | 10 | 16 |
| Four to seven, 16 paired controls | 16 | 16 | 16 | 16 |

The zero-overlap arm met the predeclared three-glyph replacement rule. The paired sharing arm had no margin for the required gain. Across the zero-overlap two-error menus at 20/23, the exact hint cut the total number of feasible words from 500 to 27 and gave 40 correct unanimous glyph forecasts with zero wrong names. All generating words survived the true hint in both positive arms. The short +1 controls made no false unique two-error calls in either overlap arm.

With zero sharing at 20/23, the true hint emptied 13/16 three-error menus and made two wrong unique calls. The no-hint arm emptied 6/16 and made one wrong unique call. The wrong +1 hint made three false unique clean calls at that cut. At 20/26, one zero-overlap two-error crib was correctly repaired under +1 with a different fitted model. All three of that model's named glyph forecasts were wrong. Word recovery and validation of the supplied hint are distinct outcomes.

The independent check matched 8,615 model keys at 23 right glyphs and 3,116 at 26. The direct cross-name calculation matched all 3,923 and 1,606 surviving word-and-selector-book domains, respectively. If the windows share no names, legal right resets are the complement of all left-minus-right coordinate differences. Shared names instead prescribe a reset for a given book, and coincidences of unequal names can still invalidate it. This conditioned trial took 918.154 CPU seconds and 931.708 wall seconds. [Overlap receipt](../../results/work/W174/overlap.json)

### Wrong hint matched to a certified alternative

All 16 fresh challenge pairs had a legal alternate chart and reset after at most 13 key draws. Each alternative swapped the first two right actions and independently re-encrypted both complete windows. The two-error presentation was at distance two from both words.

| Hint | Unique true two-error repairs / 16 | Unique competing two-error repairs / 16 | Empty two-error menus / 16 |
|---|---:|---:|---:|
| None | 0 | 0 | 0 |
| Generating displacement | 16 | 0 | 0 |
| Generating displacement +1 | 0 | 0 | 16 |
| Certified alternative displacement | 0 | 16 | 0 |

The same separation held in the clean arm. All four settings excluded all 16 three-error presentations. The intentionally wrong hint made 38 correct unanimous withheld-glyph forecasts in the two-error arm, exactly as many as the correct hint. Both underlying words generate the same complete ciphertext, so the predictive agreement cannot identify which displacement was independently measured. The independent census replayed 92 finalist models across 85,008 packet/word combinations. This challenge took 152.283 CPU seconds and 155.073 wall seconds. [Matched-hint receipt](../../results/work/W174/matched_hint.json)

## Limits

These counts condition on four supplied slopes, unit reset multipliers, a common injective chart, and correct action IDs outside the first 20 right positions. The ordinary plants sample a four-action projection of the two Kalevala editions. The zero-overlap and matched-hint cohorts deliberately condition on chart and reset properties, and the exhaustive error-center counts reuse the main charts. Those results describe the tested cases. Unknown-key recovery and applicability to the Eye Messages remain unknown. Both Eye files stayed closed, and no owner recovery-gate trial ran.

The seven follow-ups covered every allowed error placement, full disclosure, raw and calibrated measurements, inexact hints, reset-top probes, sparse cross-window overlap and a physically matched false hint. The remaining dependency is evidence for an independently observed reset or chart-scale measurement. More draws under the same supplies would leave that question open, so this item concludes before the 60-minute target. The measured trials used 1,962.561 CPU seconds under the 2,400-second cap. The compact receipts record the seals, and the manifest names the ignored bulk artifacts and their hashes. [Artifact manifest](../../results/work/W174/manifest.json)

## Next

- If an independent reset observation becomes available, test its chart scale against the second-left-selector calibration and freeze a measurement error band before testing fresh paired cribs. About 60–80 minutes.

WORK_SUMMARY id=W174 verdict=UNCLEAR readable=no gate=none eye_data=no minutes=42
