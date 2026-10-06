# Exact r=1 small-pool enumeration design

The implemented criterion stores each consecutive within-body return gap for label A as a bitmask of labels appearing between the two A events. A candidate pool S is legal exactly when every stored gap for every A in S intersects S. This follows because projecting a body onto S must have no adjacent repeated label; only the consecutive occurrences of each A need checking.

The synthetic control compared this criterion with literal projection for all 22,953 nonempty subsets across every length-1..7 word over three labels. On a fixed 83-label, six-body r=1 round-robin plant it enumerated all 95,367 candidate pools of sizes 1, 2, and 3. Every planted pool passed both the mask criterion and literal projection. The exact minimum candidate sizes L[a] were 1 for three labels and 2 for eighty labels in this plant.

For any actual pool P with m labels, each member a has L[a] <= m. Therefore sum over a in P of 1/L[a] >= m/m = 1. Summing this over the disjoint partition gives K <= sum_a 1/L[a], and integrality yields K <= floor(sum). This is an upper bound on pool count. It cannot exclude the broad at-most-83-pool family because a single pool accepts every r=1 stream with no adjacent equal outputs. A smaller K bound could still constrain a plaintext proposal that independently requires at least K+1 distinct classes/pools, narrowing its possible assignment.

Concrete next test after root review freezes an authorized input menu: run the same exact candidate enumeration over each actual body independently and over the combined within-body return-gap lists, then derive L and the K upper bound. Do not combine bodies across boundaries because resets between bodies are allowed. This remains a necessary bound, not an exact partitioning result; an exact set-packing/cover search is a separate enlargement.

Artifacts: `scripts/recency_small_pool_design_attempt06.py`, `results/recency_small_pool_design_v1/attempt_06/STARTED.json`, and `CONTROL_RECEIPT.json`. No actual puzzle rows, ninth-message data, private fixtures, or raw data were read.
