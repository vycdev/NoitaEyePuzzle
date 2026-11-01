"""Administrative source/commit pinning; no scientific construction."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

D = Path(__file__).resolve().parent
ROOT = D.parents[1]
os.environ['TMPDIR'] = str(D/'generated/tmp')
os.environ['XDG_CACHE_HOME'] = str(D/'generated/cache')


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT).decode().strip()


files = ['PAPER.md', 'RECIPES.md', 'PROTOCOL.md', 'BUDGET.json', 'BUDGET_PROOF.md',
         'audit.py', 'driver.py', 'seal.py', 'REPRODUCE.md']
paths = [str((D/f).relative_to(ROOT)) for f in files]
paths.append('results/prefix_acceptance_normalizer_20261101/boot754.py')
freeze = git('rev-parse', 'HEAD')
record = dict(original_freeze=freeze, original_freeze_utc=git('show', '-s', '--format=%cI', freeze),
              original_raw_commit=git('cat-file', 'commit', freeze),
              paper_commit='1fffec636cbcf4ff0cb681e2e6a7db6e348008f6',
              paper_raw_commit=git('cat-file', 'commit', '1fffec636cbcf4ff0cb681e2e6a7db6e348008f6'),
              blobs={p: git('rev-parse', freeze+':'+p) for p in paths},
              sha256={p: hashlib.sha256((ROOT/p).read_bytes()).hexdigest() for p in paths})
assert not (D/'FROZEN_PINS.json').exists(), 'never overwrite original pins'
(D/'FROZEN_PINS.json').write_text(json.dumps(record, sort_keys=True, indent=2)+'\n')
print(json.dumps(dict(freeze=freeze, utc=record['original_freeze_utc'], files=len(paths))))
