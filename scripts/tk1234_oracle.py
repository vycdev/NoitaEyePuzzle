"""Independent exhaustive checks of TC2 row projection and native full search."""
from tk1234_campaign import *
def support():
    clock('row_projection_oracle',True);cmd=['clang++','-std=c++17','-O2','-I',str(G/'include'),'-I',str(ROOT/'scripts'),str(ROOT/'scripts/tk1234_supportcheck.cpp'),'-o',str(G/'supportcheck')];subprocess.run(cmd,check=True,timeout=60)
    cases=[];expected=[]
    for n in (3,4,5,6,7):
        permutations=[p for p in itertools.permutations(range(n)) if defect(p)<=2 and defect(p)%2==0]
        for j in range(200):
            rng=random.Random(1234000001000+n*1000+j);rows=[]
            for p in range(n):
                rows.append([v for v in range(n) if rng.random()<(.25 if j%3==0 else .7)])
            if j%4==0:
                witness=rng.choice(permutations)
                rows=[sorted(set(row+[witness[p]])) for p,row in enumerate(rows)]
            valid=[p for p in permutations if all(p[i] in rows[i] for i in range(n))]
            want=[sorted({p[i] for p in valid}) for i in range(n)] if valid else []
            cases.append(rows);expected.append(dict(feasible=bool(valid),rows=want))
    write(G/'inputs/support_cases.json',cases);subprocess.run([str(G/'supportcheck'),str(G/'inputs/support_cases.json'),str(G/'outputs/support_cases.json')],check=True,timeout=60)
    actual=read(G/'outputs/support_cases.json');assert actual==expected,next(((i,a,e) for i,(a,e) in enumerate(zip(actual,expected)) if a!=e),None)
    dump('SUPPORT_ORACLE1234',dict(utc=utc(),status='PASS',cases=len(cases),n=[3,4,5,6,7],definition='Full independent permutation census with even transposition distance<=2; every row support and feasibility agree.',input=pin(G/'inputs/support_cases.json'),output=pin(G/'outputs/support_cases.json')))
def native(version='v2',engine='native',**options):
    clock('native_30_case_oracle',True);rows=[]
    for i in range(30):
        rng=random.Random(1234000000000+i);n=5;a=2;k=uniform_key(1234000000000+10000+i,n,a);pt=[[rng.randrange(a) for _ in range(5+i%3)] for _ in range(2)];ct=physical(pt,k['T'],k['q'],n,a)
        p=dict(n=n,a=a,ciphertext=ct,crib=[r[:] for r in pt],enumerate_all=True,engine=engine);p.update(options)
        if i%5==0:p['fixed_T']=k['T']
        elif i%5==1:p['fixed_q']=k['q']
        elif i%5==2:p['crib'][1][-1]=None
        elif i%5==3:p['ciphertext']=[r[:] for r in ct];p['ciphertext'][0][1]=p['ciphertext'][0][0]
        else:p['copies']=[[0,0,1,0,1]]
        expected=set()
        for per in itertools.permutations(range(n)):
            T=[list(range(n)),list(per)]
            if not legal(T,n,a,2) or ('fixed_T' in p and T!=p['fixed_T']):continue
            for q in itertools.permutations(range(n)):
                if 'fixed_q' in p and list(q)!=p['fixed_q']:continue
                text=decode(p['ciphertext'],pulls(T,n),q,n,a)
                if text is None:continue
                if any(x is not None and text[b][t]!=x for b,row in enumerate(p['crib']) for t,x in enumerate(row)):continue
                if any(text[b][t:t+l]!=text[c][u:u+l] for b,t,c,u,l in p.get('copies',[])):continue
                expected.add((tuple(map(tuple,T)),tuple(q),tuple(map(tuple,text))))
        out,row=call(f'{engine}_{version}_oracle{i}',p,30)
        actual={(tuple(map(tuple,x['T'])),tuple(x['q']),tuple(map(tuple,x['plaintext']))) for x in out['keys']}
        assert out['complete'] and actual==expected,(i,out['status'],len(actual),len(expected))
        rows.append(row|dict(literal_keys=len(expected),agreement=True))
    dump(engine.upper()+'_ORACLE_'+version+'_1234',dict(utc=utc(),status='PASS',cases=30,rows=rows))
