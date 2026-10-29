# Step260 reproduction

Use Python3.12 with NumPy/SciPy and one numerical thread. No network, package
installation, Eye input, fresh key draw or corpus read is needed. The exact saved
synthetic packet paths and producer-manifest hashes are in INPUTS.json. Lane8's
234 packet stream is read-only; no other clone is written.

From the repository root, choose a **nonexistent** ignored output directory:

```sh
/Users/vycdev/eyeloop/venv/bin/python -B results/fork_relative_source_kernel_20261029/reproduce.py results/fork_relative_source_kernel_20261029/generated/new_reproduction
```

The command preserves the original protocol and split, reruns the single frozen
fit, seals source-only forecasts before evaluation, evaluates all28 cells and
recounts both drift cohorts. It requires exact model coefficients, opportunity
stream hashes, packet forecasts, held-out and external results, drift tables and
verdict. Timestamps in the newly frozen model are intentionally not compared.
The clock retains the original task cap; for a later historical reproduction,
override `common.START` in a wrapper to that reproduction's start before invoking
the helper (timing metadata only, no scientific change).

The original sequence was `freeze.py`, `run.py fit`, `run.py seal`,
`run.py evaluate`, `run.py drift`, `audit.py`, the ledger fold, and delivery.
Do not rerun the historical producer drivers or overwrite sealed results.
The independent audit verifies the physical legality, source clock and all
736 packet forecasts; its1e-10 independent-sum tolerance is separately disclosed.

Large opportunity streams and the clean reproduction remain ignored under
generated/ and are indexed by GENERATED_MANIFEST.json. Compact protocols,
coefficients, per-cell validation, diagnostics and ledger receipts are committed.
