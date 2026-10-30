# Fresh rerun reproduction

The frozen inputs, seed blocks, dependency closure and checksums are in FREEZE.json. This rerun uses the original hard deadline, 2026-10-30 07:57:16 UTC, with 1,200 seconds reserved for delivery. `study498b.py` resolves the unchanged owned factory and public-book closure under `generated/mirror`; restore missing ignored inputs from the pinned public books and scripts using the earlier task REPRODUCE.md and match all hashes. Run commands in order with `/Users/vycdev/eyeloop/venv/bin/python` and one worker:

```
python results/repeat_erased_total_coverage_calibration_20261030/study498b.py runtime
python results/repeat_erased_total_coverage_calibration_20261030/rehearse498b.py
python results/repeat_erased_total_coverage_calibration_20261030/study498b.py calibration
python results/repeat_erased_total_coverage_calibration_20261030/study498b.py pilot
python results/repeat_erased_total_coverage_calibration_20261030/study498b.py main
python results/repeat_erased_total_coverage_calibration_20261030/report498b.py results/repeat_erased_total_coverage_calibration_20261030/rerun OUTPUT_REPORT
python results/repeat_erased_total_coverage_calibration_20261030/study498b.py rebuild
python results/repeat_erased_total_coverage_calibration_20261030/masks498b.py
```

Before each subsequent stage preserve the freeze or output seal and verify the preceding verdict. Existing destinations must be empty; make an isolated owned copy for replay rather than overwrite preserved evidence. A future fresh run needs new IDs, a new freeze and a valid new time budget. Physical and detector replay uses `node --single-threaded --v8-pool-size=1 results/repeat_erased_total_coverage_calibration_20261030/audit498.cjs PACKETS_JSONL`, with `NOITA_DATA_ROOT` set to the owned mirror and `EDIT_NAMESPACE=489000000`. Output prose was regenerated from rebuilt rows and compared byte for byte. The synthetic fixture with a hypothetical score 97 tests the comparator; 97 cannot occur for a legal detector passage.
