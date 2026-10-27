# Reproduction

Python3.12, clang++17-compatible C++ and Windows kernel32 suffice; no third-party packages. Historical public corpus JSONs and pinned fourgram tables must be present at the exact paths in SCOPE.json. Never open Eye data or historical truth. SEED=202610272023; exact-half seed adds100000.

The original search build source is manifest-pinned in generated/native/search_source.cpp and matches BUILD.json. Current C++ adds audit/oracle commands without changing any search definition. Compile with clang++ -O3 -std=c++17 -Wall -Wextra; outputs and TEMP/TMP must remain in a new repository-local ignored generated directory. Native workers request/reset the permitted system-awake flag. Search inputs are plaintext .txt packets with83,A,9, lengths, phi, bank, x, y, site names, then ciphertext; they deliberately contain the planted center for exact local fibers. These are not blind recovery packets.

The immutable original outputs are not overwritten on replay. The following Python entry sequence creates a fresh ignored replay folder, reuses the same seeds and models, and omits all shared documentation/housekeeping writes. Set TAG to a fresh folder name and invoke with python -c or save the snippet as a repository-local generated .py file. Set PYTHONDONTWRITEBYTECODE=1 before importing.

```python
import os, sys, shutil
sys.dont_write_bytecode = True
sys.path.insert(0, 'scripts')
import ring_plaintext_identifiability_20261027 as r
from datetime import datetime, timezone
TAG = 'replay_fresh'
r.OUT = r.ROOT / 'results/ring_plaintext_identifiability_20261027/generated' / TAG
assert not r.OUT.exists()
r.GEN = r.OUT / 'generated'
for sub in ['tmp','pip-cache','native','inputs','truth','outputs']:
    (r.GEN/sub).mkdir(parents=True, exist_ok=True)
os.environ.update(TEMP=str(r.GEN/'tmp'), TMP=str(r.GEN/'tmp'),
                  PIP_CACHE_DIR=str(r.GEN/'pip-cache'), PYTHONDONTWRITEBYTECODE='1')
r.START = datetime.now(timezone.utc).isoformat()
r.setup(); r.generate(); r.build()
shutil.copyfile(r.GEN/'native/exact.exe', r.GEN/'native/audit.exe')
r.search(); r.exact_half(); r.source_origins()
r.analyze(); r.distances(); r.language(); r.finite_checks(); r.compact()
```

Original execution order: housekeeping, setup, generate, build, search; exact_half overlaps the main search, bringing the combined native maximum to8. source_origins replays16fresh generators. analyze and distances independently audit every retained witness. language trains fixed8gram models and scores all sampled sequences; a separate single-agent semantic judge reads only NEURAL_BLIND.json and seals choices before opening NEURAL_ANSWERS.json. Those forced judgments are not executable neural likelihoods; choice receipts and their timestamps are retained. report, preserve_builds and final_artifacts are documentation/manifest stages, not replay commands for shared files.

Complete one-action counts, seeds and fresh input packets should replay exactly. Awake-capped pair slices and global node counts depend on CPU load; compare legality, reencryption, noninjectivity and declared lower bounds rather than requiring identical capped output counts. The global DFS caps without a leaf; this does not enumerate the full class. Replaying the frozen evidence is not a new blind validation.

Closeout checks: python scripts/build_research_map.py; node tests/test_research_map.cjs; stage only the named new scripts/report/compact receipts, ledger and the two authorized pending-file deletions; python scripts/check_artifact_budget.py; git diff --check. No AGENTS.md edit or research-map data node is part of this Tier1run.
