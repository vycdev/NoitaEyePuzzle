# Reproduction

Python3.12 NumPy2.5.4 SciPy1.18.1, Node24.21 and clang++ C++17; no installs. Nine hash-pinned public sources in SOURCE_AUDIT.json must be present. Main historical bulk hashes are verified against the historical manifest before use; missing bulk blocks the cross-check rather than silently substituting regeneration.

Use an isolated repository-local checkout. Preserve committed original receipts, then move aside only this task output directory locally. Update the START literal to the new run start (clock-only change), record the departure, and keep scientific settings/seeds unchanged. All new caches/temp stay under this task generated/. The frozen clock intentionally prevents a later run from masquerading as the original. Packet files use exclusive creation; never silently overwrite partial outputs. For numeric replay use saved packets/rows and the audit command, retaining original scientific receipts.

```sh
export PATH="/Users/vycdev/eyeloop/venv/bin:$PATH"
python scripts/matched_dose_redteam_20261029.py freeze
python scripts/matched_dose_redteam_20261029.py stage1
python scripts/matched_dose_redteam_20261029.py stage2
python scripts/matched_dose_redteam_20261029.py stage3
python scripts/matched_dose_redteam_20261029.py stage4
python scripts/matched_dose_redteam_closeout_20261029.py audit
python scripts/matched_dose_redteam_closeout_20261029.py report
python scripts/build_research_map.py
node tests/test_research_map.cjs
python scripts/check_artifact_budget.py
```

Stage3 extracts only the published observed.flatness scalar; omit it for a synthetic-only replay. The report command prepends the ledger and updates the existing map node, so run it only once in a reproduction checkout. A first implementation repair changed Set.size() to Set.size before the first scored packet; preserve DEVIATIONS and the original seal. Exact integer products yield identical historical scores while making tie inclusion explicit. Compare counts/features/decisions, not runtime/RSS/executable hashes. Two single-thread native workers plus waiting controller, numerical/V8/UV pools1; every child waited. All temporary/compiler caches are repository-local.
