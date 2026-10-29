# Step200 pre-registration — joint tail depth

Frozen before reading any cohort, 2026-10-29. Start UTC 2026-10-29T16:42:06Z;
10,800 second conservative elapsed/monotonic cap, one serial worker. No raw Eye
arrays, pair tables or fitted keys. Only previously published Eye scalars enter.
Owned paths: this results directory, notes/TC_JOINT_TAIL_DEPTH_20261029.md,
notes/pending/step200_IDEAS_ROWS.md. Other clones are read-only.

Vector order: b, S2, C6, E8, F_early, F_late, log_rate_slope,
R_early_over_R_flat. Eye=(110.9041095890411,66,32.5091324,15/66,
.06060606060606061,.5151515151515151,.010473108393564188,
.4958886780518659). E8=.227 is a historical rounded sensitivity, descriptive only.
b/C6 use the canonical opening mask (24,24,24,5,9,5,20,20,20).
S2 counts all same-clock returns at lags1–32 after first mismatch for pairs
with a nonempty common prefix. C_i/O_i bins are1–4,5–8,9–16,17–32.
E8=(C1+C2)/S2; F_early=C1/S2; F_late=C4/S2.
Slope: opportunity-weighted OLS log((C_i+.5)/O_i) on(2.5,6.5,12.5,24.5).
R_early=(C1/O1)/(sum(C2:C4)/sum(O2:O4)); R_flat=(C4/O4)/
(sum(C2:C3)/sum(O2:O3)); exact step155 missing/infinite conventions apply.
Missing any coordinate excludes that packet from joint analysis; +infinity is
valid in ordering. Report complete-case denominators and exclusions.

PRIMARY depth: rank Mahalanobis. For reference m, each coordinate is empirical
midrank u=(#reference<x + .5*#reference=x + .5)/(m+1). Reference rows use the
same rule. Fit mean and unbiased covariance of reference ranks; replace covariance
by .95*cov + .05*diag(cov), floor diagonal at1e-12. Squared distance q=(u-mean)'V^-1
(u-mean); depth=1/(1+q), smaller is more extreme. Cohort calibration uses exact
leave-one-out rank transforms and fits (Eye never included). Eye uses all complete
cohort rows. p=(1+#LOO depths<=Eye depth)/(n+1), inclusive ties. This is an empirical
LOO reference p, not an exact conformal/exchangeable p: reference sizes differ by1.
SECONDARY: fixed-direction approximate halfspace depth on the same ranks,
minimum over both sides of each projection. Directions:8 axes, all pair ±
directions, plus256 normalized Gaussian directions seed20020261029. Use inclusive
projection ties (tolerance1e-12), also calibrated LOO. This approximates Tukey depth;
report saturation/zero ties and do not choose between depths after results.

Direction: low depth is misfit. Primary p<.01 joint misfit, p>.10 compatible,
otherwise inconclusive. Apply Holm to the three binding primary p's (121,141,166)
and use corrected p for the joint claim. With n=256 the raw minimum1/257 and
three-test Holm minimum3/257>.01 make a corrected .01 rejection unattainable;
report this resolution limit without changing the rule. Other cohorts/secondary
scores are descriptive. No model exclusion or recovery credit follows.

Stage2 POWER GATE before Eye evaluation: use saved121 TB3, O3 and Q4, all complete
rows available. Deterministic random query order seed200; at most64 random packets
of each family as pseudo-Eyes against the other reference (both orientations),
compared with each query's own-cohort LOO p. A contrast separates if at least one
orientation has median cross-p<=.05 and >=50% cross-p<=.05, while own-reference
<=.05 frequency<=.15. Both contrasts must pass. Plant a substantial joint shift:
rank-transform TB3, take smallest-eigenvalue eigenvector of the frozen shrunk
covariance (first nonzero component positive), shift each of the same64 query
ranks by6*sqrt(eigenvalue) along it, clip to empirical rank bounds, map each
coordinate back through its empirical quantile. >=50% planted p<=.05 passes.
This establishes power for these alternatives, not power for every tail alternative.
If any pilot gate fails, stop before main; document outputs and stop later stages.

Stage3: analyze121/141/166 as binding; every other step172 cohort descriptively,
using172 canonical scalar rows where available, else reconstruct the exact scalar
vector from saved synthetic packets without generating new draws. Audit a fixed
subset using independent definitions. Record provenance and duplicate packets;
cohorts are not independent replications if inputs overlap. Decomposition: all28
pairs and56 triples with the SAME primary procedure, descriptive only; order by
p then names. Conditional ranks: for each coordinate fit rank-linear prediction
from the other coordinates (same shrink), compare signed LOO residuals with Eye
residual, report inclusive two tails; also condition top pairs on their complement.
These selected descriptions are not new confirmatory tests.

Stage4: rank saved knob cohorts by their median rank vector's squared distance to
Eye in121's frozen rank/covariance metric. Summarize other card-item costs from
published172 census, no retuning. A single clear direction requires a documented
one-knob contrast to121, >=20% smaller centre distance, increased Eye primary
depth, and no loss of cohort card-v3 items; if more than one independent direction
meets this rule or the contrast is confounded, skip new generation. Only if unique:
freeze exact knob and64 paired seeds under namespace200,000,000 before one paired
pilot on121 code; report paired change in depth/centre distance and card costs.
No extra pilot, search or Eye fit. If unavailable or ambiguous, skip explicitly.

Source access: definitions/metadata before freeze only; after freeze exact paths in
172 COHORT_INVENTORY/INPUT_PINS and named121/141/166 manifests, scores/packets;
no scratch traversal/private fixture/historical plaintext answer access. No raw
Eye or155 Eye-pair table reads. No external posting, game, settings or process
intervention. All task cache/temp/bulk outputs local under generated/. Preserve
all historical files and shared ledgers. Stage checkpoints and final artifact
budget, own-files commit/push required.
