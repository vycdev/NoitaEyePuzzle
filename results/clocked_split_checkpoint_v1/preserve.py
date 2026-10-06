"""Preserve the explicitly reviewed checkpoint files and original byte hashes."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import tarfile

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
FILES = ['README.md','data/research-map.json','research-map.html',
         'scripts/clocked_rotor_union.py']
FILES += ['results/clocked_split_checkpoint_v1/'+name for name in
          ('review.py','REVIEW_STARTED.json','REVIEW_RESULT.json','REVIEW_COMPLETION.json',
           'update_ledger.py','preserve.py','verify.py')]
DIRECTORIES = ['clocked_rotor_gate_v1','clocked_rotor_peer_v1','clocked_rotor_union_root_v1',
               'recency_natural_plant_v1','recency_split_independent_review_v1','recency_split_solver_v1']


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(name, obj):
    with (OUT/name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(obj, f, indent=2)
        f.write('\n')


def main():
    save('STARTED.json', {'utc':datetime.now(timezone.utc).isoformat(),
         'files':FILES,'directories':DIRECTORIES,'exclude':['__pycache__','*.pyc'],
         'scope':'Archive explicit new result directories and maintained page files only; no Eye corpus or reference sources.'})
    names = set(FILES)
    for directory in DIRECTORIES:
        base = ROOT/'results'/directory
        assert base.is_dir()
        names.update(p.relative_to(ROOT).as_posix() for p in base.rglob('*')
                     if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc')
    rows=[]
    with tarfile.open(OUT/'original_bytes.tar','x') as saved:
        for name in sorted(names):
            raw=(ROOT/name).read_bytes()
            saved.add(ROOT/name,arcname=name,recursive=False)
            rows.append({'path':name,'bytes':len(raw),'local_sha256':sha(raw),
                         'git_lf_sha256':sha(raw.replace(b'\r\n',b'\n'))})
    with tarfile.open(OUT/'original_bytes.tar') as saved:
        assert sorted(saved.getnames())==sorted(names)
        for row in rows:
            assert sha(saved.extractfile(row['path']).read())==row['local_sha256']
    save('manifest.json', {'members':len(rows),'files':rows,
                          'archive_sha256':sha((OUT/'original_bytes.tar').read_bytes())})
    review=json.loads((OUT/'REVIEW_RESULT.json').read_bytes())
    assert review['status']=='PASS'
    ledger=json.loads((ROOT/'data/research-map.json').read_bytes())
    result={'status':'PROGRESS_UNSOLVED','goal_status':'ACTIVE','previous_goal_turn':'PROGRESS',
            'tree':{'nodes':len(ledger['nodes']),'routes':sum(n['kind']=='route' for n in ledger['nodes']),
                    'scoped_exclusions':sum(n['status']=='excluded' for n in ledger['nodes']),
                    'entry_conditions':sum(bool(n.get('entryCondition')) for n in ledger['nodes']),
                    'revisit_gates':sum(bool(n.get('revisitWhen')) for n in ledger['nodes'])},
            'rotor':review['rotor'],'split':review['split'],'natural_fixtures':review['natural_fixtures'],
            'provenance':review['provenance'],
            'checks':{'page_tests':'9 PASS','page_freshness':'PASS','review':'PASS','original_archive':'PASS'},
            'archive_members':len(rows),'archive_bytes':(OUT/'original_bytes.tar').stat().st_size,
            'plaintext_or_key':False,'all_nine_decoder':False,
            'next':'Demonstrate full unknown-key natural-text recovery with discoverable recency splits/merges and a frozen language objective. Use only sanitized input. Keep the common-reset 83-cycle with codebook size<=36 closed; changed reset/clock models require distinct predictions.'}
    save('summary.json',result)
    print(json.dumps({'status':result['status'],'tree':result['tree'],
                      'archive_members':len(rows),'archive_bytes':result['archive_bytes']}))


if __name__=='__main__':
    main()
