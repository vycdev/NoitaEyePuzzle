from common916 import *
from source916 import packet
from solve916 import crib_matrix,labels,grade
from independent916 import verify_geometry,encode,recount_masks

def make_inputs():
    clock('stage3_generation_before')
    write(D/'PILOT_CODE_FREEZE.json',dict(
        files=[pin(D/name) for name in ['common916.py','source916.py','context_source916.py','geometry916.py','solve916.py','solver916.cpp','full916.py','independent916.py','pilot916.py','FORM.md','FORM.json','SOURCE_AMENDMENT.md','PILOT_PROTOCOL.md']],
        binaries=[pin(G/'solver916'),pin(G/'solver867')],
        public_books=pin(ROOT/'results/eye_map_source_20261030/generated/books.json'),
        utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_any_fresh_pilot_plant=True))
    tic=time.monotonic();packs=[];pins=[]
    for i in range(4):
        p,t=packet('pilot_'+str(i),i,91603000+i)
        q,u=packet('null_'+str(i),i,91604000+i)
        for x,y in [(p,t),(q,u)]:
            assert all(verify_geometry(x['cipher'],read(D/'FORM.json')['passages']))
            assert all(encode(y['key'],b)==c for b,c in zip(y['source']['pt'],x['cipher']))
            recount_masks(y['source'],x['cipher'],read(D/'FORM.json')['passages'])
        assert t['source']['pt']!=u['source']['pt']
        for regime in ['KP_LABELS','KP_FULL']:
            for level in LEVELS:
                mask=t['source']['masks'][level]
                for kind,cp,ct,values in [('TRUE',p,t,t['source']['pt']),('WRONG',p,t,u['source']['pt']),('NULL',q,u,t['source']['pt'])]:
                    ident=f'{level}_{regime}_{kind}_{i}'
                    v=dict(cp,id=ident,crib=crib_matrix(cp,values,mask))
                    if regime=='KP_LABELS':v['supplied']={k:ct['key'][k] for k in ['D','read']}
                    ip=G/'pilot_inputs'/(ident+'.json');write(ip,v);pins.append(pin(ip))
        packs.append(dict(index=i,plant=p['id'],null=q['id'],plant_input=pin(G/'inputs'/(p['id']+'.json')),plant_truth=pin(G/'answers'/(p['id']+'.json')),null_input=pin(G/'inputs'/(q['id']+'.json')),null_truth=pin(G/'answers'/(q['id']+'.json')),counts=t['source']['counts'],isomorphs=18))
    charge('pilot_source_generation_and_preflight',time.monotonic()-tic)
    write(D/'PILOT_INPUT_COMMITMENT.json',dict(cases=packs,inputs=pins,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_any_pilot_solver=True,truth_sealed=True,source=pin(D/'source916.py'),context=pin(D/'context_source916.py'),full_solver=pin(D/'full916.py'),labels_solver=pin(D/'solver916.cpp'),protocol=pin(D/'PILOT_PROTOCOL.md')))
    clock('stage3_generation_complete',plants=4,nulls=4,solver_inputs=len(pins))

def run_full(v,op,cap):
    ip=G/'pilot_inputs'/(v['id']+'.json');tic=time.monotonic()
    with op.with_suffix('.log').open('w') as f:
        child=subprocess.Popen(['/Users/vycdev/eyeloop/venv/bin/python','-B',str(D/'full916.py'),str(ip),str(op),'--cap',str(max(.05,cap-.5))],stdout=f,stderr=subprocess.STDOUT)
        try:child.wait(timeout=cap)
        except subprocess.TimeoutExpired:
            child.kill();child.wait();write(op,dict(status='UNKNOWN',seconds=time.monotonic()-tic,reason_unknown='own-child global/per-case wall watchdog',plaintext=[],key=None))
        if child.returncode and not op.exists():raise RuntimeError(('full child failed',child.returncode))
    return read(op),time.monotonic()-tic

