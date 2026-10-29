# Return anatomy — October 29, 2026

**Frozen pilot reading: TOO WEAK.** The exact matched control is undefined for
3 of the required64 m8 packets, so neither required64-packet p-value exists.
The binding stop leaves the Eye's return attribution **UNKNOWN**: no
RETURN-CARRIED, OFF-RETURN, MIXED or FLAT classification is justified. No
readable Eye text appeared; no plaintext, key or language search was attempted.

The sole Eye attempt separately stopped at the baseline b identity assertion,
before calculating masked C6, either return share or its control distribution.
The difference was floating-point arithmetic order, not a different input.
That failure is preserved rather than silently repaired after the pilot stop.

## Scope, freeze and clock

Owner/orchestrator step108, lane1, Tier1. Start **2026-10-29T13:18:31Z**;
hard cap10,800 measured-awake seconds including delivery. The owner declares
this Mac never sleeps. [CLOCK.jsonl](../results/return_anatomy_20261029/CLOCK.jsonl)
charges the greater of UTC elapsed and monotonic elapsed, checks before stages
and records checkpoints. Research ended at **13:24:53 UTC,382.132 seconds**;
the failed identity and binding stop were explicitly documented at13:26:22.
Delivery remains under the same cap.

[PROTOCOL.json](../results/return_anatomy_20261029/PROTOCOL.json) froze at
**13:23:29.509316 UTC**, SHA-256
`684e3826906d8c7dc29a649754ea6967ed5d50bbb9907bee60660097732e5ad8`.
It pins the statistics, framing, solver-free scoring code, pilot selections,
controls, seeds, missing-value rule and readings before any new Eye
computation or masked pilot score. The committed frozen files are unchanged.
All-nine historical b/C6/S2/lag-bin information informed this task; it is not
a held-out test or a new independent structural discovery.

One single-thread Python process at a time, numerical pools1, no workers or
subagents. All commands use the explicit existing venv interpreter because
the tool shell did not expose `python` on PATH. No installation or download.
All writes are in this clone; bulk and the sole-read cache are ignored under
the task's generated directory. Other-clone data reads are read-only and
confined to the named saved-result paths. A filename lookup tried a nonexistent
lane2 script outside those paths and read no content; the local key factory
was subsequently inspected. Neither forbidden step104 nor step105 result
directory was read, searched or written. Pending ledger handoffs are handled
separately at delivery as requested.

No scratch traversal, private fixture, historical answer, game/save/login,
contact, external research post, other-process intervention, system/power
setting or event-log access occurred. The owner98%-plus-proven-equivalence
recovery gate is unchanged; this task earns no recovery credit or SIGNAL.

## Frozen definitions

Nine c1 bodies use `values[1:]`, with original zero-based indices retained.
For an eligible pair, s is its first mismatch and must satisfy0<s<the shorter
length. A return at lag k is equality at the same-clock position s+k,
k1–64; the differing position s is excluded. R is the union of both endpoints
of every such return, counting a message-position only once. N is the union
of eligible opportunity endpoints, excluding R and **every shared opening**.

The step93 opening mask removes positions below24,24,24,5,9,5,20,20,20.
Compute the same b and signed cross-message C6 after removing R; recompute
each retained message length and total N. Each of200 independent control
masks draws exactly the raw |R| per message, uniformly without replacement
from its N set. Repeated masks may overlap. A message with |R|>|N| makes
the control unavailable; no shrinking, replacement sampling or packet
substitution is allowed. The frozen shares are
`rho=(mean(C6_control)-C6_R)/C6` and its b counterpart, without clipping,
absolute denominators or sign selection. Zero denominators stay missing.

Hazard is returns/opportunities at each lag1–64; slope is unweighted OLS
with intercept over lags5–64. The literal sustained numerator uses returns
at17–64 in pairs beginning to return by8, divided by S2 at1–32, and may
exceed1. A separately frozen bounded version uses17–32. Neither new Eye
hazard result was released after the failed identity run.

