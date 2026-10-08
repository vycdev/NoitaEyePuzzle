# Eight-body synthetic rank-graph calibration

The frozen menu in STARTED.json was implemented: six positive plants and six iid-uniform null controls; each has eight independently reset bodies with lengths 98, 102, 117, 101, 136, 123, 118, and 119 (914 events total). Positive alphabet sizes are 20, 20, 26, 26, 30, and 30. For each positive, the shared initial deck is shuffled, A is the first plaintext symbol in every body, and all m key ranks are sampled injectively from 0..82; A's rank is random. The positive bodies share their first ciphertext label. Each null case fixes first cipher label 0 across its eight bodies.

The same exact pairwise subset-sum graph and deterministic greedy multistart clique procedure were used. Independent bitset DP verifies every claimed edge; the planted positive rank streams were checked against the affine forms and every claimed edge separates the planted ranks it represents. Full records and certificates are in controls.json; run_controls.py reproduces the generation.

Greedy clique lower bounds are 9-10 for positives with planted m=20/26/30 and 11-13 for iid nulls. On this finite generated menu they separate an inventory cap of 10 ranks or fewer from all six null tapes, while they do not exclude any of the planted 20/26/30-rank alphabets. This is a calibration observation on these controls, not a statistical guarantee or an actual-data screen. Clique sizes are valid lower bounds, not globally maximum cliques.

EXECUTION_POSTHOC.json records that the source and menu were frozen before generation, but the runner hash and execution receipt were recorded only after the run. It does not claim a preregistered runner freeze.
