# Joint tail placement under TC+BE(3) — step200, 29 October 2026

**STOP: insufficient TB3/O3 power under the frozen primary test. The Eye's joint
placement remains UNKNOWN. No readable text appeared or was sought.** The requested
power condition prevents evaluating the Eye, decomposing a target anomaly, or
choosing a knob direction. This is a completed negative power pilot, not evidence
against TC+BE(3), a joint-tail result, or a recovery-gate result.

Owner/orchestrator step200, lane4, Tier1. Conservative UTC start
**2026-10-29T16:42:06Z**, 10,800-second limit on the owner-described never-sleeping
Mac. The method was frozen at **16:44:02.535107Z** before saved cohort contents
were opened. Its SHA256 is
`db8a630b42ad74ace8d8ad66ce8b92f97fd7ad3632d041bf4b8f921876bf2023`.
The research/independent-verification checkpoint was **16:47:00.722132Z**, charging
294.722132 seconds. Final delivery checkpoint was16:49:27.146549Z at
441.146549 charged seconds. Python syntax, local links, staged whitespace and
artifact-budget checks pass (15 results files,56,235 newly added results bytes).
[Protocol](../results/tc_joint_tail_depth_20261029/PROTOCOL.md),
[freeze](../results/tc_joint_tail_depth_20261029/FREEZE.json),
[clock](../results/tc_joint_tail_depth_20261029/CLOCK.jsonl).

## Frozen test

The eight coordinates are **b, S2, C6, E8, F_early, F_late, log-rate slope,
R_early/R_flat**, with exactly step155's definitions and missing/infinite
conventions. The protocol retains the complete formulas and published Eye
constants; E8 uses exact15/66, with historical.227 designated a descriptive
sensitivity. The published scalar constants were recorded, but no depth or rank
of the Eye was evaluated. No raw Eye arrays or Eye pair table were accessed.

