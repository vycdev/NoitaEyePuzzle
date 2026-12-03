# W143 — Test three named subjects after the first opening fork (Codex worker, GPT-6.2 Sol, 2026-12-03 17:34:14–17:58:55 UTC)

## Result

All three named pairs failed at body offsets 3 and 25. The training subjects assigned different letters to the same glyph, so the shared chart could not predict any held-out confirmer.
The controls transferred as designed. Even with a separate chart on each side of the root fork, no fixed placement admitted two complete held-out name pairs at any alias cap.
With at most three aliases, neither subject can fit two held-out panels at any common start from 3 through 25. Moving the confirmer alone cannot rescue those placements.
No Eye plaintext was produced. Other names, subject placements and cipher mechanisms remain open.

## Test as fixed before running

Protocol recorded at 2026-12-03T17:36:07Z before opening either derived Eye input. The only Eye inputs are `data/derived/trigrams.csv` in orthodox forward order and `data/derived/messages.json` for independent physical-row replay. Read all nine panels in E1, W1, E2, W2, E3, W3, E4, W4, E5 order. Discard raw glyph index 0 only, and use zero-based body offsets. Take the subject at 3 and the confirmer at 25 for exactly the token lengths. The published opening depths 2, 5, 9, 20 and 24 omit the frame. The root split lies before the subject, and even the deepest published split lies before the confirmer. [Opening depths](../HEADERIN_20261126.md)

Use the three exact ordered pairs from W022, normalized to NFC uppercase with spaces removed and Ä preserved.

| Pair | Subject | Confirmer |
| --- | --- | --- |
| 1 | KOLMISILMÄ | SAMPO |
| 2 | KOLMISILMÄ | PAHASILMÄ |
| 3 | PAHASILMÄ | KOLMISILMÄ |

