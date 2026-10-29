# Reproduction

All steps use one serial worker and numerical pools of one. Original conservative UTC start was 2026-10-29T20:04:21Z, with a 10,800-second cap and 1,500 seconds reserved in the runtime forecast. The retained commands and scripts refer to the exact lane1 frozen pure dependencies and authenticated lane8 step234 stream named in `PREFLIGHT.json`. The source/key/read dependencies and nine books must match 271's STUDY_SEAL before repeating; the original 271 driver is never executed. The 271 internal encoder salt is preserved; source edits use `EDIT_NAMESPACE=287000000` in `pipeline.runnode`.

The historical execution sequence was:

```sh
export PYTHONDONTWRITEBYTECODE=1
/Users/vycdev/eyeloop/venv/bin/python results/fixed_arm_late_shape_replication_20261029/preflight.py
/Users/vycdev/eyeloop/venv/bin/python results/fixed_arm_late_shape_replication_20261029/freeze.py
/Users/vycdev/eyeloop/venv/bin/python results/fixed_arm_late_shape_replication_20261029/rehearsal.py
/Users/vycdev/eyeloop/venv/bin/python results/fixed_arm_late_shape_replication_20261029/pilot.py
/Users/vycdev/eyeloop/venv/bin/python results/fixed_arm_late_shape_replication_20261029/main.py
/Users/vycdev/eyeloop/venv/bin/python results/fixed_arm_late_shape_replication_20261029/audit.py
/Users/vycdev/eyeloop/venv/bin/python results/fixed_arm_late_shape_replication_20261029/audit_v2.py
/Users/vycdev/eyeloop/venv/bin/python results/fixed_arm_late_shape_replication_20261029/quantile_audit.py
/Users/vycdev/eyeloop/venv/bin/python results/fixed_arm_late_shape_replication_20261029/delivery.py
```

These are execution-history commands, not safe commands to rerun in place: packet/score writers use exclusive creation, clock is append-only, and stage deadlines are tied to the original start. `rehearsal.py` is the second, strengthened fixture rehearsal and reuses the first rehearsal's generated fixture packets and measured generation receipt. `audit.py` completed scientific assertions but its receipt write failed; `audit_v2.py` corrects that bookkeeping variable and writes to a distinct clean destination. To repeat after the deadline, make a new task-owned clone/destination, explicitly set a new start and deadline without changing the scientific rules, retain the recorded identities, and preserve all existing receipts. Such a repeat is a new operational run rather than the original pre-draw freeze.

`GENERATED_MANIFEST.json` records every retained ignored bulk file, including first audit outputs and deliberately corrupted fixtures. `STUDY_SEAL.json` pins all scientific scripts and gate receipts before main; `CLOSED_STREAM_SEAL.json` pins packets and scores before inference. `CASES.csv` contains 384 main measurement rows; `SUMMARY.json` retains total and language-stratified per-group distributions, paired distributions and conditional bootstrap intervals, pooled counts/opportunities, all 64 lags and exact sign-test fractions.
