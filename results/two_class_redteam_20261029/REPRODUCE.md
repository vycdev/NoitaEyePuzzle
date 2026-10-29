# Step 113 reproduction and code inventory

From the repository root, using Python 3.12 with scipy and Node, set all numerical thread pools to one. The original command was:

```
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 UV_THREADPOOL_SIZE=1 /Users/vycdev/eyeloop/venv/bin/python results/two_class_redteam_20261029/step113_run.py
```

This frozen controller uses exclusive output creation and the original deadline; it cannot be rerun over the receipts, or after its original deadline, without an explicitly recorded reproduction-only adapter. Its fresh jobs and generated packets/scores are preserved by hash in GENERATED_MANIFEST.json. Inputs are the manifest-pinned lane2 step109 saved packets and score receipts, pinned code dependencies, and the nine pinned lane1 public books. The late supplemental saved-score audit was run with `python results/two_class_redteam_20261029/step113_saved_receipts.py` and its timing is recorded explicitly.

`step113_rebuild.cjs` independently rewrites key construction, ordered pull composition and fixed encoder; it shares step109 RNG, Q.source, K.makeKey reader/uniform baseline, detector, and measurement libraries. `step113_independent.py` is a byte-exact copy of step109's previously separate physical scatter decoder and independent numerical counters. The card scorer is shared unchanged from marathon8b. `step113_run.py` owns the seed allocation, mechanics, pilot permutation, sealing and aggregation. `step113_saved_receipts.py` is a post-confirmation comparison and key-regime audit, not part of the original frozen code. See PROTOCOL.json for frozen hashes and ALLOWLIST.json for authenticated inputs. No actual Eye messages are used.