F2253-19 documents the lore names in the game. The targeted ledger and map search found earlier keyword and opening crib tests and general stationary homophone screens. W022 tested the same tokens at offsets 0 and 15 with a one-to-one chart. Its subject straddled the root split and had zero local matches. W143 changes both offsets, permits limited homophony, and learns from the subject alone across all four training panels. Its five held-out panels were absent from W143 training. Their glyphs and opening relationships already appear in the research record. [Lore names](../gather/GATHER_2253.md#information) · [Earlier screen](WORK_W022.md) · [Stationary homophones](../../data/research-map.json) · [Idea checks](../check/CHECK_2223.md) · [Confirmer check](../check/CHECK_2217.md)

For each supplied subject, gather all positional constraints in E1, W1, E2 and W2 into one partial stationary glyph-to-letter dictionary. Every training panel contributes, including duplicate windows. A glyph cannot name two letters, and each letter can name up to three distinct glyphs. Record every conflicting glyph and every above-cap letter as a witness, even if one witness already decides the case. Grade the same rows with a cap of one as a diagnostic only. No subject clauses come from offsets outside the two fields, no name is discovered, and the partial dictionary is not extended to decode a body.

For each legally trained dictionary decode the known confirmer glyphs in E3, W3, E4, W4 and E5 before comparing any letters with a nominated confirmer. Seal the dictionary and prediction strings in a separate process, with unknown cells left blank and SHA-256 recorded. Reuse these same predictions for the nulls. On each held-out panel require a legal union of the training dictionary, its complete subject and its complete confirmer. Every trained prediction must agree and at least three distinct confirmer letters must already be correctly predicted on that panel. The score for a pair is the largest subset of held-out panels meeting those conditions with mutually distinct confirmer glyph strings and a legal union under the same dictionary. Report local compatibility without training and legal single-panel unions with training for diagnosis. Neither supplies a qualifying link by itself.

Use the exact W022 999 multiplicity-preserving confirmer permutations in the same replicate and pair order, using its seed 20261203022 and generator. Each draw keeps glyphs, subjects, multiplicities and within-confirmer equality positions fixed, and reruns the full three-pair training and transfer menu. Take the maximum pair score for each draw and use the inclusive upper tail `(1 + count(null >= observed)) / 1000`. The cap-one arm gets its own descriptive distribution. The decision menu is three ordered pairs across nine panels including 15 held-out panel checks and 30 possible two-panel comparisons per cap. Both the score and the independence of the training-only prediction from the nominated confirmer will be checked against a second implementation using physical rows, including all 999 draws.

Before Eye access, use eight whole packets, cycling the three ordered pairs 3/3/2, seeded by Python `random.Random(20261203143)`. Use the public body lengths and nested fork groups above, matching all 36 opening depths. Draw one disjoint chart per packet with three aliases for A–Z and Ä and one for Å and Ö. Generate the common opening with no adjacent equal glyphs and split by distinct aliases at the declared depths. Put the literal subject on all nine panels. Give each held-out confirmer coverage from the training map on at least three shared letters and force different confirmer strings in E3 and W3 by using different aliases for the first confirmer letter absent from the subject. Select other aliases at random when feasible. Independently re-encode every control body and round-trip all cells through physical rows. The paired unrelated-panel control retains opening, subject, true chart and training, and replaces held-out suffixes from offset 25 with random text and legal aliases under the same chart. The paired chart-switch control retains the literal words, subject and training while independently reassigning glyph names for the held-out suffixes as one shared permutation disallowing a double at the seam. Require 8/8 clean packets with at least two jointly qualifying panels in the nominated pair, and 0/8 unrelated and 0/8 switched packets with a score at least two in the full menu. Report menu-tail sensitivity on clean plants separately from these mechanical checks.

Report `SIGNAL` only with at least two independently verified held-out panels in the cap-three arm and whole-menu tail at most .05. Zero legal held-out joint matches under any legal training dictionary gives `NOTHING` for this framing. Legal held-out matches without qualifying transfer or a sufficiently small tail give `UNCLEAR`. A failed calibration or incomplete replay also gives `UNCLEAR` and prevents any Eye lead. The two supplied tokens alone are not readable plaintext. This screen gets no recovery gate credit.

### Follow-up 1 — Alias budget and a single bad observation

Fixed at 2026-12-03T17:42:03Z after the primary result and before evaluating these endpoints. Keep subject start 3 and the original four training panels. For each of the two literal subjects, compute the exact minimum number of equality observations that must be omitted before a legal training chart exists, with and without the cap of three. Repeat after counting observations of the same glyph at the same body offset once. This second unit avoids multiple charges for an observation repeated at the same site in the three identical subject windows. Deletion measures a necessary lower bound on conflicting observations. It does not repair or replace any Eye glyphs, certify an edited chart against a confirmer, or alter the primary grade. A minimum above one rules out a single erroneous observation for the designated count and cap.

Also count how many distinct rearrangements of each subject's own letter multiset could satisfy the unedited training fields, with the cap of three and without any cap. Equal glyphs across offsets force those offsets to name the same letter. Form components of forced equalities, charge each component its position count and distinct glyph count, and count assignments to the labeled multiplicities. Zero closes even a reordering of the same letters at the fixed subject start for the tested cap. No confirmer is paired with rearranged text and no candidate from a positive count will be emitted. Independently certify the deletion minima by branching on one explicit impossibility witness at a time, and the arrangement counts by exhaustive distinct subject permutations with separately extracted physical glyphs. Audit both methods on 160 random tiny sheets and the original eight positive controls before applying them to these Eye endpoints. Use seed 202612031431 for the tiny sheets.

### Follow-up 2 — Fixed starts after the four later forks

Fixed at 2026-12-03T17:42:03Z after the primary run and before reading any alternate-start fields. Test the same three ordered names at subject starts 6, 10, 21 and 25, each one cell after a published fork at 5, 9, 20 or 24, with the confirmer always 22 cells after the subject start. Every panel uses the same offsets in each cell. Keep the four training panels, alias cap of three, injective diagnostic, training-only sealing and complete two-panel prediction rule. For calibration draw one new guided no-double chart plant for each of the 12 added cells, along with its paired unrelated-suffix and switched-chart controls, with seed 202612031432. Preserve the published opening tree on all controls. Require all 12 plants to have at least two jointly qualifying panels in their nominated cell and zero two-panel scores in each control family across the full menu.

The expanded statistical menu includes the original start as well, for 15 pair-and-start cells per cap. Apply each of the 999 W022 draws to every start together. For a second null, hold the literal tokens and first 25 cells of every body fixed. Draw 399 packets by rejecting uniform within-body suffix permutations that create a double in the suffix or at its seam. This keeps every glyph histogram and all published forks, with suffix shuffles independent across bodies. Seed 202612031433. Allow 128 proposals per body per packet, and treat any unfinished null menu as unresolved. Compare the observed maximum score with each inclusive null tail after recomputing the full menu. An alternate-start lead needs two compatible held-out panels and both tails at most .05, with exact physical replay and the positive calibration gate. A legal joint match without those conditions stays unclear. Zero legal held-out joint matches closes these four additional placements. These follow-up decisions are recorded separately from the original grade.

### Follow-up 3 — One chart per branch at the root

Fixed at 2026-12-03T17:47:48Z after the one-chart sweep. This tests whether its training failures come from joining the two sides of the known root fork. Keep the 15 declared pair-and-start cells. Require the subject on all four training panels and separate cap-three charts on E1/W1/E2 and W2, with no agreement demanded across the fork. The upper chart has no held-out panels. The lower chart predicts all five held-out confirmers from W2 alone. Keep the same minimum of three distinct correctly predicted letters on each supporting panel, unique confirmer strings and joint legality within the lower branch. Seal lower-branch predictions before grading any confirmer. Carry over the cap-one diagnostic and both null streams with the same whole-menu inclusive test. Treat any compatible branch-split chart with insufficient predictive evidence as unclear. If no pair-and-start cell gives a legal held-out joint match even here, the one-switch variant has no survivor.

Use one fresh guided plant per pair-and-start cell (15 plants, seed 202612031434), with positive coverage from W2 alone. Reassign glyphs on E1/W1/E2 by one permutation that fixes both shared opening glyphs and leaves the root split intact. Sample at most 64 candidate permutations per plant and use the first under which the merged training chart fails and separate charts remain legal. Re-encode under the two charts and confirm all 36 opening depths. Pair each plant with an unrelated lower-branch suffix control and a single further shared permutation on lower held-out suffixes, as in the main test. Require 15/15 designated split-chart positives to score at least two, and zero two-panel scores in each control family across the whole menu. Replay every graded cell from the physical rows by the independent incidence checker.

### Follow-up 4 — Power with unassisted alias emission

Fixed at 2026-12-03T17:50:27Z before the power calculation or these synthetic plants. The guided positives deliberately provide trained aliases in the confirmer. Estimate how often the structural two-panel rule fires with a true chart and unassisted aliases. The literal words have no consecutive repeated letters. Simulate uniform independent alias draws except where the opening tree forces branches to share a glyph or split across distinct aliases. Use the same true words on every simulated panel and no forced confirmer visibility or diversity. Compare the pooled four-panel training set with W2-only training conditional on a legal upper chart. Use all 15 pair-and-start cells and 256 fresh whole packets per cell, shared across training arms, with seed 202612031435. Independently re-encode and physically replay the first whole packet in each cell. Apply the 999 primary-menu confirmer permutations to the first eight packets of each ordered pair at starts 3/25, for both training arms, to record the full decision rate at the original offsets. The W2-only tail in this subtest uses the three original pairs at those offsets and conditions on the separate upper chart being legal.

Calculate the structural probability independently of the Monte Carlo. For each shared letter count trained aliases using the number of independent positions and the forced three-alias split where it falls inside a subject. Conditional on known alias counts, use the number of confirmer glyph strings with at least three predictions and count the event that at least two different qualifying strings occur in five draws. Verify the occupancy and qualifying-string counts by exhaustive alias tuples, and verify the five-draw count on tiny alphabets. Require Monte Carlo counts to lie within four binomial standard deviations of the exact probability plus one count in each cell and arm. Report power conditional on this idealized positive model, with the original Eye conclusion unchanged.

### Follow-up 5 — Necessary subject compatibility over the whole opening interval

Fixed at 2026-12-03T17:52:52Z, after the fixed-start one- and two-chart screens and before evaluating this wider menu. Ask whether moving the confirmer alone could ever rescue each possible common subject start from 3 through 25, inclusive, for either literal subject. Retain the same training panels, both the pooled and root-split chart models, and cap three. Remove all confirmer constraints for this necessary check. Test all ten pairs of held-out panels. To survive, the two complete held-out subjects must fit jointly with the full relevant training chart, and both training charts must exist in the split model. A failed cell cannot give two qualifying panels regardless of the confirmer start or wording. A survivor earns only feasibility and no Eye lead.

Use the 15 controlled split-chart and 12 common-chart positives from the earlier follow-ups as supplied-case controls at the planted subject starts. Add 160 fresh tiny synthetic row sets, seed 202612031436, to compare chart feasibility with direct canonical-table enumeration. Independently replay each Eye pair from physical rows and report a conflicting glyph or excess alias count for any incompatible union that has legal training. No statistical threshold is used because this endpoint is only a necessary equality and cardinality condition.

### Follow-up 6 — Minimum alias budget

Fixed at 2026-12-03T17:54:58Z after the cap-three subject envelope. On its exact 23-start, two-subject menu compute the least alias cap that could accommodate the training and any pair of held-out subjects. If two proposed letters use the same glyph anywhere within a chart, mark that union impossible at every cap. Otherwise the least cap is the maximum number of distinct glyphs naming a letter, across both charts in the split case. Independently exhaust all integer caps for every candidate union from the physical rows. At the five previously declared subject/confirmer placements, repeat the calculation for two complete held-out name pairs, requiring distinct confirmer strings and three distinct predictions per panel from the training subject map. Chart feasibility at a larger cap is descriptive and earns no lead. This calculation changes no offsets and emits no candidate from a newly named glyph.

Audit synthetic cap-four and cap-seven charts, an unbounded same-glyph contradiction, a legal duplicated confirmer string, and a legal four-position prediction covering only two different letters, along with 160 randomized small union controls seeded by 202612031437. For the tiny controls verify the cap by direct labeled-map enumeration.

## What was run

Used Python 3.9.6 with `-B`. Only the two named derived Eye files were read for ciphertext. The CSV supplied the main arrays. The independent extractor rebuilt every one of the 1,036 trigrams, including the nine frames, from physical orientation rows and checked the CSV values and base-5 digits. All 36 opening depth comparisons matched the published tree. The 1,027 body glyphs then fed both implementations. The project corpus validator's write path was unnecessary because the task's replay worked directly on the two derived files.

| Stage | Module after `python3 -B -m scripts.work.W143.` | UTC interval | Measured seconds |
| --- | --- | --- | ---: |
| Primary calibration | `run controls` | 17:40:35–17:40:48 | 12.804 |
| Primary Eye seal and grade | `run seal-eye`, then `run grade-eye` | 17:41:36–17:41:39 | 0.013 + 2.489 |
| Equality/edit certificate | `conflict_bound` | 17:44:05–17:44:39 | 34.360 |
| Later-fork calibration and Eye test | `fork_sweep controls`, `seal-eye`, `grade-eye` | 17:45:41–17:47:11 | 1.389 + 29.761 |
| Split-chart calibration and Eye test | `root_split controls`, `seal-eye`, `grade-eye` | 17:49:51–17:50:28 | 1.854 + 35.059 |
| Natural alias power | `alias_power` | 17:51:34–17:52:57 | 82.825 |
| Subject interval | `subject_envelope` | 17:53:56–17:53:57 | 0.444 |
| Alias-demand audit | `minimum_aliases` | 17:56:10–17:56:11 | 0.794 |

The three prediction stages received the subject and confirmer width, then wrote their receipts before a separate process graded the full name pairs. The shared-chart primary seal SHA-256 is `3c8ca5c4f6303a340a7b2dbd04d9994b3b7b0c1c5762256abb37b01f2d746eef`. The two diagnostic seals use the same order. No full-body plaintext, key fit, or planted recovery gate was run. [Primary seal](../../results/work/W143/predictions.json) · [Later-fork seal](../../results/work/W143/fork_predictions.json) · [Root-split seal](../../results/work/W143/root_predictions.json)

## Results

### Primary fixed offsets

| Ordered pair | Legal shared training charts | Held-out subject-only fits | Held-out confirmer-only fits | Complete held-out local fits | Joint held-out fits with training |
| --- | ---: | ---: | ---: | ---: | ---: |
| KOLMISILMÄ / SAMPO | 0 | 1/5 | 3/5 | 0/5 | 0/5 |
| KOLMISILMÄ / PAHASILMÄ | 0 | 1/5 | 4/5 | 0/5 | 0/5 |
| PAHASILMÄ / KOLMISILMÄ | 0 | 1/5 | 3/5 | 0/5 | 0/5 |

KOLMISILMÄ requires glyph 62 to name K at E1 body offset 3 and Ä at E1 offset 12. Glyph 75 must name L at E1 offset 5 and K at W2 offset 3. Independently of these conflicts, L and M each require four aliases. For PAHASILMÄ, glyph 75 must name H at E1 offset 5 and P at W2 offset 3, while A needs four aliases. The injective arm had zero legal training charts and zero local joint fits. No confirmer predictions were available to compare on the Eyes. [All fixed-offset witnesses and scores](../../results/work/W143/eye.json) · [Training alias and conflict records](../../results/work/W143/predictions.json)

The guided positives reached score 5 in 8/8 packets. The unrelated suffixes and switched confirmer charts reached score 0 in all 16 controls. The guided positives' menu tails were .016 for pair 1, .001 for pair 2 and .014 for pair 3. On the Eyes, all 999 W022 draws scored zero in both caps and gave inclusive `p = 1.000`. The draws contained 120, 913 and 144 distinct permuted confirmers, with 6, 0 and 8 draws equal to the respective originals, matching W022. Both independent graders agreed on all nominal and permuted held-out checks. [Primary controls](../../results/work/W143/controls.json) · [Permutation receipt](../../results/work/W143/eye.json)

### Follow-up results

1. **Alias budget and a bad observation.** The exact bounds below are for subject clauses alone. The 160 tiny sheets, eight physically replayed plants, cap-constrained optimization and explicit conflict search all agreed. KOLMISILMÄ has zero compatible arrangements among 453,600 multiset permutations, even with unlimited aliases. PAHASILMÄ has 5,040 compatible arrangements among 181,440 at cap three, so its original order matters. Neither calculation selects or tests alternate words as Eye text. [Bounds and component witnesses](../../results/work/W143/conflict_bounds.json)

   | Subject | Minimum omitted panel cells, cap 3 / unlimited | Minimum omitted observations after merging repeated sites, cap 3 / unlimited |
   | --- | ---: | ---: |
   | KOLMISILMÄ | 6 / 4 | 3 / 2 |
   | PAHASILMÄ | 2 / 1 | 2 / 1 |

2. **Four later starts.** At offsets 6/28, 10/32, 21/43 and 25/47 the cap-three isolated local fits numbered four of 15 held-out cells per setting. Their shared training charts all failed, and the injective arm had zero local joint fits. All 12 guided positives scored 5 in their own cell. Neither of the two sets of 12 decoys reached two-panel support. Across the 15-cell menu, all 999 letter permutations and 399 suffix shuffles scored zero on the Eyes. Both tails were 1.000 and the largest per-body rejection draw count was 19 of 128. [Later-fork results](../../results/work/W143/fork_sweep.json) · [Controls](../../results/work/W143/fork_controls.json)

3. **One chart per root branch.** Five of 15 Eye cells could train both charts at cap three. None yielded even one joint match with the lower-branch training chart. Every Eye null scored zero in both arms of the 999- and 399-packet menus. All 15 guided plants supported four or five held-out panels, and each set of 15 decoys had zero two-panel scores. Three permutations was the largest number needed to construct a supplied split-chart plant. [Root-split results](../../results/work/W143/root_split.json) · [Controls](../../results/work/W143/root_controls.json)

4. **Natural alias visibility.** All 30 conditional power checks on 3,840 simulated packets agreed with the independent exact calculation within the frozen tolerance. The lowest power at the primary starts was for SAMPO, whose three shared letters all have to be seen. With one W2 training window that pair's two-panel probability falls to 3.4%. In the first eight cases per pair, the full original-offset score and permutation-tail rule passed 0/8, 8/8 and 8/8 cases with pooled training, and 0/8, 4/8 and 4/8 with W2-only training. The eight sampled SAMPO packets all missed the two-panel requirement. [All exact and simulated powers](../../results/work/W143/alias_power.json)

   | Pair at offsets 3/25 | Pooled exact power | Pooled successes / 256 | W2-only exact power | W2-only successes / 256 |
   | --- | ---: | ---: | ---: | ---: |
   | KOLMISILMÄ / SAMPO | 35.8% | 89 | 3.4% | 8 |
   | KOLMISILMÄ / PAHASILMÄ | 98.8% | 250 | 70.0% | 182 |
   | PAHASILMÄ / KOLMISILMÄ | 98.7% | 255 | 72.3% | 191 |

5. **Subject-only opening interval.** Each chart model had 46 cells and 460 possible held-out pairs. Only PAHASILMÄ at start 12 could train a pooled chart. The root-split variant could train at 17 cells. Both models gave zero compatible held-out pairs. All 27 reused positive controls retained all ten held-out subject pairs. All 160 tiny table checks agreed, and the physical replay supplied explicit conflicts or above-cap letters for the 180 unions whose training charts existed. [Opening-interval certificates](../../results/work/W143/subject_envelope.json)

6. **Minimum alias budget.** All 460 pooled subject unions at starts 3–25 have a same-glyph conflict regardless of cap. In the split model 36 of 460 subject unions become compatible. Exactly 15 need at least four aliases, six need at least five and 15 need at least six. When the complete confirmers are required at the five declared starts, all 150 unions in each chart model have a same-glyph conflict at every cap. The independent integer-cap sweep agreed with all exact counts and the dedicated distinct-string and distinct-letter controls. [Per-union minimum caps](../../results/work/W143/minimum_aliases.json)

## Limits

The negative applies to the two literal subjects, the tested common starts, the nominated confirmer placements and the stated chart models. The subject-only bound at cap three permits any confirmer because every two-panel extension would first have to accommodate both subjects. The unbounded-cap result still requires one character per glyph in each chart and a common subject start. Independent starts per panel, other subjects, position-dependent readings and other cipher families remain open.

The training/transfer split is internal to W143. The opening depths and earlier results used information from all nine panels, and follow-ups were chosen after the reported primary failure. The conditional name permutation keeps subject conflicts fixed; its degenerate score distribution supplies no general power claim. The natural-alias result measures a supplied-chart plant law, and the small eight-packet tail subset is descriptive. These tests give no unknown-key recovery credit.

The screen finished early after the opening-interval certificate exhausted common subject placements inside W143's cap-three model and the unbounded-cap audit exhausted the five fixed complete layouts. Further widening would require a distinct placement or chart hypothesis. The 13 receipts total 728,250 bytes, and the largest is 241,920 bytes.

## Next

If independent evidence supports four or more aliases and a chart change at the root, test the 36 surviving subject unions with a separately fixed confirmer placement rule. Budget 45 minutes.

WORK_SUMMARY id=W143 verdict=NOTHING readable=no gate=none eye_data=yes minutes=25