def run():
    clock('stage3_pilot_before');make_inputs();used=0.;outputs=[];index=[];budget_stop=False;lstar=None
    for level in LEVELS:
        for regime in ['KP_LABELS','KP_FULL']:
            for kind in ['TRUE','WRONG','NULL']:
                for i in range(4):
                    remaining=2400-used
                    if remaining<=1:budget_stop=True;break
                    cap=min(600.,remaining-.5);ident=f'{level}_{regime}_{kind}_{i}';ip=G/'pilot_inputs'/(ident+'.json');v=read(ip);op=G/'pilot_outputs'/(ident+'.json');op.parent.mkdir(parents=True,exist_ok=True)
                    clock('stage3_case_before',id=ident,cap=cap,pilot_used=used)
                    if regime=='KP_LABELS':
                        tic=time.monotonic();z=labels(v,v['supplied'],v['crib'],op,max(.05,cap-.5));wall=time.monotonic()-tic
                    else:
                        z,wall=run_full(v,op,cap);charge('pilot_KP_FULL',wall,id=ident)
                    used+=wall;outputs.append(pin(op));row=dict(id=ident,index=i,level=level,regime=regime,kind=kind,status=z['status'],wall_seconds=wall,cap_seconds=cap,global_censored=cap<600,max_prefix=z.get('max_prefix'),nodes=z.get('nodes'),build_seconds=z.get('build_seconds'),reason_unknown=z.get('reason_unknown'));index.append(row)
                    write(D/'PILOT_PROGRESS.json',dict(rows=index,numerical_seconds=used));clock('stage3_case_complete',**row,pilot_used=used)
                    if cap<600:budget_stop=True;break
                    if (kind=='TRUE' and z['status']!='SAT') or (kind!='TRUE' and z['status']!='UNSAT'):break
                if budget_stop:break
            if budget_stop:break
        if budget_stop:break
        # Only a complete status-positive level can possibly qualify. Seal it
        # before checking planted text, and stop at its first complete pass.
        current=[r for r in index if r['level']==level]
        candidate=len(current)==24 and all(r['status']==('SAT' if r['kind']=='TRUE' else 'UNSAT') for r in current)
        if candidate:
            write(D/(level+'_PILOT_SEAL.json'),dict(outputs=[pin(G/'pilot_outputs'/(r['id']+'.json')) for r in current],before_answer_grading=True))
            passed=True
            for r in current:
                if r['kind']!='TRUE':continue
                z=read(G/'pilot_outputs'/(r['id']+'.json'));t=read(G/'answers'/('pilot_'+str(r['index'])+'.json'))
                passed=passed and z['plaintext']==t['source']['pt']
            if passed:lstar=level;break
    write(D/'PILOT_SEAL.json',dict(outputs=outputs,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),before_answer_grading=True,numerical_seconds=used,budget_exhausted=budget_stop))
    rows=[]
    for r in index:
        ident=r['id'];v=read(G/'pilot_inputs'/(ident+'.json'));z=read(G/'pilot_outputs'/(ident+'.json'));truth=read(G/'answers'/(('null_' if r['kind']=='NULL' else 'pilot_')+str(r['index'])+'.json'))
        if r['regime']=='KP_LABELS':g=grade(v,z,truth,v['supplied'],v['crib'])
        else:
            sat=z['status']=='SAT';g=dict(exact_plaintext=sat and z['plaintext']==truth['source']['pt'],exact_original_key=sat and maps(z['key'])==maps(truth['key']) and z['key']['D']==truth['key']['D'] and z['key']['read']==truth['key']['read'],exact_reencryption=sat and all(encode(z['key'],b)==c for b,c in zip(z['plaintext'],v['cipher'])),legal_witness=sat,correct_characters=sum(x==y for b,c in zip(z['plaintext'],truth['source']['pt']) for x,y in zip(b,c)) if sat else None)
        r.update({k:g.get(k) for k in ['exact_plaintext','exact_original_key','exact_reencryption','legal_witness','correct_characters']});r['refuted']=r['status']=='UNSAT';rows.append(r)
    write(D/'PILOT.json',dict(rows=rows,numerical_seconds=used,budget_exhausted=budget_stop,Lstar=lstar,scope='Fresh matrix is censored by the hard40-minute numerical pilot budget; unrun cells carry no inferred result.'))
    clock('stage3_pilot_complete',cases=len(rows),numerical_seconds=used,Lstar=lstar,budget_exhausted=budget_stop)

if __name__=='__main__':run()
