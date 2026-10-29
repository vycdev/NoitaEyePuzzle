from common import *
from features import NAMES_FEATURES,BLOCKS
def main():
 clock('Closeout before report');p=load('PILOT.json');audit=load('AUDIT.json');check=load('PILOT_VALIDATION.json');pre=load('PRECHECK.json')
 table='|Pair|Logistic out-of-card|Logistic all|Rank-kNN out-of-card|Rank-kNN all|\n|---|---:|---:|---:|---:|\n'
 for pair,r in p['results'].items():table+='|'+pair+'|'+ '|'.join(f"{r[s][k]['AUC']:.6f}" for k,s in [('logistic','out'),('logistic','all'),('knn','out'),('knn','all')])+'|\n'
 contexts=load('CONTEXT_COUNTS.json')['arms'];context_table='|Pilot arm|Packets with opportunities /32|Context-pair opportunities|Consistent pairs|Consistency given an opportunity|\n|---|---:|---:|---:|---:|\n'
 for a,c in contexts.items():context_table+=f"|{a}|{c['packets_with_opportunity']}|{c['opportunities']}|{c['consistent_pairs']}|{c['pooled_consistency']:.6f}|\n"
 body=f'''# Discriminator ceiling study — step320

**Verdict: instrument invalid.** The required positive-control AUC was
{p['positive_AUC']:.6f} (threshold≥.90), but the negative-control AUC was
{p['negative_AUC']:.6f} (threshold≤.60). The explicit Stage2 STOP rule therefore
prohibited the frozen main and the one-eye-read stage. **No Eye input was opened,
hashed or fitted; no readable Eye plaintext appeared.** This is not any of the
four Stage4 scientific verdicts, and no indistinguishability claim is earned.

## Frozen feature bank and production

Sealed before any new population draw: **{len(NAMES_FEATURES)}** global-label-bijection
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

{table}

These are **nested grouped-CV pilot AUCs**, not held-out main/test estimates.
The companion also fails the all-block negative control (.657715). Its positive
control is 1.000000. The out-of-card logistic negative estimate .599609 is reported,
but cannot replace the predeclared all-block control after observing the results.
No threshold, seed, feature, penalty grid or success rule was repaired or relaxed.

Synthetic context availability and consistency remain separate (counts pool
unordered within-message occurrence pairs, never cross-message contexts):

{context_table}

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

All {check['packets']} packets independently decode and physically re-encrypt,
covering {check['physical_reencrypted_characters']:,} characters. All {check['canonical_scalar_checks']}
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
completed 21:30:10Z ({p['elapsed_seconds']:.3f} seconds, below 30 minutes).
CLOCK.jsonl checks before/checkpoints after every completed stage and closeout;
charge uses the maximum of UTC and monotonic elapsed under the four-hour cap.
One serial worker, numerical pools 1, no installs or network fetches.
{pre['priority']}. No helper remains running after closeout.

No prohibited running-step path, private fixture, scratch content, historical
answer, game/save/login, external post/contact, other process, settings or power
log was accessed. All task/cache/bulk writes stay in this repository. No shared
ledger/map/README/AGENTS edits were made; the owner-required Tier1 handoff is
notes/pending/step320_IDEAS_ROWS.md. No fitted key, recovery-gate credit or Tier2
promotion. Compact receipts include PILOT.json, PILOT_PROTOCOL.json, AUDIT.json,
PILOT_VALIDATION.json and STOP.json; generated streams remain ignored and manifested.

NEXT: Validate discriminator negative-control calibration with a prospectively frozen, fresh synthetic same-family permutation benchmark before any Eye access.
'''
 (ROOT/'notes/DISCRIMINATOR_CEILING_20261029.md').write_text(body)
 pending='''The discriminator pilot failed its same-family negative control, so the required stop rule prevented the main study and every Eye read. No readable Eye text appeared, and the pilot does not establish whether the surviving families are distinguishable.

|Date /tier /step|Hypothesis /expected observation|Test|Result /numbers|Scope /receipt|
|---|---|---|---|---|
|2026-10-29 /Tier1 /320-feature|A broad invariant bank captures return timing, linked triple patterns and recurrence beyond the card.|Seal189 features P54/T58/S50/C27 before population draws; keep context opportunities and continuation consistency separate.|PASS mechanical checks: bijection invariance, canonical card/marginal replay;256 physical packet roundtrips /262,912 characters.|No fitted Eye key or new Eye measurement. [Theory](../results/discriminator_ceiling_20261029/THEORY.md).|
|2026-10-29 /Tier1 /320-controls|The learned instrument separates distinct mechanisms while same-family AUC stays≤.60.|32 matched groups16EN/16FI; nested grouped4-fold L2 logistic and rank-kNN; fixed independent-K0 namespace.|INSTRUMENT INVALID: primary all-block K0/FA16 AUC1.000000; K0/independent-K0 .635742>.60. Companion negative .657715. STOP unchanged.|No main/test groups generated, finalizer seal/rehearsal, Eye read, probability/rank or leave-one-out result. One declared lazy runtime dependency lacks initial hash closure; recorded without repairing original seals. [Report](DISCRIMINATOR_CEILING_20261029.md).|
|2026-10-29 /Tier1 /320-persistent-pilot|Persistent families might remain separable by temporal structure.|Same sealed pilot, exploratory out-of-card/all-block logistic AUCs.|UNCLEAR: K0/LF4 .823242/.852539; K0/TB3 .865234/.877930; LF4/TB3 .724609/.778320.|Pilot only; failed negative control earns no SIGNAL, held-out separation, information ceiling, family exclusion, Tier2 or recovery credit. [Pilot](../results/discriminator_ceiling_20261029/PILOT.json).|

NEXT: Validate discriminator negative-control calibration with a prospectively frozen, fresh synthetic same-family permutation benchmark before any Eye access.
'''
 (ROOT/'notes/pending/step320_IDEAS_ROWS.md').write_text(pending)
 manifest=[pin(q) for q in sorted(G.rglob('*')) if q.is_file() and '__pycache__' not in str(q)]
 save('GENERATED_MANIFEST.json',dict(files=manifest,regeneration='See REPRODUCE.md; do not continue past failed pilot or rerun actual-input branches.',bulk_ignored=True))
 clock('Closeout report checkpoint')
if __name__=='__main__':main()
