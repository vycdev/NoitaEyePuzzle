# Step 326 lane 2 handoff

The earlier failed negative control was consistent with ordinary sampling variation under the declared calibration rule. The follow-up produced partial held-out results but could not classify the Eye messages because the frozen learners failed to converge, and no readable Eye plaintext appeared.

|Tier|Hypothesis|Expected observation|Test|Result|Numbers|Report|
|---|---|---|---|---|---|---|
|1|Step 320 control failure is sampling noise|Fresh same-family null means stay near chance; old AUC lies within size-matched range|500 label permutations;40 cohorts each for32/64 and source/key splits|NOTHING (NOISE)|means 0.496167/0.491528;q95 0.652441/0.600317;old score92.5th percentile|notes/DISCRIMINATOR_CEILING_V2_20261029.md|
|1|Frozen feature bank separates persistent arms under calibrated controls|Heldout AUC exceeds null99 with Holm6;complete main permits one Eye classification|128 train/64 sealed test;all264 pair fits attempted;null path attempted|UNCLEAR|237/264 fits;27 cap failures;softmax400 cap;0/127 nulls;0 Eye reads|results/discriminator_ceiling_v2_20261029/MAIN.json|

