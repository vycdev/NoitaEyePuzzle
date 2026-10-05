"""Preserve this checkpoint's original bytes separately from Git LF normalization."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import tarfile

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
FILES = [
    'README.md', 'data/research-map.json', 'notes/SCIENTIFIC_RESEARCH_DIRECTION.md',
    'research-map.html', 'scripts/build_research_map.py', 'tests/test_research_map.cjs',
    'web/research-map.css', 'web/research-map.js', 'web/research-map.template.html',
    'results/decision_tree_progress_v2/preserve.py',
]
DIRECTORIES = [
    'results/hidden_wheel_design_v1', 'results/hidden_wheel_design_review_v1',
    'results/hidden_wheel_graph_design_v1', 'results/structural_stationary_design_v1',
    'results/variable_overlap_proof_review_v1',
]


def write_new(name, value):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(value, handle, indent=2)
        handle.write('\n')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def main():
    write_new('STARTED.json', {
        'started_utc': datetime.now(timezone.utc).isoformat(),
        'purpose': 'Preserve explicit new synthetic/design records and offline decision-tree changes',
        'actual_input_access': False,
        'directories': DIRECTORIES,
        'files': FILES,
        'excluded': ['__pycache__', '*.pyc'],
    })
    paths = set(FILES)
    for name in DIRECTORIES:
        directory = ROOT / name
        if not directory.is_dir():
            raise FileNotFoundError(directory)
        paths.update(p.relative_to(ROOT).as_posix() for p in directory.rglob('*')
                     if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc')
    rows = []
    with tarfile.open(OUT / 'original_bytes.tar', 'x') as archive:
        for name in sorted(paths):
            raw = (ROOT / name).read_bytes()
            archive.add(ROOT / name, arcname=name, recursive=False)
            rows.append({'path': name, 'bytes': len(raw), 'local_sha256': sha(raw),
                         'git_lf_sha256': sha(raw.replace(b'\r\n', b'\n'))})
    with tarfile.open(OUT / 'original_bytes.tar', 'r') as archive:
        assert sorted(archive.getnames()) == sorted(paths)
        for row in rows:
            raw = archive.extractfile(row['path']).read()
            assert len(raw) == row['bytes'] and sha(raw) == row['local_sha256']
    write_new('manifest.json', {'files': rows, 'members': len(rows),
                              'archive_sha256': sha((OUT / 'original_bytes.tar').read_bytes())})
    ledger = json.loads((ROOT / 'data/research-map.json').read_text(encoding='utf-8'))
    summary = {
        'status': 'PROGRESS_UNSOLVED',
        'nodes': len(ledger['nodes']),
        'routes': sum(n['kind'] == 'route' for n in ledger['nodes']),
        'scoped_exclusions': sum(n['status'] == 'excluded' for n in ledger['nodes']),
        'ui': ['Rule chain with a final all-nine completion gate', 'Narrower-child navigation',
               'Cross-branch links', 'Seven-route coverage overview'],
        'checks': {'build': 'PASS', 'node_tests': '8 PASS', 'diff_check': 'PASS',
                   'original_archive': 'PASS'},
        'findings': [
            'Fixed-step hidden-wheel controls and independently reviewed triangle proof; actual graph untested.',
            'Unknown-step edge-coloring relaxation is redundant with the distinct-degree bound.',
            'Independently reviewed variable-width one-character-overlap capacity K+2; reused published graph certificate implies K>=81 for 83 distinct words.',
        ],
        'scope': 'No new actual-input run. Overlap implication is derivative evidence. No decoded content or verified all-nine mechanism.',
        'original_byte_members': len(rows),
        'completed_utc': datetime.now(timezone.utc).isoformat(),
    }
    write_new('summary.json', summary)
    print(json.dumps(summary))


if __name__ == '__main__':
    main()
