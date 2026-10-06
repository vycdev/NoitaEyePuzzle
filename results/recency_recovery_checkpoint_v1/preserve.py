"""Preserve the fixed recovery trials and reviewed decision-map checkpoint."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import tarfile

OUT=Path(__file__).resolve().parent
ROOT=OUT.parents[1]
FILES=['README.md','data/research-map.json','research-map.html']
FILES+=['results/recency_recovery_checkpoint_v1/'+name for name in
        ('review.py','REVIEW_STARTED.json','REVIEW_RESULT.json','REVIEW_COMPLETION.json',
         'offset_review.py','OFFSET_REVIEW_STARTED.json','OFFSET_REVIEW_RESULT.json',
         'confirm_truth_review.py','TRUTH_REVIEW_CONFIRMATION.json',
         'update_ledger.py','preserve.py','verify.py')]
DIRECTORIES=['recency_language_trial_v1','recency_recovery_audit_v1',
             'recency_text_solver_v1','rotor_offset_bound_v1']


def sha(raw):return hashlib.sha256(raw).hexdigest()


def save(name,obj):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(obj,f,indent=2);f.write('\n')


def main():
    save('STARTED.json',{'utc':datetime.now(timezone.utc).isoformat(),'files':FILES,'directories':DIRECTORIES,
         'exclude':['__pycache__','*.pyc'],'scope':'Archive explicit new directories and maintained page files only. No Eye corpus, reference corpora or original fixture truth access.'})
    names=set(FILES)
    for directory in DIRECTORIES:
        base=ROOT/'results'/directory;assert base.is_dir()
        names.update(p.relative_to(ROOT).as_posix() for p in base.rglob('*')
                     if p.is_file() and '__pycache__' not in p.parts and p.suffix!='.pyc')
    rows=[]
    with tarfile.open(OUT/'original_bytes.tar','x') as saved:
        for name in sorted(names):
            raw=(ROOT/name).read_bytes();binary=b'\x00' in raw
            saved.add(ROOT/name,arcname=name,recursive=False)
            rows.append({'path':name,'bytes':len(raw),'local_sha256':sha(raw),
                         'git_lf_sha256':sha(raw if binary else raw.replace(b'\r\n',b'\n')),
                         'binary':binary})
    with tarfile.open(OUT/'original_bytes.tar') as saved:
        assert sorted(saved.getnames())==sorted(names)
        for row in rows:assert sha(saved.extractfile(row['path']).read())==row['local_sha256']
    save('manifest.json',{'members':len(rows),'files':rows,
                         'archive_sha256':sha((OUT/'original_bytes.tar').read_bytes())})
    review=json.loads((OUT/'REVIEW_RESULT.json').read_bytes());assert review['status']=='PASS_PROGRESS_UNSOLVED'
    ledger=json.loads((ROOT/'data/research-map.json').read_bytes())
    summary={**review,'goal_status':'ACTIVE',
             'post_selection_truth_review':json.loads((OUT/'TRUTH_REVIEW_CONFIRMATION.json').read_bytes()),
             'tree':{'nodes':len(ledger['nodes']),'routes':sum(n['kind']=='route' for n in ledger['nodes']),
                     'scoped_exclusions':sum(n['status']=='excluded' for n in ledger['nodes']),
                     'entry_conditions':sum(bool(n.get('entryCondition')) for n in ledger['nodes']),
                     'revisit_gates':sum(bool(n.get('revisitWhen')) for n in ledger['nodes'])},
             'checks':{'page_tests':'9PASS','page_freshness':'PASS','review':'PASS','original_archive':'PASS'},
             'archive_members':len(rows),'archive_bytes':(OUT/'original_bytes.tar').stat().st_size}
    save('summary.json',summary)
    print(json.dumps({'status':summary['status'],'tree':summary['tree'],
                      'archive_members':len(rows),'archive_bytes':summary['archive_bytes']}))


if __name__=='__main__':main()
