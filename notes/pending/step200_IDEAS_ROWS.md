# Step200 — joint tail depth, lane4

The frozen eight-scalar rank-Mahalanobis depth detects Q4 differences and a large planted joint shift, but fails its required TB3/O3 power check, so the study stops before evaluating the Eye. The121/141/166 target p values, driving Eye scalar combination and knob direction remain undetermined; no readable text appeared or was sought.

| Tier | Hypothesis / expected observation | Test | Result | Numerical receipt |
|---|---|---|---|---|
|1|An eight-scalar rank depth distinguishes TB3 from O3 before any Eye interpretation.|64 random saved queries per family, both orientations, fully recomputed LOO references; frozen median p≤.05 and≥32/64 rejection requirement.|UNCLEAR — power failure; mandatory STOP, no Eye joint-tail claim.|TB3→O3 1/64 at p≤.05, median.355422; O3→TB3 9/64, median.322266; complete n255/248.|
|1|The same frozen depth distinguishes TB3 from Q4.|Same64-query test, references TB3 n255/Q4 n128.|NOTHING about the cipher — synthetic contrast PASS.|TB3→Q4 60/64, median p.00775194; reverse0/64, median.125.|
|1|The depth detects a substantial planted dependence violation.|Shift64 saved TB3 rank vectors by6SD along the smallest covariance eigenvector, clip and map back to observed marginal quantiles.|NOTHING about the cipher — positive control PASS.|64/64 p≤.05; median.0078125; direction mainly+b/−C6, not an Eye finding or encoder knob.|
|1|A failed power pilot must not support target compatibility or misfit.|Frozen gate audit and independent calculation replay.|UNCLEAR —121/141/166 p values NOT COMPUTED; no decomposition/direction/pilot.|48 independent packet vectors agree to2.274e−13;48 depth checks to1.277e−15.|

Report: [TC_JOINT_TAIL_DEPTH_20261029.md](../TC_JOINT_TAIL_DEPTH_20261029.md).
Receipts: [PILOT](../../results/tc_joint_tail_depth_20261029/PILOT.json),
[VALIDATION](../../results/tc_joint_tail_depth_20261029/VALIDATION.json),
[PROTOCOL](../../results/tc_joint_tail_depth_20261029/PROTOCOL.md).
No shared ledger/map/AGENTS/README edit, no raw Eye access, no new recovery credit.

NEXT: Pre-register a directional rank-copula test and validate TB3/O3 power on saved synthetic packets before evaluating any published Eye scalars.
