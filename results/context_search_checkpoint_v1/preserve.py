"""Archive the new controlled experiments and their maintained decision map."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import tarfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
DIRECTORIES = ['context_search_trial_v1', 'context_rerank_v1', 'soft_recency_search_v1',
               'soft_recency_search_attempt02', 'offset_multibody_bound_v1',
               'context_trial_audit_v1', 'context_search_checkpoint_v1']
FILES = ['README.md', 'data/research-map.json', 'research-map.html', 'scripts/context_rerank_v1.py']


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(name, obj):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as handle:
        json.dump(obj, handle, indent=2)
        handle.write('\n')


def main():
    assert not (OUT / 'original_bytes.tar').exists()
    save('ARCHIVE_STARTED.json', {'utc': datetime.now(timezone.utc).isoformat(),
         'directories': DIRECTORIES, 'files': FILES,
         'scope': 'Only named new experiment directories and maintained page files; exclude Python caches. No Eye, raw ninth, private fixture, or source-corpus access.'})
    names = set(FILES)
    for directory in DIRECTORIES:
        for path in (ROOT / 'results' / directory).rglob('*'):
            if path.is_file() and '__pycache__' not in path.parts and path.suffix != '.pyc':
                names.add(path.relative_to(ROOT).as_posix())
    rows = []
    with tarfile.open(OUT / 'original_bytes.tar', 'x') as archive:
        for name in sorted(names):
            raw = (ROOT / name).read_bytes()
            binary = b'\0' in raw
            archive.add(ROOT / name, arcname=name, recursive=False)
            rows.append({'path': name, 'bytes': len(raw), 'binary': binary,
                         'local_sha256': sha(raw), 'git_lf_sha256': sha(raw if binary else raw.replace(b'\r\n', b'\n'))})
    save('manifest.json', {'members': len(rows), 'files': rows,
                          'archive_sha256': sha((OUT / 'original_bytes.tar').read_bytes())})
    ledger = json.loads((ROOT / 'data/research-map.json').read_bytes())
    result = json.loads((OUT / 'REVIEW_RESULT.json').read_bytes())
    peer = json.loads((OUT / 'PEER_CONFIRMATION.json').read_bytes())
    assert peer['status'] == 'PASS'
    save('summary.json', {**result, 'independent_review': peer,
         'post_answer_landscape': json.loads((OUT / 'LANDSCAPE_RESULT.json').read_bytes()),
         'landscape_peer_review': json.loads((OUT / 'LANDSCAPE_PEER_CONFIRMATION.json').read_bytes()),
         'next': 'Both unfinished controls admit wrong legal keys above the true-key context score. Preserve ambiguity and develop independent selection evidence; also design coordinated exploration for the verified Finnish one-label local trap. Freeze fresh controls before assessing changes.',
         'tree': {'nodes': len(ledger['nodes']), 'routes': sum(n['kind'] == 'route' for n in ledger['nodes']),
                  'scoped_exclusions': sum(n['status'] == 'excluded' for n in ledger['nodes']),
                  'entry_conditions': sum(bool(n.get('entryCondition')) for n in ledger['nodes']),
                  'revisit_gates': sum(bool(n.get('revisitWhen')) for n in ledger['nodes'])},
         'checks': {'page_tests': '9PASS', 'page_freshness': 'PASS', 'independent_review': 'PASS'},
         'archive_members': len(rows), 'archive_bytes': (OUT / 'original_bytes.tar').stat().st_size})
    print(json.dumps({'status': 'ARCHIVED', 'members': len(rows), 'bytes': (OUT / 'original_bytes.tar').stat().st_size}))


if __name__ == '__main__':
    main()
