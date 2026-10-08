# Synthetic rank-graph calibration

Pinned source: results/fixed_insertion_exact_v2/solver.py, SHA-256 7bff47c0645e1580ad8e5e3ffc671c08e45b44c99748a9a300631fdf75461d86. The pure coefficient-row routine is exprs. Full generated plants and tapes, deduplicated row vectors, hex adjacency, edge certificates, and greedy clique vertex IDs are in controls.json; run_controls.py regenerates them with Python's standard library.

Twelve controls were generated: six positive fixed-key plants and six iid-uniform null tapes. Every control has two independently reset bodies sharing the first ciphertext label. Positive plaintext begins with A, A maps to rank 41, the initial deck is shuffled once per control and shared across its two reset bodies, and the remaining key is sparse and injective. Positive alphabet sizes are 20, 20, 26, 26, 30, and 30. The paired body lengths cycle through all eight supplied lengths. Negative tapes have fixed first label 0 and random uniform later labels.

All affine rows were derived from the pinned exprs routine, checked event-by-event against literal deck ranks on positive plants, and deduplicated by coefficient vector. An edge is certified only where exact subset-sum DP proves the coefficient difference has no signed zero sum. The exact DP reference checked each claimed edge. On every positive plant, every event represented by either endpoint had distinct planted ranks, so every claimed edge is respected by the planted key.

The deterministic multistart greedy clique lower bounds are positive 7-9 and iid-null 9-11. They overlap, so this calibration does not discriminate 20/26/30-rank fixed inventories from the random null. These are lower bounds from the specified greedy heuristic, not maximum clique sizes. No side bits, plaintext inference, model identification, or Eye conclusion is claimed.

