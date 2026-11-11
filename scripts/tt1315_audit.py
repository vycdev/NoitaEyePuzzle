"""Independent cached-table replay of the sealed43-card practice pilot."""
from tt1315_common import *
import numpy as np
import scipy

defs(ROOT/'scripts/tq1283_child.py',{'parse'},globals())
defs(ROOT/'scripts/tq1283_replay.py',{'physical'},globals())
TABLES={}
for lang in ('en','fi'):
    with np.load(G/f'lm_{lang}.npz') as z:TABLES[lang]={k:z[k] for k in z.files}

def score(text,lang):
    total=0.
    for row in text:
        for t,x in enumerate(row):
            k=min(t+1,4);total+=float(TABLES[lang][f'lp{k}'][tuple(row[t-k+1:t+1])])
    return total

def replay(p,key):
    n=p['n'];lookup={r:j for j,r in enumerate(p['readers'])};pushes=[inverse([(v+1)%n for v in row]) for row in key['T']]
    texts=[];objective=0.;lm=0.;hits=0;known=0
    for ct,crib in zip(p['ciphertext'],p['crib']):
        pos=inverse(key['q']);text=[]
        for y,forced in zip(ct,crib):
            r=pos[y];x=lookup.get(r)
            if x is None:objective-=12
            else:hits+=1
            if forced is not None:
                if r==p['readers'][forced]:objective+=20;known+=1
                else:
                    d=abs(r-p['readers'][forced]);objective-=.3*min(d,n-d)
                x=forced
            k=min(4,len(text)+1);history=tuple(text[-(k-1):]) if k>1 else ()
            values=TABLES[p['language']][f'lp{k}'][history]
            if x is None:x=int(np.argmax(values))
            v=float(values[x]);lm+=v;objective+=v;text.append(x);pos=[pushes[x][v] for v in pos]
        texts.append(text)
    return dict(plaintext=texts,objective=objective,lm=lm,reader_hits=hits,crib_hits=known)

def grade(p,ans,out):
    assert p['readers']==readers(43) and legal(out['key'],43)
    pr=replay(p,out['key'])
    for field in ('plaintext','reader_hits','crib_hits'):assert pr[field]==out[field],field
    for field in ('objective','lm'):assert abs(pr[field]-out[field])<1e-7,field
    cert=certificate(p,out['key'],out['plaintext']);assert cert==out['certificate']
    if cert:assert physical(out['plaintext'],out['key'],43)==p['ciphertext']
    correct=sum(x==y for rr,tt in zip(ans['plaintext'],out['plaintext']) for x,y in zip(rr,tt))
    return dict(correct=correct,names=sum(x==y for x,y in zip(ans['key']['q'],out['key']['q'])),objective_gap=score(ans['plaintext'],p['language'])+20*766-pr['objective'],certificate=cert,reader_hits=pr['reader_hits'],crib_hits=pr['crib_hits'],identity_moves=sum(t==list(range(43)) for t in out['key']['T']),move_rows_exact=sum(x==y for x,y in zip(ans['key']['T'],out['key']['T'])))

def selected(a,b):
    if a is None:return b
    if a['certificate']!=b['certificate']:return b if b['certificate'] else a
    field='lm' if a['certificate'] else 'objective'
    return b if b[field]>a[field] else a

