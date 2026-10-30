# Step 676 reproduction and scope

Run in this repository with `/Users/vycdev/eyeloop/venv/bin/python -B`, one numerical thread and Node `--single-threaded --v8-pool-size=1`. Source paths and file hashes are in AUTH and IDENTITY_CLOSURE_AUDIT; source archives and definitions must remain available at the recorded exact paths. Generated outputs are ignored and hash-listed in GENERATED_MANIFEST. The local copy of run652/core652 is used for the shared factory replay and initial report/controls, not as the independent graph or report implementation. Historical start time is fixed in both runners; for a new reproduction change it in a copied runner to a newly recorded UTC start. Use an empty task-owned generated directory and retain the original receipts.

Original executed sequence (the first four commands were shell prechecks; the run652 control replay intentionally follows the first pilot precheck):

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_lower_tail_redteam_20261030/auth676.py
node --single-threaded --v8-pool-size=1 results/disjoint_component_eye_reading_20261030/fixtures638.cjs results/disjoint_lower_tail_redteam_20261030/generated/carriers.json
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_lower_tail_redteam_20261030/rebuild676.py controls
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_lower_tail_redteam_20261030/pilot676.py
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_lower_tail_redteam_20261030/replaypilot676.py
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_lower_tail_redteam_20261030/run652.py controls
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_lower_tail_redteam_20261030/harness676.py
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_lower_tail_redteam_20261030/extra_controls676.py
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_lower_tail_redteam_20261030/forecast676.py
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_lower_tail_redteam_20261030/census676.py
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_lower_tail_redteam_20261030/validation676.py
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_lower_tail_redteam_20261030/consumer676.py
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_lower_tail_redteam_20261030/audit676.py
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_lower_tail_redteam_20261030/package676.py
```

The 4-block pilot seed replay was originally called between pilot676 and the run652 controls using `run652.replay(s, 4, 'pilot676')` serially for 582, 597, 598, 632; replaypilot676.py records that same call for reproduction. Initial archive hashes and the job audit were run as short Python snippets; their complete results are in AUTH and JOBS_AUDIT. The separate consumer was applied to the pilot *after* the census, as recorded in PILOT_REPORT_POSTHOC. This chronology is a defect: running the same commands again cannot make the original pre-main requirement true. A new valid run would need to rehearse its independent pilot consumer before its own census, with independent control evidence and newly measured component timings.

The console output, checkpoints and relevant owned generated files are retained; copied source closure receipts and replay packet comparisons are under `generated/replay/`. `package676.py` marks the historical pilot `CHRONOLOGY_DEFECT` after the run, so it is not a command to rerun before census. For the actual delivery run the staged artifact-budget and whitespace checks, commit and push were performed separately; no shared map build or shared ledger changes were made.

## Continuation and final census

The original run was continued after the owner directed completion. Its incomplete status and the out-of-order initial report remain preserved in STATUS, PILOT and the first commit. The following new scripts use the same frozen archives, arms, priors and bootstrap seed. The forecast script reproduces the exact inline formula that was executed before the final census; it charges the separately measured packet setup that the first continuation forecast missed. The final scripts create fresh `generated/final676` outputs and separate replay tags. Existing tags and directories must be absent before reproduction.

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_lower_tail_redteam_20261030/continuation_controls676.py
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_lower_tail_redteam_20261030/continuation_pilot676.py
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_lower_tail_redteam_20261030/continuation_census676.py
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_lower_tail_redteam_20261030/continuation_validation676.py
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_lower_tail_redteam_20261030/final_forecast676.py
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_lower_tail_redteam_20261030/final_census676.py
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_lower_tail_redteam_20261030/final_validation676.py
```

CONTINUATION_CONTROLS and CONTINUATION_PILOT record the full-shape independent-consumer rehearsal and pilot. FINAL_PILOT_DECISION precedes FINAL_CENSUS; FINAL_VALIDATION includes actual block/arm/book coverage and a separate saved-row report rebuild. FINAL_GENERATED_MANIFEST covers all current ignored outputs, including earlier versions. The earlier unrestricted read of the 638 note remains a disclosed scope deviation and is not erased by the rerun.
