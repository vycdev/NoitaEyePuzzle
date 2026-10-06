# Independent recency complement certificate audit

The audit pins the catalog and LP result to the SHA-256 values in their completion records before loading them. The exclusive start record is attempt_02/AUDIT_START.json and includes those expected hashes plus the exact verifier source hash.

The saved eligible catalog has 95,367 tested subsets and counts 2 singleton, 7 pair, and 52 triple candidates. The LP order covers exactly those 61 eligible sets. The verifier checked all 61 dual inequalities; the 83 dual values are nonnegative integers summing to 15. The saved primal is binary, selects eight eligible pairwise-disjoint subsets, and has packing weight 15. Thus the integer optimum W is exactly 15, yielding floor((83+15)/4)=24.

This audits consistency of saved artifacts only. It assumes the pinned eligible-catalog computation is correct, does not independently reconstruct its 95,367 verdicts, and does not prove a full partition with 24 classes exists. No raw input was accessed.
