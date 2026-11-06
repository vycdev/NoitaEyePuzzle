"""All synthetic qualification controls, followed by a committed verdict."""
from kt1110_synthetic import *
from kt1110_catalogue import recipe,canonical,edge_catalogue

def witness_survives(D,M,packet,naming,h):
    assert all(D.names[g]&(1<<naming.index(g)) for g in range(M['n']))
    text=decode(M,packet,naming,h);assert text is not None
    for b,row in enumerate(text):
        for t,a in enumerate(row):
            o=D.obs[D.positions[b,t]]
            assert o['letters']&(1<<a) and o['acts']&(1<<h[a])

def all_witnesses(M,packet,D):
    n=M['n'];A=M['A'];K=M['K'];keys=0;classes=set();maps=set()
    hs=list(itertools.product(range(K),repeat=A)) if M['arm']=='U' else [tuple(a%2 for a in range(A))]
    for initial in itertools.permutations(range(n)):
        for h in hs:
            text=decode(M,packet,initial,h)
            if text is None:continue
            keys+=1;classes.add(tuple(map(tuple,text)));maps.add(h)
            witness_survives(D,M,packet,initial,h)
    return dict(keys=keys,classes=len(classes),maps=len(maps))
def coordinate_controls():
    count=0;reflection=0
    for n in [5,7,9]:
        cats=edge_catalogue(n)
        for edges in cats:
            for shift in [0,1,n-1]:
                M=model(n=n,A=2,m=2,s=1,edges=edges);rng=random.Random(1110109000+count);deck=list(range(n));rng.shuffle(deck);h=[0,2];text=[[rng.randrange(2) for _ in range(9)]]
                new=copy.deepcopy(M);new['bank']=[(x-shift)%n for x in M['bank']];new['edges']=[[(x-shift)%n for x in e] for e in M['edges']]
                nd=[deck[(x+shift)%n] for x in range(n)]
                assert encrypt(M,text,deck,h)==encrypt(new,text,nd,h)
                assert canonical(M['edges'],n)==canonical(new['edges'],n)
                # Direct conjugation verifies reflection flips C direction.
                U=actions(M);reflected=[[(-u[(-x)%n])%n for x in range(n)] for u in U]
                assert reflected[0]==[(x-1)%n for x in range(n)] and reflected[0]!=U[0]
                count+=1;reflection+=1
    return dict(translations=count,signed_reflections=reflection,invalid_unsigned_reflection_quotient_rejected=True)
