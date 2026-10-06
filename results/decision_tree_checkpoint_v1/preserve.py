"""Archive exact bytes for this decision-tree and three-lane control checkpoint."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import tarfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
FILES = ['README.md', 'data/research-map.json', 'research-map.html',
    'scripts/build_research_map.py', 'tests/test_research_map.cjs',
    'web/research-map.js', 'web/research-map.css', 'web/research-map.template.html',
    'scripts/recency_selection_design_attempt02.py']
FILES += ['results/decision_tree_checkpoint_v1/'+name for name in
    ('review.py', 'REVIEW_STARTED.json', 'REVIEW_RESULT.json', 'REVIEW_COMPLETION.json',
     'update_ledger.py', 'preserve.py', 'verify.py')]
DIRECTORIES = ['recency_selection_design_v1', 'register_reset_design_v1', 'variable_framing_design_v1']


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(name, value):
    with (OUT/name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2)
        f.write('\n')


def main():
    save('STARTED.json', {'utc': datetime.now(timezone.utc).isoformat(),
        'files': FILES, 'directories': DIRECTORIES, 'exclude': ['__pycache__', '*.pyc'],
        'purpose': 'Archive explicit new research artifacts and decision page; no actual or private input.'})
    names = set(FILES)
    for directory in DIRECTORIES:
        base = ROOT/'results'/directory
        assert base.is_dir()
        names.update(p.relative_to(ROOT).as_posix() for p in base.rglob('*')
            if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc')
    rows = []
    with tarfile.open(OUT/'original_bytes.tar', 'x') as saved:
        for name in sorted(names):
            raw = (ROOT/name).read_bytes()
            saved.add(ROOT/name, arcname=name, recursive=False)
            rows.append({'path': name, 'bytes': len(raw), 'local_sha256': sha(raw),
                'git_lf_sha256': sha(raw.replace(b'\r\n', b'\n'))})
    save('manifest.json', {'members': len(rows), 'files': rows,
        'archive_sha256': sha((OUT/'original_bytes.tar').read_bytes())})
    with tarfile.open(OUT/'original_bytes.tar') as saved:
        assert sorted(saved.getnames()) == sorted(names)
        for row in rows:
            assert sha(saved.extractfile(row['path']).read()) == row['local_sha256']
    ledger = json.loads((ROOT/'data/research-map.json').read_bytes())
    review = json.loads((OUT/'REVIEW_RESULT.json').read_bytes())
    assert review['status'] == 'PASS_SCOPED_REVIEW'
    summary = {'status': 'PROGRESS_UNSOLVED', 'goal_status': 'ACTIVE',
        'tree': {'nodes': len(ledger['nodes']), 'routes': sum(n['kind']=='route' for n in ledger['nodes']),
            'entry_conditions': sum(bool(n.get('entryCondition')) for n in ledger['nodes']),
            'revisit_gates': sum(bool(n.get('revisitWhen')) for n in ledger['nodes']),
            'scoped_exclusions': sum(n['status']=='excluded' for n in ledger['nodes'])},
        'changes': ['Every non-root branch has a specific entry condition.',
            'Excluded, inconclusive and deferred nodes have explicit revisit criteria; links preserve navigation and clear stale details.',
            'Three parallel lanes distinguish synthetic capability, a failed control objective, and pending actual tests.'],
        'checks': {'page_build': 'PASS', 'page_freshness': 'PASS', 'interaction_tests': '9 PASS',
            'framing_inverse_roundtrips': review['framing_roundtrips'],
            'framing_full_domain_roundtrips': review['full_125_domain_roundtrips'],
            'recency_memory_comparisons': review['recency_oracle_comparisons'],
            'exact_public_target_supports': [x['combined_support'] for x in review['fixed_public_targets']]},
        'preservation_notes': ['All prior failed control attempts are preserved, including interrupted runs and diagnostic files.',
            'Framing v1 attempt05 menu support results are invalid because two reversals canceled; v2 attempt06 candidate and independent root inverse controls supersede them.',
            'Register early failures include corruption in a newly written Finnish literal, not in the pinned helper alphabet.',
            'Register attempt05 did not execute or preserve literal replay on below-coverage outcomes; its separate reporting addendum corrects the initial agent claim.',
            'Recency initial design claims were corrected by attempt02 proof; its original marker does not pin its own source. Root review is explicitly post-result.',
            'First page test run failed because its DOM mock lacked the new revisit selector; the harness was extended and navigation/clearing tests pass.'],
        'actual_eye_input_accessed': False, 'new_eye_exclusion': False, 'plaintext_or_key': False,
        'archive_members': len(rows), 'archive_bytes': (OUT/'original_bytes.tar').stat().st_size,
        'next': 'A frozen within-body recency census or independently compared corrected short-block scanner provides a new finite test. Natural-text key recovery needs a feasible coverage objective before further encoder search.'}
    save('summary.json', summary)
    print(json.dumps(summary))


if __name__ == '__main__':
    main()
