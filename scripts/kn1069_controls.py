from kn1069_run import *
def main():
    clock('stage1_before');rows=[];full=[];faults=[];act=table(7,2)
    for i in range(10):
        rng=random.Random(1069100000+i);n,a=7,2;w=[rng.randrange(a),rng.randrange(a),0,0];q=list(range(n));rng.shuffle(q)
        text=[[rng.randrange(a) for _ in range(9)],[rng.randrange(a) for _ in range(10)]]
        text[1][:2]=text[0][:2];text[1][4:7]=text[0][3:6];ct=encrypt(w,q,text,a,n)
        blocks=[[0,3,1,4,3]];p=dict(n=n,a=a,ct=ct,cr=[r[:i%4] for r in text],w=w,cap=30,limit=100000,enumerate_unused=1,seed=1069110000+i,blocks=blocks,equalities=constraints(ct,blocks))
        if i==8:p['cr'][0]=[1-v for v in p['cr'][0]]+[1-text[0][0]]
        if i==9:p['equalities'].append([0,9+next(j for j,v in enumerate(text[1]) if v!=text[0][0])])
        expected=set()
        for qq in itertools.permutations(range(n)):
            pt=decode_legal(w,list(qq),ct,p['cr'],a,n)
            if pt is not None:
                flat=sum(pt,[])
                if all(flat[u]==flat[v] for u,v in p['equalities']):expected.add(tuple(qq))
        r,out=native(f'control_tiny{i}',p,'reduced_control',act,'-');got={tuple(h['q']) for h in out if h['type']=='witness'}
        assert r['summary']['status'] in ['EMPTY','EXHAUSTIVE'] and got==expected,('FAILED_CONTROL',i,len(expected),len(got))
        for h in out:
            if h['type']=='witness':verify(h,p)
        rows.append(dict(case=i,tuples=5040,expected=len(expected),emitted=len(got),exact_set_match=True,input=r['input'],output=r['output']))
    cases=wall_cases()
    for c in cases:
        p=packet(c,10);ans=read(c['answer']['path']);p['q']=ans['q'];p['cr']=[[] for _ in p['ct']]
        r,out=native(f'control_full{c["case"]}',p,'full_key_control');hs=[h for h in out if h['type']=='witness'];assert len(hs)==1 and verify(hs[0],p)==ans['text']
        full.append(dict(case=c['case'],characters=1027,exact_reencryption=True,output=r['output']))
    p=packet(cases[0],10);ans=read(cases[0]['answer']['path']);p['q']=ans['q']
    for i in range(3):
        bad=copy.deepcopy(p)
        if i==0:bad['w'][0]=(bad['w'][0]+1)%27;name='wrong_root'
        elif i==1:bad['cr']=[r[1:n+1] for r,n in zip(ans['text'],SHAPE)];name='crib_offset_one'
        else:
            continuous=encrypt(ans['w'],ans['q'],[sum(ans['text'],[])],27)[0];bad['ct']=[continuous[o:o+n] for o,n in zip(OFF,L)];name='missing_body_reset'
        r,out=native('fault_'+name,bad,'fault_control');assert not any(h['type']=='witness' for h in out),('FAILED_CONTROL fault',name)
        faults.append(dict(fault=name,caught=True,output=r['output']))
    write(R/'CONTROLS1069.json',dict(status='PASS',reduced_answer_sets=rows,full_key_controls=full,faults=faults,calls=17,brute_force_tuples=50400,full_reencrypted_characters=4108,score='Frozen1013Englishorder5; full exact-propagation continuation sum; no annealing.',copy_constraints='All18 exact supplied geometry blocks; whole blocks, no detector false-positive pairs.',gate_credit=0))
    write(R/'BUILD1069.json',dict(binary=pin(G/'engine'),source=pin(ROOT/'scripts/kn1069_engine.cpp'),included_pinned_engine=pin(ROOT/'scripts/hy1019_engine.cpp'),actions=pin(G/'tables/A27.actions'),model=pin(G/'tables/A27_order5.bin'),command='clang++ -O3 -std=c++17 scripts/kn1069_engine.cpp -o generated/kn1069/engine'))
    clock('stage1_complete',status='PASS',calls=17)
    checkpoint('1069 validate exact copy propagation and language-ordered naming',['scripts/kn1069_engine.cpp','scripts/kn1069_run.py','scripts/kn1069_controls.py',str(R.relative_to(ROOT))])
if __name__=='__main__':
    try:main()
    except Exception as e:
        write(R/'CONTROL_FAILURE1069.json',dict(status='FAILED_CONTROL',exception=repr(e)));raise
