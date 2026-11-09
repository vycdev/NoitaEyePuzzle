"""Owned pins, physical equivalence, resource and commit-path audit."""
from jc1215_common import *
from jc1215_verify import encrypt,verify
def main():
    clock('owned_artifact_audit');assert disk('owned_artifact_audit');watch(True);publication()
    f=read(ROOT/'results/m1red_1210_20261108/FREEZE_JOB1210.json');checks=[]
    for p in [f['original_freeze'],*f['runtime']['pins'],f['runtime']['engine']]:assert pin(ROOT/p['path'])==p;checks.append(p)
    native=f['runtime']['engine']['sha256'];calls=[]
    for p in sorted(R.glob('CALL_*.json')):
        x=read(p)
        if x['kind']=='exact_frozen_decoder':assert x['binary']['sha256']==native and x['cap']==1800
        calls.append(dict(tag=x['tag'],kind=x['kind'],binary_sha256=x['binary']['sha256'],cap=x['cap']))
    seals=[]
    for p in sorted(R.glob('SEAL_*.json')):
        x=read(p)
        for field in ['input','output','resource']:
            q=x.get(field)
            if q:assert pin(ROOT/q['path'])==q,(p.name,field)
        seals.append(pin(p))
    resources=[read(p) for p in sorted(R.glob('RESOURCE_*.json'))];assert all(x['reaped'] and x['peak_rss_bytes']<=6*1024**3 for x in resources);assert all(x['peak_threads']<=1 for x in resources if 'clang++' not in x['command'][0])
    equivalence=[]
    for name in ['M1_BEATTY17','M1_STERN17']:
        ff=R/f'CONTRAST_FREEZE1215_{name}.json';rr=R/f'EYE_CONTRAST1215_{name}.json'
        if not ff.exists() or not rr.exists():continue
        freeze=read(ff);result=read(rr);bytag={x['tag']:x for x in freeze['packets']}
        for r in result['rows']:
            if r['status']!='SAT':continue
            item=bytag[r['tag']];a=read(ROOT/item['answer']['path']);o=read(G/f'outputs/{r["tag"]}.json');ct=a['ciphertext'];assert encrypt(a['config'],a['key'],a['sigma'],a['plaintext'])==ct;assert verify(o,a['config'],ct)==1027
            diff=[dict(body=b,cell=t,planted=x,recovered=y) for b,(aa,bb) in enumerate(zip(a['plaintext'],o['plaintext'])) for t,(x,y) in enumerate(zip(aa,bb)) if x!=y]
            equivalence.append(dict(tag=r['tag'],correct=1027-len(diff),residuals=diff,both_complete_legal_keys_reencrypt_all_nine=True,equivalence_certified=True,owner_gate_credit=False))
    paths=[]
    commits=subprocess.check_output(['git','log','--format=%H','--grep=^JOBCONTRAST1215:'],text=True).splitlines()
    for commit in commits:
        pp=subprocess.check_output(['git','diff-tree','--no-commit-id','--name-only','-r',commit],text=True).splitlines()
        for p in pp:
            assert p.startswith(('scripts/jc1215_','results/jobcontrast_1215_20261109/')) or p in ['notes/JOBCONTRAST_20261109.md','notes/pending/step1215_IDEAS_ROWS.md'],('UNOWNED_COMMIT_PATH',commit,p)
        paths.append(dict(commit=commit,paths=pp))
    published=[]
    for name in ['M1_BEATTY17','M1_STERN17','M1_COSTAS19']:
        rel=f'results/m1red_1210_20261108/basepre/FREEZE_JOB_EYE1210_{name}.json';p=ROOT/rel
        if not p.exists():continue
        raw=subprocess.check_output(['git','show','origin/main:'+rel]);assert hashlib.sha256(raw).hexdigest()==pin(p)['sha256'];ff=read(p);assert ff['decoder']==pin(ROOT/'results/m1red_1210_20261108/FREEZE_JOB1210.json');assert ff['Eye_cap']==ff['parent_cap']==3600 and ff['parents']==4
        published.append(pin(p))
    dump('EQUIVALENCE1215',dict(utc=utc(),rows=equivalence,Eye_bytes_opened=0,scope='Exposed synthetic diagnostics; no fresh-null cohort or new owner gate credit'))
    dump('AUDIT1215',dict(utc=utc(),status='PASS',pins=checks,calls=calls,seals=seals,resources=len(resources),all_reaped=True,max_threads=max(x['peak_threads'] for x in resources),max_rss_bytes=max(x['peak_rss_bytes'] for x in resources),commit_paths=paths,published_source_objects=published,Eye_bytes_opened=0))
    checkpoint('pins seals legal equivalence and owned-path audit')
if __name__=='__main__':main()
