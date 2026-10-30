# FAILED_CONTROL: stop at certificate consumption

UTC start 06:51:52; reduction and development/pilot before 06:53:06; proof and script sealed 06:53:06; full first enumeration stopped 06:53:18, all on 2026-10-30. The owner describes the Mac as never sleeping, so elapsed UTC is charged as awake; 86 seconds had elapsed. One process at a time; no numerical thread pool.

The frozen full run wrote census.json and then its certificate consumer raised `ValueError: certificate differs from independent complete regeneration`. `json.loads` returns lists while `run()` contains tuples, so the equality test rejects even an unchanged good certificate. The pilot did not exercise serialization and therefore failed to catch this before freezing. Per the explicit frozen-control stop rule the source and seal are unchanged, and the mutation checks, second empty rebuild, final certificate, 496 detailed receipt comparison and acceptance of the census are not performed. The task is incomplete, not a scientific empty result. In particular, the consumer has not demonstrated rejection of rehashed malicious claims, and the controls do not establish all requested negative cases through the final classifier. The detailed historical receipts were not opened.

The first pass's provisional cell table has 144 collision tuples (all in the 5-output, 3-input natural-plus-sign action cell); each such tuple passed the internal product-graph assertions, but the serialization and full certificate have failed and these are not certified final census counts. The pre-seal pilot reported a conservative forecast under the cap, but did not test the consumer and therefore is not a valid full-pipeline forecast. Full scientific agreement with 496 is untested. The frozen reduction in FROZEN.md is independently justified; it proves the sharp state and conditional input/output lower bounds if its displayed witness is valid. A constructive witness was found by the first pass but its final exported certificate was not reached.

Reproduce the failure from the repository root, with only standard Python 3.12, one process and no inputs:

```
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/minimum_faithful_register_escape_independent_audit_20261030/audit544.py full results/minimum_faithful_register_escape_independent_audit_20261030/generated/reproduce_failure
```

No Eye data, private fixture, historical answer, cipher fit, readable recovery or gate credit. No external source, install or other clone write. Suggested next task: fix serialization normalization in a newly frozen independent audit, include the consumer and negative controls in the pilot, and rerun the full protocol including seal, scoped comparison and empty rebuild.
