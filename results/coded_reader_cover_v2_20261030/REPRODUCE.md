# Step 726 reproduction and immutable stop

Use one numerical worker/thread, the absolute owner Python, and repository-local
TMPDIR/cache. Do not rerun into the delivered directory: several outputs are
exclusive creates, and historical receipts must stay unchanged. Copy the compact
implementation to a fresh owned `results/<name>/` directory first. Python scripts
resolve their own directory, so this preserves the read boundary and output scope.
All copied public-book/source hashes are in INPUTS.json. No raw Eye loader is used.

The following is the executed ordering, from the repository root, with the owned
directory shown as delivered. Prefix every Python command with
`PYTHONDONTWRITEBYTECODE=1` and use `/Users/vycdev/eyeloop/venv/bin/python`.

1. `setup726.py`, then `common726.py`: named hash-pinned source/book copies and UTC start.
2. Run `audit_factory726.cjs` with Node `--single-threaded --v8-pool-size=1`,
   `UV_THREADPOOL_SIZE=1`, `EDIT_NAMESPACE=717000000` and `NOITA_DATA_ROOT` set to
   the owned `generated/public` absolute path. The first counter insertion was
   corrected; its discarded output is retained. The delivered script is the
   corrected complete 68-call audit of the unchanged historical source.
3. Run `census726.cjs` with the same Node caps and own public path, now
   `EDIT_NAMESPACE=726000000`; then `stage1_finish726.py`. All four arms pass.
4. The original assembly used `setup_pipeline726.py`, followed by
   `controls726.py`, `toy_controls726.py`,
   `finalizer_rehearsal726.py`, `code_toys726.py`. The checklist is written before
   consumer tests. The delivered production worker additionally retains the exact
   early-return categorization/relative-deck certificates added before any packet
   generation. setup_pipeline726.py is an assembly helper; the delivered
   worker726.cjs/analysis726.py are the final pinned pre-pilot versions.
   **For regeneration from the compact delivered implementation, keep those final
   production files and do not rerun the assembly helper over them.** Its initial
   generated versions precede the documented pre-packet categorization extension.
   Run the controls directly against the delivered final files. The received
   protocol/checklist and pre-pilot code hashes identify the exact executed state.
5. Authenticate all copied hashes; run `run726.py physical`,
   `validate726.py physical`, `extra_validation726.py physical`. The16 excluded
   paired blocks include8 per language. Complete/check the checklist and seal all
   production code before the pilot; PRE_PILOT_SEAL.json preserves that boundary.
6. `run726.py pilot`, `pilot_decision726.py`, `validate726.py pilot`,
   `extra_validation726.py pilot`. The256 balanced paired blocks select
   COVER1/TOWER; both COVERL arms fail the S2 band.
7. `forecast726.py`, `power726.py`: the timing wrappers reproduce8 excluded
   complete packets identically. The largest fitting main is4096, with512 nulls
   per arm/reference and UNPOWERED_COHORT planning status. PRE_MAIN_SEAL.json
   preserves the main settings. Power uses a fixed seed and the real classifier.
8. `run726.py main` **fails** at trial726200115/TOWER protected-null generation.
   It must not be retried with different inputs, permutation, allocation or null
   law under this completed task. No main score file is created. The partial
   packet file is retained and hash-pinned.
9. `diagnose_null726.cjs` replays only the failed null to expose its exact state.
   It proves one free position25 must be18 beside fixed18 at26. It produces no
   null and no outcome score. NULL_INFEASIBILITY_CERTIFICATE.json records the
   mathematical obstruction. Raising the rejection cap cannot repair it.
10. `preserve_partial726.py` mechanically re-encrypts/decodes616 originals and
    verifies615 completed nulls, without scoring the stopped main. Delivery
    renders only saved receipts; all pending handoffs are folded as opaque bytes,
    and the shared map/tests/artifact check precede commit/push.

The task deliberately stops as FAILED_CONTROL. A corrected null feasibility
algorithm requires a new law/freeze and new direction. Do not infer zero main
corners, E, masks, ratios or language effects from the missing main score file.
The validated pilot is descriptive. There is no Eye fit or recovery-gate credit.

GENERATED_MANIFEST.json pins ignored books, key/counter bulk, rehearsal/pilot
packets/rows, true seed replays, empty rebuilds, timing samples, the unscored main
prefix and the null-state witness. Compact committed receipts do not depend on
another clone's mutable generated files after the initial authenticated copy.
