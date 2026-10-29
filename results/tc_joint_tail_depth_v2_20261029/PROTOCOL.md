# Step206 directional orthant protocol

Start UTC 2026-10-29T16:53:41Z; cap 10,800 measured seconds on the owner's
never-sleeping Mac, conservatively charging UTC elapsed. One worker, numerical
pools1; priority reduction attempted but sandbox returned Operation not permitted.
Use the explicit /Users/vycdev/eyeloop/venv/bin/python (python is absent from PATH).
This replaces neither Step200 nor any historical result. No target depth was
computed in Step200 or before this registration. Published target scalars are
already known, so this is an informed descriptive test, not a blind prediction.

## Stage1 reference and exact inputs

REFERENCE.json authenticates the Step172 manifest and producer protocols.
121,141,166 use the same TC-m16-L3 law, c=.015673386, source arm A plus BE(3),
same framing/nine books. 141's independent sampler uses an exchangeable draw
order, not historical seed-to-key identity. 166 explicitly uses unchanged121.
The single binding reference is their pooled union: 768 saved rows, **766
complete**, excluding undefined R_early/R_flat at121200141 and141200226.
Arithmetic minimum p=**1/767=.001303780964797914<.01**; no multiplicity factor
for three cohorts. This is resolution, not a promise that zero-depth ties permit
that minimum. Measure the actual zero-depth floor in the pilot, never retune it.

Use Step200 study.py and depth.py only after verification against CODE_PINS.json:
study 28b58b63e6a992e3f11abdbeacf9074c5386b7ad0a474c36c65280f06b4452ab;
depth 00ec9e69922f456069608a8800f55b5659f041c50f140cb724181de5f5ff1144.
Reuse its authenticated loader, scalar/vector code and authenticated saved vectors
(b68c1b764138de19bd2158ddd6b4ef08d0580d7643e5eab0c6d037ae7317c020),
checking all3200 canonical vectors against authenticated Step172 RESCORED.jsonl.
No fresh key/source/cipher draw in any stage. Seeds only select saved row splits.
All access uses exact paths from these manifests and Step155 PROTOCOL.json;
no scratch search, raw Eye arrays/pair table, historical plaintext answer or
private fixture. All new files stay in this task's owned results/report/pending
paths, bulk/cache in generated/. Other clones read-only; shared files untouched.

## Stage2 statistic

Coordinates in fixed order: b,S2,C6,E8,F_early,F_late,log_rate_slope,
R_early_over_R_flat. Definitions and omissions are exactly Step200/155.
Complete cases exclude None/NaN in any coordinate; positive infinity is a valid
ordered value. Main eight-coordinate complete-case set also supplies the card
secondary. No imputation. Target E8 is exact15/66, not rounded .227.

