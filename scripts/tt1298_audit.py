"""Replay owned TCTIME trajectories and seal compact final evidence."""
from tt1298_run import *
def audit():
    clock('closeout_audit_before');protocol=read(R/'PROTOCOL.json')
    for p in protocol['pins']:assert pin(ROOT/p['path'])==p,('FROZEN_PIN_CHANGED',p['path'])
    assert pin(G/'search')==protocol['binary']
    rows=[]
    for s in protocol['pilot']+[protocol['null']]:
        tr=read(R/(s['tag']+'_TRAJECTORY.json'));assert [x['t'] for x in tr['rows']]==list(range(150,2401,150))
        p=read(G/'inputs'/(s['input']+'.json'));ans=read(G/'answers'/(s['input']+'.json'));best=None
        for seg in (1,2):
            op=G/'outputs'/f'{s["tag"]}_seg{seg}.json';out=read(op);assert out['seconds']<=1200
            seal=next(z for z in R.glob('SEAL_'+str(seg)+'_*.json') if any(v['tag']==s['tag'] for v in read(z)['rows']))
            assert pin(op)==next(v['output'] for v in read(seal)['rows'] if v['tag']==s['tag'])
            for t in range(150,1200,150):
                sample=Path(str(op.with_suffix(''))+'.native_output.at'+str(t));v=parse(sample);v['certificate']=certificate(p,v['key'],v['plaintext']);v=selected(best,v)
                assert dict(t=1200*(seg-1)+t,**grade(p,ans,v))==next(z for z in tr['rows'] if z['t']==1200*(seg-1)+t)
            best=selected(best,out);assert dict(t=1200*seg,**grade(p,ans,best))==next(z for z in tr['rows'] if z['t']==1200*seg)
        assert best==read(G/'outputs'/(s['tag']+'_best.json'));rows.append(dict(tag=s['tag'],snapshots=16,final=grade(p,ans,best)))
    kids=[json.loads(x) for x in (R/'CHILDREN.jsonl').read_text().splitlines()]
    assert sorted(x['pid'] for x in kids if x['event']=='launch')==sorted(x['pid'] for x in kids if x['event']=='reap')
    verdict();dump('AUDIT',dict(status='PASS',rows=rows,trajectory_rows=112,all_children_reaped=True,pins_unchanged=True,synthetic_only=True,owner_gate_credit=0,p83_credit=0))
    manifest=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and p.name!='.gitignore']
    dump('BULK_MANIFEST',dict(files=manifest,dependencies='Python3.12 numpy scipy clang++; single-thread numerical libraries',regeneration=['python -B scripts/tt1298_setup.py','clang++ -O3 -std=c++17 scripts/tt1298_search.cpp -o generated/tt1298/search','python -B scripts/tt1298_run.py stage0','python -B scripts/tt1298_run.py freeze','python -B scripts/tt1298_run.py pilot','python -B scripts/tt1298_audit.py'],limit='Timed heuristic outputs are hash-sealed observations; regeneration under different load need not reproduce selected states.',source_restoration='Exact committed1283 public-body receipts; setup reads missing ignored bodies and historical synthetic outputs from lane1 read-only. Fetch public URLs and validate receipt hashes if unavailable.'))
    clock('closeout_audit_after')
if __name__=='__main__':audit()
