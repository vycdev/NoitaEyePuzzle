"""Finite complete-set controls before any word-drag pilot is opened."""
from cdrag985_run import *
def controls():
    clock('stage1_controls_before');ref=Ref972();phys=physical_api();rows=[];faults=[];full=[]
    for ri,rule in enumerate(RULES):
        for rep in range(2):
            rng=random.Random(985010000+ri*10+rep);A=3+rep;N=11+2*rep
            w=[rng.randrange(2) for _ in range(6)];q=list(range(N));rng.shuffle(q)
            pt=[[rng.randrange(A) for _ in range(6)],[rng.randrange(A) for _ in range(5)]]
            # Full independent naming except three labels, nominal binary digits.
            ct=phys['encrypt'](pt,w,q,rule,A,N);free=rng.sample(range(N),3)
            allowed=[[int(p==q[c] or (c in free and p in [q[x] for x in free])) for p in range(N)] for c in range(N)]
            fixed=q[:]
            for c in free:fixed[c]=-1
            crib=[x[:2] for x in pt]
            # All strings supplied by the wide escape; dictionary prefix sharing
            # is also exercised with mixed word lengths and empty-space tokens.
            vocab=[[0],[1],[0,1],[1,0],[0,0,1]]
            name=f'control_{rule}_{A}'
            r,h=call(name,ct,crib,A,rule,N=N,domain=2,canonical=False,cap=20,maxhits=0,frontier=65536,vocab=vocab,allowed=allowed)
            r972,h972=ref.run(ct,crib,A,rule,N=N,domain=2,canonical=False,allowed=allowed)
            r976,h976=ref976(name,ct,crib,A,rule,N=N,domains=[list(range(2)) for _ in range(6)],fixed=fixed)
            got=set(map(signature,h));a=set(map(signature,h972));b=set(map(signature,h976))
            assert r['native']['exhaustive'] and r972['exhaustive'] and r976['exhaustive'],('control cap',name)
            assert got==a==b,('exact sets disagree',name,len(got),len(a),len(b))
            for hit in h:assert phys['encrypt'](hit['plaintext'],hit['word'],hit['q'],rule,A,N)==ct
            rows.append(dict(case=name,rule=rule,A=A,N=N,keys=len(got),same_key_and_text_sets_972_976=True,set_sha256=digest(sorted(got)),drag=r['native'],reference972=r972,reference976=r976))
    # Every rule/alphabet full-size supplied text and supplied key check.
    for ri,rule in enumerate(RULES):
        for A in [27,30]:
            name=f'{rule}_A{A}_0';p,a=plant(name);pt=a['source']['plaintext'];ct=p['ciphertext']
            w=[x%(12 if rule=='H2' else (3 if j<3 else 4) if rule=='H3' else 13 if rule=='B3' else 16 if rule=='L1' else A) for j,x in enumerate(a['word'])]
            fixed=[[int(p==a['q'][c]) for p in range(83)] for c in range(83)]
            truth=dict(plaintext=pt,word=w,q=a['q'])
            # Supplied text checks lazy constraints. Supplied key sends all 1027
            # letters through word extension with no opening, a singleton naming.
            text_r,text_h=call('fulltext_'+name,ct,pt,A,rule,fixedword=w,maxhits=0,cap=10,truth=truth)
            key_r,key_h=call('fullkey_'+name,ct,[[] for _ in pt],A,rule,fixedword=w,allowed=fixed,maxhits=0,cap=10,vocab=[],truth=truth)
            for r,h in [(text_r,text_h),(key_r,key_h)]:
                assert r['native']['exhaustive'] and h,(name,r['native'])
                assert all(hit['plaintext']==pt and phys['encrypt'](hit['plaintext'],hit['word'],hit['q'],rule,A)==ct for hit in h)
            full.append(dict(plant=name,supplied_text_hits=len(text_h),supplied_key_hits=len(key_h),characters=len(sum(pt,[])),all_exact=True))
    # Mutate three independently satisfiable full controls; the expected whole
    # text with its fixed key must disappear. Each mutant reaches the engine.
    p,a=plant('H3_A27_0');pt=a['source']['plaintext'];w=[v%(3 if j<3 else 4) for j,v in enumerate(a['word'])]
    fixed=[[int(p==a['q'][c]) for p in range(83)] for c in range(83)]
    for fault,label in [(1,'required naming row emptied'),(2,'wrong body reset letter'),(3,'last ciphertext label changed to adjacent double')]:
        r,h=call('fault_'+str(fault),p['ciphertext'],pt,27,'H3',fixedword=w,allowed=fixed,maxhits=0,vocab=[],fault=fault,cap=10)
        assert r['native']['exhaustive'] and not h,(fault,r)
        faults.append(dict(fault=label,caught=True,status=r['native']['status']))
    write(R/'CONTROLS.json',dict(status='PASS',complete_set_cases=rows,complete_set_count=len(rows),full=full,faults=faults,scope='12 exhaustive reduced full nominal key, naming and plaintext sets agree with both unchanged972 and independently authored976; 24 full-size supplied-component paths, 3 reached faults. No unknown-key recovery or owner-gate credit.'))
    clock('stage1_controls_checkpoint',complete_set_cases=len(rows),fullsize=len(full)*2,faults=len(faults))
if __name__=='__main__':controls()