For m reference rows, u_j(x)=(#ref<x + .5#ref=x + .5)/(m+1).
Reference rows get the identical mapping (average rank/(m+1)). Medians are
coordinatewise medians of these **reference ranks**, using the average of middle
ranks for even m. In coordinate j, s_j=sign(u_j(x)-median_j). A positive sign
requires u_j(ref)>=u_j(x); a negative sign requires <=. A median tie counts both
weak sides as a **union**: that coordinate imposes no restriction. This avoids
arbitrary tie breaking or selecting the smaller of two orthants. No tolerance.
T(x) is the fraction of reference packets satisfying all directional conditions.
Every reference calibration value fully removes that row and recomputes ranks,
medians, signs and T on m-1 rows. Query p=(1+#LOO T<=T(query))/(m+1), inclusive
ties. Compare integer counts by cross-multiplication, preserving exact rational
ties across m and m-1 denominators. Low p indicates low directional depth.

Each calibration row chooses its own sign with the same deterministic rule as
the query. Thus choosing the query's own orthant is part of one statistic, not
an optimization over 256 tests, and needs no extra orthant multiplicity factor.
This argument does **not** make this an exact conformal p: calibration fits have
one fewer row and dependence/ties remain. The held-out own-reference check in
Stage3 tests its empirical calibration on these saved priors only.

Primary reading: p<.01 MISFIT; p>.10 COMPATIBLE; otherwise INCONCLUSIVE.
"Compatible" means not flagged by this statistic under these priors, not model
equivalence or recovery evidence. Secondary1 is the identical orthant procedure
on first4 card coordinates; secondary2 is Step200 rank Mahalanobis depth with
5% diagonal covariance shrinkage and full LOO, comparison only. No secondary
can override the primary or failed capability gate.

## Stage3 fixed capability, before binding seal or target scoring

Sort complete pooled rows by(cohort,trial). PCG64 seed206000001 randomly permutes
them; the first floor(n/2)=383 rows are the pilot reference, the complement is a
disjoint query reservoir. Seed206000002 chooses64 from that reservoir. The full
766-row binding reference is never scored/calibrated for capability; the saved
pilot data will be included in it later, as explicitly requested, so no claim of
fresh validation of the binding population is made.

(a) Those64 unshifted TB3 queries must have p<=.05 in at most15% (at most9/64).
(b) Move the SAME64 query midpoint ranks by two **marginal rank SDs** (unbiased
SD within pilot reference) along (+b,-S2,+C6,-E8,0,0,0,0). Clip to reference
midrank bounds and map each coordinate to the nearest observed reference
midrank/value (first sorted value on distance tie). This is the rank-space SD
interpretation consistent with the requested quantile mapping and Step200.
Unchanged four coordinates retain their original query values, without
quantization. At least32/64 must have p<=.05. No physical encoder claim follows.
(c) Preselect **marathon13|screen|Q4|original**, manifest card-v5=false,
card-v3=false, before any orthant score. Select64 complete queries with seed
206000004. All are scored query->TB3 pilot reference; at least32/64 at p<=.05.
No second failing cohort can replace Q4 after the score.

O3 is descriptive only: seed206000003 splits its248 complete rows into a124-row
reference half and124-row reservoir; seed206000005 selects64 reservoir queries.
Report O3->383TB3, the same64TB3->124O3, and O3 own-reference frequency. These
queries never appear in their scoring reference. If neither cross orientation
detects >=32/64, state the test does not distinguish TB3/O3; any later Eye depth
then speaks to both equally, without asserting equal distributions.

All(a,b,c) must pass. Otherwise **STOP_CAPABILITY_FAIL**: do not seal a binding
protocol, compute Eye p/secondaries/signs/decomposition/knob ranks, or use a
secondary to proceed. The failure is a completed stage, not a data blocker.
Rehearse finalizer receipts for all four verdict branches on saved-data-derived
fixtures before the binding seal. If saved p values do not reach all branches,
inject a clearly labelled valid numerator into a saved score receipt to test
routing/serialization only. These are not scorer-power results. Also exercise
threshold equalities .01/.10 and the capability stop's Eye-null fields.

## Stage4 binding seal, conditional on capability PASS

After all finalizer rehearsals and independent scoring checks pass, seal this
protocol SHA256, code pins, input pins, pilot receipt hash and UTC. Only then
evaluate the published Eye vector ONCE against full pooled reference, along
with registered secondaries and all descriptive complete-case cohorts in172/155.
If capability fails, FREEZE.json explicitly says NOT_ELIGIBLE and target receipts
contain nulls/reason, never numeric placeholders. Do not read any raw Eye input.
Eye=(110.9041095890411,66,32.5091324,15/66,.06060606060606061,
.5151515151515151,.010473108393564188,.4958886780518659).
Report signs, midpoint ranks, reference empirical inverse-CDF 5th/95th percentiles
(ceil(.05n),ceil(.95n) order statistics), and strict beyond indicators. Separately
written scorer recomputes the primary rational p from reference rows and query;
it does not import the primary rank/depth functions. On a stop it validates
saved pilot p's only and explicitly records binding p NOT_COMPUTED.

## Stage5 descriptive direction, only after4

Drop each coordinate in turn and fully recompute primary LOO p. Describe results,
without selecting a new confirmatory test. For every saved172/155 knob cohort
(including available m,L,source A-E,QM8,O3,Q4), rank descending orthant p and by
projection toward Eye of its rank-space median displacement from TB3. Use pooled
TB3 rank transform for all medians: movement=dot(median_cohort-median_TB3,
u_Eye-median_TB3)/norm(u_Eye-median_TB3); also give residual distance and projection
fraction. Record card-v3 and each six structure floor from manifest, unavailable
as UNKNOWN. Do not treat unknown as pass. Compare like-for-like only.
On a primary misfit, name at most one documented knob/knob pair with both better
p and positive movement, favoring card-v3+all six floors, as a written later
64-pair pre-registration. Generate nothing here; ambiguous direction means NONE.

## Delivery

Task-owned scripts and receipts, independent recomputation, clock and report;
notes/pending/step206_IDEAS_ROWS.md supplies Tier1 rows and two-sentence summary.
No shared ledger/map/README/AGENTS edits or map build. Syntax/local-link/staged
whitespace/artifact-budget checks, own-files commit and push, rebase if required.
No readable text is sought; no key fitting, cipher SIGNAL, Tier2 or recovery-gate
credit. Final report preserves all failure branches and actual denominators.
