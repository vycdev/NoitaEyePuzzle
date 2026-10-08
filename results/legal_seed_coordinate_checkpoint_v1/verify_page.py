"""Build and check the offline decision map after final ledger edits."""
import hashlib
import json
from pathlib import Path
import subprocess

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
checks = []
for command in [['python', 'scripts/build_research_map.py'],
                ['python', 'scripts/build_research_map.py', '--check'],
                ['node', 'tests/test_research_map.cjs']]:
    result = subprocess.run(command, cwd=ROOT, capture_output=True)
    checks.append({'command': command, 'exit_code': result.returncode,
                   'stdout': result.stdout.decode('utf-8', errors='replace'),
                   'stderr': result.stderr.decode('utf-8', errors='replace')})
    if result.returncode:
        print(json.dumps(checks, indent=2))
        raise SystemExit(result.returncode)
ledger = json.loads((ROOT / 'data/research-map.json').read_bytes())
files = ['README.md', 'data/research-map.json', 'research-map.html',
         'web/research-map.css', 'web/research-map.js', 'web/research-map.template.html',
         'tests/test_research_map.cjs', 'scripts/build_research_map.py']
record = {
    'status': 'PASS', 'checks': checks,
    'sha256': {p: hashlib.sha256((ROOT / p).read_bytes()).hexdigest() for p in files},
    'nodes': len(ledger['nodes']),
    'routes': sum(n['kind'] == 'route' for n in ledger['nodes']),
    'scoped_exclusions': sum(n['status'] == 'excluded' for n in ledger['nodes']),
    'visual_inspection': False, 'gui_used': False,
    'scope': 'Build, ledger validation, and existing offline model/DOM tests. No screenshot or GUI verification.'
}
record['supersedes'] = 'PAGE_VERIFICATION.json; final ledger wording corrected after its build.'
with (OUT / 'PAGE_VERIFICATION_v2.json').open('x', encoding='utf-8', newline='\n') as stream:
    json.dump(record, stream, ensure_ascii=False, indent=2)
    stream.write('\n')
print(json.dumps({k: record[k] for k in ['status', 'nodes', 'routes', 'scoped_exclusions']}))
