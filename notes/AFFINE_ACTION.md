# Shared affine coordinate probe

The Eye data has no affine-coordinate exclusion or recovered coordinate map from this probe. The finite certificate search passes through depth 6 over both fields. Exact bounded SMT returns `unknown (timeout)` for both Eye cases and for both matched plants with hidden coordinates. Supplying the true planted coordinates gives SAT and replays every registered correspondence. These results neither establish an affine decoder nor exclude one.

`python scripts/affine_action_probe.py` regenerates `results/affine_action_probe.json` using only the standard library. The observed runtime is about 0.8 seconds. Its JSON is deterministic, uses LF, and has no timing or solver telemetry. Optional SMT runs use the already isolated Z3 package; their evidence goes to the system temporary directory rather than changing the repository result. Six named trials are separately preserved with their original file hashes in `results/affine_action_solver.json`.

## Necessary condition and gauge

Let a single arbitrary initial deck label permutation be Phi, and let every action be an affine permutation of the physical coordinate field. A deck state is then Phi composed with an affine map g. An identical plaintext action window emits a fixed sequence of window-local coordinates z[k], starting from its entry state. If the two entry states are g_A and g_B, then

```
x[c_A[k]] = g_A(z[k])
x[c_B[k]] = g_B(z[k]) = (g_B o inverse(g_A))(x[c_A[k]])
```

where `x = inverse(Phi)`. Thus one injective map of all 83 ciphertext labels into F83 or F101 must make every corresponding window pair affine: `x[b] = a_j*x[a] + b_j`, with `a_j != 0`. The coefficients can differ between pairs. This is weaker than requiring a consistent action for each plaintext symbol or recovering any plaintext.

An arbitrary permutation of labels does not preserve the physical affine group, so setting `x[label]=label` is invalid. Only a global affine change of coordinates is used: choose two distinct labels and normalize their coordinates to 0 and 1. The deterministic plants use labels 0/1. SMT selects the first two labels of its largest partial map; Eye uses labels 79/57. The initial physical top is not fixed by this normalization.

This necessary condition applies with a common initial deck, and also when every initial deck differs from it by an affine coordinate map. It does not cover unrelated arbitrary per-message initial deck permutations. All registered windows exclude the leading marker. Including or omitting that marker changes the entry state but leaves the window condition necessary. All 83 labels occur in the bodies as well.

## Conditional correspondence families

All indices below are zero-based indices into the original `values`, including the leading marker. The script validates those slices against `results/nonlinear_feedback.json` before using them. E/W abbreviate east/west. Equal plaintext at each relative column is an assumption; copied ciphertext or matching equality patterns do not prove it. There are 14 pair comparisons and 205 paired columns. No additional literal prefix or resynchronization family is imported.

| Family | Reference | Other starts | Length | Action indices |
| --- | --- | --- | ---: | --- |
| first_group_core | E1:40 | E1:68, W1:40, W1:70, E2:45, E2:80 | 9 | 0-4 |
| last_group_core | E4:51 | W4:53, E5:52 | 12 | 5-6 |
| last_group_long_gap | E3:75 | E4:84, W4:87, E5:85 | 14 | 7-9 |
| last_phase1_17 | E4:48 | W4:50, E5:49 | 17 | 10-11 |
| last_phase2_30 | E4:68 | W4:71, E5:69 | 30 | 12-13 |

Each pair first becomes a consistent injective partial map on ciphertext labels. Two agreeing input/output pairs force two affine actions to be equal. In Eye, actions 5/10 agree on 47->50 and 45->57, while actions 6/11 agree on 47->7 and 45->34. Therefore there are 12 distinct action variable pairs. Action 1 fixes labels 47 and 44, so it must be identity. The JSON includes these proofs explicitly.

## Finite certificates and limits

The search composes partial maps and their inverses and checks reconstructable signed label paths. A nonidentity affine map cannot fix two points. A word with zero signed exponent sum for every generator has multiplier one, so a fixed point makes that word identity. A nontrivial translation has one orbit of length q; a nontranslation has one fixed point and all other cycles have a common length dividing q-1. Two affine words agreeing at two points must agree everywhere. The certificate verifier checks every saved path directly against the original partial maps.

For each field, the default search tests 6,759 words and retains 4,060 distinct partial maps, reaches depth 6, and does not hit the 20,000-record cap. There is no Eye certificate. Five small impossible examples per field exercise every certificate type. Both true-action controls also pass. Search signatures deduplicate identical partial maps and can discard another formal word with different exponent sums; this is a bounded search, not a completeness or extendability proof.

## Planted calibration

The plants use the exact nine Eye event lengths and exactly the registered plaintext equality graph. Unrelated event classes are assigned one of 26 plaintext symbols. The generator maintains an actual affine state, emits a selector after the symbol action, and updates that state by composition. The true coordinate map is verified against every window and independently normalized by a global affine map.

F83 uses generic affine actions with 26 distinct nonzero selector displacements and observes all 83 labels. F101 uses distinct nonidentity square-subgroup scalings with initial top 1, observes 50 labels, and fills the remaining coordinate variables with distinct unused coordinates. This subgroup control is weaker than a generic F101 calibration but is an actual affine-action cipher. The stored actions are inverses of the apply-action-then-emit convention in `scripts/affine_gak.py`; affine permutations are closed under inversion. An independent materialized-deck check encoded and decoded all 1,036 symbols of each plant using the converted actions.

## Exact SMT attempts

The optional solver uses 83 bounded distinct coordinate variables, nonzero bounded multipliers, bounded offsets, and every distinct pair of each partial map. Bit vectors are widened from 7 to 14 bits before multiplication and addition, then reduced by unsigned remainder modulo q. The maximum product plus offset is 10,100, so no overflow occurs. An alternative bounded-integer encoding is available through `--encoding int` but is not required for the result below.

| Case | True coordinates supplied | Budget | Z3 5.1.0 result |
| --- | --- | ---: | --- |
| plant83 | yes | 10 seconds | SAT, all correspondences replay |
| plant101 | yes | 10 seconds | SAT, all correspondences replay |
| plant83 | no | 30 seconds | unknown: timeout |
| plant101 | no | 30 seconds | unknown: timeout |
| eye83 | no | 30 seconds | unknown: timeout |
| eye101 | no | 30 seconds | unknown: timeout |

For example, run `python scripts/affine_action_probe.py --solver-case eye83 --timeout-ms 30000`. Use `--solver-case plant83 --fix-planted-coordinates --timeout-ms 10000` for the fixed-coordinate positive. Temporary evidence records the solver version, budget, encoding, gauge labels, aliases, outcome, and elapsed time. Solver access can require a permitted execution identity because the existing temporary package has restrictive Windows permissions.

The two-point alias and identity proofs are permanent solver background derived from all windows. Any future UNSAT core listing tracked windows is relative to that background; it must carry the corresponding alias proofs before being presented as a self-contained subset certificate. SAT would provide only a necessary coordinate candidate for the action decoder. At present no such candidate was obtained, and positive hidden-coordinate timeouts show why Eye timeouts have no exclusion force.