Control spread was to mean the empirical central95% of200 masks, plus SD
and SE of their mean, rather than population uncertainty. The prospective
cohort table uses inclusive empirical order ranks ceil(.025n)/ceil(.975n),
with missing controls reported explicitly. Its deck cohorts are m8–m20,
BE and C3-16; other families and historical phases remain separate.

## Stage0: saved identities pass; sole Eye attempt stops

**512/512 saved packets pass**, all256 step92 armA m8 and all256 step98
armA m16. Every lag count and opportunity1–64, every bin and S2 exactly
matches both the independent unchanged step106 recount and the sealed step106
packet profiles. The centered-count pair-loop C6 agrees within1e-10 with the
new algebraic implementation. All named input packet files authenticate
against original manifest SHA-256 and byte counts. No new masked scores
were computed for the full512 during this validation.
[Saved oracles](../results/return_anatomy_20261029/SAVED_ORACLES.json).

At13:24:07.802677 UTC the authorized adapter read
`data/derived/messages.json` **once** and cached the c1 arrays. The b
calculation produced **110.90410958904113**, versus the required exact
**110.9041095890411**, a difference of about2.84e-14. C6 was
**32.509132420091284**, within the required tolerance of the published
32.50913242009133. The exact-b assertion therefore stopped the command.

The cause is the implemented arithmetic order `83*sumSquares/N-N`, whereas
the unchanged card-v2 computes `(83*sumSquares-N*N)/N`. They are equal over
real arithmetic but not necessarily binary floating point. The numerator
form should have been used and checked on saved scalar oracles before this
attempt. No masked C6, rho, rho_b or200-mask Eye control was calculated.

The initial code evaluated position classes and hazard before that assertion;
those unsealed intermediate results were lost when the process exited. This
ordering error is explicitly recorded, not described as zero new hazard
evaluations. No Eye computation was repeated and the cached arrays were not
used to complete or rescue the result. The original failed code and protocol
remain unchanged. [Failure receipt](../results/return_anatomy_20261029/FAILURE.json).

The independent synthetic pilot started after this failed attempt; the planned
arithmetic-order repair was superseded by its binding TOO WEAK stop. Thus the
intended fully completed Stage0-before-pilot order was not met. No main
inference depends on the incomplete Eye run.

## Stage1: binding pilot cannot supply its required tests

Use the first64 saved step92 m8 armA packets and first64 step101 screen UR
packets, without selection or replacement. Derive exactly64 controls by
resampling labels at original R positions independently from the same
message's retained histogram. The control retains the original R/N classes
and uses the original packet's matched-mask random seed. It tests a fixed
location intervention, not a new legal cipher. Re-detecting R after the edit
would change the intervention; it was not done.

Both comparisons require two-sided asymptotic Mann–Whitney p<.01, with tie
and continuity correction. Neither can be evaluated on the required64:

| Comparison | Required n | Available rho | Required p | Frozen result |
| --- | --- | --- | --- | --- |
| UR versus m8 |64 versus64|64 versus61|Unavailable|TOO WEAK|
| m8 versus resampled m8 |64 versus64|61 versus61|Unavailable|TOO WEAK|

The three exact-mask failures are concrete finite-set shortages:

| m8 trial | Message, zero based | Raw R | Eligible N | R actually retained by step93 |
| --- | --- | --- | --- | --- |
|92100009|4|35|34|31|
|92100018|6|40|39|26|
|92100028|8|45|32|33|

The matched resampled counterpart has the same shortage because its position
classes are fixed. No complete-case p-value was substituted, and no extra
packets were drawn. [Pilot](../results/return_anatomy_20261029/PILOT.json),
[shortages](../results/return_anatomy_20261029/PILOT_MISSING.json).

For transparency, these are the already-computed available-value summaries;
they are not a64-case power result or a rescued gate:

| Pilot group | Available /64 | rho median | Empirical central95% |
| --- | --- | --- | --- |
|m8|61|1.183335447|[-13.46821863,7.531060132]|
|Resampled m8|61|0.174459316|[-4.953822234,33.19224995]|
|UR|64|0.216940125|[-0.388160822,1.042766154]|

