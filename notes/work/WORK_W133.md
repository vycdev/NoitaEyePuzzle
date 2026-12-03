# W133 — Join action cribs across separately reset affine decks (Codex worker, GPT-6.2 Sol, 2026-12-03T16:19:28Z–2026-12-03T17:14:37Z UTC)

## Result

The exact common-chart join qualified on all 16 synthetic pairs. It made 156 correct named forecasts with zero errors, versus 19 from the separate windows.
All 16 mixed-selector pairs and all 16 label-alias pairs were legal locally and excluded jointly. The plants reached the ceiling for glyph names disclosed in either window.
In a separate stress test, 32 wrong one-action cribs each had a unique joint fit and made at least one wrong forecast. Six more right-window glyphs rejected all 32 and enabled exact repair in eight new one-error cases.
The join also qualified with an unknown relative reset multiplier and recovered held-out action IDs when given the continuation glyphs.
Both Eye data files stayed unopened. This qualifies a synthetic component. Eye applicability remains UNKNOWN.

## Test as fixed before running

Fixed 2026-12-03T16:21:14Z before drawing or solving any packet. The targeted ledger and map search found I2142-1 and related exact affine chart work. W108 joins visible-state trajectories with supplied slopes. Its proposed evolving-deck follow-up is the subject of W133. The prior affine-action GAK recovery supplies the chart or obtains it from a deliberately planted full-prime orbit. W133 joins arbitrary partial charts on two windows of an evolving physical deck, supplies the actions and slopes, and leaves the selectors and resets unknown. [Idea ledger](../IDEAS.md#L44802) · [Research map](../../data/research-map.json) · [W108](WORK_W108.md) · [Affine-action GAK](../AFFINE_GAK.md) · [I2142-1 audit](../check/CHECK_2142.md#ideas)

- Use the Crawford English and Lönnrot Finnish local Kalevala editions, SHA-256 `e98322160b0161120f0d0ceda251ca7f12a38915d33db6d9517734f4489d6017` and `23e57fdc123b738f49e31a68ceef2b74b77a83baa0359ffd820f682905283631`. Take NFC uppercase from runes XXI–XXX, skip headings and English titles, and project the zero-based rank modulo four in A–Z for English and A–Z Å Ä Ö for Finnish. Draw 16 within-rune windows of 32 letters per edition, sequentially uniformly from the remaining nonoverlapping starts, pair in draw order, and keep every pair. Use Python's `random.Random` with integer SHA-256 seeds of the slash-delimited strings `W133/base/{EN|FI}/source` and `W133/base/{EN|FI}/{0..7}/{key|mixed}`. For each key draw a shuffled 83-label chart, four distinct uniform nonzero slopes, four distinct uniform nonzero selectors, and two independent uniform reset coordinates, in that order. Both reset multipliers are 1. The plant is an arbitrary full chart with known action IDs for all 32 positions in each window and known slopes, with the first 20 emissions disclosed and the last 12 held out.
- Use the GAK action `B_j(x)=a_j*x-a_j*r_j` on current positions before reading their new top at zero. In initial coordinates the next emission is `v+u*r_j`, then update `u ← u/a_j`. For fixed slopes accumulate one linear form per emission in four selectors and the appropriate reset offset. Equality of disclosed glyph names is equality of these forms. Fix the first two distinct chronological disclosed names to coordinates 0 and 1, each window separately when solving alone. Use exact modular elimination and impose distinct coordinates for distinct glyphs plus distinct nonzero selectors. Every injective partial chart extends to a full chart. Report feasibility and enumerate equality counterexamples exactly over the reduced solution space. Name a held-out position only if a legal representative assigns it a training name and there is no legal counterexample to that equality. A cross-window prediction names a glyph absent from that window's disclosed prefix. Report separate and joint counts, including positions gained, and grade oracle ceilings with the true chart restricted to the locally disclosed or pooled names and with the full chart.
- Per plant use one mixed-selector control with the same chart, slopes, reset coordinates and action streams, replacing the right four selectors by a uniform legal vector outside the planted vector's scalar class. Use one alias control that swaps the last distinct shared right-prefix name, in right chronological first-appearance order, with the smallest label absent from both prefixes, throughout the right window and its local chart. Mark alias unavailable if the necessary names are absent. Separately test a wrong action crib by swapping the earliest adjacent unequal IDs within the right disclosed prefix while keeping the ciphertext and everything else fixed. Report local legality and the joint verdict for each control. These are one physical model, 16 plant pairs, 16 mixed pairs, at most 16 alias pairs and at most 16 wrong cribs. Apply a 60 CPU-second profiling timer per packet, including its local and joint solves. A cap is UNKNOWN and prevents qualification if it affects a required result.
- Before grading, run an independent exact F5 census on 32 deterministic `W133/tiny/{0..31}` cases with the same four legal selectors and length-eight streams. Cycle the prefix lengths from 2 through 5, use randomly drawn nonzero slopes with replacement, and cover plants, mixed, aliases and wrong cribs in equal blocks of eight. Compare full gauge-fixed partial witness sets and predictions for the joint model and each separate model against direct physical-coordinate enumeration. Independently materialize and apply the deck permutation to all positions for every full witness from the F83 solver, verifying every disclosed cell and all computed witness emissions. Generate public inputs and separate evaluator answers, give only the public packet to the solver, and seal the entire forecast receipt with SHA-256 before the grader reads the answers. This is procedural separation.
- Qualify as TOOL if every plant has a legal joint assignment, at least 12 of 16 plants have four or more correct joint forecasts with zero errors and at least one cross-window glyph, the join adds verified forecasts over the separate models in at least eight plants, and at least 12 of 16 mixed controls are jointly excluded while locally legal. An incorrect forecast or a failed exact check invalidates the run. A complete valid screen missing a numerical threshold yields NOTHING for the predeclared qualification. Alias and wrong-crib outcomes are diagnostics. This is a synthetic component test, with no Eye inputs or owner-gate credit. The code may read only the named public books, affine implementation, and W133 packets and receipts.

Verification details fixed 2026-12-03T16:22:40Z, still before generation. Tiny alias and wrong-crib cases redraw only when their prescribed control cannot be constructed, with at most 1,000 draws per seed. The F83 independent census fixes the first two names by the physical second increment, enumerates all remaining selectors directly, and uses the first shared name to resolve the relative reset when one exists. It checks injectivity and consensus by direct binding of deck coordinates. Both routes must agree on each plant and control, for the two local models and the joint model.

Code sealed before generation at 2026-12-03T16:27:24Z. SHA-256 values for `exact.py`, `packets.py`, `run.py` and `physical_census.cpp`, respectively:

```text
e860d89f5539837044bceaa00181bcb37e11166f1dacb8a614751e9f670a746f
17c4a75aa0cbed3b9c8c9954f7f848dcfbff57289d4d4438ec483297f0fa4c2b
22ae0a4d86e227f6651bc33af1d2bb283d50ff1db184c94f7b17b59b447fc16d
22e2e5a9f0a4c281efbae016a736fdaa29c9a5db08c70c9e53e40f065278af2a
```

### Follow-up 1 — Unknown relative multiplier at reset

Fixed 2026-12-03T16:30:19Z after grading the base screen and before drawing follow-up cases. Draw another eight pairs per edition from XXI–XXX, excluding every letter window used in the base cohort. Use the same nonoverlap and draw order with seeds `W133/phase/{EN|FI}/source` and `W133/phase/{EN|FI}/{0..7}/{key|mixed|scalar}`. Generate the same chart, slopes, selectors and two independent reset coordinates. After the reset coordinates draw the right initial multiplier uniformly from 2–82, with the left set to 1. Keep the first 20 emissions and all action IDs as before. Use the fixed model's multiplier-1 branch as a misspecification comparison.

Enumerate the unknown relative multiplier from 1 through 82. For each value use the exact common-chart solver with that value multiplying the right window's displacement coefficients. Retain a name only if every feasible multiplier branch forces that name. Compare the number of admissible multiplier and selector tuples, the multiplier-1 branch, separate predictions and the pooled-name oracle. Use the same 60 CPU-second cap per packet, including the branch menu and both local solves. Match each plant with one right mixed-selector vector outside the shared scalar class and one proportional right vector, with a second scalar drawn uniformly from 2–82. With the right deck's multiplier fixed during generation, the proportional vector is a positive equivalence control: its emissions also fit a common selector book with right multiplier equal to the product. Verify this identity by physical replay on the full windows.

An independent census will enumerate gauge-fixed selector vectors, first bind both local charts, then solve the relative affine correspondence directly using the first two shared names. With fewer shared names it will enumerate all remaining shifts or multipliers. It must agree on every feasible branch, the assignment total and all forecasts. Materialize all solver and supplied-key witnesses. Seal the entire branch receipt before opening the evaluator answers. The extension qualifies on this cohort if all 16 plants and all 16 proportional controls fit, at least 12 plants meet the base forecast criterion, at least eight gain forecasts over separate windows, at least 12 mixed controls are excluded, and there are no forecast errors or failed checks. Report resolved wrong reset branches and any caps separately.

Code sealed before generation at 2026-12-03T16:32:45Z. SHA-256 `9268db5fd6261464d6874991f491638ac3b4fc1cedecb7300fedf426903c646a` for `phase.py` and `f86d80f33744b0e7293645084f197434c7ec46806e247a7e3c13b4e598882a65` for `phase_census.cpp`.

### Follow-up 2 — Exact one-action crib alternatives

Fixed 2026-12-03T16:34:05Z after scoring the original fixed swap and before drawing cases for this follow-up. Draw another eight pairs per edition with seed `W133/crib/{EN|FI}/source`, excluding all previous W133 source excerpts. Generate the same base key and resets from `W133/crib/{EN|FI}/{0..7}/key`. Use the 20-of-32 disclosure and exact supplied slopes with both multipliers 1. For each pair run the genuine crib and all 60 single substitutions of the action ID in the first 20 right-window positions. Keep the emitted names, left actions, and both continuation action sequences unchanged. The substitutions span the whole declared one-edit menu, giving 16 positives and 960 wrong cribs.

Seal exact local and joint statuses and named forecasts before opening the held-out emissions. Count exact alternative cribs if a wrong edit is legal under both windows jointly. Count a misleading forecast if any legal wrong crib forces a glyph different from its actual held-out glyph. After grading the sealed forecasts, test each surviving wrong crib with all 32 emissions per window disclosed. Count a full-output alias only if a legal common chart and action book reproduce both traces in independent physical replay. Use the independent physical-coordinate census for every local and joint result, including full-output aliases, and materialize each saved witness. Report wrong-crib feasibility and forecast accuracy separately, with the number locally legal as denominator for the join's additional filtering. A verified counterexample establishes the corresponding ambiguity or forecast risk for this model. Zero verified counterexamples only bounds this finite menu. Each packet has the same 60 CPU-second solve and census caps.

Code sealed before generation at 2026-12-03T16:35:33Z. SHA-256 `8fd26a827500caa4e1c185374c6c6e92b8708d9dc6d0c700443d13a368e8d60d` for `crib.py`.

Disclosure-boundary diagnostic fixed 2026-12-03T17:00:59Z after scoring the 32 surviving edits. On these exposed cases, find the minimum additional chronological glyph count from 0 through 12 that rejects each edit. Check three fixed schedules: left only, right only, and the same count from each window. Feasibility can only shrink as names are added. Use exact binary searches, then independently verify the last feasible and first infeasible prefix under each schedule, and materialize the saved feasible witness. Report the first added count that rejects every edit under a schedule, or the number left at full disclosure. This describes the observed alternatives and earns no fresh qualification.

### Follow-up 3 — Decode a continuation with the action IDs withheld

Fixed 2026-12-03T16:37:28Z before drawing this cohort. Draw eight new nonoverlapping pairs per edition with seed `W133/inverse/{EN|FI}/source`, excluding all W133 source excerpts used through Follow-up 2. Use `W133/inverse/{EN|FI}/{0..7}/key` for the base chart, slopes, selectors and independent reset offsets, with both multipliers 1. Give the solver all 32 emission labels but only the first 20 action IDs per window. Freeze the training model on those first 20 cells. Continue only on a unique gauge-fixed selector vector, reset pair, and partial chart. If it is ambiguous, report that training result separately and give the packet no continuation credit.

Decode both tails with an exact constraint search. A named glyph forces its next action through its known coordinate. An unnamed glyph branches over legal selector moves to unoccupied coordinates. Use a single growing injective chart for the joint solve. Choose the next window with the fewest legal actions, breaking ties on the left. Compare against solving each tail separately from the same paired training key and partial chart. Name an action only when all complete legal continuations agree. In the matched null, use the same physical key through the training prefixes, then switch the right selector book at position 20 to a nonproportional vector drawn with `W133/inverse/{EN|FI}/{0..7}/mixed`. The output still has a legal physical deck execution in each window and no adjacent repeats. Keep negative outcomes conditional on a common continuation book.

Seal the action predictions and model counts before reading the withheld action sequences. Independently enumerate each tail by physically moving cards for all action choices and join the full lists of locally legal extensions by their new glyph coordinates. Compare feasibility, assignment counts and consensus for both individual tails and the paired solve. Independently materialize every saved full witness. Cap each packet at 60 CPU seconds per route and count caps as unresolved. The inverse extension qualifies if all plants have unique training fits and stay feasible, at least 12 of 16 have at least 16 action IDs forced with zero errors, the joint tail adds verified actions in at least eight plants, and at least 12 of 16 switched-book controls are excluded. Compare the joint and local oracle with the true full chart, which gives all 24 action IDs on a legal plant. This is a separate synthetic test with held-out action IDs.

Code sealed before generation at 2026-12-03T16:40:28Z. SHA-256 `89dc6065f6dbe8125f31060d70c0f98f7b971c395fd9ee5844ad14992d141fef` for `inverse.py` and `b998c942d4dd4f217a875d6831d4911b356966ed66d988a20d9861e6f0cb5ed8` for `inverse_census.cpp`.

### Follow-up 4 — Can disjoint disclosed alphabets still force a cross-window name?

Fixed 2026-12-03T16:42:04Z before drawing or solving the low-overlap cohort. Draw eight new nonoverlapping pairs from each source using `W133/overlap/{EN|FI}/source`, excluding all W133 source excerpts through Follow-up 3. Use `W133/overlap/{EN|FI}/{0..7}/{key|mixed}`. For each 32-action pair draw the base chart, slopes, selectors and left reset. Enumerate all 83 right reset offsets, grouped by the number of shared names in the 20-position prefixes. Keep the first draw with at least one zero-share reset and one one-share reset, within 128 key draws. Sample one right reset uniformly in each group. Hold the source, chart, slopes and selectors fixed between the two arms. For each plant draw a nonproportional right selector vector and use the same zero-share and one-share reset selection, within 128 attempts. The controls remain locally legal by construction and match overlap exactly. Treat any unavailable draw or capped result as unresolved, without replacement.

Run the same known-slope, known-multiplier forward consensus and 60 CPU-second packet cap, plus the independent physical-coordinate census. Qualify an existence witness only if a zero-share plant forces at least one genuinely cross-window held-out name, all its forecasts are correct, and independent physical replay verifies the join and the unique allowed right reset at the planted selector vector. Compare the paired one-share arm and matched mixed controls descriptively. With a fixed selector vector, let `L` be the set of left disclosed coordinates and `R` the set on the right before its reset translation. In the zero-share arm, a legal shift lies in the complement of the difference set `L−R`. If any legal selector vector admits two shifts, a proposed cross-window name fails on at least one of them. Independently check the shift menu at each true generating vector by physical forward replay at all 83 offsets. Exhaust every pair of subsets of size at least two in F5 and F7 and compare the difference-set count with direct translated intersection. Seal the forecasts before grading. Zero examples would bound only this cohort.

Code sealed before generation at 2026-12-03T16:43:44Z. SHA-256 `f896719b6d4a0f50d477bb529b7b56a53d7d237fdf9b7c09e8f651e0d8b00536` for `overlap.py`.

### Follow-up 5 — Locally legal label splits and fusions in inverse continuations

Fixed 2026-12-03T16:44:31Z after observing that Follow-up 3's switched-book nulls all failed separately, and before drawing new cases. Draw eight pairs per edition with seed `W133/inverse-alias/{EN|FI}/source`, excluding all W133 source excerpts used through Follow-up 4. Use `W133/inverse-alias/{EN|FI}/{0..7}/key` and the base key law. For each fixed source pair keep the first draw with at least one new name shared in the withheld tails, at least one new name private to each tail, and at least one glyph absent from both complete traces. Draw at most 128 keys. Here a new name is absent from both training prefixes. Reject no case based on fitted or held-out accuracy.

Use the first 20 action IDs and all 32 emission names in both windows as in Follow-up 3. Each pair gets two controls by swapping names in the right chart only. In the split, replace the last distinct shared new name in right chronological first-appearance order with the smallest unused glyph. In the fusion, replace the last right-private new name in the same order with the smallest left-private new name. Both preserve the right tail's internal equality pattern and have full legal separate replay with the planted actions. Under the learned joint training key, repeating both true action continuations gives a chart conflict in the paired controls. The exact action search can still admit different continuation paths. Measure joint exclusions and any forced action mismatch on each accepted alias. Count a joint-only exclusion only when both separate extensions have a physically verified witness. Report the two finite control menus separately, and characterize the component as robust to this control only if it rejects at least 12 of 16 splits and 12 of 16 fusions, retains all positives, and has no caps or disagreements.

Seal before opening action answers. Independently enumerate physical tail paths and their chart join, and replay every saved joint or local witness. Repeat the 60 CPU-second packet cap. If a training fit is ambiguous, keep that packet unresolved for the conditional comparison.

Code sealed before generation at 2026-12-03T16:46:00Z. SHA-256 `915d6dc4ecd28de3957cb5c70c7cdd8b7952fad97b12ea2d0253dcfc0adf1885` for `inverse_alias.py`.

### Follow-up 6 — Hide two of the four slopes

Fixed 2026-12-03T16:47:56Z before drawing this cohort. Draw eight new nonoverlapping pairs from each edition with `W133/slopes/{EN|FI}/source`, excluding all W133 source excerpts used through Follow-up 5. Generate the base model and one nonproportional right-selector control from `W133/slopes/{EN|FI}/{0..7}/{key|mixed}`. Supply only the slopes for action IDs 0 and 1, all action IDs, and the 20-prefix emissions. Both multipliers at reset stay 1. Enumerate slopes for IDs 2 and 3 over all 82² nonzero choices, including equal slopes. Use exact chart consensus across all feasible pairs. Count branch and assignment totals and the position-specific correct forecasts, comparing the original known-slopes model as an oracle only after grading. Check that the generated mixed selectors remain locally legal by direct physical replay.

The independent census will use the composed forward position map, remove the gauge and reset offsets explicitly, and solve the remaining selector equations using cross-window differences before direct physical-coordinate binding. It must agree on every feasible slope pair, the assignment total and all forecasts. Materialize all saved solver witnesses with their branch-specific slopes. Seal the 32 packets' complete forecast results before reading the evaluator answers. Qualify if all plants are feasible, at least 12 produce at least four correct names including one cross-window name, at least 12 mixed controls are excluded, and there are no forecast errors, caps or independent disagreements. Report slope identifiability separately. Keep the 60 CPU-second packet budget in both implementations.

Code sealed before generation at 2026-12-03T16:50:40Z. SHA-256 `bd20bf041cc8b8dba06af867711493e930eba12036959f6adf479706f35d048d` for `slopes.py` and `3e5fe5bf91b953317460ed10f152b2394a29c8d9f5d39810c8a8cf6e0ab787f8` for `slope_census.cpp`.

Cap diagnostic fixed 2026-12-03T16:57:23Z after grading. For the sole capped packet, FI4, record the independent compiled solver's exact slope-pair and assignment counts and count the affine dimensions before inequality checks over all 6,724 branches. Use the same 60 CPU-second limit per route. This diagnostic prices an alternative implementation and relates the cap to algebraic ambiguity. The scored solver's cap stays UNKNOWN.

### Follow-up 7 — Price exact enumeration with all four slopes hidden

Fixed 2026-12-03T16:53:09Z before drawing the price cohort. Draw four fresh pairs per edition with seed `W133/full-slopes/{EN|FI}/source`, excluding all W133 source excerpts used through Follow-up 6. Generate the base law and one matched nonproportional right-selector control for each with `W133/full-slopes/{EN|FI}/{0..3}/{key|mixed}`. Supply only the action IDs and 20-prefix emissions. Both initial multipliers stay 1. Visit the nonzero slope tuples lexicographically in action order, with up to 82⁴ tuples per packet. Build homogeneous equations on the four selectors from same-name positions within each window and from differences between shared names. These differences remove the independent resets. A rank-four matrix permits only the all-zero selector vector and is incompatible with the model. Certify every rank-four prune with a separate direct determinant of the four original pivot rows. Run the exact chart solver on retained tuples. Take unanimous names across all candidates only if the two stages exhaust the menu.

Cap the rank stage at 55 CPU seconds or 20,000 retained tuples, and the rank and chart stages together at 60 CPU seconds per packet. Store visited and retained counts and the completed verdict for each packet. A cap leaves feasibility or consensus unresolved where appropriate. Independently enumerate the full physical-model support on four F5 packets from the tiny controls, the fourth case of each arm. For the F83 audit compare the exact support of the fixed slope-prefix slices `(1,1)`, `(2,3)` and `(82,82)` with the independent two-hidden-slope census, and verify any surviving complete model's prefix slice and physical witness. Seal full forecasts before grading. This is a fixed runtime and identifiability diagnostic. It earns no further qualification and makes no claim about unknown action IDs or the Eye Messages.

Code sealed before generation at 2026-12-03T16:55:59Z. SHA-256 `56b51b0cd08ceb8c7bcc8f971a54079e8345d332f3482754dc66f45409db4b0d` for `full_slopes.py` and `3bbfdda2f72fb201ec73bf0d276f43062a2d6d8ee4159dd485242f284641d9db` for `full_rank.cpp`.

### Follow-up 8 — Prospectively verify six additional glyphs on noisy action cribs

Fixed 2026-12-03T17:10:11Z after the exposed disclosure-boundary diagnostic and before drawing fresh pairs. Draw four pairs per edition with seed `W133/repair/{EN|FI}/source`, excluding all W133 source excerpts through Follow-up 7. Use the same base key and resets from `W133/repair/{EN|FI}/{0..3}/key`. Each planted pair yields three presentations of its right action crib: clean, one deliberately wrong action, and two wrong actions. Draw distinct perturbation sites uniformly from right positions 15–20, one-based, and replacement IDs uniformly among the three alternatives using distinct `W133/repair/{EN|FI}/{0..3}/{one|two}` seeds.

Give the solver all claimed action IDs and exact slopes. For each presentation, enumerate the action crib as given plus all 60 single-action replacements anywhere in its first 20 right positions. Test the same 61 candidates at 20 left and 20 right disclosures, then at 20 left and 26 right disclosures. This gives 2,928 exact candidate trials. Count a repaired crib only if its action sequence is the unique legal candidate in the entire menu. Single-error presentations test repair, clean presentations test needless edits, and the two-error presentations test specificity when the true crib is outside the menu. Under the six-extra rule, qualify the repair screen if the true candidate survives every one-error and clean case, at least six of eight in each group give the correct unique sequence, no case gives an incorrect unique sequence in any group, and at least six of eight two-error controls are excluded. Compare the 20-and-20 baseline descriptively. Seal all menus and selected sequences before revealing answers. Independently enumerate the compatible chart support for each candidate and read its multiplier-1 branch. Materialize each saved feasible certificate. Use the same 60 CPU-second packet cap for each candidate. This is a new synthetic test of the six-extra disclosure rule.

Code sealed before generation at 2026-12-03T17:11:37Z. SHA-256 `089da18a7792a507a45ee3249efe4f3f93e269e159f7a6e7319b9fabbbf35633` for `repair.py`.

## What was run

The coordinate equation at an emission is the initial reset offset plus a sum of selector terms. Each term is weighted by the inverse product of the slopes before it. This follows by composing each action's inverse with the current position-to-initial-position map. A change of global coordinates `x ↦ s*x+t` scales each selector by `s` and sends both reset offsets to `s*v+t` while keeping the supplied slopes. Thus selecting the first two distinct chronological names as 0 and 1 preserves all possible glyph sequences. Same-name equations determine a partial chart, and injectivity is sufficient to complete it because every unused glyph can be assigned a remaining coordinate.

For a requested held-out name, an admissible assignment with a different coordinate is a counterexample. Absence of such an assignment proves the forecast because each occupied coordinate has exactly one name. An unmapped coordinate may be assigned any unused glyph in a complete chart. This bounds the number of predictions about previously named glyphs by the pooled-name oracle even when the selectors and reset pair are known exactly.

Run the following from the repository root with Python 3.9.6 and Apple Clang 21. The verifier needs only the public packet and sealed forecasts. The grader checks those commitments before opening the evaluator answers.

```sh
TMPDIR="$PWD/generated/work_W133/" clang++ -std=c++17 -O3 -Wall -Wextra -pedantic scripts/work/W133/physical_census.cpp -o generated/work_W133/physical_census
python3 -B scripts/work/W133/packets.py
python3 -B scripts/work/W133/run.py solve
python3 -B scripts/work/W133/run.py verify
python3 -B scripts/work/W133/run.py grade
```

By 2026-12-03T16:29:24Z, the 64 F83 packets took 0.436 solver CPU seconds in total, with a slowest packet of 0.014 seconds and no caps. The exact independent audit took 91.802 wall seconds and agreed on 192 F83 model results and 96 F5 model results. It physically replayed 250 solver witnesses and 8,672 emissions. The receipt includes input, forecast and answer hashes, rune coordinates, exact model counts, full forecast cells and grading. [Base receipt](../../results/work/W133/base.json)

For the relative-multiplier follow-up, compile `phase_census.cpp` with the same flags into `generated/work_W133/phase_census`. Run `python3 -B scripts/work/W133/phase.py` with `generate`, `solve`, `audit`, then `grade`. The 48 packets and 3,936 joint branches used 2.821 solver CPU seconds in total, with a slowest packet of 0.498 seconds and no caps. The independent census and physical verification took 66.741 wall seconds and replayed 217 witnesses and 8,224 emissions. [Reset multiplier receipt](../../results/work/W133/phase.json)

Run `python3 -B scripts/work/W133/crib.py` with `generate`, `solve`, `audit`, then `grade`. The 976 packet solves used 5.643 CPU seconds in total, with a slowest packet of 0.044 seconds. The independent physical audit took 1,387.491 wall seconds, replaying 3,234 witnesses and 105,024 emissions. Verification on the 32 full-output continuations took another 44.104 wall seconds and replayed 34 remaining local witnesses and 1,088 emissions. [Wrong action receipt](../../results/work/W133/crib.json)

For inverse continuation, compile `inverse_census.cpp` with the same flags into `generated/work_W133/inverse_census`. Run `python3 -B scripts/work/W133/inverse.py` with `generate`, `solve`, `audit`, then `grade`. All 32 packets had unique training keys. The Python search took 0.253 CPU seconds in total, with a slowest packet of 0.032 seconds. Independent physical enumeration and joining took 15.479 wall seconds and replayed 64 witnesses and 2,560 emissions. [Inverse continuation receipt](../../results/work/W133/inverse.json)

Run `python3 -B scripts/work/W133/overlap.py` with `generate`, `solve`, `audit`, then `grade`. All 64 low-overlap packets completed. They used 1.145 solver CPU seconds in total and 96.386 independent audit wall seconds, with a slowest solver packet of 0.569 seconds. The audit replayed 231 witnesses and 8,704 emissions. The small-set shift counts agreed on all 676 F5 and 14,400 F7 subset pairs. [Low-overlap receipt](../../results/work/W133/overlap.json)

Run `python3 -B scripts/work/W133/inverse_alias.py` with `generate`, `solve`, `audit`, then `grade`. All 48 packets completed. The solver took 0.428 CPU seconds in total, with a slowest packet of 0.030 seconds. Independent verification took 15.429 wall seconds and replayed 125 witnesses and 4,928 emissions. [Split and fusion receipt](../../results/work/W133/inverse_alias.json)

For the two-hidden-slope test, compile `slope_census.cpp` with the same flags into `generated/work_W133/slope_census`. Run `python3 -B scripts/work/W133/slopes.py` with `generate`, `solve`, `audit`, then `grade`. The 32 packets had a 6,724-branch menu each and used 175.172 solver CPU seconds in total. The FI4 profiling timer fired at 60.042 CPU seconds. The independent census and replay took 1.805 wall seconds and replayed 23 witnesses and 1,472 emissions. [Two-hidden-slope receipt](../../results/work/W133/slopes.json)

For the complete slope menu, compile `full_rank.cpp` with the same flags into `generated/work_W133/full_rank`. Run `python3 -B scripts/work/W133/full_slopes.py` with `generate`, `solve`, `audit`, then `grade`. The rank and chart passes took 560.618 CPU seconds in total and 569.775 wall seconds. The independent audit took 163.727 wall seconds. It finished 75 of 77 F83 slope-prefix slice checks and all four F5 full menus. It physically replayed 2,372 witnesses and 151,808 emissions. [Complete slope-menu receipt](../../results/work/W133/full_slopes.json)

Run `python3 -B scripts/work/W133/repair.py` with `generate`, `solve`, `audit`, then `grade`. The 2,928 candidate solves took 1.689 wall seconds. The independent census replayed 59 witnesses and 3,776 emissions in 13.708 wall seconds. [Noisy-crib repair receipt](../../results/work/W133/repair.json)

The source generators are deterministic with the recorded Python version. The `public`, `forecasts` and `answers` artifacts stay under the task-local ignored directory `generated/work_W133/`. Compact receipts record their SHA-256 commitments.

Run `python3 -B scripts/work/W133/audit_sources.py` after grading the nine cohorts. It reproduced every public and evaluator packet byte for byte, verified the three commitments in each cohort, and independently projected 256 distinct nonoverlapping 32-letter source windows. It also checked the exact gauge-normalized planted selectors, reset offsets, chart coordinates and all 156 named forecasts for the original 16 plants. The 12 compact receipts total 683,907 bytes. The largest is 197,807 bytes. [Source and commitment verification](../../results/work/W133/verification.json)

## Results

### Frozen 20-of-32 screen

| Packet | Count | Both windows locally legal | Joint feasible |
|---|---:|---:|---:|
| Plant | 16 | 16 | 16 |
| Mixed selectors, same chart | 16 | 16 | 0 |
| Swapped output name on the right | 16 | 16 | 0 |
| Earliest unequal adjacent actions swapped on the right | 16 | 12 | 5 |

| Cohort | Joint correct | Separate correct | Cross-window correct | Pooled-name oracle | Local-name oracle | Full-chart oracle |
|---|---:|---:|---:|---:|---:|---:|
| English | 79 | 13 | 36 | 79 | 43 | 192 |
| Finnish | 77 | 6 | 31 | 77 | 46 | 192 |
| Total | 156 | 19 | 67 | 156 | 89 | 384 |

Every plant had 6–13 correct joint forecasts, including 1–6 names unseen in the window being predicted. All 16 gained forecasts. Each joint solution was unique on the observed names, selectors and reset pair after fixing the gauge. Only six of the 32 individual windows had a unique solution. One mixed control exhausted the reduced legal domain and the other 15 had inconsistent linear equations. All alias exclusions forced two distinct disclosed names to the same chart coordinate. The five surviving wrong cribs are joint fits conditional on the edited action IDs.

### Follow-up 1 results

The hidden-multiplier extension qualified. All 16 plants had exactly one feasible multiplier and one gauge-fixed assignment. All 16 excluded the fixed-multiplier-1 branch. The join made 165 correct forecasts, including 64 cross-window names, versus 30 separate forecasts, with zero errors and full coverage of the pooled-name oracle. All 16 mixed-vector controls were legal locally and excluded jointly. All 16 proportional-vector controls fit the common model with the product multiplier. Fourteen were unique, while the other two admitted four and six multiplier branches. Consensus made 151 correct forecasts on those controls, with zero errors and a pooled-name oracle of 167. The card process cannot distinguish a rescaling of the right selector book from the corresponding rescaling of its reset multiplier under a common chart.

### Follow-up 2 results

| Cohort | Edits | Both windows locally legal | Joint feasible | Wrong forced names | Full-output aliases |
|---|---:|---:|---:|---:|---:|
| English | 480 | 429 | 18 | 75 | 0 |
| Finnish | 480 | 348 | 14 | 67 | 0 |
| Total | 960 | 777 | 32 | 142 | 0 |

All 16 genuine charts and action books remained feasible and unique on the supplied names. The join excluded 745 of 777 locally legal substitutions. The 32 accepted edits were in ten pairs and each had one joint assignment. The changed action was at position 15 or later in every survivor, with 19 changes at position 20. The accepted edits collectively made 274 forecasts and forced 142 wrong glyphs, including 11 in the unedited left window. Both full outputs together excluded all 32 edits. Thus an exact training fit and a unanimous forecast are conditional on the supplied crib.

The exposed disclosure-boundary diagnostic verified 155 endpoints of 391 primary queries. Three extra right glyphs excluded 27 of 32 edits. Six excluded all 32. Revealing three extra glyphs from each window excluded 29, and six from each again excluded all 32. Twelve extra left glyphs alone excluded 11. The independent census replayed 614 witnesses and 22,208 emissions in 213.095 wall seconds. Reproduce with `python3 -B scripts/work/W133/crib_boundary.py`. [Disclosure boundaries](../../results/work/W133/crib_boundary.json)

### Follow-up 3 results

The inverse extension met its thresholds. The join forced 337 of 384 held-out action IDs correctly, versus 304 with each tail decoded separately using the same training key and chart. Every plant had 17–24 forced IDs and zero errors, and 10 plants gained IDs from joint decoding. Three plants had exactly one complete joint continuation. The other 13 admitted 2–497. The full-chart oracle recovered all 384. All 16 switched-book controls failed with the right tail alone, so that control provides no evidence about the join's incremental rejection power. It measures the sensitivity of the paired training key to a later change in the selector book.

### Follow-up 4 results

| Shared names in disclosed prefixes | Plant pairs feasible | Pairs with a cross-window forecast | Joint correct | Separate correct | Cross-window correct | Mixed controls excluded |
|---|---:|---:|---:|---:|---:|---:|
| Zero | 16/16 | 8/16 | 112 | 27 | 45 | 15/16 |
| One | 16/16 | 16/16 | 153 | 27 | 78 | 16/16 |

Both arms made zero errors. The zero-share pooled-name oracle was 156, including 81 cross-window cells. The one-share arm met its oracle of 153, including 78 cross-window cells. In nine zero-share plants the planted selectors allowed one right reset. Eight of those nine had a unique joint assignment and forced cross-window names. The ninth had additional selector assignments. All zero-share cases with several legal shifts at the planted selectors abstained from cross-window naming. A single mixed-vector pair survived in the zero-share arm, showing that the legality filter can admit a wrong selector relation in this sparse case.

### Follow-up 5 results

All 16 new positives retained their training keys and continuation paths. The join forced 350 of 384 action IDs with zero errors. All 32 alias controls had valid separate physical witnesses. The join excluded six of 16 splits and 13 of 16 fusions, missing the split robustness threshold. It accepted 10 splits and three fusions despite their verified chart conflict under the two true action paths. Four accepted splits forced 13 wrong action IDs in total. One accepted fusion forced one wrong ID. The other accepted controls allowed some alternative action paths while the actions that remained unanimous matched the generating ones.

### Follow-up 6 results

Fifteen plants completed, of which 14 met the four-name and cross-window criterion. In total they made 133 correct forecasts, including 66 cross-window names, with zero errors. Giving the true slopes to the same join yields 141 correct forecasts on those 15. Thirteen completed plants had exactly one joint assignment. One had 20 assignments for a single slope pair, and FI6 had seven feasible slope pairs. The join excluded 15 of 16 locally legal mixed-selector controls. A different hidden slope pair made EN7's mixed control legal. FI4 capped in the scored Python solver, so the extension missed the no-cap qualification rule.

The post-grade FI4 diagnostic found two disjoint 19-name prefixes. The independent census finished in 0.955 wall seconds with 3,676 assignments over 2,556 slope pairs and zero consensus forecasts. The algebraic profile took 43.408 CPU seconds and had two free variables in all 6,042 branches that survived equation reduction and forced-equality filtering. The Python cap remains UNKNOWN for that run, while the independent solver shows this case is also structurally ambiguous. Reproduce with `python3 -B scripts/work/W133/slope_cap.py`. [Cap diagnostic](../../results/work/W133/slope_cap.json)

### Follow-up 7 results

The rank stage visited 634,628,962 slope tuples and certified 634,568,663 rank-four prunes. Fourteen packets exhausted all 45,212,176 tuples. All six completed plants retained their true slopes, and five had one legal assignment. The sixth admitted five slope tuples and made zero consensus forecasts. The six completed plants made 37 correct forecasts with zero errors, including 16 cross-window names. Six of eight mixed controls were excluded. The other two admitted eight and four slope tuples, respectively.

EN3 and FI2 hit the 20,000-candidate retention cap. Each already had physically verified legal witnesses, so their unresolved results concern total support, planted-slope identifiability and consensus. EN3 had four homogeneous rows. FI2 had two rows and no shared name, so rank four was impossible throughout its menu. FI2 also reached the chart-stage CPU cap and had two capped independent slope-prefix checks. All completed independent checks agreed.

### Follow-up 8 results

| Right glyphs disclosed | Clean cribs identified uniquely | One-error cribs repaired uniquely | Two-error controls excluded | Wrong unique answers |
|---|---:|---:|---:|---:|
| 20 | 4/8 | 6/8 | 5/8 | 3 |
| 26 | 8/8 | 8/8 | 8/8 | 0 |

The six-extra rule qualified on these new pairs. All genuine candidates survived both rounds. Each of the three two-error controls admitted exactly one wrong candidate at 20 glyphs, and all three were excluded at 26. The repair menu and deadline cover the declared action errors and follow-up supplies.

## Limits

The base result supplies exact slopes and action IDs through the prediction horizon. The inverse experiments supply the full emission continuation and exact action IDs through the 20-position training cutoff. All experiments use a four-action projection of the two Kalevala editions and a full F83 shuffled chart, with freshly generated keys. They measure behavior conditional on these sources, framing and component supplies. The named forecasts are synthetic glyph labels or four action IDs.

The filters admit some wrong cribs and locally legal controls, even when the remaining forecasts are unanimous. A fitted partial chart leaves the unsighted names unidentifiable without further evidence. Capped solver runs retain UNKNOWN for the corresponding complete search. Both Eye files and the private fixture stayed unopened. Eye applicability and unknown-key recovery remain UNKNOWN. The owner recovery gate was outside this item.

## Next

- Price the full 1,771-candidate repair menu for two unknown right-crib errors with the fixed six-extra disclosure. Use fresh clean, one-error, two-error and three-error cases. About 80–90 minutes.
- Test unknown relative reset multipliers and unknown slopes together on new zero- and one-share pairs. Keep the two uncertainty sources paired so the report can distinguish ambiguity from a search cap. About 80–90 minutes.

WORK_SUMMARY id=W133 verdict=TOOL readable=no gate=none eye_data=no minutes=55
