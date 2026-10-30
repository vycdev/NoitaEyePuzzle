# Regeneration

From the repository root on the same configured Mac, with the authenticated step 346 files at their recorded lane-2 paths and the Python 3.12 environment installed, run sequentially (one numerical worker; the entry sets numerical thread pools to one):

```sh
cd results/k0_classification_feature_block_attribution_20261030
rm -rf generated
mkdir generated
/Users/vycdev/eyeloop/venv/bin/python attribution394.py init
/Users/vycdev/eyeloop/venv/bin/python attribution394.py rehearsal
/Users/vycdev/eyeloop/venv/bin/python attribution394.py pilot
/Users/vycdev/eyeloop/venv/bin/python attribution394.py runfit
/Users/vycdev/eyeloop/venv/bin/python attribution394.py finish
/Users/vycdev/eyeloop/venv/bin/python closeout394.py
```

`runfit` seals every row before `finish` loads the saved named vector for ablation scoring. `finish` requires an empty rebuild directory and fails on any missing row, convergence failure, or numerical discrepancy. The initial baseline check is deliberately performed before ablations. The same machine and pinned input bytes are required for exact binary reproduction; timestamps, solver runtime fields and certificate log hashes vary. Generated manifests record the actual run, not invariant pickle bytes. The original interrupted two-row attempt, repeated pilot and clock history are not reconstructed by this clean route. No raw Eye extraction is invoked.
