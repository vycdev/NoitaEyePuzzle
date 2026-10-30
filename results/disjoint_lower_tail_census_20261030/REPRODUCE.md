# Step652 reproduction (synthetic-only)

Use `/Users/vycdev/eyeloop/venv/bin/python`, one serial worker, all numerical
thread limits1, and Node `--single-threaded --v8-pool-size=1`. The runner sets
these limits and nice10 itself. Its original UTC start is deliberately fixed.
For a later reconstruction copy these task files to a new owned output tree
and override only START in memory to a newly recorded UTC start. Never alter
historical source artifacts or write into the source clones. The four exact
archive roots, file names, included arm IDs, manifests, hashes and source
commits are recorded in INPUTS.json and DESIGN.json. No Eye material is needed.

The original commands, from the repository root, were:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_lower_tail_census_20261030/run652.py auth
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_lower_tail_census_20261030/run652.py controls
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_lower_tail_census_20261030/run652.py pilot
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_lower_tail_census_20261030/run652.py census
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_lower_tail_census_20261030/run652.py validation
/Users/vycdev/eyeloop/venv/bin/python -B results/disjoint_lower_tail_census_20261030/deliver652.py
```

Use empty owned generated storage: controls, discovery, seed replay and report
writers intentionally refuse to overwrite output directories/files. Two rejected
preparations and their single fixes are retained in PREPARATION_AUDIT.json and
generated/failures/. The bounded final controls and complete code freeze precede
the pilot. DELIVERY_AMENDMENTS records delivery-only reporting/packaging changes.
Neither historical worker drivers nor their report/ledger scripts are invoked.

For each source archive the replay builder copies only exact named files from
its IO manifest, or step597's declared582 closure plus its three named adapters,
into generated/replay/<study>/vendor. COPIED_CLOSURE receipts authenticate those
copies. Historical source/key/null seeds, arm order, source namespaces and
stage strings stay unchanged. Only destination paths and operational deadlines
change. Source seeds:582000000 for582/598,597000000 for597,632000000 for632;
worker632 also has its separate fixed632000000 key-order namespace. Its public
root remains the copied generated/public tree. Full packet JSON must match;
IO paths, timings and logs are operational, not scientific comparison fields.

Saved rows in generated/rows_<study>.json contain complete graphs and anatomy.
To rebuild the actual census JSON/Markdown/bootstrap outputs into a new empty
directory without reading any original packets:

```python
import pathlib, sys
sys.path.insert(0, 'results/disjoint_lower_tail_census_20261030')
from run652 import D, G, read
from core652 import writers
design = read(D / 'DESIGN.json')
rows = [r for s in design for r in read(G / ('rows_' + s + '.json'))]
writers(rows, design, G / 'another_empty_rebuild')
```

`deliver652.main(destination=G/'another_full_report_rebuild')` rebuilds the
complete narrative report, pending handoff and joint anatomy into an empty
owned tree. FINAL_REPORT_REBUILD.json records the original byte comparisons.
The compact632rows are split by arm under1MiB; ROW_PACKAGING records exact
reconstruction. Original row order is trial order in DESIGN, then R_6_3 and
R_6_3_NULL. All bulk has SHA-256/size entries in GENERATED_MANIFEST.json.

Delivery checks (only the three assigned paths are staged):

```sh
git diff --cached --check
/Users/vycdev/eyeloop/venv/bin/python scripts/check_artifact_budget.py
git commit -m "Describe disjoint component lower tails across four synthetic cohorts"
git -c pack.threads=1 push origin main
```

If push is rejected, use `git -c pack.threads=1 -c fetch.parallel=1 pull --rebase` followed by `git -c pack.threads=1 push origin main`.
Do not run the research-map build or edit the lane1 ledger/maps/README/AGENTS.
