# K2 definition (before any stage3/4 encryption)

The feature and source choices were fixed in PREDICTION.md before estimation.
K2 uses64 independent keys/machine (32 per natural alphabet;64 A22),2,040
controlled-history templates/key and the exact physical committed encoder.
Templates span16 four-wide lag groups, feasible full run lengths0..24, and
prior-run gaps absent/1/2/4/8/16. Prior lengths rotate4/8/11/16/24, truncated
only at the fork boundary. Half of feasible templates add one earlier run at
the same stated gap. All nonplanted post-fork positions are forced unequal;
their two letters are otherwise random. All current-run positions and the
next mismatch are scored. Thus exact backward depth is available in addition
to complete run length. The full raw two-body probe and key index are saved.
Forks are drawn from the36 supplied pair clocks, before drawing any key.

The sparse penalized logistic model, bins, ridge and160-iteration solver are
in PREDICTION.md and kernel897.py. Prior8 classes are0/1–3/4–6/7/8;
prior16 classes0/1–3/4–7/8–11/12–15/16; prior32 classes0/1–3 then four-wide
groups through32. Exact census counts are retained. Depth and full length have
25 explicit levels, with24+ clamped. Per-key offsets retain covariance induced
by a common key across all five output bins. Finite-iteration fits are the
estimator even when their optimization tolerance is not reached; convergence
receipts are reported and never used to select a fit or a seed.

For each packet forecast, draw512 entire keys with replacement from the fitted
key mixture, then simulate a Gaussian copula with a shared latent per pair/run.
Its per-bin correlation is estimated from adjacent current-run probe outcomes
after subtracting fitted per-key means; an equal-marginal tetrachoric mapping
uses fixed50-node quadrature. Run latents span bin boundaries; residual normals
are otherwise independent. These assumptions are tested rather than called a
proved joint cipher law. Bin means, S2 medians, LATE5 counts and packet bin
variances follow from whole simulated five-bin vectors. Cohort99% ranges use
4,096 independently resampled whole packet vectors, conditional on the actual
text-only census of each fresh source packet. No measured packet enters them.

The final KERNELS2.json byte hash, estimator code hashes and timestamp are sealed
in FREEZE.json before validation encryption. No kernel parameter is tuned on
885 tables,895 ciphertexts or fresh validation outputs. Source factories and
committed machine implementations are storage-relocated into this step only.
CMm5 graph clauses remain NOT_IDENTIFIABLE from this census; report-only.
