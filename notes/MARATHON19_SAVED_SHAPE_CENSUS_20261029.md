# Marathon 19 saved-packet census: stopped before pilot

**No readable text appeared or was sought. The requested independent census was not completed.** The inventory authenticated 544 original synthetic packets and 352 separate controls, but an operator error violated the requested pre-seal suppression barrier. The first-record schema inspection printed the length of each embedded historical `H` array, and the length of its first `arrows` array, for each stage. These are historical detector-derived quantities; although the corresponding numerical score streams were not opened, showing those lengths before the new seal violated the explicit requirement to suppress embedded `H`. Consequently there is no valid blind pilot, no new seal, and no main or post-seal comparison. This is an actual protocol failure, not a missing file or a result of the ciphertext.

## Authenticated inventory

The two metadata files and all four original closed-seal files exactly match committed bytes at `7af831e985530325cc1ded6df8e49b833866c684`. All 12 authorized packet, job and I/O-manifest files match the committed generated manifest in SHA-256 and byte size, and each packet also matches its original stage seal. This is repository provenance and consistency, not an external signature. The identity inventory checks each `(arm, trial, control)` against the job expansion, rejects duplicates, checks stage and language, and checks the declared source and base-key hash fields agree among originals in each matched trial. It does not independently validate those declared hashes or physical histories.

| Stage | Original packets | Separate nulls | Original arms, each balanced EN/FI |
|---|---:|---:|---|
| Confound | 64 | 0 | K0, K1W8, K2W8, TB3; 8 EN and 8 FI each |
| Screen | 224 | 224 | K0, TB3, LF4, GC4, AG8, SH8, RS8, DS8, CT5, ME4, CY4, MJ8, BP4, MA8; 8 EN and 8 FI each |
| Calibration | 128 | 0 | K0, TB3, LF4, DS8; 16 EN and 16 FI each |
| Pilot | 128 | 128 | K0, TB3, LF4, DS8; 16 EN and 16 FI each |

The 896 identities reconcile the published 544 originals plus 352 nulls. Duplicate clean-delivery copies are not counted. These are the saved packets from the original study, not fresh draws or independent source evidence; the pilot arms were selected using the screen, so stages cannot be pooled as unselected data.

## Incomplete work and limits

The initial partial `census.py` implements direct pair masks, a separate streaming check, lag/bin/run statistics, rational b/C6 and a provisional floor calculation; its small synthetic mask and run checks pass. It is **not a validated census implementation**: the required full adapter, identity corruption tests across every table route, four marginal fixtures, detector oracle comparison, EN/FI pilot, forecasts, physical codec, reconstruction, historical comparator and eight seed replays were not completed. The canonical detector wrapper was written but not run. No original packet was measured by these new counters. The old counter implementation was inspected while preparing definitions; no historical counter was imported or run. The preliminary schema inspection was broader than the permitted value-suppressing schema extraction, as stated above.

The published Marathon 19 report describes LF4 as a paired-E8 candidate and reports no 13-run or quoted mask in its original arm groups; these are historical statements, not independently recounted here. Lag profiles, 155 marginals, six-floor hit rates, exact-13 versus at-least-13 run counts, shared-field discrepancies, and canonical-window mask statements are **unmeasured in this attempt**. The physical decode/re-encrypt, source/key semantic pairing and per-body-history verification are also unperformed. No historical score or aggregate export was opened for comparison, and no discrepancy count can be claimed.

Started 2026-10-29 20:57:50 UTC; inventory checkpoint 20:59:14 UTC. Charged UTC elapsed conservatively as awake under the stated never-sleep environment. One serial worker at a time; no subagents. No Eye input, key fit, recovered plaintext, source sweep, game, private fixture, external contact, system settings or power/event logs were accessed. No recovery-gate credit or cipher signal is claimed. See [inventory](../results/marathon19_saved_shape_census_20261029/INVENTORY.json), [checkpoint](../results/marathon19_saved_shape_census_20261029/CHECKPOINTS.json), and [reproduction](../results/marathon19_saved_shape_census_20261029/REPRODUCE.md).

NEXT: Have a new executor perform a fresh, fully blinded saved-packet census with a loader that never emits embedded historical measurement fields, retaining this failed attempt as an exposure record.
