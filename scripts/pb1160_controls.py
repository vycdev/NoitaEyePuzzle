"""Reduced complete verdict oracle, algebra counterexamples and full-key controls."""
from pb1160_native import *

def algebra():
    tick=time.monotonic();rr=random.Random(11600001);cases=0;characters=0;mutated_rejections=0;exhaustive=[];queries=[];expected=[]
    # Complete ciphertext spaces. Every legal raw key and every source word is
    # enumerated with the unchanged pb1147 encrypter, then native existence is
    # checked for EVERY possible observed packet in the reduced universe.
    for n,length in [(5,4),(7,3),(11,3)]:
        A=2;P=2
        for host in DESIGNS:
            d=dict(host,period=P,opening=0)
            for rung in ['R1','R2']:
                sitebanks=itertools.permutations(bank(d['bank_recipe'],n,A)) if rung=='R1' else itertools.permutations(range(n),A)
                images=set();keycount=0;encs=0
                for B in sitebanks:
                    for K in itertools.product(range(n),repeat=P):
                        key=dict(bank=list(B),dials=list(K));keycount+=1
                        for word in itertools.product(range(A),repeat=length):
                            pt=[list(word)];ct=encode(d,key,pt,n,A);assert literal(d,key,pt,n,A)==ct;images.add(tuple(ct[0]));encs+=1
                            sites=[(raw(g,0,t,n,0)-K[driven_phase(d,0,t,pt[0])])%n for t,g in enumerate(ct[0])]
                            assert all((a==b)==(x==y) for a,x in zip(pt[0],sites) for b,y in zip(pt[0],sites));assert len(set(sites))<=A
                            assert sites==[B[a] for a in word]
                            cases+=1;characters+=length
                for cy in itertools.product(range(n),repeat=length):
                    ct=[list(cy)];q=query(d,rung,ct,n,A,seconds=1,gauge=False,support=False);queries.append((q,dict(d=d,rung=rung,ct=ct,n=n,A=A)));expected.append(tuple(cy) in images)
                exhaustive.append(dict(n=n,A=A,period=P,opening=0,length=length,host=d['id'],rung=rung,raw_keys=keycount,source_words=A**length,forward_cases=encs,ciphertext_space=n**length,legal_ciphertexts=len(images)))
    rows,c=batch(queries,'control_complete',110)
    for i,(o,want) in enumerate(zip(rows,expected)):
        assert o['status'] in ['SAT','UNSAT'],(i,o)
        assert (o['status']=='SAT')==want,(i,o,want)
    # Exhaustive bank elimination over all site words for each prime. This tests
    # necessity AND sufficiency, with no encoder image used as the truth table.
    relation_checks=0
    for n in [5,7,11]:
        for word in itertools.product(range(2),repeat=4):
            for sites in itertools.product(range(n),repeat=4):
                relation=all((a==b)==(x==y) for a,x in zip(word,sites) for b,y in zip(word,sites))
                assigned={};legal=True
                for a,x in zip(word,sites):
                    if a in assigned and assigned[a]!=x:legal=False
                    assigned[a]=x
                legal=legal and len(set(assigned.values()))==len(assigned)
                assert relation==legal;relation_checks+=1
    # Two proved faults: same rank forced to two sites; two ranks forced to one.
    d=dict(DESIGNS[0],period=1,opening=4);faults=[]
    for name,ct,pt in [('equal_rank_two_sites',[[0,1]],[[0,0]]),('injectivity',[[0,0]],[[0,1]])]:
        o=native(d,'R2',ct,'fault_'+name,n=5,A=2,seconds=5,crib=pt,gauge=False);assert o['status']=='UNSAT';faults.append(dict(name=name,result=o))
    mutant=native(d,'R2',[[0,0]],'mutant',n=5,A=2,seconds=5,crib=[[0,1]],gauge=False,injective=False);assert mutant['status']=='SAT'
    # Unknown clocks require rank-compatible site naming: support alone is
    # insufficient. Find an explicit fixed-dial counterexample exhaustively.
    d=dict(DESIGNS[1],period=2,opening=0);counter=None;key=dict(bank=[0,1],dials=[0,1])
    true_images={tuple(encode(d,dict(bank=list(B),dials=[0,1]),[list(w)],5,2)[0]) for B in itertools.permutations(range(5),2) for w in itertools.product(range(2),repeat=4)}
    for cy in itertools.product(range(5),repeat=4):
        if cy in true_images:continue
        for phases in itertools.product(range(2),repeat=4):
            sites=[(x-key['dials'][p])%5 for x,p in zip(cy,phases)]
            if len(set(sites))<=2:counter=dict(ciphertext=list(cy),unconstrained_phases=list(phases),sites=sites,dials=[0,1],no_legal_named_plaintext=True);break
        if counter:break
    assert counter
    out=dict(status='PASS',exhaustive=exhaustive,forward_cases=cases,characters=characters,complete_verdict_queries=len(queries),site_word_equivalence_checks=relation_checks,faults=faults,injectivity_mutant=mutant,support_alone_counterexample=counter,native_batch_call=c,seconds=time.monotonic()-tick)
    write(R/'ALGEBRA1160.json',out)

