"""Complete reduced puzzle verdicts and chronological/masked controls."""
from pc1166_native import *
def main():
    clock('stage1_controls_before');queries=[];expected=[];details=[];fwd=0
    old=read(ROOT/'results/pbank2_1160_20261107/ALGEBRA1160.json')['exhaustive']
    for n,length in [(5,4),(7,3),(11,3)]:
        for host in DESIGNS:
            d=dict(host,period=2,opening=0)
            for rung in ['R1','R2']:
                images=set();banks=itertools.permutations(bank(d['bank_recipe'],n,2)) if rung=='R1' else itertools.permutations(range(n),2)
                for B in banks:
                    for K in itertools.product(range(n),repeat=2):
                        key=dict(bank=list(B),dials=list(K))
                        for w in itertools.product(range(2),repeat=length):
                            ct=encode(d,key,[list(w)],n,2);assert literal(d,key,[list(w)],n,2)==ct;images.add(tuple(ct[0]));fwd+=1
                ep=next(v for v in old if v['n']==n and v['host']==d['id'] and v['rung']==rung);assert len(images)==ep['legal_ciphertexts']
                for cy in itertools.product(range(n),repeat=length):
                    ct=[list(cy)];queries.append((query(d,rung,ct,n,2,seconds=1,gauge=False),dict(d=d,rung=rung,ct=ct,n=n,A=2)));expected.append(cy in images)
                details.append(dict(n=n,host=d['id'],rung=rung,legal_ciphertexts=len(images),verdicts=n**length,agrees1160=True))
    rows,c=batch(queries,'controls_complete',110)
    assert len(rows)==len(expected)
    for i,(o,want) in enumerate(zip(rows,expected)):assert o['status'] in ['SAT','UNSAT'] and (o['status']=='SAT')==want,(i,o,want)
    # All fixed raw keys on two reduced packets. Compare exact membership in the
    # legal key set, independently enumerating source words.
    qs=[];wants=[];sets=[]
    for host in DESIGNS:
        d=dict(host,period=2,opening=0);ct=[[0,0,1,0]];yes=0
        for B in itertools.permutations(range(5),2):
            for K in itertools.product(range(5),repeat=2):
                key=dict(bank=list(B),dials=list(K));want=any(encode(d,key,[list(w)],5,2)==ct for w in itertools.product(range(2),repeat=4));yes+=want
                qs.append((query(d,'R2',ct,5,2,seconds=1,gauge=False,dials=list(K),fixed_bank=list(B)),dict(d=d,rung='R2',ct=ct,n=5,A=2)));wants.append(want)
        sets.append(dict(host=d['id'],raw_keys=500,accepted_raw_keys=yes))
    keys,kc=batch(qs,'controls_keysets',110)
    for o,w in zip(keys,wants):assert o['status'] in ['SAT','UNSAT'] and (o['status']=='SAT')==w
    d=dict(DESIGNS[1],period=2,opening=0)
    counter=native(d,'R2',[[0,0,1,0]],'control_pair_counter',n=5,A=2,seconds=5,dials=[0,1],gauge=False);assert counter['status']=='UNSAT'
    faults=[];d=dict(DESIGNS[0],period=1,opening=4)
    for name,ct,pt in [('equal_rank_two_sites',[[0,1]],[[0,0]]),('injectivity',[[0,0]],[[0,1]])]:
        o=native(d,'R2',ct,'control_fault_'+name,n=5,A=2,seconds=5,crib=pt,gauge=False);assert o['status']=='UNSAT';faults.append(dict(name=name,status=o['status']))
    mutant=native(d,'R2',[[0,0]],'control_mutant_hall_disabled',n=5,A=2,seconds=5,crib=[[0,1]],gauge=False,injective=False);assert mutant['status']=='SAT'
    # True Hall deficit, no singleton domain: three names, only two sites.
    def hall(domains,disabled=False):
        if disabled:return True
        return any(all(v in D for v,D in zip(perm,domains)) for perm in itertools.permutations(range(3)))
    assert not hall([{0,1}]*3) and hall([{0,1}]*3,True)
    # Additional opening-mask and cross-message chronological witnesses.
    rr=random.Random(1166000001);small=[]
    for j in range(32):
        d=dict(DESIGNS[j%2],period=2,opening=3);key=draw(d,'R2',1166001000+j,n=7,A=3);pt=[[rr.randrange(3) for _ in range(9)] for _ in range(3)];ct=encode(d,key,pt,7,3);crib=[[a if rr.randrange(2) else -1 for a in row[:3]] for row in pt];o=native(d,'R2',ct,f'control_mask{j}',n=7,A=3,seconds=2,crib=crib,gauge=False);assert o['status']=='SAT';assert all(a<0 or a==b for cr,pr in zip(crib,o['plaintext']) for a,b in zip(cr,pr));small.append(dict(case=j,status='SAT'))
    full=[]
    for hi,d in enumerate(DESIGNS):
        for j in range(2):
            key=draw(d,'R2',1166002000+hi*2+j);pt=[[rr.randrange(27) for _ in range(n)] for n in L];ct=encode(d,key,pt);o=native(d,'R2',ct,f'control_full{hi}_{j}',seconds=115,dials=key['dials'],fixed_bank=key['bank'],gauge=False)
            if o['status']=='CAPPED':o=native(d,'R2',ct,f'control_full{hi}_{j}_rerun',seconds=595,dials=key['dials'],fixed_bank=key['bank'],gauge=False)
            assert o['status']=='SAT' and o['plaintext']==pt;full.append(dict(host=d['id'],case=j,status='SAT',correct=1027,seconds=o['seconds'],peak_rss_bytes=o['peak_rss_bytes']))
    write(R/'CONTROLS1166.json',dict(status='PASS',native_source=pin(ROOT/'scripts/pc1166_solver.cpp'),native_binary=pin(G/'solver'),complete_verdict_queries=len(rows),forward_cases=fwd,details=details,raw_key_membership_checks=len(keys),raw_key_sets=sets,complete_batch_call=c,keyset_call=kc,pair_support_counterexample=dict(status=counter['status'],ciphertext=[0,0,1,0],dials=[0,1]),faults=faults,Hall_disabled_mutant=dict(status='SAT',production='UNSAT',relaxation='Disables bank injectivity, including Hall/singleton/equal-site naming constraints; diagnostic only',proper_Hall_deficit_production=False,proper_Hall_deficit_mutant=True),masked_multimessage_controls=small,full_size_supplied_key_controls=full,full_size_characters=4108))
    clock('stage1_controls_complete',verdicts=len(rows))
if __name__=='__main__':main()
