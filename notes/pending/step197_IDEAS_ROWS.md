# Step197 Tier 1 handoff — lane 5

| Step | Question / frozen scope | Result | Status | Evidence |
|---|---|---|---|---|
|197.1|Full equality partitions versus return masks under actual reduced TC source/key prior; N=5* boundary extension, N=7/9/11, length scales1/2/4|Original-scale deterministic full information: N=5* 63.376–87.330 bits; N=7 50.804–86.473 bits; N=9 31.209–86.689 bits; N=11 46.465–125.693 bits; exact N=7 prefix Q/M1.034194930/.276120107 bits|UNCLEAR for N=11 recovery; no cipher SIGNAL|[Report](../FULL_PARTITION_SCALING_20261029.md), [scaling](../../results/full_partition_scaling_20261029/SCALING.json)|
|197.2|Complete N=5*/N=7 full-source posteriors;576 fresh packets, all legal key/source masses summed; equivalence-certified98% balls|Both concentration and far-equivalent ambiguity certified; posterior tables give prior-average CI and packet-level verdicts; no matched nulls or owner-gate credit|UNCLEAR for transfer to N=9/11 or Eyes|[Posterior summary](../../results/full_partition_scaling_20261029/POSTERIOR_SUMMARY.json), [witnesses](../../results/full_partition_scaling_20261029/POSTERIOR_WITNESSES.json)|
|197.3|Exact first-return marginal under TC prior via one-/two-marked-reader kernels; no ciphertext input|All small-N kernels and N=5*/N=7 mask joint cells match exact enumeration; synthetic N=83 local information 0.058341737 bits; tiny-N key-support fit underestimates83 ceiling by factor 3.731|Information result only; no cipher SIGNAL or Eye claim|[Exact mask channel](../../results/full_partition_scaling_20261029/MASK_PREFIX_EXACT.json), [marked-reader checks](../../results/full_partition_scaling_20261029/WALK_MARGINALS.json)|

Full partitions retain substantial source information, and exact small-model posteriors show that some ciphertexts concentrate while others leave distant plaintext alternatives.
N=11's 98% attainability and global minimum length remain unresolved; no readable text or Eye result appeared, and the fixed-N entropy-rate law does not establish recovery.

NEXT: Compute the exact N=11 prefix partition channel from joint reader trajectories, validating it against N=7.