def run():
    clock('audit_before');protocol=read(R/'PROTOCOL.json');assert read(R/'STAGE0.json')['status']=='PASS'
    for p in protocol['solver_pins']:assert pin(ROOT/p['path'])==p
    assert pin(G/'search')==protocol['binary']
    for p in protocol['LM']['tables']:assert pin(ROOT/p['path'])==p
    specs=[dict(tag='harness43',input='p43_fi_75',seed=1315999,segments=1)]+protocol['pilot']
    rows=[];seals=[];warm=[]
    for s in specs:
        p=read(G/'inputs'/(s['input']+'.json'));ans=read(G/'answers'/(s['input']+'.json'));best=None
        assert physical(ans['plaintext'],ans['key'],43)==p['ciphertext']
        for seg in range(1,s['segments']+1):
            op=G/'outputs'/f'{s["tag"]}_seg{seg}.json';sealed=read(R/f'SEAL_{s["tag"]}_{seg}.json');assert pin(op)==sealed['output']
            out=read(op);g=grade(p,ans,out);seals.append(sealed['output']);rows.append(dict(tag=s['tag'],segment=seg,**g));best=selected(best,out)
            v=list(map(int,op.with_suffix('.warm').read_text().split()));key=dict(q=v[:43],T=[v[43+43*j:43+43*(j+1)] for j in range(27)]);assert len(v)==43*28 and legal(key,43)
            warm.append(dict(tag=s['tag'],segment=seg,seed=s['seed']+100000*(seg-1),identity_moves=sum(t==list(range(43)) for t in key['T']),planted_identity_moves=sum(t==list(range(43)) for t in ans['key']['T']),names=sum(x==y for x,y in zip(ans['key']['q'],key['q'])),move_rows_exact=sum(x==y for x,y in zip(ans['key']['T'],key['T']))))
        bp=G/'outputs'/(s['tag']+'_best.json');assert read(bp)==best
        final=grade(p,ans,best);tr=read(R/(s['tag']+'_TRAJECTORY.json'))['rows'][-1]
        for field in ('correct','names','certificate','reader_hits','crib_hits','identity_moves','move_rows_exact'):assert tr[field]==final[field]
        assert abs(tr['objective_gap']-final['objective_gap'])<1e-7
    children=[json.loads(v) for v in (R/'CHILDREN.jsonl').read_text().splitlines()]
    active=set();maximum=0
    for row in children:
        if row['event']=='launch':assert row['pid'] not in active;active.add(row['pid']);maximum=max(maximum,len(active))
        else:active.remove(row['pid']);assert row['returncode']==0
    assert maximum==1 and not active and len(children)==16
    dump('INITIALIZATION',dict(rows=warm,scope='Post-answer diagnostic only; no tuning or further runs. Identity counts are observations, not a causal ablation.'))
    dump('AUDIT',dict(status='PASS',rows=rows,seals=seals,all8_timed_children_reaped=True,maximum_concurrent_workers=maximum,solver_pins_unchanged=True,source_scope='1292 authorized synthetic43EN/FI dev plants only',no_Eye_access=True,independent_native_score_and_physical_replay=True,selected_best_replayed=True,cached_tables='Pinned NPZ arrays loaded once; original arithmetic/order retained. Grader optimization only; frozen solver and pilot unchanged.',python=sys.version,numpy=np.__version__,scipy=scipy.__version__,compiler=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0]))
    files=[p for p in G.rglob('*') if p.is_file() and not any(d in p.parts for d in ('cache','tmp')) and p.name!='.gitignore']
    for p in files:assert subprocess.run(['git','check-ignore','--quiet',str(p.relative_to(ROOT))]).returncode==0,('UNIGNORED_BULK',str(p))
    dump('BULK_MANIFEST',dict(files=[pin(p) for p in sorted(files)],commands=[PY+' -B scripts/tt1315_run.py stage0',PY+' -B scripts/tt1315_run.py freeze',PY+' -B scripts/tt1315_run.py pilot',PY+' -B scripts/tt1315_audit.py'],dependencies='Python3.12, numpy, scipy; clang++ -O3 -std=c++17; all numerical threads1; restoration copies the pinned43EN/FI1292 dev packets and LM tables from lane2 read-only',original_source='scripts/tq1283_search.cpp',copied_observational_source='scripts/tt1315_search.cpp',fresh_answers_opened=False,bootstrap_log_relocation=dict(original='generated/tt1315_stage0_bootstrap.log',ignored_location='generated/tt1315/bootstrap_interruption.log',reason='Own untracked bootstrap log placed under the task-local ignore; bytes preserved. All bulk remained unstaged throughout.')))
    checkpoint('audit_complete')

if __name__=='__main__':run()
