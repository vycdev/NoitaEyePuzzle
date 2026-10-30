# Step349 reproduction

Use Python3.12 from `/Users/vycdev/eyeloop/venv/bin/python` and Apple clang++.
One computational worker; common.py sets numerical thread pools1 and all temporary/cache paths locally.
Start a fresh task-local generated directory and START.json before running; the committed START.json is historical clock evidence and must not be reused for a new elapsed-time budget.

The task used these sequential commands from the repository root:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_n9_v4_20261030/controls349.py
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_n9_v4_20261030/validate349.py
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_n9_v4_20261030/finish_stage1.py
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_n9_v4_20261030/campaign349.py
/Users/vycdev/eyeloop/venv/bin/python -B results/ciphertext_only_n9_v4_20261030/finalize349.py
```

The preliminary N7 run used `val<TAG>` output names before validate349.py was changed to `val4<TAG>` for final validation. Initial validation receipts are retained under generated/prefreeze_*.json. The final controls script always compiles the final committed search349.cpp. To reproduce only the final result, run controls349.py, trace349.py and validate349.py once, write the Stage1 checkpoint, then campaign349.py and finalize349.py; finish_stage1.py exists to preserve and document the in-session preliminary-to-final transition.

Historical sources are imported read-only using common.history(), only from exact named Python modules under full_partition_scaling_20261029 and their declared model imports. Fresh packets use the unchanged make_case(N,4,tag) generator. N7 validation reads only270 dev outputs197450000–007 and their197 exact posterior files. No Eye or private fixture data is used.

Stage1: historical failure,32 supplied/perturbed bases times3 orders,32 fresh N7 and32 fresh N9 cases times3 orders,64 small assertion cases times3 orders,16 model controls,8 N7 validation runs. Stage2's32 explicit independent seeds are in STAGE2_PROTOCOL.json; native120s/seed, whole210s with a final stage-deadline guard. Stage3/4 seeds, budgets and stopping rules are in V4_PROTOCOL.json and their per-stage protocols. Code seals precede fresh generation; output seals precede answer grading.

Timing-bounded catalogues are not bitwise replayable across processor loads. Exact conditional controls and source probabilities are bitwise/rational replayable. Input seeds and archived output hashes permit independent physical/selection audit of this run.

All generated inputs, answers, compiler products, exact leaf terms, native TSVs, source caches and full class-mass rows stay ignored and are covered by GENERATED_MANIFEST.json.
