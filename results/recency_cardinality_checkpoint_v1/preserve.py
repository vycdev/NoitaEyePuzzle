"""Preserve original bytes for the recency-cardinality and observable-key checkpoint."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import tarfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
FILES = ['README.md','notes/HOMOPHONES.md','notes/SCIENTIFIC_RESEARCH_DIRECTION.md',
    'data/research-map.json','research-map.html','scripts/recency_small_pool_audit.py',
    'scripts/recency_small_pool_design_v1.py']
FILES += ['scripts/recency_small_pool_design_attempt'+str(i).zfill(2)+'.py' for i in range(2,7)]
FILES += ['results/recency_cardinality_checkpoint_v1/'+name for name in
    ('review.py','REVIEW_STARTED.json','REVIEW_RESULT.json','REVIEW_COMPLETION.json',
     'final_review.py','FINAL_REVIEW_STARTED.json','FINAL_REVIEW_RESULT.json','preserve.py','verify.py')]
DIRECTORIES = ['observable_reset_gate_v1','primary_finite_lead_v1','recency_cardinality_proof_v1',
    'recency_small_pool_design_v1','recency_small_pool_actual_v1','recency_small_pool_root_v1',
    'observable_reset_replay_v1','observable_reset_replay_review_v1','recency_packing_design_v1']


def sha(raw): return hashlib.sha256(raw).hexdigest()


def save(name, value):
    with (OUT/name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2); f.write('\n')


def main():
    save('STARTED.json', {'utc':datetime.now(timezone.utc).isoformat(),
        'scope':'Explicit new result directories and maintained files; no raw/private/ninth/corpus access.',
        'files':FILES, 'directories':DIRECTORIES, 'exclude':['__pycache__','*.pyc']})
    names = set(FILES)
    for directory in DIRECTORIES:
        base = ROOT/'results'/directory
        assert base.is_dir()
        names.update(p.relative_to(ROOT).as_posix() for p in base.rglob('*')
                     if p.is_file() and '__pycache__' not in p.parts and p.suffix != '.pyc')
    rows = []
    with tarfile.open(OUT/'original_bytes.tar','x') as saved:
        for name in sorted(names):
            raw = (ROOT/name).read_bytes()
            saved.add(ROOT/name,arcname=name,recursive=False)
            rows.append({'path':name, 'bytes':len(raw), 'local_sha256':sha(raw),
                         'git_lf_sha256':sha(raw.replace(b'\r\n',b'\n'))})
    with tarfile.open(OUT/'original_bytes.tar') as saved:
        assert sorted(saved.getnames()) == sorted(names)
        for row in rows: assert sha(saved.extractfile(row['path']).read()) == row['local_sha256']
    save('manifest.json', {'members':len(rows), 'files':rows,
                          'archive_sha256':sha((OUT/'original_bytes.tar').read_bytes())})
    review = json.loads((OUT/'REVIEW_RESULT.json').read_bytes())
    replay = json.loads((OUT/'FINAL_REVIEW_RESULT.json').read_bytes())
    assert review['status'] == 'PASS_INDEPENDENT_COMPLETE_CENSUS_COMPARISON'
    assert replay['status'] == 'PASS_SAVED_ARTIFACT_COMPLETENESS_AND_PIN_AUDIT'
    ledger = json.loads((ROOT/'data/research-map.json').read_bytes())
    summary = {'status':'PROGRESS_UNSOLVED', 'goal_status':'ACTIVE', 'previous_goal_turn':'PROGRESS',
        'tree':{'nodes':len(ledger['nodes']), 'routes':sum(n['kind']=='route' for n in ledger['nodes']),
                'scoped_exclusions':sum(n['status']=='excluded' for n in ledger['nodes']),
                'entry_conditions':sum(bool(n.get('entryCondition')) for n in ledger['nodes']),
                'revisit_gates':sum(bool(n.get('revisitWhen')) for n in ledger['nodes'])},
        'recency_depth_one':{'candidate_pools_tested':95367, 'sizes':[1,2,3],
            'legal_counts':{'1':3,'2':10,'3':77}, 'L_histogram':{'1':3,'2':8,'3':19,'4':53},
            'exact_reciprocal_sum':'319/12', 'observed_class_upper_bound':26,
            'verification':'Gap-mask and literal-projection implementations agree on every ordered verdict and all valid subsets.',
            'scope':review['scope'], 'attainability_or_plaintext':False},
        'known_key_register_calibration':replay['languages'],
        'calibration_limit':'Known-key encoder feasibility and full saved-stream replay, not unknown-key recovery. Unused key identities remain unidentifiable. Peer audit independently reconstructs normalization but uses the previously independently validated scalar interpreter.',
        'packing_refinement':'Synthetic only: 9,210 solver/oracle cases and278 partition inequalities. Requires a complete small-pool candidate family. No actual packing result or improved bound.',
        'source_review':'Bounded six-query researcher-source review selected no eligible new finite rule; not an exhaustive web or community census.',
        'provenance':review['provenance']+[
            'Documentation pinned by historical controls has since been updated; the previous checkpoint archive preserves those earlier bytes. Executed source and result files in this checkpoint are unchanged.',
            'Synthetic bound proof source checks one/two bodies of lengths0..2 on alphabets1..5; the separate literal/gap controls include all three-symbol words through length7.'],
        'checks':{'page_tests':'9 PASS','page_freshness':'PASS','original_archive':'PASS'},
        'input_scope':'Extensively reused first eight bodies,914 events and83 labels; markers omitted. No ninth or private/raw input accessed in this checkpoint.',
        'plaintext_or_key':False, 'all_nine_mechanism':False,
        'archive_members':len(rows), 'archive_bytes':(OUT/'original_bytes.tar').stat().st_size,
        'next':'Apply a frozen exact packing or upper-certificate test to the complete small-pool catalog, or supply a new content/state prediction. Do not rerun old Eye language searches solely because a known-key encoder now passes replay.'}
    save('summary.json',summary)
    print(json.dumps({'status':summary['status'],'tree':summary['tree'],
                      'archive_members':len(rows),'archive_bytes':summary['archive_bytes']}))


if __name__ == '__main__': main()
