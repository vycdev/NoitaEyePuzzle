# Repeat-map threshold slope — step 689

**INCOMPLETE.** The saved inputs were authenticated and partial analysis machinery was constructed, but the required pre-pilot controls, independent report consumer, pilot and census were not completed. No threshold counts or slope are asserted. This is an execution shortfall, not evidence of a scientific discrepancy or an external data blocker. The incomplete prerequisite prevents interpreting or running the main census under the requested protocol.

The measured start was 2026-10-30 11:45:04 UTC. The input checkpoint finished at 11:48:19 UTC. The three main files match the 661 committed manifest in size and SHA-256. All 45,056 jobs, packets and rows agree on trial, arm and stage, with packet/row control, language and book identity and common per-trial source hashes. K0 and R_6_3 have 16,384 records each; the other three arms have 4,096 each. There are 4,096 common five-arm trials and 12,288 additional common K0/R_6_3 trials. [INPUTS.json](../results/repeat_map_threshold_slope_20261030/INPUTS.json) records the nine-book allocation and exact input pins. These checks do not independently rebuild the scientific fields, authenticate all factory dependencies, or establish physical encoding correctness.

The proposed independent implementation in [analysis689.py](../results/repeat_map_threshold_slope_20261030/analysis689.py) constructs passage-position union-find and BFS graphs and computes the fixed corner from saved floor and opportunity fields. It has not passed the full required controls and is not a validated analysis. The partial tests in [CONTROLS_PARTIAL.json](../results/repeat_map_threshold_slope_20261030/CONTROLS_PARTIAL.json) cover small graphs, singleton and merge behavior, floor minima, and closure conflict. The first authentication attempt failed because jobs omit the `control` field; the adapter was corrected to compare that field only between packet and row and the entire input audit was rerun. No pilot or archived-field comparison was performed after this fix.

Still required are all remaining boundary and actual mutation fixtures, the full-allocation paired-event rehearsals, a separately implemented complete report rebuild, the 18-block pilot including physical/discovery and true seed replay, its pre-census report rebuild and runtime decision, the 45,056-row census, and the 16-block physical/discovery plus eight-block seed validation and independent final tables. Therefore E counts at 100%, 95%, 90%, 80% and 70%, paired differences and the slope are **not measured**. The published 661 result and recovery gate remain unchanged. No Eye arrays were read or fitted, no new books were read, and no unknown readable text appeared.

Commands, run serially from the repository root with `/Users/vycdev/eyeloop/venv/bin/python` and `PYTHONDONTWRITEBYTECODE=1`:

```text
python results/repeat_map_threshold_slope_20261030/authenticate689.py
python -m py_compile results/repeat_map_threshold_slope_20261030/analysis689.py
python results/repeat_map_threshold_slope_20261030/controls689.py
```

No bulk output was produced; `generated/` is empty. Historical inputs were read only from lane 1; no other clone was written. The first failed authentication attempt and its fix are described above; the input receipt represents the successful full rerun.
