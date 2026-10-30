# Step 612 — Tier 1 handoff

The new estimator passed 47 of 48 comparisons with exact probabilities from persistent keys. One required precision check failed and the independent-key support bound remained unresolved, so no family probabilities or readable unknown text were produced.

|ID|Tier|Idea and scope|Result|Weights|Evidence|
|---|---|---|---|---|---|
|612|1|Synthetic one-step mask likelihood; K0, LF4-TC6, QT_TC6_3; no Eye fit|FAILED_CONTROL; T1 exact zeros 2/16, other bounds incomplete; T2 supported in 16/16 independent-key units; pilot/main barred|none|[Report](../MASK_RARE_EVENT_ADAPTED_20261030.md); [census](../../results/mask_rare_event_adapted_20261030/CENSUS_RESULT.json); [controls](../../results/mask_rare_event_adapted_20261030/CONTROL_TABLE.json)|
|612a|1|Exact one-step conditional-mass estimator and independent-key support qualification|Control gate FAILED_CONTROL; no iid-to-physical support inference; computational retry deviation documented|none|[Theory](../../results/mask_rare_event_adapted_20261030/ADAPTED_THEORY.md); [audit](../../results/mask_rare_event_adapted_20261030/BOUND_AUDIT.md); [replay](../../results/mask_rare_event_adapted_20261030/REPLAY.json)|

NEXT: Build a factorized exact independent-K0 T1 support census that bounds the fresh-key expected path count before another likelihood gate.
