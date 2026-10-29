# Step 157 lane-5 Tier 1 handoff

The unchanged step-142 N=11 generator and known-action control reproduce exactly, and an exact marginal soft source score was calibrated on eight fresh plants with 64 wrong-key controls each. The strict key-ranking gate stops at 2/8 because six plants admit identical-plaintext physical alternatives; no recovery/null search or Eye access occurred, and no readable text appeared.

| Idea / hypothesis | Expected observation | Test | Result | Numerical line |
|---|---|---|---|---|
| Step157: marginal arm-A+.12/motif/BE/opening prior ranks the true N11 physical key above prefix-matched and corrupted-action controls | True key strictly best in >=7/8 and gap grows with corruption | Frozen source likelihood; 8 fresh plants,64 controls/plant,16 prefix+48 oracle-initialized local optima; exact full-ciphertext decode | UNCLEAR / TOO WEAK for strict-key calibration; no SIGNAL | 2/8 strict best;0/512 wrong outputs better;114 same-plaintext ties,111 all-plaintext graph certificates;126 full wrong decodes;6 positive-source different texts lower by12.313–35.523nats |
| Step157: corruption supplies progressively larger source-score gaps | Median gap increases from1 to4 corrupted factors | 128 terminal local optima per level; invalid decode has infinite gap; report finite subset separately | UNCLEAR: hard-consistency attrition, no demonstrated finite source-gap growth | Extended medians0,+inf,+inf;finite medians0,0,0;full decodes69/34/5;all384 terminal optima certified in wrong-key domain |

Report: [SOFT_PRIOR_CRIB_SOLVER_20261029.md](../SOFT_PRIOR_CRIB_SOLVER_20261029.md). Receipts: [PRECHECK.json](../../results/soft_prior_crib_solver_20261029/PRECHECK.json), [CALIBRATION.json](../../results/soft_prior_crib_solver_20261029/CALIBRATION.json), [AUDIT.json](../../results/soft_prior_crib_solver_20261029/AUDIT.json), [RECOVERY.json](../../results/soft_prior_crib_solver_20261029/RECOVERY.json).

Construction correction: original t=6 prefix sampler exhausted20000 draws on excluded case157000000 before completing calibration; original seal retained, only prefix controls shortened, replacement suite157000100–107 freshly frozen. No objective/search/pass-rule tuning; both protocol hashes retained.

Implementation controls:4/4 historical packets+keys and14/14 known actions exact;160 independent probability comparisons,5 normalization checks,512 independent JavaScript key checks/18358 re-encrypted characters,882 class reconstructions pass. Recovery0attempted,accuracyN/A,nulls0attempted,N17notrun;owner98%+proven-equivalence gate unchanged and receives0credit.

NEXT: Calibrate the same source posterior on distinct plaintext equivalence classes with complete-decoding wrong-key controls at N=11, using fresh controls before any recovery rung.
