"""Frozen finite-m and one-letter state-law controls; no Eye key search."""
from rj1224_law import *
def freeze():
    clock('stage4_tail_freeze')
    # Git objects only, exactly as directed. Never dereference generated paths
    # carried as metadata inside these two committed receipts.
    pins=[];sk=None
    for name in ('SPANAUDIT1221','SKELETON1221'):
        path='results/copyspan_1221_20261109/'+name+'.json';b=subprocess.check_output(['git','show','d5a68d1cc:'+path]);pins.append(dict(path=path,commit='d5a68d1cc',bytes=len(b),sha256=sha(b)))
        if name=='SKELETON1221':sk=json.loads(b)
    extra=[(g[0],p) for g in sk['levels']['S2c'] for p in g[1:]]
    write(G/'s2c_ties_from_git.json',extra)
    dump('TAIL_FREEZE1224',dict(utc=utc(),script=pin(Path(__file__)),laws=pin(ROOT/'scripts/rj1224_law.py'),git_only=pins,S2c_extra=pin(G/'s2c_ties_from_git.json'),finite_m=[8,12,16,20,24],plants_per_m=40,seeds=[1224400000,1224400199],source='A27 projected public panel books,20EN20FI per m; fixed cycle/read bank specialization of finite-m proposal law, m independent uniform transpositions then exact no-double rejection; T0 not forced to identity in this historical finite-m member.',one_letter_cases=200,one_letter_seeds=[1224500000,1224500199],one_letter_geometry='Two literal copied flanking windows length8 at starts0and20; exactly one changed letter in the gap at12. No clipping or replacement of the18Eye clauses.',Eye_rule='No new Eye or key call. Universal all18 closure contradiction applies to every m, to closure-only and monotonically to18plusS2c. Existing frozen observed extraction is reused, with no fit.',interpretation='The overlapping10/11windows have no gap between their entrances outside the first copy; a one-letter change there violates at least one whole-window literal-copy premise. Such a changed source contract cannot inherit the existing Eye maps as valid full state transports.'))
    checkpoint('stage4 tail law variants frozen before plants')
def finite_key(seed,m):
    rng=random.Random(seed);rs=banks();T=[];attempts=[]
    for a in range(27):
        count=0
        while True:
            count+=1;P=list(range(83))
            for _ in range(m):
                u=rng.randrange(83);v=rng.randrange(82);v+=v>=u;P[u],P[v]=P[v],P[u]
            if all((P[r]+1)%83!=rs[a] for r in rs):break
            assert count<10000
        T.append(P);attempts.append(count)
    q=list(range(83));rng.shuffle(q);return T,q,attempts
def run_tail():
    clock('stage4_tail_start');pushed('TAIL_FREEZE1224');f=read(R/'TAIL_FREEZE1224.json');assert pin(Path(__file__))==f['script']
    cs=read(ROOT/'results/marathon109_1222_20261109/ISOTARGET1222.json')['candidates'];rows=[];extra=read(G/'s2c_ties_from_git.json')
    for i in range(200):
        if i%20==0:clock('stage4_finite_m_'+str(i));disk('stage4_finite_m_'+str(i))
        m=f['finite_m'][i//40];seed=1224400000+i;lang=('EN','FI')[i%2];pt,recipe=source(lang,'panel',seed,cs,extra=extra if i%5==0 else ())
        T,q,attempts=finite_key(seed+10000,m);ct,states=trace(pt,T,q);maps=extract(ct,cs);a=closure_audit(cs,maps);assert a['status']=='SAT_RELAXATION'
        count=0
        for j,c in enumerate(cs):
            M=compose(states[c['j']][c['other_start']],inverse(states[c['i']][c['start']]))
            for t in range(c['length']+1):assert compose(states[c['j']][c['other_start']+t],inverse(states[c['i']][c['start']+t]))==M;count+=1
        rows.append(dict(seed=seed,m=m,language=lang,S2c_added=i%5==0,copy_state_checks=count,violations=0,max_letter_rejections=max(attempts)))
    changes=0;aliased=0;letterrows=[]
    for i in range(200):
        seed=1224500000+i;rng=random.Random(seed);k=uniform_key(seed);U=pulls(k['T']);pt=[rng.randrange(27) for _ in range(30)];other=pt[:];a=pt[12];b=(a+1+rng.randrange(26))%27;other[12]=b
        D=list(range(83));E=list(range(83));rng.shuffle(D);rng.shuffle(E);ct,states=trace([pt,other],k['T'],k['q'],initials=[D,E])
        M0=compose(states[1][0],inverse(states[0][0]));M20=compose(states[1][20],inverse(states[0][20]));relative=compose(inverse(M0),M20)
        assert cycle_type(relative)==cycle_type(compose(U[b],inverse(U[a])))
        assert all(compose(states[1][t],inverse(states[0][t]))==M0 for t in range(9))
        assert all(compose(states[1][t],inverse(states[0][t]))==M20 for t in range(20,29))
        if M0==M20:aliased+=1;assert U[a]==U[b]
        else:changes+=1;assert a!=b
        letterrows.append(dict(seed=seed,letter_pair=[a,b],map_changed=M0!=M20,cycle_type=cycle_type(relative)))
    write(G/'tail_plants.json',dict(finite_m=rows,one_letter=letterrows))
    observed=read(R/'OBSERVED1224.json')['rows'];assert all(x['closure']['status']=='UNSAT' for x in observed)
    result=dict(utc=utc(),finite_m_plants=200,per_m=40,law_violations=0,copy_state_checks=sum(x['copy_state_checks'] for x in rows),S2c_positive_plants=sum(x['S2c_added'] for x in rows),one_letter_plants=200,one_letter_law_violations=0,map_changes=changes,action_aliases=aliased,Eye_and_parent_all18_contradiction_preserved=True,new_Eye_key_calls=0,variants=[dict(name='m'+str(m),Eye='SOURCE_CONTRACT_UNSAT_BY_UNIVERSAL_LAW') for m in f['finite_m']]+[dict(name='closure_only',Eye='SOURCE_CONTRACT_UNSAT'),dict(name='18plusS2c',Eye='SOURCE_CONTRACT_UNSAT_BY_MONOTONICITY'),dict(name='one_letter_gap',Eye='NOT_TRANSFERABLE_TO_OVERLAPPING_WHOLE_WINDOWS')],bulk=pin(G/'tail_plants.json'))
    dump('TAIL1224',result);print(json.dumps(result),flush=True);checkpoint('stage4 finite m S2c and one-letter law controls')
if __name__=='__main__':globals()[sys.argv[1]]()
