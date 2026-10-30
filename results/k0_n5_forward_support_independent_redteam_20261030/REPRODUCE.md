# Diagnostic reproduction

The frozen implementation contains the documented receipt-count fault. Do not treat its internal PASS labels as an overall pass. In a clean checkout with this task's `generated/` absent, use one process and the listed commands from the repository root. These are the exact computation commands; the generated binaries, data, caches and temporary files stay in the ignored task directory. Review the stage gates and timing before running later stages; under the original protocol the newly discovered receipt defect requires stopping and is not regraded.

```sh
mkdir -p results/k0_n5_forward_support_independent_redteam_20261030/generated
TMPDIR="$PWD/results/k0_n5_forward_support_independent_redteam_20261030/generated" clang++ -std=c++17 -O3 results/k0_n5_forward_support_independent_redteam_20261030/census.cpp -o results/k0_n5_forward_support_independent_redteam_20261030/generated/census
/Users/vycdev/eyeloop/venv/bin/python results/k0_n5_forward_support_independent_redteam_20261030/route.py preflight
/Users/vycdev/eyeloop/venv/bin/python results/k0_n5_forward_support_independent_redteam_20261030/route.py pilot
/Users/vycdev/eyeloop/venv/bin/python results/k0_n5_forward_support_independent_redteam_20261030/route.py pilot_rebuild
/Users/vycdev/eyeloop/venv/bin/python results/k0_n5_forward_support_independent_redteam_20261030/route.py main
/Users/vycdev/eyeloop/venv/bin/python results/k0_n5_forward_support_independent_redteam_20261030/route.py replay
```

A correct audited rerun requires a new direction and a corrected, newly sealed reporting implementation; the commands above reconstruct the flawed run, not a passed audit. The pilot reconstruction loop checks 6 fixed files + 13 kernel files; the full loop checks 6 + 15. The hard-coded receipt counts are 17 and 19 respectively. The file comparisons themselves completed; the defect is in their reporting. `SCIENTIFIC_SEAL.sha256` was written before the authorized producer receipts were opened. The exposed producer aggregate figures can be inspected, but those receipts cannot reproduce a comparison of every producer-side verdict because they do not contain those verdicts.
