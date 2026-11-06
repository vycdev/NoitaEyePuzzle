"""Fresh finite and inherited full-size controls; synthetic puzzle packets only."""
from tt1111_check import *

def static_verdict(m,ct):
    dom=[set(range(m['n']))for _ in range(m['n'])]
    for b,row in enumerate(ct):
        for t,g in enumerate(row):dom[g]&=set(sites(m,b,t,t))
    # Independent permutation census for the small mutant controls.
    count=sum(all(sig.index(g)in dom[g]for g in range(m['n']))for sig in itertools.permutations(range(m['n'])))
    return count>0,count

def thin(z):return {k:v for k,v in z.items()if k not in ['q_counts','q_widths','naming_sizes']}

def main():
    clock('stage1_controls_before');pushed(R/'TICKTIER1111.json');reduced=[];mutants=[];full=[];faults=[];matching_rows=[]
    try:
        for arm in ['L','W']:
            for i in range(12):
                seed=1111100000+(arm=='W')*100+i;rng=random.Random(seed)
                rs=(0,)if arm=='L'else(1,)if i%2==0 else(0,1)
                m=member((0,1),rs,7,2);m['switch']=2+i%2
                text=[[rng.randrange(2)for _ in range(4)]for _ in range(2)];sig=list(range(7));rng.shuffle(sig)
                ct,tr=physical(m,text,sig);assert ct==encode(m,text,sig)
                if i%3==2:ct[0][1]=ct[0][0]
                witnesses=naming_oracle(m,ct);words=word_oracle(m,ct)
                assert {tuple(map(tuple,w['text']))for w in witnesses}==words['texts']
                d=TickTier(m,ct,cap=30);z=d.solve();assert z['status']!='UNKNOWN'
                assert not witnesses or z['status']=='OPEN_RELAXATION',(arm,i,z)
                for w in witnesses:
                    assert all(d.D[g]&(1<<w['naming'].index(g))for g in range(m['n']))
                    assert all(d.Q[b][t]&(1<<T)for b,row in enumerate(w['ticks'])for t,T in enumerate(row))
                # Exactness of endpoint pair supports is independently checked
                # against every binary tick history and both endpoint ranks.
                for b in range(2):
                    for t,u in itertools.combinations(range(4),2):
                        packet=[[0]*4 for _ in range(2)];dd=TickTier(m,packet,cap=30)
                        expected=set()
                        for ranks in itertools.product(range(m['A']),repeat=u+1):
                            obs,_=physical(m,[[]]*b+[ranks],list(range(m['n'])))
                            if obs[b][t]==obs[b][u]:expected.add(obs[b][t])
                        got=set(indices(dd.one_pair((b,t),(b,u))))
                        assert got==expected,(arm,i,b,t,u,got,expected)
                artifact=G/f'controls/{arm}{i}.json';write(artifact,dict(seed=seed,model=m,text=text,naming=sig,ciphertext=ct,result=thin(z),legal_namings=len(witnesses)))
                reduced.append(dict(arm=arm,case=i,seed=seed,exact_legal=bool(witnesses),legal_namings=len(witnesses),namings_examined=math.factorial(m['n']),source_words=words['source_words'],binary_tick_words=words['binary_tick_words'],slack=not witnesses and z['status']=='OPEN_RELAXATION',result=thin(z),all_legal_values_retained=True,input=pin(artifact)))
                if arm=='L':
                    off=copy.deepcopy(m);off['R']=[]
                    zz=TickTier(off,ct,cap=30).solve();expect,count=static_verdict(off,ct)
                    assert (zz['status']=='OPEN_RELAXATION')==expect
                    mutants.append(dict(case=i,static_legal_namings=count,static_OPEN=expect,result=thin(zz),agree=True))
                print('REDUCED',arm,i,len(witnesses),z['status'],round(z['seconds'],4),flush=True)
        for ent in read(OLD/'CONTROLS1105.json')['full_size']:
            p=ROOT/ent['artifact']['path'];assert sha(p)==ent['artifact']['sha256'];x=read(p)
            literal,tr=physical(x['member'],x['plaintext'],x['naming']);assert literal==x['ciphertext']
            d=TickTier(x['member'],x['ciphertext'],cap=30);z=d.solve()
            assert z['status']=='OPEN_RELAXATION',('full',ent['case'],z)
            assert all(d.D[g]&(1<<x['naming'].index(g))for g in range(83))
            assert all(d.Q[b][t]&(1<<T)for b,row in enumerate(tr)for t,T in enumerate(row))
            full.append(dict(case=ent['case'],input=pin(p),characters=sum(L),naming_hidden=True,result=thin(z),all_planted_values_survive=True))
            print('FULL',ent['case'],z['status'],round(z['seconds'],3),flush=True)
        base=read(ROOT/read(OLD/'CONTROLS1105.json')['full_size'][0]['artifact']['path']);m=base['member'];ct=base['ciphertext'];sig=base['naming']
        # Independent analytic first-position premise with no supplied key.
        bad=copy.deepcopy(ct);bad[1][1]=bad[0][0]
        assert set(m['bank']).isdisjoint({(v+q)%83 for v in m['bank']for q in [1,2]})
        z=TickTier(m,bad,cap=30).solve();assert z['status']=='DEAD'
        faults.append(dict(kind='F_free_naming',premise='B disjoint from B+1 and B+2 at reset; min gap3',result=thin(z)))
        # The inherited lag60 insertion has a supplied-key unchanged-prefix
        # premise. Independently replay all forced emissions through126.
        b=4;u=66;t=126;bad=copy.deepcopy(ct);bad[b][t]=ct[b][u]
        q=0;expected=None
        for k,y in enumerate(bad[b][:t+1]):
            table=sites(m,b,k,q);x=sig.index(y)
            if x not in table:expected=k;break
            a=table.index(x);q+=1+int(a in m['R'])
        assert expected==126
        z=TickTier(m,bad,naming=sig,cap=30).solve();assert z['status']=='DEAD'
        faults.append(dict(kind='F2_lag60_supplied_key',coordinates=[[b,u],[b,t]],premise='Supplied naming and all unchanged earlier emissions force clock; independent scalar replay first fails at126',result=thin(z)))
        wrong=copy.deepcopy(m);wrong['R']=[26];assert inverse(wrong,ct,sig)is None
        z=TickTier(wrong,ct,naming=sig,cap=30).solve();assert z['status']=='DEAD'
        faults.append(dict(kind='wrong_R_supplied_key',premise='Independent deterministic inverse fails under wrong rank set',result=thin(z)))
        bad=copy.deepcopy(ct);bad[1][0]=(bad[0][0]+1)%83
        prefix=[[base['plaintext'][0][0]]for _ in range(2)]+[[]for _ in range(7)]
        z=TickTier(m,bad,prefix=prefix,cap=30).solve();assert z['status']=='DEAD'
        faults.append(dict(kind='broken_supplied_prefix',premise='Supplied equal first source ranks and reset force one identical physical site, two distinct glyphs violate naming injection',result=thin(z)))
        # A key-free Hall fault:28distinct reset glyphs cannot occupy27sites.
        z=TickTier(m,[[g]for g in range(28)],cap=30).solve();assert z['status']=='DEAD'
        faults.append(dict(kind='reset_Hall',premise='28distinct reset glyphs into27bank sites',result=thin(z)))
        for i in range(128):
            rng=random.Random(1111101000+i);n=3+i%5;dom=[rng.randrange(1,1<<n)for _ in range(n)]
            perms=[p for p in itertools.permutations(range(n))if all(dom[g]&(1<<p[g])for g in range(n))]
            got=matching(dom,n);expected=[sum(1<<x for x in {p[g]for p in perms})for g in range(n)]if perms else None
            assert got==expected,(i,got,expected)
            matching_rows.append(dict(case=i,n=n,legal_matchings=len(perms),edges=sum(x.bit_count()for x in dom),pass_=True))
        write(R/'CONTROLS1111.json',dict(status='PASS',reduced=reduced,reduced_packets=len(reduced),namings_examined=sum(r['namings_examined']for r in reduced),source_words=sum(r['source_words']for r in reduced),slack_by_arm={arm:sum(r['slack']for r in reduced if r['arm']==arm)for arm in ['L','W']},full=full,full_characters=sum(x['characters']for x in full),faults=faults,mutants=mutants,matching=matching_rows))
        clock('stage1_controls_complete',status='PASS',reduced=len(reduced),full=len(full),faults=len(faults))
        checkpoint('stage 1 exhaustive tick and naming controls pass')
    except Exception as e:
        write(R/'CONTROLS1111.json',dict(status='TICKTIER_CONTROL_FAIL',error=repr(e),reduced=reduced,full=full,faults=faults,mutants=mutants,matching=matching_rows))
        raise
if __name__=='__main__':main()