The primary score is Mahalanobis depth on empirical midpoint ranks, with fixed
5% diagonal covariance shrinkage. Each cohort packet's calibration depth uses a
fully recomputed leave-one-out rank transform, centre and covariance. For an
external query, p=(1+#LOO depths no greater than query depth)/(n+1), counting ties
inclusively. This is a finite-reference LOO p, **not an exact conformal p**: the
reference for an external query has one more packet than a calibration fit.
Complete-case selection is part of the estimand; no imputation was used.

A fixed-direction approximate halfspace depth was registered as secondary:
axes, signed pairs and256 fixed Gaussian directions. It was not executed after
the primary power gate stopped the study. It cannot replace the failed primary
method retrospectively. Frozen readings were p<.01 misfit, p>.10 compatible,
otherwise inconclusive, with Holm across the three binding primary p values.
At256 packets even the smallest Holm-corrected p is3/257=.0116732, above.01;
complete-case omissions can only worsen that resolution.

## Saved-input power pilot

All3,200 canonical rows in step172's19 cohorts were authenticated against its
committed manifest and prepared, without target evaluation. Five additional
step155 source-arm cohorts supplied1,280 saved packets, including the required
O3 control: **4,480 saved rows total**, no new key/source/cipher draws. Auxiliary
O3/O1/UR/Hb/TC are explicitly outside step172's19-cohort census. These extra
source arms were prepared before the pilot; no tail or direction results were
computed for them. All inputs were available: there was no missing-data blocker.
[Input pins and counts](../results/tc_joint_tail_depth_20261029/INPUTS.json).

Pilot complete cases were **TB3 255/256**, **O3 248/256**, **Q4 128/128**. All
exclusions were undefined R_early/R_flat, one and eight respectively; there were
no infinite coordinates in these three pilot cohorts. Random query order used
seed200 and64 queries per family. Both orientations were predeclared. A contrast
required at least one orientation with median cross-p≤.05, at least32/64 cross
queries at p≤.05, and own-reference rejection frequency≤.15.

| Query family → reference | Reference n | Median cross-p | Cross p≤.05 | Own-reference p≤.05 | Frozen orientation |
|---|---:|---:|---:|---:|---|
| TB3 → O3 |248|.355421687|1/64|2/64|FAIL|
| O3 → TB3 |255|.322265625|9/64|1/64|FAIL|
| TB3 → Q4 |128|.007751938|60/64|2/64|PASS|
| Q4 → TB3 |255|.125000000|0/64|1/64|FAIL|

Thus **TB3/Q4 passes; TB3/O3 fails; the binding power gate fails**. Own-reference
rank counts are an internal calibration check, not independent false-positive
validation. Query packets remain part of their own saved cohorts; no new or
held-out replication is claimed. Exact selected indices and all256 cross-query
p values are retained in the [pilot receipt](../results/tc_joint_tail_depth_20261029/PILOT.json).

The planted joint shift passes **64/64 at p≤.05**, median p=.0078125. It moves
TB3 query ranks by six standard deviations along the reference's smallest
shrunk-covariance eigenvector, clips to observed rank bounds, then maps to nearest
observed marginal quantiles. The direction is chiefly **+b/−C6** (components
.70565/−.70554); the eigenvalue is.004996805. This is a deliberately large,
artificial dependence violation, not an encoder knob or an Eye anomaly. It shows
power against that alternative, not sensitivity to every scientifically relevant
tail placement. The failure on O3 is sufficient to stop despite this positive
control and the Q4 separation.

## Binding target results and direction

| Binding cohort | Eye joint-depth p | Holm p | Reason |
|---|---|---|---|
|121 TB3|NOT COMPUTED|NOT COMPUTED|Frozen power stop|
|141 TB3|NOT COMPUTED|NOT COMPUTED|Frozen power stop|
|166 fresh TB3|NOT COMPUTED|NOT COMPUTED|Frozen power stop|

The task says **“If it cannot, stop and report.”** The pre-registration implements
this as failure of either family contrast or the planted shift. This explicit
rule forbids Stages3–4 after the observed O3 failure. No descriptive Eye test in
the other census cohorts, pair/triple decomposition, conditional target rank,
centre-to-Eye comparison,175 extension, direction selection, or64-pair knob pilot
was run. Consequently the **driving Eye scalar combination and best knob
direction are undetermined**. The planted+b/−C6 direction above is a power
fixture only. Supplying target p values here would bypass the requested gate.

A scalar depth maps different signed coordinate configurations to one number;
rank compression also bounds distances beyond a cohort's marginal range. These
are plausible explanations for weak separation, not diagnosed causes. This
result does not establish that TB3 and O3 have equal joint distributions or that
the Eye is compatible with either family. No test was retuned after this failure.

## Independent verification and scope

Post-stop verification reconstructed **48 saved packets**,16 each from TB3,
O3 and Q4, using separate vectorized lag counts, a different algebraic C6 formula
and weighted least squares for slope. Counts and fractions match exactly;
maximum b/C6 error is2.274e−13 and slope error1.926e−16. A second rank/covariance
implementation checks48 depth/LOO cases: maximum depth error1.277e−15 and LOO
error7.217e−16. Tie, constant-coordinate, infinite-rank and Holm fixtures pass.
These checks verify the frozen calculation; they do not reopen the failed gate.
[Validation](../results/tc_joint_tail_depth_20261029/VALIDATION.json).

One serial worker, numerical pools1, no persistent helper. Every write, bulk
file and cache is repository-local under this task's generated area; other clones
were read-only. Initial filename-only discovery across results was broader than
the exact-path access rule; this is disclosed in FREEZE.json. No private fixture,
scratch contents, historical plaintext answer, raw Eye input or Eye pair table was
read or hashed. Subsequent data access used exact named authenticated paths.
Definitions and prior published155 summaries were known before freeze, so this
is informed saved-cohort analysis, not a novel blinded Eye prediction.

No installation/download, game/save/login, contact, external research post,
system/power/event-log access, setting change or intervention in another process
occurred. Shared ledgers, maps, README and AGENTS were not edited, and the map was
not rebuilt. Historical files and the98%-plus-certified-equivalence recovery gate
remain unchanged. No readable output, cipher SIGNAL, Tier2 promotion or recovery
credit follows. [Reproduction](../results/tc_joint_tail_depth_20261029/REPRODUCE.md),
[bulk manifest](../results/tc_joint_tail_depth_20261029/GENERATED_MANIFEST.json),
[lane1 handoff](pending/step200_IDEAS_ROWS.md).

NEXT: Pre-register a directional rank-copula test and validate TB3/O3 power on
saved synthetic packets before evaluating any published Eye scalars.
