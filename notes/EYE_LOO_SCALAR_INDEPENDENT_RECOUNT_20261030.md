# Step 459: independent scalar recount — incomplete preflight

No Eye input was read, and no Eye deletion results were reconstructed. The requested independent recount and its deletion headlines therefore remain unverified by this step. No readable text appeared; no inference, decoder, gate credit or family exclusion is claimed.

At 2026-10-30 03:36:55 UTC the task began. During definition inspection, the executor displayed the permitted frozen MASKS.json and PASSAGES.json **before** hashing them. This violates the stipulated pin-before-read order. Their hashes were recorded immediately afterwards, at 03:37:03 UTC, but this cannot establish that they were pinned before access. The independent precommitment requirement is consequently not met. The target read was not attempted, and TABLES.json and RANKINGS.json were not opened. This is an execution error, not a discrepancy in the historical results or an external data blocker.

The pre-access plan, exact formulas, prescribed selectors and read ledger are in [PREACCESS.md](../results/eye_loo_scalar_independent_recount_20261030/PREACCESS.md). The only inspected definition files were the five task-named receipts, the canonical definition sheet and the canonical card script; the two witness files were also displayed in the order-error described above. No raw Eye source, private fixture, historical answer, corpus, solver, other lane product or historical target driver was read. No body projection or target-read marker exists.

The synthetic-only implementation in [recount.py](../results/eye_loo_scalar_independent_recount_20261030/recount.py) constructs ten sets, fixed endpoint masks, 83-bin integer histograms and rational b, bc and subset-centered C6. It checks a floating route to absolute 1e-10 / relative 1e-12, independently implements two eligible-pair/lag/run reducers, computes deltas and stable rankings, and recomputes a synthetic artifact to detect edited products. With seed 459000000 the two reducers agree on the nine-body carrier and lag 4, 5, 8, 9, 32, 33 and 64 fixtures. A planted 13-run disappears with deletion of either incident body and each deletion reduces S2 by 13. The fixed endpoint on a surviving partner remains masked; all-equal and zero-LCP pairs are excluded. Synthetic E1 has the largest absolute b change. These are instrument checks, not Eye findings.

This is **not** the required complete preflight: the witness read-order error is irreversible for this attempt; duplicate message identities, stale/subset-mask rejection, independent serialized empty-storage rebuild, clipping/no-return edge cases, explicit rehashed-corruption envelopes, run-effect final prose and a full end-to-end target/report/rebuild timing forecast have not all been implemented or established. SYNTHETIC.json's two-times figure measures only the synthetic script and is not a valid target forecast. Its target_preflight_pass is false. A fresh, clean attempt must complete these prerequisites and pre-pin witnesses before accessing them; do not run the target based on this receipt.

Reproduce the partial synthetic check from repository root:

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/eye_loo_scalar_independent_recount_20261030/recount.py
```

The ignored synthetic product was 45,170 bytes, SHA-256 `24fbdfe04969dc851d6c5287744be50a87cdd5267acddeb27488f066d7753ae2`; the elapsed-time receipt varies by run. Checkpoint at 03:38:20 UTC, 85 seconds after start; no long-running helper was started. This partial work cannot repair step 273's historical read-count deviation or establish localization, causality or significance.
