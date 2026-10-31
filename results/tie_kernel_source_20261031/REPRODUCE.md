# Reproduce step771

Run from this clone. The task does not read raw Eye data. Approved Eye-value inputs are only the committed repeat-map, passage-position and return-site receipts named in INPUT_PINS.json. Public corpus/vendor dependencies must match the pins. Other lanes’ bulk is read-only and is not copied.

The original task used the absolute Python3.12 interpreter, unchanged754 bootstrap and task-local765 native supervisor. Native751,759 and767 source is compiled unchanged into ignored task-owned libraries. The initial watch compilation is:

```sh
mkdir -p results/tie_kernel_source_20261031/generated/tmp results/tie_kernel_source_20261031/generated/cache
TMPDIR="$PWD/results/tie_kernel_source_20261031/generated/tmp" clang++ -O2 -std=c++17 results/tie_kernel_source_20261031/watch771.cpp -o results/tie_kernel_source_20261031/generated/watch771
```

For each NAME in core751, core759, count767, kernel771, capacity771 and transitive771, invoke the following separately:

```sh
results/tie_kernel_source_20261031/generated/watch771 build_core751 120 results/tie_kernel_source_20261031/build771.py core751
results/tie_kernel_source_20261031/generated/watch771 build_core759 120 results/tie_kernel_source_20261031/build771.py core759
results/tie_kernel_source_20261031/generated/watch771 build_count767 120 results/tie_kernel_source_20261031/build771.py count767
results/tie_kernel_source_20261031/generated/watch771 build_kernel771 120 results/tie_kernel_source_20261031/build771.py kernel771
results/tie_kernel_source_20261031/generated/watch771 build_capacity771 120 results/tie_kernel_source_20261031/build771.py capacity771
results/tie_kernel_source_20261031/generated/watch771 build_transitive771 120 results/tie_kernel_source_20261031/build771.py transitive771
```

The tag and cap are separate arguments. Every scientific Python child starts with marker/faulthandler, takes pipe I/O, and inherits one-thread numerical/cache settings. Node is single-threaded with V8 pool1 and an uncaught-exception handler. Supervisor startup stalls are logged after90wall seconds with under1 own-child CPU second and retried at most twice. No ps is used.

The recorded scientific commands include `study771.py stage0`, `kernel`, `capacity`, `sources`, `seal_precohort`, `frontier`, `pilot`, `preflight`, `supplement`, `transitive`, `prepare`, `repair1`, `repair2`, `main`, `resume`, `restore_reports`, and `validation`, each passed after a native-watch tag and cap. The research entry points preserve the original hard authorization clock; they are not an authorization for future research. Original771020000 source audit,771030000 frontier and771040000 pilot cohorts are under generated/retired_logic1. Repair1 redraws771410000/771420000/771430000 and partial main771100000 are under generated/retired_logic2. Nothing retired is pooled. Final source audit771510000, frontier771520000 and pilot771530000 precede final main771700000, report OVERLAP771800000 and report K0_LOW771900000. Repair2 conditions raw source candidates on the named source checks before any cipher/key: largest<=5, source R/J15%, no same-clock24. Raw candidate construction, whole quotations and numerical dials are unchanged; this is a conditional source replication, not an unconditioned767 replication. Attempt0 preserves the original raw RNG; retries use the additional deterministic validity_retry tag and attempt, capped at128. SOURCE_ACCEPTANCE.json records every rejected candidate hash and reason. Trial balancing is `base+(-base)%9+index*9+((index//2)%3 if even else3+(index//2)%6)`. Source namespace771000000; historical767 replay uses inherited759 environment namespace. Key/null laws retain their original frozen namespaces with fresh771 trial identifiers. The finite frozen null channel can return-2 with no value after100000 residual proposals. resume771.py preserves the serialized prefix, continues the same trial sequence and records each such control as missing, never zero or replaced. NULL_FAILURES.json and NULL_FAILURE_REPLAY.json certify this; the sealed main completeness flag is false.

Eight balanced main trials (all primary cells) can be regenerated without the original main bulk, within a600-second local replay cap:

```sh
results/tie_kernel_source_20261031/generated/watch771 replay 600 results/tie_kernel_source_20261031/replay771.py
```

The replay verifies committed source/packet/row object hashes. It uses supplied synthetic keys and public whole-book donors; no unknown-key recovery or Eye fit occurs. Full table/counter rebuilds use the immutable ignored rows/packets authenticated by GENERATED_MANIFEST.json. The compact receipts retain exact event counts, median/event intervals, per-language tables, paired tests, every corner histogram, target midranks, and independent validations. All outputs and caches are task-owned ignored generated storage; binaries/plaintext bulk are not committed.