def cpsat():native('v2','cpsat')
def action_only(engine='cpchart',version='v1'):
    clock('supplied_action_hidden_text_oracle_'+engine,True);rows=[]
    for i in range(30):
        rng=random.Random(1234000005000+i);n=5;a=2;k=uniform_key(1234000005000+10000+i,n,a);pt=[[rng.randrange(a) for _ in range(5+i%3)] for _ in range(2)];ct=physical(pt,k['T'],k['q'],n,a)
        fraction=(1,.5,0)[i%3];p=dict(n=n,a=a,ciphertext=ct,fixed_T=k['T'],crib=[[x if t<int(len(row)*fraction) else None for t,x in enumerate(row)] for row in pt],engine=engine,enumerate_all=True)
        if i%5==0:p['fixed_q']=k['q']
        if i%5==4:
            p['fixed_q']=k['q'];bad=next(y for y in range(n) if k['q'][y] not in banks(n,a) and y!=ct[0][1]);p['ciphertext']=[row[:] for row in ct];p['ciphertext'][0][0]=bad
        expected=set();T=k['T']
        for q in itertools.permutations(range(n)):
            if 'fixed_q' in p and list(q)!=p['fixed_q']:continue
            text=decode(p['ciphertext'],pulls(T,n),q,n,a)
            if text is None:continue
            if any(x is not None and text[b][t]!=x for b,row in enumerate(p['crib']) for t,x in enumerate(row)):continue
            expected.add((tuple(map(tuple,T)),tuple(q),tuple(map(tuple,text))))
        out,row=call(f'{engine}_{version}_action_oracle{i}',p,30);actual={(tuple(map(tuple,x['T'])),tuple(x['q']),tuple(map(tuple,x['plaintext']))) for x in out['keys']}
        assert out['complete'] and actual==expected,(i,out['status'],len(actual),len(expected))
        rows.append(row|dict(literal_keys=len(expected),agreement=True))
    dump(engine.upper()+'_ACTION_ORACLE_'+version+'_1234',dict(utc=utc(),status='PASS',cases=30,rows=rows))
def anneal(engine='anneal',version='v1'):
    clock('anneal_exact_naming_oracle',True);rows=[]
    for i in range(30):
        rng=random.Random(1234000008000+i);n=5;a=2;k=uniform_key(1234000008000+10000+i,n,a);pt=[[rng.randrange(a) for _ in range(5+i%3)] for _ in range(2)];ct=physical(pt,k['T'],k['q'],n,a);p=dict(n=n,a=a,ciphertext=ct,crib=pt,fixed_T=k['T'],engine=engine)
        if i%5==1:p['fixed_q']=k['q']
        elif i%5==2:p['ciphertext']=[r[:] for r in ct];p['ciphertext'][0][-1]=(p['ciphertext'][0][-1]+1)%n
        elif i%5==3:p['copies']=[[0,0,1,0,1]]
        elif i%5==4:p['fixed_T']=[list(range(n)),[1,0,2,3,4]]
        valid=[]
        if legal(p['fixed_T'],n,a,2) and all(pt[b][t:t+l]==pt[c][u:u+l] for b,t,c,u,l in p.get('copies',[])):
            for q in itertools.permutations(range(n)):
                if 'fixed_q' in p and list(q)!=p['fixed_q']:continue
                if physical(pt,p['fixed_T'],q,n,a)==p['ciphertext']:valid.append(tuple(q))
        tag='anneal_naming_oracle'+str(i) if engine=='anneal' else engine+'_'+version+'_naming_oracle'+str(i)
        out,row=call(tag,p,30)
        assert (out['status']=='SAT')==bool(valid),(i,out['status'],len(valid))
        if valid:assert all(tuple(key['q']) in valid for key in out['keys'])
        else:assert out['status']=='UNSAT'
        rows.append(row|dict(exact_bijections=len(valid),agreement=True))
    receipt='ANNEAL_NAMING_ORACLE1234' if engine=='anneal' else engine.upper()+'_'+version+'_NAMING_ORACLE1234'
    dump(receipt,dict(utc=utc(),status='PASS',cases=30,rows=rows,scope='Exact supplied-action naming/profile-matching classification and returned witness validity; this is not completeness of the unknown-action heuristic.'))
if __name__=='__main__':globals()[sys.argv[1]]()