The resampled median moves closer to zero on the61 available cases, but the
required significance result is unavailable. Signed rho can be very large or
negative when original C6 is near zero; that behavior was frozen, not clipped.
The spread gives no basis for claiming this ratio has calibrated binding power.

There is also a definition issue exposed by the audit: R includes positions
that are post-split for one pair but still inside another pair's shared
opening. Step93 has already removed those positions, whereas N excludes
shared openings. Matching raw |R| can therefore remove more retained
positions in controls than deleting R does. The table distinguishes these
counts rather than silently redefining R. A future statistic should establish
comparable effective deletion counts before attempting another Eye attribution.

## Stages2–3: withheld under the binding stop

The intended19 separate cohorts were loaded and authenticated, with at most
256 records per cohort; none was passed to the main masked scorer. This
includes every requested finite-m/BE/C3 family and UR/SR/CH8/S01/T_v2.
[Input selection](../results/return_anatomy_20261029/INPUT_COHORTS.json)
lists exact trials. These are input receipts, not cohort results.

| Requested Eye output | Delivered status |
| --- | --- |
|rho, rho_b and control spreads|Unavailable: baseline identity stop before masked calculation|
|rho ranks in every saved cohort|NOT_RUN: binding pilot stop|
|RETURN-CARRIED / OFF-RETURN / MIXED|Not reached; UNKNOWN|
|OLS slope ranks and all-deck FLAT rule|NOT_RUN; no flat/decay conclusion|
|Sustained-share ranks|NOT_RUN|
|Numerical fixed-point/fork/alignment table and saved-plant comparison|NOT_RUN under binding stop|

The conditional theory remains useful without a numeric Eye inference. If
two right-composed deck states have constant difference Delta, and an aligned
shared continuation probes its83 sites uniformly, the return probability is
approximately `p=fix(Delta)/83`. This is conditional on aligned shared
plaintext and sufficiently representative readers; a marginal ciphertext
return rate alone does not establish either premise. Common suffix updates
preserve the difference in the appropriate label frame; unaligned text and
additional differing letters change the interpretation.

Under the idealized **unconditioned** independent distinct-endpoint random
transposition model, one point's nonconstant transition eigenvalue is
`lambda=1-2/82=40/41`. With m swaps per letter and d independent differing
input positions, a heuristic expected fixed-site count is
`f=1+82*lambda^(2*m*d)`, giving
`d=log((f-1)/82)/(2*m*log(lambda))` when1<f<83. This is an expected
random-walk inversion, not an identified integer fork length. Repeated
letters/actions, cancellations, reader bias and the actual key factory's
no-double rejection violate its simple independence assumptions.

Expected aligned opportunities for66 returns would be `66/p`; this counts
pair-position opportunities, not distinct characters or per-message suffix
length. Counts that any eventual explanation must jointly retain are the
already-published **66 returns in1–32**, **83 returns in1–64**, lag-bin counts
**4/11/17/34/17**, b≈**110.904**, and cross-message C6≈**32.509**.
These are known design inputs, not new computed results. No inferred Eye
fixed-site range, number of differing letters for m4/8/12/16/20, or model
exclusion is claimed after the stop.

## Delivery

The64 derived interventions and pilot scores are ignored bulk with SHA/size
manifest; no new full source/key plants or encoders were created. Derived
schema/range checks pass64/64. No model comparison was fitted to Eye data,
and no language/readability search was run.

[Reproduction](../results/return_anatomy_20261029/REPRODUCE.md),
[stage status](../results/return_anatomy_20261029/STAGE_STATUS.json),
[provenance](../results/return_anatomy_20261029/PROVENANCE.json),
[manifest](../results/return_anatomy_20261029/GENERATED_MANIFEST.json), and
[checks](../results/return_anatomy_20261029/CHECKS.json) preserve the stop and
delivery. Lane1 integrates every available pending ledger handoff, updates
the five-sentence plain-English summary and existing fingerprint research-map
node, builds/tests the map, checks the staged artifact budget, commits and
pushes. AGENTS.md receives no new Completed section.

NEXT: Calibrate an opening-consistent return-removal statistic on saved UR and finite-m packets, matching controls to the positions actually removed.