def full():
    rr=random.Random(11600004);rows=[]
    for d in DESIGNS:
        for rung in ['R1','R2']:
            key=draw(d,rung,1160001000+d['index']+int(rung[1]));pt=[[rr.randrange(27) for _ in range(n)] for n in L];ct=encode(d,key,pt)
            o=native(d,rung,ct,f'full_{d["id"]}_{rung}',seconds=115,dials=key['dials'],fixed_bank=key['bank'],gauge=False)
            if o['status']=='CAPPED':o=native(d,rung,ct,f'full_{d["id"]}_{rung}_rerun',seconds=595,dials=key['dials'],fixed_bank=key['bank'],gauge=False)
            assert o['status']=='SAT' and o['plaintext']==pt
            op=G/f'outputs/full_key_control{len(rows)}.json';write(op,o);rows.append(dict(host=d['id'],rung=rung,correct=1027,output=pin(op),result={k:o[k] for k in ['status','seconds','nodes','rounds','peak_rss_bytes','literal_reencrypts','legal_bank']}))
    write(R/'FULLKEY_CONTROLS1160.json',dict(status='PASS',rows=rows,characters=4108))
if __name__=='__main__' and sys.argv[1] in ['algebra','full']:globals()[sys.argv[1]]()

def support_controls():
    queries=[];expected=[];details=[]
    for n,length in [(5,4),(7,3),(11,3)]:
        for host in DESIGNS:
            d=dict(host,period=2,opening=1)
            for rung in ['R1','R2']:
                images=set();banks=itertools.permutations(bank(d['bank_recipe'],n,2)) if rung=='R1' else itertools.permutations(range(n),2)
                for B in banks:
                    for K in itertools.product(range(n),repeat=2):
                        for w in itertools.product(range(2),repeat=length):images.add(tuple(encode(d,dict(bank=list(B),dials=list(K)),[list(w)],n,2)[0]))
                for cy in itertools.product(range(n),repeat=length):
                    ct=[list(cy)];queries.append((query(d,rung,ct,n,2,seconds=1,support=True),dict(d=d,rung=rung,ct=ct,n=n,A=2)));expected.append(cy in images)
                details.append(dict(n=n,length=length,host=d['id'],rung=rung,ciphertext_space=n**length,legal_ciphertexts=len(images)))
    rows,c=batch(queries,'support_complete',110)
    for i,(o,w) in enumerate(zip(rows,expected)):assert o['status'] in ['SAT','UNSAT'] and (o['status']=='SAT')==w,(i,o,w)
    write(R/'SUPPORT_CONTROLS1160.json',dict(status='PASS',complete_verdict_queries=len(queries),details=details,call=c,full_native_gauge_and_support_branching=True))

if __name__=='__main__' and sys.argv[1]=='support_controls':support_controls()
