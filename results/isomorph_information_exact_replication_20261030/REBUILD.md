# Regeneration and audit

From the repository root, using Python 3 and clang++ on one thread:

```
PYTHONDONTWRITEBYTECODE=1 python3 results/isomorph_information_exact_replication_20261030/run.py
PYTHONDONTWRITEBYTECODE=1 python3 results/isomorph_information_exact_replication_20261030/extra.py
PYTHONDONTWRITEBYTECODE=1 python3 results/isomorph_information_exact_replication_20261030/orbits.py
```

run.py builds its own ignored executable, regenerates the historical witness fixtures from the explicitly permitted step-362 STAGE1.json, and creates the fresh fixtures from fixed seeds. Its scatter and forward routes share only legal-support construction and equality evaluation, not the decoding method. It prints actual count disagreements rather than replacing them. It empties generated/empty_rebuild and recomputes each count table with the forward route; canonical JSON objects are compared exactly. Gauge witnesses are recomputed separately. extra.py and orbits.py then add the correct-arrow and explicit-orbit canonical results to that directory. Counts, fixtures and gauge witnesses are deterministic; timings, CLOCK and executable hashes are not. Preserve the recorded CLOCK before an archival replay, which appends timestamps and replaces the compact tables with equivalent content.

PILOT.json records the pre-main pilot and its N5 forecast. N6/N7 were not individually forecast before their enumeration; the recorded N5 estimate is not represented as a forecast for those supports. REBUILD.json records completed comparisons. SEEDS_AND_CLOSURE.json lists the twelve pre-specified seed transformations and composition checks; the code is the pre-enumeration support specification. GAUGE.json provides representative preserving and breaking witnesses, with every eligible permutation checked for inverse and all eligible N5/N6 arrows and a deterministic N7 sample tested on all 126 binary words of lengths 1–6. Closure follows from composition of the first-nonreader transport condition; sampled compositions also exercise the actual transformation code. ORBITS.json independently constructs distinct full-key sets. One equality control uses a physical ciphertext that cannot satisfy the given equality, preserving its zero fibre.

A separate Python bytecode-compilation check attempted to create the platform default cache outside the workspace and was denied by the sandbox; no external cache was created. Reproduction disables bytecode writes and the runner directs temporary files and numeric thread limits to its local generated directory.
