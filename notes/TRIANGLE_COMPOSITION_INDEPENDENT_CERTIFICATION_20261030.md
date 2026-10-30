# Independent triangle composition audit — step 460

**Partial: the abstract theorem and an independent finite string audit are complete; the requested physical pilot and 24-cell census are not.** No readable text was sought or appeared. This is synthetic only, without Eye data, a recovery gate, reader variant, or family inference.

## Proof and boundary

For exact AB, BC and AC bijections on intervals with offsets d, e−d, e, let J = I_AB ∩ (I_BC−d) ∩ I_AC. For any label x appearing at an A position t in J, exactness gives f_AB(x)=B(t+d), f_BC(f_AB(x))=C(t+e), and f_AC(x)=C(t+e). Thus the two routes agree on every distinct label realized in A(J). The maps are bijections, so the aligned B and C sets have the same cardinality. Reversing edges and permuting the three bodies gives the same argument for all six orientations. If J is empty, support is zero. This proof does not require a physical model or a 25-label floor.

Off the realized overlap, composition fails exactly if some x lies in the domains of AC and AB, AB(x) lies in the domain of BC, and AC(x) differs from BC(AB(x)). An arbitrary extension can assign unused arrows differently; unmatched previous-face states can destroy the hypotheses. Neither demonstrates disagreement on J.

## Independent finite audit

The standalone [audit](../results/triangle_composition_independent_certification_20261030/audit_460.py) enumerates all 512 ordered triples of binary strings of length three, every contiguous interval including empty intervals, all offsets, and all exact pairwise bijections. Its dictionary and pairwise-equality recognizers agree on 46,080 pair/interval evaluations. Among 1,688,768 exact, closing triangles, 51,264 have nonempty J and 1,637,504 have empty J; the sum of distinct-label support is 52,280. All 10,132,608 oriented checks have zero conflicts. This is a finite check of the proof machinery, not the requested physical domain. Semantic controls reject altered maps, intervals and offsets. The audit does not claim the full requested mutation/control suite.

A concrete closing-offset boundary witness is A=(0,0,0), B=(0,0,0), C=(0,0,1): AB and BC each use [0,1), while AC uses [2,3), all with offset zero. The first route maps 0→0→0, AC maps 0→1, and J is empty. This is an arbitrary-string witness, not an established legal physical output. It does not claim an on-overlap conflict.

## Physical-stage blocker and protocol limitation

The allowed THEORY.md says that equal histories choose equal Latin reader sites, that the previous face is temporarily excluded when in the bank, and that a positional right update follows. The 24 literal keys provide read banks, actions and history length, but neither input specifies the Latin function, history initialization, the precise timing of history/input selection, or the detailed order of reading, exclusion, and action. Multiple transition systems satisfy those descriptions. A direct and inverse implementation based on a guessed choice could agree with each other while failing to implement the intended physical law. The prior implementation is expressly prohibited before the independent full-count seal, and the allowed input list does not supply a complete written law. Therefore the physical serialized controls, empty rehearsal, pilot, forecast, 24-cell counts, physical boundary search, seal, comparison, and physical empty rebuild are **not run**. No physical completeness or agreement with step 380 is claimed. The literal definitions were projected into [KEYS.json](../results/triangle_composition_independent_certification_20261030/KEYS.json); these are 24 witnesses, not a sampled population or all legal keys.

A protocol error also occurred: while searching the named context note for the missing reader law, its lines containing step 380's aggregate toy and geometry counts were displayed before an independent physical count seal. This precludes claiming a blind same-domain comparison in this attempt even if the missing law were later supplied. The abstract audit does not reproduce that physical domain and was not tuned to those figures.

## Reproduction and clock

Start 2026-10-30 03:36:56 UTC; input checkpoint 03:37:14; abstract audit completed before 03:38:10; rebuild began 03:38:10. One serial worker, numerical pools set to one. The initial write and a deterministic rebuild use:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/triangle_composition_independent_certification_20261030/audit_460.py
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/triangle_composition_independent_certification_20261030/audit_460.py verify
```

The verify command reconstructs from the string definitions and compares the complete serialized result against ignored generated storage; it is not an empty-storage physical rebuild. [MANIFEST.json](../results/triangle_composition_independent_certification_20261030/MANIFEST.json) records the ignored receipt's size and SHA-256. No other clone was written.
