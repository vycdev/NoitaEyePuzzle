# Discriminator ceiling study — step320

**Verdict: instrument invalid.** The required positive-control AUC was
1.000000 (threshold≥.90), but the negative-control AUC was
0.635742 (threshold≤.60). The explicit Stage2 STOP rule therefore
prohibited the frozen main and the one-eye-read stage. **No Eye input was opened,
hashed or fitted; no readable Eye plaintext appeared.** This is not any of the
four Stage4 scientific verdicts, and no indistinguishability claim is earned.

## Frozen feature bank and production

Sealed before any new population draw: **189** global-label-bijection
invariant features, P54 pair-return, T58 shared-opening-triple, S50 recurrence/context,
C27 separate card features. [THEORY.md](../results/discriminator_ceiling_20261029/THEORY.md)
gives all definitions, zero-denominator conventions, temporal/deck assumptions and
the exact ordered names; [FEATURE_SEAL.json](../results/discriminator_ceiling_20261029/FEATURE_SEAL.json)
pins them. The exact triple identity is Delta12 Delta23=Delta13; a common update
conjugates all three differences. That identity remains true for effective emission
maps in every arm. Reader alignment and previous-output exclusion govern whether a
common conjugation model predicts the observed returns; equality transitivity is
never treated as a unique persistent-deck signature.

LF3 was available from the published step304 encoder and was included. All seven arms
use the unchanged step312→271 A+BE3 source factory, c1 framing, nine real lengths and
opening tree. The eighth pilot arm is independent K0: same recipe/book/language,
trial seed+9,000,000, with fresh source and key, retained in the original group's
fold. K0/LF4/LF3 share the same source and TC8 action core within each group;
TB3-S90 retains the same TB3 key and its step312 high-source-membership realization.
Foreign factories/corpora were read-only, with explicit IO allowlists.

## Power pilot — completed and stopped

Namespace 320000000; 32 matched groups, 16 English/16 Finnish, 256 packets.
Four outer folds each contain 4 English and 4 Finnish groups; whole-group inner
four-fold CV selects L2 penalty by log loss from .01,.1,1,10,100. Every scaler
is fitted within its training fold. Companion rank-kNN uses training empirical
midranks and k=3,7,15,31 selected by inner grouped log loss. Predictions retain
the frozen direction: second arm positive; no AUC inversion or winner selection.
The primary control instrument was preregistered as all-block logistic.

|Pair|Logistic out-of-card|Logistic all|Rank-kNN out-of-card|Rank-kNN all|
|---|---:|---:|---:|---:|
|K0/FA16|1.000000|1.000000|1.000000|1.000000|
|K0/K0-independent|0.599609|0.635742|0.610840|0.657715|
|K0/LF4|0.823242|0.852539|0.849609|0.866211|
|K0/TB3|0.865234|0.877930|0.817383|0.830566|
|LF4/TB3|0.724609|0.778320|0.676758|0.721680|


These are **nested grouped-CV pilot AUCs**, not held-out main/test estimates.
The companion also fails the all-block negative control (.657715). Its positive
control is 1.000000. The out-of-card logistic negative estimate .599609 is reported,
but cannot replace the predeclared all-block control after observing the results.
No threshold, seed, feature, penalty grid or success rule was repaired or relaxed.

Synthetic context availability and consistency remain separate (counts pool
unordered within-message occurrence pairs, never cross-message contexts):

|Pilot arm|Packets with opportunities /32|Context-pair opportunities|Consistent pairs|Consistency given an opportunity|
|---|---:|---:|---:|---:|
|K0|11|13|0|0.000000|
|LF4|5|7|0|0.000000|
|LF3|8|10|0|0.000000|
|TB3|6|7|0|0.000000|
|FA16|32|679|617|0.908689|
|SR12|32|950|872|0.917895|
|TB3-S90|3|3|0|0.000000|
|K0-independent|5|6|0|0.000000|


