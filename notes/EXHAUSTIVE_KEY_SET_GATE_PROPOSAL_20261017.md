# Proposed ambiguity-aware gate - October 17, 2026

Status: declined by the user at 11:43 UTC on October 17: **Keep original-key
gate**. This proposal is historical and must not be executed. The earlier
post-first-state proposal is withdrawn as insufficient.
The original four timeouts remain failures; no actual input has been released.

## Why the first proposal needed correction

The first-step proof remains valid. Its proposed post-first recovery target
does not remove all ambiguity. Distinct read selectors r do not imply distinct
physical translations b=-a*r. If two second actions v and v' have the same b,
then, for a fixed post-second deck D2,

    D1' = inverse(T_v')(D2), D0' = inverse(T_a)(D1')

can use the same first action a and a different second action. Its first output
is D2[b_v']=D2[b_v], and the second state is still D2. The complete ciphertext
is unchanged, while the post-first deck may differ outside a joint bank/deck
gauge. Moving a recovery target one fixed step later is not a general remedy.

Public example over F83: T_a(x)=4*x-12, T_v(x)=x-1, T_v'(x)=2*x-1.
Start with D0[position]=position, or alternatively D0'[position]=2*position+80.
Use actions (a,v) or (a,v'). Both emit 3,24 and reach the same post-second
deck. The post-first decks differ. The bank can be extended to 27/30 actions
with distinct nonzero selectors and distinct multipliers, defeating a joint
scaling/action-renaming identification. The script's second-step mode also
checks the 101-position case with 83 labelled cards and 18 empty slots.

The same reviewer checked this extension without private/actual input. It is
not an inference about the hidden planted cases. Under the frozen random bank
law, b values may collide even though selectors are distinct. No original
result or review receipt is overwritten by this subsequent correction.

## Proposed exact target

Keep the full original broad constraints: an arbitrary common initial deck,
at most K distinct active affine actions, zero/colliding selectors allowed,
the declared marker/header/reset/direction framing, and no skipped hole events.
Do not assume common post-first or post-second states from shared ciphertext.

For each calibration packet, explicitly enumerate the entire finite compatible
set of complete active action banks, initial decks and per-message states at
the training boundaries. Retain training-path witnesses sufficient for literal
replay and action-name alignment. Quotient only by a precisely frozen scaling
and anonymous-action renaming rule. Omit inactive padding from the representation
rather than filling arbitrary entries. A compatible fit with fewer than K
training-supported actions leaves possible unseen actions unresolved and fails
the complete-recovery gate; do not remove such fits from the family to obtain
a pass. This failure witness can stop a case without claiming exhaustive
enumeration. Unseen card coordinates likewise fail. A symbolic copy of the original constraints is not an
enumerated answer, and a list containing one successful fit is not exhaustive.

After blocking all returned normalized bank/deck/boundary tuples, the solver
must prove there are no others within the frozen budget. Validate this
enumeration/blocking construction against exhaustive independent toy oracles
before any fresh suite. Preserve the enumeration, final status, source pins,
literal replays and compact manifests; large outputs stay ignored.

A fresh case passes only if ALL conditions hold:

1. Enumeration is complete within budget, not a cap, sample or partial list.
2. The normalized original planted full bank/reset-deck/all-boundary-state
   tuple occurs in the retained set, not merely its reset-key projection.
3. Every retained active action bank is exactly the planted bank under the
   declared gauge/action-name equivalence. A compatible different bank fails.
4. Every retained boundary state predicts every withheld output correctly
   under the evaluator's known withheld action sequence. Report action-name
   alignment explicitly. Align banks, states and withheld actions with the same
   single coordinate transformation and action permutation for a whole case;
   initial-deck normalization may give reset alternatives different raw bank
   scales. Determine admissible alignments from training/key information only.
   If several bank automorphisms allow alignments, require agreement under all
   of them or mark ambiguity UNKNOWN. Do not choose a favorable alignment per
   transition or after withheld answers. Any retained disagreement fails.
5. Every retained witness passes independent materialized full-deck replay;
   all required label/action parameters have training support.

Keep at least three of four fresh passes, sealing before answer access, matched
nulls and the one actual-run rule. Fresh means a newly frozen, separately
generated suite after adequate public preflight; never regrade or retune on
the old suite. No resampling ambiguous or difficult keys. Ambiguous different
banks, disagreeing predictions, caps and incomplete enumerations do not pass.

This changes single-original-key recovery to exact bank recovery plus an
exhaustive ambiguity set with unanimous independent predictions. It does not
claim a uniquely identifiable original, a simpler solver, or likely success
within the remaining window. It may be computationally harder. The original
actual feasibility family stays unchanged. A real fit still needs substantive
readable plaintext and re-encryption; calibration is not a puzzle solution.

## Decision and execution status

The public extension ran at 11:36 UTC from source commit 6b7fa58. All four
cases passed: fields 83/101 with 27/30 actions, nine messages and 1,027 events
per case, identical complete ciphertext and differing post-first decks.
The same reviewer approved the exact-set proposal as logically sound and
nontrivial, with no claim of computational feasibility or likely success.

The user declined this replacement. The original gate remains authoritative;
no dependent campaign may use this specification. Preserve the proposal and
review as historical methodology notes, not a passed or approved test.
The research deadline remains October 19, 2026 at 08:53:13 UTC.

Root owns this proposal, the public counterexample source and compact receipts.
Read-only model-design helpers own no files. No protected/raw/private input,
old planted answer, source search, Steam login, external posting or new app
thread is involved. Track C remains reserved for the final four hours.

Public extension command, zero fresh-gate credit:

    python scripts/shared_first_key_identifiability.py --mode second-step --output results/shared_first_key_identifiability_20261017/SECOND_STEP.json
