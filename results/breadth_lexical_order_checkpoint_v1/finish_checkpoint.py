"""Record page checks and prepare the explicitly bounded preservation archive."""
from pathlib import Path
import hashlib
import json
import subprocess

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]


def save(name, value):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2)
        f.write('\n')


checks = []
for command in [['python', 'scripts/build_research_map.py'],
                ['python', 'scripts/build_research_map.py', '--check'],
                ['node', 'tests/test_research_map.cjs']]:
    run = subprocess.run(command, cwd=ROOT, capture_output=True)
    checks.append({'command': command, 'exit_code': run.returncode,
                   'stdout': run.stdout.decode('utf-8', errors='replace'),
                   'stderr': run.stderr.decode('utf-8', errors='replace')})
    if run.returncode:
        save('PAGE_CHECK_FAILURE.json', {'status': 'FAIL', 'checks': checks})
        raise SystemExit(run.returncode)
pins = {}
for rel in ['web/research-map.js', 'web/research-map.css', 'web/research-map.template.html',
            'data/research-map.json', 'research-map.html', 'README.md', 'tests/test_research_map.cjs']:
    pins[rel] = hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
save('PAGE_VERIFICATION.json', {'status': 'PASS', 'checks': checks, 'sha256': pins,
                              'visual_inspection': False, 'gui_used': False})

folders = ['results/breadth_lexical_order_checkpoint_v1', 'results/coordinate_order_design_v1', 'results/coordinate_order_eye_v1', 'results/coordinate_order_gate_v1', 'results/grammar_new_rule_design_v1', 'results/insertion_first_event_design_v1', 'results/insertion_joint_full_order_search_v1', 'results/lexical_recovery_trial_v1', 'results/lexical_selection_diagnostic_v1', 'results/lexical_selection_review_v1']
files = ['data/research-map.json', 'research-map.html', 'README.md', 'web/research-map.js', 'web/research-map.css', 'web/research-map.template.html', 'tests/test_research_map.cjs', 'results/coordinate_order_review_v1']
source = (ROOT / 'results/order_and_boundary_checkpoint_v1/preserve.py').read_text(encoding='utf-8')
source = '\n'.join('FOLDERS = ' + repr(folders) if line.startswith('FOLDERS = ') else
                   'FILES = ' + repr(files) if line.startswith('FILES = ') else line
                   for line in source.splitlines()) + '\n'
with (OUT / 'preserve.py').open('x', encoding='utf-8', newline='\n') as f:
    f.write(source)
print(json.dumps({'status': 'PASS', 'page_checks': len(checks), 'archive_script_prepared': True}))
