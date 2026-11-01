print('ENTRY850_ADMIN', flush=True)
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import ast
import datetime
import hashlib
import json
import subprocess
from schema850 import ROOT, dump, entry
entry()

if sys.argv[1] == 'syntax':
    for path in sorted(ROOT.glob('*.py')):
        ast.parse(path.read_text(), filename=str(path))
    print('SYNTAX_ONLY_PASS_NO_SCIENTIFIC_EXECUTION', flush=True)
elif sys.argv[1] == 'pin':
    commit = subprocess.check_output(['git', 'rev-parse', 'HEAD'], text=True).strip()
    raw = subprocess.check_output(['git', 'cat-file', 'commit', commit])
    (ROOT/'ORIGINAL_FREEZE_COMMIT.txt').write_bytes(raw)
    paths = sorted([*ROOT.glob('*.py'), ROOT/'PROOF.md', ROOT/'PROTOCOL.md', ROOT/'TABLES.json'])
    sources = {p.name: dict(bytes=p.stat().st_size, sha256=hashlib.sha256(p.read_bytes()).hexdigest()) for p in paths}
    sources['UNCHANGED_boot754.py'] = dict(sha256=hashlib.sha256((ROOT.parents[1]/'results/prefix_acceptance_normalizer_20261101/boot754.py').read_bytes()).hexdigest())
    pins = dict(original_commit=commit, freeze_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                raw_commit_sha256=hashlib.sha256(raw).hexdigest(), sources=sources)
    (ROOT/'FROZEN_PINS.json').write_text(dump(pins)+'\n')
    print(dump(pins), flush=True)
elif sys.argv[1] == 'verify':
    pins = json.loads((ROOT/'FROZEN_PINS.json').read_bytes())
    for name, expected in pins['sources'].items():
        path = ROOT/name if name != 'UNCHANGED_boot754.py' else ROOT.parents[1]/'results/prefix_acceptance_normalizer_20261101/boot754.py'
        assert hashlib.sha256(path.read_bytes()).hexdigest() == expected['sha256'], name
    assert hashlib.sha256((ROOT/'ORIGINAL_FREEZE_COMMIT.txt').read_bytes()).hexdigest() == pins['raw_commit_sha256']
    print('FROZEN_BYTES_UNCHANGED', flush=True)
elif sys.argv[1] == 'budget':
    import runpy
    sys.argv = [str(ROOT.parents[1]/'scripts/check_artifact_budget.py')]
    runpy.run_path(sys.argv[0], run_name='__main__')
else:
    raise ValueError(sys.argv[1])
