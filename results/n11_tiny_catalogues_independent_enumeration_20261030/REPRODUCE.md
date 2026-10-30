# Step 499 partial reproduction

Only these historical files were copied: `results/differential_crib_solver_20261029/model.py` for the synthetic plant, and `results/full_partition_scaling_20261029/source_bounds.py` and `source_probability.py` as pinned but unused prospective likelihood dependencies. SHA-256 and sizes, including all regenerated packets and the compiled binary, are in MANIFEST.json. The packet runner imports the copied factory directly, not historical campaign, common, or solver wrappers. It discards the factory's returned answer in memory and writes only input packets. The null recipe is independently transcribed from `campaign349.py:null_packet`. Parameters are transcribed from `controls476.py`, and checked against `DESIGN.md`. No historical answer file or producer result catalogue was opened.

From the repository root, use one process at a time:

```
mkdir -p results/n11_tiny_catalogues_independent_enumeration_20261030/generated/deps
cp results/differential_crib_solver_20261029/model.py results/n11_tiny_catalogues_independent_enumeration_20261030/generated/deps/model.py
cp results/full_partition_scaling_20261029/source_bounds.py results/n11_tiny_catalogues_independent_enumeration_20261030/generated/deps/source_bounds.py
cp results/full_partition_scaling_20261029/source_probability.py results/n11_tiny_catalogues_independent_enumeration_20261030/generated/deps/source_probability.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/n11_tiny_catalogues_independent_enumeration_20261030/packet499.py
clang++ -std=c++17 -O3 results/n11_tiny_catalogues_independent_enumeration_20261030/enumerate499.cpp -o results/n11_tiny_catalogues_independent_enumeration_20261030/generated/enumerate499
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/n11_tiny_catalogues_independent_enumeration_20261030/oracle499.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/n11_tiny_catalogues_independent_enumeration_20261030/centres499.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/n11_tiny_catalogues_independent_enumeration_20261030/manifest499.py
```

Compiler binary hashes can vary across environments. The packet JSON hashes have not been compared to producer seals. `enumerate499.cpp` is a preliminary source-free physical loop, not a complete posterior solver: no source scoring, region and action priors, marginalization, catalogue serialization, sensitivity tests, or full rebuild is implemented. Its hard-coded prefix is specific to these packets. Do not treat its output as a finished catalogue. The finite N4 oracle checks the canonical early-rejection rule against a direct named-key enumeration on two fixtures; it does not validate a complete 12-case census.