All 256 context count pairs agree with the independent step312 counter. A zero
opportunity count supplies no evidence about conditional consistency. No Eye
context was read or recomputed.

## Required main and Eye endpoints

|Persistent pair|Main held-out out-of-card AUC /95% interval|Main held-out all-block AUC /95% interval|
|---|---|---|
|K0/LF4|NOT RUN — Stage2 STOP|NOT RUN — Stage2 STOP|
|K0/LF3|NOT RUN — Stage2 STOP|NOT RUN — Stage2 STOP|
|K0/TB3|NOT RUN — Stage2 STOP|NOT RUN — Stage2 STOP|
|LF4/LF3|NOT RUN — Stage2 STOP|NOT RUN — Stage2 STOP|
|LF4/TB3|NOT RUN — Stage2 STOP|NOT RUN — Stage2 STOP|
|LF3/TB3|NOT RUN — Stage2 STOP|NOT RUN — Stage2 STOP|

The 128 training groups and 64 sealed-test groups were not generated. Pairwise
test bootstrap intervals, ablations/strongest-block comparison, calibrated
softmax/reliability, Mahalanobis typicalities, finalizer rehearsal, FINAL_SEAL,
exclusive Eye lock/read and leave-one-out spreads are all **NOT RUN** because
the user's Stage2 rule forbids proceeding. Prepared main/finalizer code is retained
as unexecuted code, not as validation or an achieved stage. There are no Eye arm
probabilities, ranks, context opportunity/consistency counts or leave-one-out
results from this run. Published Eye context information was not re-counted.

Even a passing study could only assess these finite learners under this frozen
nine-book source/key prior, not bound ANY possible ciphertext discriminator or
prove an information-theoretic ceiling. The pilot's apparent persistent-pair
separation earns no SIGNAL, exclusion or solver-versus-discrimination conclusion
after the failed negative control. Chance sampling variation, a prior artefact
and implementation behaviour cannot be distinguished by this single failed control.

## Checks, provenance and timing

All 256 packets independently decode and physically re-encrypt,
covering 262,912 characters. All 1536
canonical scalar checks pass; four step155 marginals are compared whenever defined.
Eight packet isomorph detectors match an independent Python sliding-window replay.
The literal pre-seal fixture passes global relabelling invariance and canonical
card comparison. Independent midrank AUC calculation matches all 20 stored
classifier/feature/pair predictions. All four outer folds retain whole groups;
32 negative-control source/key pairs are distinct and 64 K0/LF core checks pass.

One freeze-closure limitation is explicit: lazy marathon7_encoders was on the
predeclared access allowlist but omitted from the initial INPUTS hash manifest.
Its runtime hash was closed with the packet stream before any analysis and is
retained in AUDIT.json; no substitution occurred. The original seals stay unchanged.
This does not repair or override the failed control.

Start 2026-10-29T21:24:15Z; feature seal 21:28:58Z; pilot start 21:29:48Z,
completed 21:30:10Z (21.295 seconds, below 30 minutes).
CLOCK.jsonl checks before/checkpoints after every completed stage and closeout;
charge uses the maximum of UTC and monotonic elapsed under the four-hour cap.
One serial worker, numerical pools 1, no installs or network fetches.
sandbox denied nice+10; inherited priority: [Errno 1] Operation not permitted. No helper remains running after closeout.

No prohibited running-step path, private fixture, scratch content, historical
answer, game/save/login, external post/contact, other process, settings or power
log was accessed. All task/cache/bulk writes stay in this repository. No shared
ledger/map/README/AGENTS edits were made; the owner-required Tier1 handoff is
notes/pending/step320_IDEAS_ROWS.md. No fitted key, recovery-gate credit or Tier2
promotion. Compact receipts include PILOT.json, PILOT_PROTOCOL.json, AUDIT.json,
PILOT_VALIDATION.json and STOP.json; generated streams remain ignored and manifested.

NEXT: Validate discriminator negative-control calibration with a prospectively frozen, fresh synthetic same-family permutation benchmark before any Eye access.
