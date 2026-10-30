# Step 466 handoff

The finite fixed-ciphertext tests show that observed isomorph predicates either leave the plaintext-equality key fibre unchanged or eliminate it, while assuming equal plaintext can itself reduce the fibre. Two independent exhaustive counters and an empty-storage rebuild agree across 24 synthetic carriers and 24 replacement controls, including every plaintext-class multiplicity; no readable text appeared.

| Tier | Finding | Evidence / limits |
|---|---|---|
| 1 | Fixed-c CEI=CE when the observed predicate passes; CEI=0 otherwise. | 48 exhaustive synthetic variants, 40 passes and 8 failures, including 2 failures with CE>0; wrong full sigma always gives zero. N5/A2, N6/A2 and N6/A3 fixed-frame only; N5/A3 empty. |
| 1 | Literal plaintext equalities are separate key-dependent constraints. | 30 positive CE, 18 exhausted zeros; 17 positive CE strictly below C0; finite reductions 0–4.826214 bits. Independent class multiplicities and rebuild match. No Eye fit or gate credit. |

Report: notes/ISOMORPH_CONDITIONAL_KEY_FIBRES_INDEPENDENT_20261030.md; receipts: results/isomorph_conditional_key_fibres_independent_20261030/.