def main():
    clock('stage1_controls_before');build();native=Native();reduced=[];full=[];faults=[];mutants=[]
    for K in [2,3,4]:
        for i in range(12):
            n=5 if i<8 else 6;A=2 if i<10 else 3
            edges=[(0,1),(2,3),(1,4)][:K-1];M=model(n=n,A=A,m=1 if n==6 else 2,s=i%n,edges=edges)
            seed=1110100000+K*100+i;rng=random.Random(seed);naming=list(range(n));rng.shuffle(naming);h=[rng.randrange(K) for _ in range(A)]
            text=[[rng.randrange(A) for _ in range(8+b)] for b in range(2)];packet=encrypt(M,text,naming,h)
            if i in [3,6,9]:packet[1][-1]=rng.randrange(n)
            D=Domains(M,packet);b=D.solve();a=tier_a(M,packet);nb=native.check(M,packet);na=native.check(M,packet,1)
            assert (b['status']=='DEAD')==(nb['tier']!=0),(K,i,b,nb)
            assert (a['status']=='DEAD')==(na['tier']!=0),(K,i,a,na)
            oracle=all_witnesses(M,packet,D)
            assert not oracle['keys'] or a['status']==b['status']=='OPEN',(K,i,oracle,a,b)
            p=G/f'controls/reduced_K{K}_{i}.json';write(p,dict(model=M,seed=seed,ciphertext=packet,oracle=oracle,independent=b,native=nb))
            reduced.append(dict(K=K,case=i,n=n,A=A,maps_enumerated=K**A,namings_enumerated=math.factorial(n),**oracle,tierA=a['status'],tierB=b['status'],slack=not oracle['keys'] and b['status']=='OPEN',artifact=pin(p)))
        clock('stage1_reduced_complete',K=K,cases=12)
        for i in range(4):
            M=recipe(['TOPDECK','PORT7','PORT10','TOPDECK'][i],K);M['arm']='U';seed=1110110000+K*100+i;x=synthetic(M,seed);packet=x['ciphertext']
            nb=native.check(M,packet);na=native.check(M,packet,1);D=Domains(M,packet);b=D.solve()
            assert not nb['tier'] and not na['tier'] and b['status']=='OPEN',(K,i,nb,na,b)
            witness_survives(D,M,packet,x['naming'],x['h'])
            p=G/f'controls/full_K{K}_{i}.json';write(p,x);full.append(dict(K=K,case=i,input=pin(p),native=nb,independent=b,all_letters_used=len(set(sum(x['plaintext'],[])))==27))
            bad=copy.deepcopy(packet);bad[0][1]=bad[0][0]
            B=set(M['bank']);successors={U[s] for U in actions(M) for s in B}
            assert not B&successors,'independent physical no-double premise'
            assert sum(a!=b for a,b in zip(sum(packet,[]),sum(bad,[])))==1
            fa=tier_a(M,bad);fb=native.check(M,bad);assert fa['status']=='DEAD' and fb['tier'] in [1,2]
            faults.append(dict(K=K,case=i,one_cell_change=True,premise='For every legal naming and fixed h, B and union_c Uc(B) are disjoint; a repeated first glyph is impossible.',read_bank=sorted(B),successor_bank=sorted(successors),certificate=fa,native=fb))
            if K>2:
                smaller=copy.deepcopy(M);smaller['K']-=1;smaller['edges']=smaller['edges'][:-1]
                # The removed-action mutant is the literal smaller model, not an approximation.
                mm=native.check(smaller,packet);di=Domains(smaller,packet).solve()
                assert (mm['tier']!=0)==(di['status']=='DEAD')
                if K==3:
                    normalized=copy.deepcopy(smaller);normalized['edges']=[[0,M['edges'][0][1]-1]];normalized['s']=(M['s']-1)%83;normalized['bank']=[(v-1)%83 for v in M['bank']]
                    ref=native.reference(normalized,packet);assert (mm['tier']!=0)==(ref!=0)
                mutants.append(dict(K=K,case=i,kminus1=mm,independent=di))
        clock('stage1_full_complete',K=K,plants=4,faults=4)
    # At least1000frozen geometries, both tiers/arms, entirely synthetic parent.
    parent=read(G/'controls/full_K2_0.json')['ciphertext'];comparisons=[];N=82*83*41
    ids=random.Random(1110108000).sample(range(N),1000)
    write(R/'K2_REPLAY_FREEZE1110.json',dict(sample_seed=1110108000,geometries=ids,parent=pin(G/'controls/full_K2_0.json'),arms=['P','U'],tiers=[1,2],Eye_input=False))
    for idx in ids:
        m,left=divmod(idx,83*41);s,k=divmod(left,41)
        for arm in ['P','U']:
            M=model(m=m+1,s=s,edges=[(0,k+1)],arm=arm)
            for tier in [1,2]:
                actual=native.check(M,parent,tier);ref=native.reference(M,parent,tier)
                assert (actual['tier']!=0)==(ref!=0),(M,tier,actual,ref)
                comparisons.append(dict(id=idx,arm=arm,tier=tier,actual=actual['tier'],reference=ref))
    write(G/'controls/k2_replay.json',comparisons)
    # Authorized inherited1104cores only, not a raw packet or a new Eye call.
    core=[];old=read(ROOT/'results/deckdomain_1104_20261106/EYE_DOMAIN1104.json')
    for row in old['rows']:
        name=row.get('recipe') or row.get('model');M=recipe('TOPDECK' if name=='H27' else name,2)
        facts=row['core']['facts'];B=unary(M,1+max(v['position'] for v in facts));sets=[B[v['position']] for v in facts]
        assert len(sets)==2 and not sets[0]&sets[1]
        core.append(dict(recipe=name,facts=facts,counts=[v.bit_count() for v in sets],disjoint=True))
    atlas=read(ROOT/'results/deckfamily_1107_20261106/CORE_ATLAS1107.json')
    assert all(atlas['arms'][a]['pair_deaths']==100866 and atlas['arms'][a]['intersection_deaths']==137004 for a in ['P','U'])
    coords=coordinate_controls()
    graphs=[]
    for i in range(32):
        rng=random.Random(1110107000+i);n=6;dom=[sum(1<<j for j in range(n) if rng.random()<.5) for _ in range(n)];expected=[0]*n;count=0
        for p in itertools.permutations(range(n)):
            if all(dom[g]&(1<<p[g]) for g in range(n)):
                count+=1
                for g in range(n):expected[g]|=1<<p[g]
        assert matching(dom)==(expected if count else None)
        graphs.append(dict(seed=1110107000+i,matchings=count,all_edge_support_equal=True))
    write(R/'CONTROLS1110.json',dict(status='PASS',reduced=reduced,full=full,faults=faults,mutants=mutants,k2_replay=dict(geometries=1000,calls=len(comparisons),artifact=pin(G/'controls/k2_replay.json')),inherited1104_cores=core,inherited1107_atlas_pin=pin(ROOT/'results/deckfamily_1107_20261106/CORE_ATLAS1107.json'),coordinate_checks=coords,matching_graphs=graphs,relaxation_slack={str(K):sum(r['slack'] for r in reduced if r['K']==K) for K in [2,3,4]},Eye_raw_read=False,gate_credit=0))
    clock('stage1_controls_complete',status='PASS',reduced=len(reduced),full=len(full),faults=len(faults),k2_calls=len(comparisons))
    checkpoint('stage1 synthetic exact enumeration full plants faults and k2 replay pass')
if __name__=='__main__':
    try:main()
    except Exception as exc:
        write(R/'KTIER_CONTROL_VERDICT1110.json',dict(verdict='KTIER_CONTROL_FAIL',error=repr(exc),Eye_calls=0));raise
