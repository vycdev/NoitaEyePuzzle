# Step804 reproducibility and preservation

All science uses deterministic synthetic strings. Do not execute historical
801/798/796 runners, read natural books, launch a census, or overwrite delivered
generated storage. Original inputs are the exact16 native paths in
INPUT_ALLOWLIST/DOMAIN_FREEZE, authenticated against801's generated manifest.

The successful original science sequence (non-login pipes, repository cwd) was:

```sh
mkdir -p results/interval_incidence_validator_20261101/generated/tmp results/interval_incidence_validator_20261101/generated/cache
TMPDIR="$PWD/results/interval_incidence_validator_20261101/generated/tmp" CLANG_MODULE_CACHE_PATH="$PWD/results/interval_incidence_validator_20261101/generated/cache" clang++ -std=c++17 -O1 results/interval_incidence_validator_20261101/watch804.cpp -o results/interval_incidence_validator_20261101/generated/watch804
results/interval_incidence_validator_20261101/generated/watch804 --selftest
results/interval_incidence_validator_20261101/generated/watch804 init 60 results/interval_incidence_validator_20261101/init804.py
results/interval_incidence_validator_20261101/generated/watch804 controls_numbered 300 results/interval_incidence_validator_20261101/controls804.py prepilot_controls_numbered
results/interval_incidence_validator_20261101/generated/watch804 freeze 60 results/interval_incidence_validator_20261101/freeze804.py
results/interval_incidence_validator_20261101/generated/watch804 pilot 600 results/interval_incidence_validator_20261101/stage804.py pilot
results/interval_incidence_validator_20261101/generated/watch804 main 600 results/interval_incidence_validator_20261101/stage804.py main
results/interval_incidence_validator_20261101/generated/watch804 empty 600 results/interval_incidence_validator_20261101/stage804.py empty
```

These delivered directories already exist and the scripts intentionally refuse
to replace a freeze or scientific output directory. For a new authorized replay,
copy the compact code/SPECIFICATION into a new results namespace in this clone.
Change only that copy's task-local path strings in watch804.cpp and its start
timestamp in common804.py; record those mechanical changes. D/ROOT are otherwise
derived from the copied module location. Build its own watcher and run the same
sequence with every task-local prefix replaced by the new namespace. Retain the
absolute original801 input paths, all input pins, family, thresholds, code logic,
controls and600 CPU cap. No seed or stochastic state exists. A new run records new
timings/logs/hashes; semantic certificate cores and tables must match. The native
inputs can be copied/read only from the exact manifest paths; absence is an input
blocker here because no source regeneration is authorized.

The unchanged754 bootstrap is always invoked by the watcher through absolute
/Users/vycdev/eyeloop/venv/bin/python -I -S -B. The first statement prints a marker,
then enables faulthandler. common804 immediately sets task-local TMP/cache and
one-thread numerical environment variables. No numerical package or Node is used.
The native watcher owns only newly created child handles; science workers spawn
no descendants. Its SIGTERM forwarding/selftest child is collected with wait4.
The own-worker SIGPROF timer accounts for startup/import CPU and stops at the
remaining600-second inclusive science allowance. STARTUP_STALL is<1CPU second
after90wall seconds, with at most2 fully collected relaunches; none occurred.
Final wait4 receipts, rather than the in-worker ledger's last microseconds, are
the authoritative inclusive CPU totals. Controls/startup/delivery receipts are
also retained so a stricter all-worker total can be checked.

The empty branch executes no primary constructor/scan/graph/verify. It rebuilds
scaling inputs with the separate reverse constructor, reconstructs last writes
per position, observes every literal T-window, expands edges with sets, finds
components with BFS, rebuilds weighted incidence and separately emits/parses the
table. All semantic fields except implementation-specific operation counters
are hash-compared. Lower/upper masked-letter products have their own independent
window validation; they are never promoted to complete plaintext graphs.

Delivered generated/ also preserves earlier successful pre-freeze development
rehearsals and their logs, plus the original post-science delivery failure.
The latter was a missing notes/pending directory, not a scientific/control
mismatch. Its source is generated/delivery_pre_mkdir804.py, with its original
log/collected receipt bound by DELIVERY_REPAIR.json. Do not remove an existing
pending directory to reproduce an incidental path failure. Development traces
are archival; final certificate/table regeneration is the sequence above.

The original closeout creates only this task's report/pending row/result files.
Do not run deliver804.py in a copied namespace without changing its two explicit
owned note destinations. Metadata804 records generated byte hashes/sizes and
rechecks historical/frozen pins; it does not rerun science. tmp/cache, watcher
binary, currently written metadata log/receipt and final budget log/receipts are
excluded from the generated manifest to avoid self-reference. They are checked
after exit; all other bulk outputs are listed.

After staging only the three owned path prefixes, run the unchanged artifact
checker through budget804.py (which supplies per-command Git thread/maintenance
options to the checker's metadata subprocesses):

```sh
results/interval_incidence_validator_20261101/generated/watch804 budget 300 results/interval_incidence_validator_20261101/budget804.py
git -c pack.threads=1 -c index.threads=1 -c maintenance.auto=false -c gc.auto=0 commit -m "Prove complete interval-incidence checker with residual scan (step804)"
git -c pack.threads=1 -c index.threads=1 -c maintenance.auto=false -c gc.auto=0 push origin main
```

If push loses a lane race, use those same options for pull --rebase and push.
Never stage shared ledgers/maps/README/AGENTS or another pending row. No research
map build, historical source runtime estimate, recovery gate or later census is
part of this replay or authorized by a passing certificate checker.
