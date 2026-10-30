# WF and SF independent engine rebuild — step 453

**Qualified numerical replay: 24/24 records agree.** No readable unknown text appeared or was sought. This is verification of exposed historical pilot cases, not a fresh confirmation, cipher signal, family exclusion, decoder, recovery-gate credit, or authorization to run the Eyes.

The 2026-10-30 03:20:30 UTC start and subsequent UTC timestamps are conservatively charged as awake time. Work ran serially with one numerical thread. Stage checkpoints: independent implementation and 54 source/protocol pin checks by 03:21:26; artificial-route rehearsal and source replay by 03:22:54; six-record pilot sealed 03:23:05 and compared by 03:23:28; 24-record seal and comparison by 03:23:40; empty rebuild and delivery followed. The six-record pilot's measured 1.275 seconds produces a doubled 24-record forecast of 10.2 seconds plus the 900-second delivery reserve. This forecast covers the timed export-to-score route, not the separately timed source regeneration or final comparison; the entire observed run and reserve fit the three-hour cap.

## Scope and independent law

The implementation in `engine453.py` follows the planner-supplied conventions, which resolve ambiguity but are not an independently discovered law. On rails `2j+rail`, N=83 with site 82 fixed by T, WF shifts a width 13/5 hole by floor(a/3), while the active traversal begins at the unshifted g+h; WF reverses its cycle between rails. SF holds the hole fixed, splits the same active traversal at floor(length/2), counter-rotates the halves and reverses them between rails. The affine deck emits at 2a, then composes with S after T; anchors are identity, generator and inverse. The supplied scalar choices specify later generator/inverse draws. Every action passes the exact universal no-double condition for every pair of readers. Deck updates and inverse label-location updates are separate implementations; every record also passes decode, re-encryption, and fixed-sigma covariance. The development tests exercise both rails, wrapped holes, split halves, inverse powers, same-action letters, noncommuting updates, and a changed-key/output control.

The authenticated 437 producer and closure pins are summarized in `INPUT_AUTH.json`. The minimal saved selector exports only trial, language, plaintext, book and source-edit metadata, affine parameters and scalar choices; it does not export producer action arrays, ciphertext, H, or scores. The separately regenerated source uses an owned adapter of the frozen TB3 factory, original fixed base-source salts, namespace 437000000, and the pinned nine-book root. All eight groups match the saved plaintext, book, edit plans and attempt counts, with rejected plans retained in the regenerated stream. This is a **conditioned shared-factory replay**, not independent source-law validation. The source factory imports shared scaffolding; no producer geometry, make function, or encoder constructs the independent actions.

## Results

| Arm | Median E8 | Median S2 | Median distinct triangle support | Joint floors |
|---|---:|---:|---:|---:|
| WF00 | 0.245952677 | 67 | 27.5 | 7/8 |
| WF11 | 0.254754098 | 57.5 | 28 | 8/8 |
| SF11 | 0.278684907 | 69.5 | 28.5 | 3/8 |

All 24 sources, action arrays and ciphertexts match the saved producer exactly; both physical engines agree. Independent 64-lag counts, S2 and E8 match all 24, as do the compared detector H, integer triangle/floor fields and joint flags; E8 agrees within 1e-9. `CASES.csv` contains all eight rows per arm. The historical detector and scalar/graph scorer are shared dependencies, not independent replications. Triangle support is separately checked by the pinned positional triangle audit, and floor/joint arithmetic is separately recomputed, including UNKNOWN closure and conflict handling. The null law and mixing are inherited and unvalidated; no nulls or fresh laws were generated.

The synthetic rehearsal passed serialization, both physical implementations, detector/scoring, arithmetic audit, numerical report and empty rebuild. Rehashed changes to geometry, deck, ciphertext, triangle support, UNKNOWN closure, floor conflict, missing/duplicate/wrong-arm rows and report text failed their corresponding consumers. The pilot and full independent products were separately hashed before comparing their corresponding producer fields; no mismatch was repaired or regraded. An empty owned directory reproduced the 24 source draws, action/ciphertext products, detector output, scores and numerical table.

**Protocol qualification:** `compare453.py`, the wrapper that maps sealed products to the historical producer fields, was written after the rehearsal freeze and after the independent pilot products were sealed. The rehearsal exercised the same independent physical, scoring, arithmetic and report consumers with complete artificial carriers and faults, but did not rehearse this exact historical-field wrapper before freeze. Thus the required pre-pilot freeze of the *entire* comparison route was not achieved. The exact numerical matches are exposed, retrospective verification and must not be presented as a fully prespecified independent replication. The independent engine code, selector, source adapter, detector wrapper and rehearsal were frozen before the pilot; comparisons were made only after their corresponding independent seals.

## Receipts and reproduction

Compact receipts, exact per-case results, the freeze, stage seals, comparison receipts and `REBUILD.json` are in `results/wf_sf_engines_independent_rebuild_20261030/`. Bulk files are ignored under `generated/` and inventoried with SHA-256 and size in `GENERATED_MANIFEST.json`; paths from the original 437 input closure are read-only. Commands, run from the repository root with `PYTHONDONTWRITEBYTECODE=1`, one numerical thread and `UV_THREADPOOL_SIZE=1`:

```sh
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_THREADPOOL_SIZE=1
python3 results/wf_sf_engines_independent_rebuild_20261030/export453.py
NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle EDIT_NAMESPACE=437000000 node --single-threaded --v8-pool-size=1 results/wf_sf_engines_independent_rebuild_20261030/source453.cjs '[437100003,437100000,437100004,437100001,437100005,437100002,437100012,437100006]' > results/wf_sf_engines_independent_rebuild_20261030/generated/source_all.jsonl
python3 results/wf_sf_engines_independent_rebuild_20261030/geometry453.py
python3 results/wf_sf_engines_independent_rebuild_20261030/route453.py rehearsal
python3 results/wf_sf_engines_independent_rebuild_20261030/run453.py freeze
python3 results/wf_sf_engines_independent_rebuild_20261030/run453.py pilot
python3 results/wf_sf_engines_independent_rebuild_20261030/compare453.py pilot
python3 results/wf_sf_engines_independent_rebuild_20261030/run453.py full
python3 results/wf_sf_engines_independent_rebuild_20261030/compare453.py full
mkdir -p results/wf_sf_engines_independent_rebuild_20261030/generated/rebuild_full
NOITA_DATA_ROOT=/Users/vycdev/code/NoitaEyePuzzle EDIT_NAMESPACE=437000000 node --single-threaded --v8-pool-size=1 results/wf_sf_engines_independent_rebuild_20261030/source453.cjs '[437100003,437100000,437100004,437100001,437100005,437100002,437100012,437100006]' > results/wf_sf_engines_independent_rebuild_20261030/generated/rebuild_full/source.jsonl
python3 results/wf_sf_engines_independent_rebuild_20261030/rebuild453.py
```

NEXT: Freeze and rehearse the complete producer-comparison wrapper on fresh synthetic carriers before an independent replication of the WF/SF laws.
