# Reproduction and checkpoints

Start 2026-10-30 13:57:45 UTC. The Mac is described as never sleeping; UTC elapsed is conservatively charged as awake. Predecessor manifest checks completed before 13:59:17; enumeration began 13:58:54 and took 10.54 s set / 0.15 s tensor. Census began 13:59:49 and took 197.53 s; independent rebuild began 14:05:51 and took 273.84 s. The requested prelaunch saved-census pilot and doubled forecast were not recorded. Delivery began 14:11 UTC, well within the three-hour cap. One early hash/compilation overlap and denied priority request are disclosed in the report.

The pinned predecessor data are in the lane-1 clone at results/marathon35_20261030/generated/main. Their SHA-256 values are jobs 136c3e7101039368278783bdeb07810bf8173a38c3277a0768260e23a84235a1, packets 520f0e77660887eff3cb72f5e3597a5a301725d6dd5e7a8d9868051b62cf862f and rows e575441af0067715b6799be7ec6e06043ba10aa6da1369ae6abb82811bde6896. All 97 entries from AUTHENTICATION.json and MAIN_FREEZE.json were checked for size and SHA-256 against this clone, with lane 1 fallback.

From the repository root, with Python 3.12/numpy and a single worker:

    D=results/digit_stabilizer_redteam_20261030
    mkdir -p "$D/generated"
    clang++ -O3 -std=c++17 "$D/group728.cpp" -o "$D/generated/group728"
    "$D/generated/group728" 5 set native > "$D/generated/group_set.txt"
    "$D/generated/group728" 5 tensor native > "$D/generated/group_tensor.txt"
    cmp "$D/generated/group_set.txt" "$D/generated/group_tensor.txt"
    /Users/vycdev/eyeloop/venv/bin/python "$D/audit728.py"
    /Users/vycdev/eyeloop/venv/bin/python "$D/mutants728.py"
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python "$D/census728.py"
    OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python "$D/rebuild728.py"

Toy invocations use each mode with arguments 2 full, 2 single, 3 full, 3 single, 3 asym and 5 single; expected counts are 8,1,216,8,8,13824. A full cube admits every coordinate permutation. A singleton fixes its value on each coordinate, giving ((n-1)!)³. For the two-cell asymmetric set at radix 3, the first two coordinates fix 0 and the third preserves {0,1}, giving 2×2×2.

For seed replay, copy the committed 710 CJS closure and reused611 tree into a new empty owned generated/replay/closure, copy its authenticated generated/public corpus tree there, and put the first eight K0 jobs from the main jobs file in closure/jobs.json. Set EDIT_NAMESPACE=710000000, NOITA_DATA_ROOT to the copied closure/generated/public, UV_THREADPOOL_SIZE=1, and run its worker710.cjs with Node --single-threaded --v8-pool-size=1, the jobs path, an unused output path and a future deadline. Compare parsed original and null packets by (id,trial) against main. The first execution lacked EDIT_NAMESPACE and disagreed; correcting the documented environment produced 16/16 exact parsed-JSON matches. No new seeds or source draws were selected.
