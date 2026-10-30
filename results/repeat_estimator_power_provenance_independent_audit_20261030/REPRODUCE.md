# Qualified independent census reproduction

Use the authenticated, unchanged lane 1 paths recorded in the report and manifest. The script is synthetic-only and does not use Eye inputs. Run from the repository root; use an empty owned directory and one worker:

```sh
mkdir -p results/repeat_estimator_power_provenance_independent_audit_20261030/generated/reproduction/generated
cp results/repeat_estimator_power_provenance_independent_audit_20261030/audit.cjs results/repeat_estimator_power_provenance_independent_audit_20261030/generated/reproduction/audit.cjs
node --single-threaded --v8-pool-size=1 results/repeat_estimator_power_provenance_independent_audit_20261030/generated/reproduction/audit.cjs controls
node --single-threaded --v8-pool-size=1 results/repeat_estimator_power_provenance_independent_audit_20261030/generated/reproduction/audit.cjs pilot
node --single-threaded --v8-pool-size=1 results/repeat_estimator_power_provenance_independent_audit_20261030/generated/reproduction/audit.cjs census
cmp results/repeat_estimator_power_provenance_independent_audit_20261030/generated/census.json results/repeat_estimator_power_provenance_independent_audit_20261030/generated/reproduction/generated/census.json
```

The census is deterministic; pilot elapsed seconds are not. `BULK_MANIFEST.json` lists ignored generated artifacts, and `NUMERICAL_SEAL.json` predates producer table inspection. The outputs are not sufficient to certify source ancestry, all pre-pilot controls, or the producer's complete report route. Historical stop and frozen settings are unchanged.
