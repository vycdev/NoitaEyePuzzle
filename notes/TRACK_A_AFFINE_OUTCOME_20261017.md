# Track A outcome - October 17, 2026

Status: calibration FAILED; affine-family question UNKNOWN. This solver
campaign ended without any Eye Message or matched-null recovery run. The
requested decisive fit or exclusion was not achieved. The overall research
window remains active until October 19 at 08:53:13 UTC.

The selected exact finite-field-log worker recovered **0 of 4** fresh complete
keys. All four returned UNKNOWN with reason `timeout` after their 850-second
solver checks, within the 900-second external caps. With no recovered key,
withheld-transition predictions were not reached; this is not a measured
zero-percent prediction accuracy.

Subsequent calibration correction, October 17 at 11:24 UTC: a reviewed proof
and six public examples show that the common unknown first action can be
absorbed into the arbitrary starting deck, outside the gate's declared gauge.
Thus its single-original-key target has an identifiability flaw as well as the
observed computational failures. No result above is revised or credited as a
pass. [Exact ambiguity, bounds and proposed grading correction](SHARED_FIRST_KEY_IDENTIFIABILITY_20261017.md).
At 11:43 UTC the user retained the original-key gate and declined its proposed
replacement. No adapted recovery target or further fitted campaign is authorized.

| Case | Deck positions | Letter actions | Worker outcome | Wall seconds | Complete key |
| --- | ---: | ---: | --- | ---: | --- |
| H01 | 83 | 27 (English plus space) | UNKNOWN: timeout | 851.109 | No |
| H02 | 83 | 30 (Finnish plus space) | UNKNOWN: timeout | 851.110 | No |
| H03 | 101, with 83 occupied | 27 (English plus space) | UNKNOWN: timeout | 851.313 | No |
| H04 | 101, with 83 occupied | 30 (Finnish plus space) | UNKNOWN: timeout | 851.266 | No |

## Scope

Each letter applies its own full-deck affine position permutation
`x -> a*x+b mod q`, then the new top is emitted. Initial label coordinates
are arbitrary and unknown. The encoded broad family permits zero or colliding
selectors; the planted positive keys use distinct nonzero selectors so their
letter streams are uniquely decodable. For 101 positions, the 18 empty slots
move with the deck; generated plaintext is conditioned on emitting occupied
slots, with no skipped emissions.

The declared future Eye framing was: c0 external metadata, c1 the first text
action, all 15 header positions processed, common initial-deck reset before
each message, forward reading, apply before read. **No real-data result covers
even that framing**, or any alternative marker, reset or reading convention.
Neither the general affine family nor its C83 semidirect C41 subgroup is
excluded. Old conditional prefix results retain their original scopes.

Each fresh case has nine streams totaling 1,027 events: 817 training events
and 210 reserved ending events. Keys were generated after protocol commit
`6d7fdb9`; all four first outputs were sealed before evaluator answer access.
The predeclared equivalence is coordinate scaling by the first observed
difference and action naming by training-first-occurrence order. No missing
parameters were filled, no case was resampled, and no source or budget changed
after answers. The 3-of-4 gate therefore blocks the entire actual/null batch.
No budget extension, new seed suite or tuning of this stopped worker follows.

## Evidence and local reproduction

- [Frozen protocol](TRACK_A_AFFINE_20261017.md) and
  [source/dependency/budget freeze](../results/affine_track_a_20261017/FREEZE.json).
- [Generation receipt](../results/affine_track_a_20261017/GATE_GENERATION.json),
  [four-output seal](../results/affine_track_a_20261017/GATE_SEALED_OUTPUTS.json)
  and [evaluation](../results/affine_track_a_20261017/GATE_RESULT.json).
- [Controller](../scripts/affine_deck_gate.py) `status` is an administrative
  view; `evaluate` rechecks committed source and artifact pins before grading.
  Do not rerun `generate` or `run` against the completed campaign.
- Exact worker commands, packet/output hashes, sizes, seed rule, dependency
  version and private evaluator location are in those receipts. Private seed
  and answer files remain outside both checkouts; ignored generated outputs
  are retained locally. Exact local re-evaluation uses those retained files.
  Public source alone does not include the hidden answer packet.

This is a failed capability check, not evidence against the puzzle's use of
affine actions. The requested affine decision remains unresolved. Track B may
consider genuinely different lower-parameter families after this bounded
attempt has ended; it does not replace or settle the open affine question.
