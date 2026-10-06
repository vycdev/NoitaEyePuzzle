"""Preserve this checkpoint's original bytes and declared research outcomes."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import tarfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
FILES = ['README.md', 'notes/HOMOPHONES.md', 'notes/BREADTH_SCREEN.md',
    'data/research-map.json', 'research-map.html', 'scripts/leading_block_framing_audit.py']
FILES += ['results/recency_framing_checkpoint_v1/'+name for name in
    ('review.py','REVIEW_STARTED.json','REVIEW_RESULT.json','REVIEW_COMPLETION.json','preserve.py','verify.py')]
DIRECTORIES = ['leading_block_producer_v1','leading_block_root_actual_v1','leading_block_root_controls_v1',
    'recency_pool_actual_v1','recency_pool_independent_v1','recency_pool_root_review_v1',
    'recency_opcode_design_v1','recency_opcode_review_v1']


def sha(raw): return hashlib.sha256(raw).hexdigest()


def save(name, value):
    with (OUT/name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2); f.write('\n')


def main():
    save('STARTED.json', {'utc': datetime.now(timezone.utc).isoformat(),
        'purpose': 'Archive explicitly named final and failed artifacts; no corpus, raw, ninth or private input.',
        'files': FILES, 'directories': DIRECTORIES, 'exclude': ['__pycache__','*.pyc']})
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
                'git_lf_sha256': sha(raw.replace(b'\r\n',b'\n'))})
    with tarfile.open(OUT/'original_bytes.tar') as saved:
        assert sorted(saved.getnames()) == sorted(names)
        for row in rows: assert sha(saved.extractfile(row['path']).read()) == row['local_sha256']
    save('manifest.json', {'members': len(rows), 'files': rows,
        'archive_sha256': sha((OUT/'original_bytes.tar').read_bytes())})
    review = json.loads((OUT/'REVIEW_RESULT.json').read_bytes())
    assert review['status'] == 'PASS_INDEPENDENT_RECORD_AND_SOURCE_AUDIT'
    ledger = json.loads((ROOT/'data/research-map.json').read_bytes())
    summary = {'status': 'PROGRESS_UNSOLVED', 'goal_status': 'ACTIVE', 'previous_goal_turn': 'PROGRESS',
        'tree': {'nodes': len(ledger['nodes']), 'routes': sum(n['kind']=='route' for n in ledger['nodes']),
            'scoped_exclusions': sum(n['status']=='excluded' for n in ledger['nodes']),
            'entry_conditions': sum(bool(n.get('entryCondition')) for n in ledger['nodes']),
            'revisit_gates': sum(bool(n.get('revisitWhen')) for n in ledger['nodes'])},
        'framing': {'settings': 639132, 'per_body_minima': [54,56,61,53,64,62,59,61],
            'shared_codebook_lower_bound': 64, 'registered_limit': 30, 'survivors': 0,
            'verification': 'Two implementations agree on all ordered setting/vector record streams, counts, first argmins and full minimizing vectors.',
            'scope': 'Each body independently selects input-digit-slot order, whole-digit direction, period and separately serialized short-first-block width. Actual-width final block. No arbitrary later widths.'},
        'recency': {'returns_replayed': 419, 'adjacent_duplicates': 0, 'ABA_witnesses': 5,
            'minimum_gap': 1, 'r_ge2': 'SCOPED_EXCLUSION', 'r1': 'COMPATIBLE_ONLY',
            'r1_necessary_maximum_pool_count': 78, 'r1_forces_equal_character_triples': 5,
            'scope': 'Fixed disjoint pools, uniform per-pool recency depth, no internal reset or skipped outputs; arbitrary interbody reset.'},
        'recency_opcodes': {'minimum_fixed_opcode_labels': 5, 'excluded_budget': 'q<=4',
            'scope': 'Uniform ordinary r>=2; fixed opcode labels may change arbitrary pool memories; ordinary events have no extra state effects or hidden resets.',
            'proof_review': 'Independent root witness-field/disjointness checks and separate proof review.'},
        'provenance_notes': review['provenance']+[
            'Opcode producer witness guard uses the wrong field indices and its proof misnames one local trace. Root actual replay and independent proof review check the correct five triples; original diagnostics retained.',
            'Old notes pinned by historical controls can change as documentation advances; their previous checkpoint archives preserve the earlier bytes. New actual executed sources and receipts remain unchanged.'],
        'checks': {'page_tests': '9 PASS', 'page_freshness': 'PASS', 'original_archive': 'PASS'},
        'input_scope': 'Reused first8 canonical914tokens,83labels,markers omitted; ninth absent. Not blind.',
        'all_nine_mechanism': False, 'plaintext_or_key': False,
        'archive_members': len(rows), 'archive_bytes': (OUT/'original_bytes.tar').stat().st_size,
        'next': 'Do not repeat the completed framing menu or uniform r>=2 with at most4 fixed opcodes. A nontrivial r1 partition/content hypothesis must satisfy all five equal-character triples. Observable-reset-key calibration needs a feasible coverage objective. General homophones, other framing/state rules and language interpretations remain open.'}
    save('summary.json', summary)
    print(json.dumps({'status': summary['status'], 'tree': summary['tree'],
        'archive_members': len(rows), 'archive_bytes': summary['archive_bytes']}))


if __name__ == '__main__': main()
