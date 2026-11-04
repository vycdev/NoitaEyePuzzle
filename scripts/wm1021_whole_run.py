"""Stage3 controls and the same four power parents; no Eye access."""
from wm1021_common import *
from wm1021_designs import *
from wm1021_search import call
from concurrent.futures import ThreadPoolExecutor
def packet(path,language=True):
    z=iter(Path(path).read_text().split());N,A,B=[int(next(z))for _ in range(3)]
    for _ in range(6):next(z)
    ds=[]
    for _ in range(4):ds.append([int(next(z))for _ in range(int(next(z)))])
    q=[int(next(z))for _ in range(N)];ct=[];cr=[]
    for _ in range(B):
        n,k=int(next(z)),int(next(z));ct.append([int(next(z))for _ in range(n)]);cr.append([int(next(z))for _ in range(k)])
    assert not list(z);return dict(N=N,A=A,domains=ds,fixed=q,ct=ct,crib=cr)
def controls():
    from wm1021_controls import reduced,oracle,signature
    from wm1021_physical import decode,encrypt
    clock('stage3_controls_before');actions,table=reduced();rows=[];faults=set()
    choices=menu()[:10]+menu()[-2:]
    for i,spec in enumerate(choices):
        p=packet(G/'inputs'/f'FINITE_LDS_{i:02}.in');p.update(cap=20,mode=1,limit=100000,table=table,spec=spec,arm=0)
        s,hs=call(f'WHOLE_FINITE_{i:02}','WHOLE',**p)
        got={signature(h,'WHOLE',p['ct'],actions)for h in hs};want=oracle(p['ct'],p['crib'],actions)
        assert s['status']in ['EXHAUSTIVE','EMPTY']and got==want
        rows.append(dict(i=i,keys=len(got),input_sha256=s['input_sha256'],output_sha256=s['output_sha256']))
        for _,_,text in got:
            original=[invert(list(r),spec)for r in text]
            for name,bad in [('wrong_design',menu()[0]if spec['id']!='REV'else menu()[1]),('wrong_parameter',menu()[3])]:
                if [invert(list(r),bad)for r in text]!=original:faults.add(name)
            if list(map(list,text))!=original:faults.add('not_inverted')
    full=[]
    for A in [27,30]:
        p=packet(G/'inputs'/f'SCORE_A{A}_REV_LDS.in');spec=menu()[0]
        s,hs=call(f'WHOLE_FULL_A{A}','WHOLE',**p,cap=10,spec=spec)
        assert len(hs)==1;h=hs[0];w=h['keyword'];text=decode('M61_A4',w,h['q'],p['ct'],A)
        assert text is not None and encrypt('M61_A4',w,h['q'],text,A)==p['ct']
        assert h['q']==p['fixed']and w==[d[0]for d in p['domains']]
        full.append(dict(A=A,key_exact=True,characters=1027,input_sha256=s['input_sha256'],output_sha256=s['output_sha256']))
    assert len(faults)==3
    write(R/'WHOLE_CONTROLS1021.json',dict(passed=True,exact_finish_sets=rows,full_global_search_controls=full,faults=sorted(faults),
        qualification='Full key-set oracle validates exact finish, not heuristic completeness. Supplied full controls test that global whole-body fitness reaches exact finish correctly.'))
    clock('stage3_controls_checkpoint',complete_sets=12,full_controls=2,faults=3)

def run():
    assert read(R/'WHOLE_CONTROLS1021.json')['passed']
    clock('stage3_power_before');jobs=[];spec=menu()[0]
    plans=[z for z in read(R/'PILOT_INPUT_SEAL1021.json')['plants']if z['design']=='REV']
    for kind in ['plant','wrong','null']:
        for item in plans:
            p=read(G/'inputs'/(item['tag']+'.json'));np=read(G/'inputs'/(item['tag']+'_null.json'))
            crib=p['exact_mapped151']
            if kind=='wrong':crib=known([r+[-1]*(n-len(r))for r,n in zip(p['exact_front151'],L)],OPEN,next(s for s in menu()if s['id']=='BLK4_reverse'))
            jobs.append(dict(tag='WHOLE_'+item['tag']+'_'+kind,consumer='WHOLE',ct=np['ciphertext']if kind=='null'else p['ciphertext'],
                crib=crib,A=p['A'],cap=120,spec=spec,limit=1))
    write(R/'WHOLE_POWER_FREEZE1021.json',dict(before_new_calls=True,solver_sha256=sha(R/'WHOLE_SOLVER1021.json'),
        cases=[dict(tag=j['tag'],ciphertext_sha256=digest(j['ct']),crib_sha256=digest(j['crib']),cap=j['cap'])for j in jobs],
        source='Same four sealed Stage2REV parents, four strong nulls; development power only, no fresh owner-gate credit'))
    results=[]
    for i in range(0,len(jobs),2):
        pair=jobs[i:i+2];guard(240,deadline=9600)
        with ThreadPoolExecutor(max_workers=2)as ex:got=list(ex.map(lambda j:call(**j),pair))
        overlap=read(G/'overlap.json');overlap.append(min(s['wall_seconds']for s,h in got));write(G/'overlap.json',overlap)
        results +=[dict(summary=s,hits=h)for s,h in got]
        write(G/'whole_progress.json',results);clock('stage3_pair_checkpoint',calls=len(results))
    write(G/'whole_results_sealed.json',results)
    write(R/'WHOLE_OUTPUT_SEAL1021.json',dict(before_answers=True,results_sha256=sha(G/'whole_results_sealed.json'),
        outputs=[dict(tag=r['summary']['tag'],sha256=r['summary']['output_sha256'])for r in results]))
    # Reuse the unchanged1011 certificate, in encipher order.
    import types
    checker=types.ModuleType('wm_whole_checker')
    src=(ROOT/'scripts/tq1011_certificate.py').read_text().replace('from tq1011_common import *','from wm1021_common import *').replace('from tol1001_physical import','from wm1021_physical import')
    exec(src,checker.__dict__)
    from wm1021_physical import decode,encrypt
    grades=[]
    for item in plans:
        r=next(x for x in results if x['summary']['tag']=='WHOLE_'+item['tag']+'_plant')
        ans=read(G/'answers'/(item['tag']+'.json'));p=read(G/'inputs'/(item['tag']+'.json'));cert=None
        if r['hits']:
            h=r['hits'][0];w=h['keyword'];text=decode('M61_A4',w,h['q'],p['ciphertext'],p['A'])
            assert text is not None and encrypt('M61_A4',w,h['q'],text,p['A'])==p['ciphertext']
            cert=checker.certificate(dict(w=w,q=h['q'],text=text),ans,p['ciphertext'],p['A'])
        grades.append(dict(tag=item['tag'],passed=bool(cert and checker.passes(cert)),certificate=cert))
    neg=[r['summary']for r in results if not r['summary']['tag'].endswith('_plant')]
    passes=sum(g['passed']for g in grades)
    write(R/'WHOLE_POWER1021.json',dict(grades=grades,passes=passes,plants=4,negative_calls=len(neg),
        negative_keys=sum(r['witnesses']for r in neg),negative_caps=sum(r['status']=='UNKNOWN'for r in neg),
        qualified=passes>=2 and all(r['status']=='EMPTY'for r in neg),calls=len(results),
        projection_credit=0,owner_gate_credit=False))
    clock('stage3_checkpoint',passes=passes,plants=4)
if __name__=='__main__':
    if sys.argv[1]=='controls':controls()
    else:run()
