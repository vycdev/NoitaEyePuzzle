# Step 509: natural-duration letter-law isolation — incomplete preflight

This is a partial implementation, not a completed experiment. No pilot or main source group was generated, no sensitivity or family comparison was calculated, and no letter-law verdict is warranted. No unknown readable text appeared. No Eye input or cache was read or fitted, and no recovery-gate credit is claimed. Start was 2026-10-30 05:24:05 UTC; stage timestamps are in the receipt. This session did not reach the three-hour cap. The remaining work is implementation and verification, not an external-data blocker; the requested full pipeline was not completed.

The 490 closure files were compared byte for byte with commit `2f2c5f41` in the main checkout. The 490 catalogue hash and all nine exact book bytes matched. The nine book counts and equal-book order-0 vectors are in `INPUTS.json`. They use the 490 normalizer, the 27/30 alphabets including space, and equal weighting of books within language. The fixed six keys, including the WF11 affine decks, and the existing `NATURAL_K.json` mixture were inspected but not replaced. Seeds 490100000 and 490100001 belong to the inherited keys, not new sample groups.

For probabilities p and g classes, the declared candidate sampler chooses a g-subset with probability proportional to the product of its weights using a suffix elementary-symmetric-polynomial DP, then independently shuffles that subset uniformly into class order. The tuple probability is product(p)/(g! e_g(p)). A specified class has marginal p[a] e_(g-1)(p without a)/(g e_g(p)); two distinct classes have joint p[a] p[b] e_(g-2)(p without a,b)/(g(g-1)e_g(p)), with zero diagonal. Classes that share a draw use the one-class marginal at active ticks; inactive ticks use p itself. This is an order-0 surrogate, not prose. These formulas have not been frozen for a pilot.

Exact rational enumeration covers 500 cases with A=2..5, all class counts, and positive integer compositions of denominators A through A+3: 20,780 ordered tuple instances. Normalization, these marginals and uniform reduction pass. The serial sampler has reproducible SHA-256 tagged draws for subsets, shuffling and shared letters; 40,000 diagnostic ticks per class count passed coarse marginal checks, and illegal repeated, missing and out-of-range class assignments were rejected. These diagnostics are not a pilot.

A separately structured exact enumerator tested 504 three-site synthetic action/schedule cases. Full physical-deck occupancy agreed exactly with an independently computed N-squared moment recurrence; the physical first-event/risk tables also agreed with a killed relative-permutation propagation. These are small controls only; they do not validate the full-size conditional forecasts, real nine-body encoder, reducer, reporting or inference.

Still needed before any pilot: finish the actual serialized law-to-nine-body physical route and independent per-pair replay, all requested mutation and boundary checks, matched path-conditioned forecasts, output seals and empty reconstruction; predeclare and validate the physical positive-control power test and every stop/verdict branch; establish the runtime gate. Then and only then can the specified four paired pilot groups run; the 16-group main depends on its pass. No six primary contrasts, bootstrap intervals, occupancy or S2 comparisons, expectations-versus-observations, family decision, SOURCE_REQUIRED or exclusion were produced.

Reproduction commands (from repository root, single numerical thread):

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/natural_duration_letter_law_isolation_20261030/preflight509.py
/Users/vycdev/eyeloop/venv/bin/python -B results/natural_duration_letter_law_isolation_20261030/deck_controls509.py
/Users/vycdev/eyeloop/venv/bin/python -B results/natural_duration_letter_law_isolation_20261030/sampler_checks509.py
```

Each command overwrites its own receipts and appends a timestamp; it is a same-seed control replay, not a new independent experiment. No bulk files were generated. All task writes were repository-local. The historical closure and shared ledger were not modified.
