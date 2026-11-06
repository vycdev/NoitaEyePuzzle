"""Ordered synthetic admission. Never imports an Eye packet reader."""
from m95_1137_literal import *
import ctypes, numpy as np
defs(ROOT/'scripts/rt1065_screen.py',{'independent_detect','frozen_detect','closure','merged','getmaps','commutation'},globals())
defs(ROOT/'scripts/ct1085_measure.py',{'measures'},globals())
defs(ROOT/'scripts/m94_1131_source.py',{'offset_order','base_source'},globals())
_placeholder_source=base_source
def base_source(corpus,seed):
    pt,prov=_placeholder_source(corpus,seed)
    # The historical layout leaves two W1 placeholders equal to E1 until its
    # cipher-specific bridge constructor runs. Here source preparation is
    # independent of the cipher: replace both by actual natural windows and
    # enforce every source fork BEFORE any model or detector is called.
    for start in [24,32]:
        for pos in offset_order(len(corpus)-4,seed+113700003+start):
            word=[ALPH.index(c) for c in corpus[pos:pos+5]]
            if start==24 and word[0] in [pt[0][24],pt[2][24]]:continue
            pt[1][start:start+5]=word;prov['windows'].append(dict(body=1,start=start,length=5,offset=pos,bridge=True));break
        else:raise RuntimeError('SOURCE_FORK_DOMAIN_EMPTY')
    assert all(lcp(pt[i],pt[j])==f for i,j,f in TREE),'SOURCE_FORK_PRECHECK'
    assert all(pt[i][s:s+n]==pt[j][t:t+n] for i,s,j,t,n in COPIES),'SOURCE_COPY_PRECHECK'
    assert all(pt[w['body']][w['start']:w['start']+w['length']]==list(map(ALPH.index,corpus[w['offset']:w['offset']+w['length']])) for w in prov['windows']),'SOURCE_PROSE_PRECHECK'
    prov['prechecks']=dict(source_forks=36,source_copies=18,all_windows_natural=True)
    return pt,prov
def build_detectors():
    for src,name in [('rt1065_native.cpp','independent.dylib'),('m61_core751.cpp','frozen751.dylib')]:
        subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts'/src),'-o',str(G/name)],check=True)
def structural(ct):
    freq=collections.Counter(sum(ct,[]));total=sum(map(len,ct))
    return dict(lengths=list(map(len,ct))==L,forks=sum(lcp(ct[i],ct[j])==f for i,j,f in TREE),mask49=[a==b for a,b in zip(ct[0][:49],ct[1][:49])]==MASK,doubles=sum(a==b for row in ct for a,b in zip(row,row[1:])),labels=len(freq),pearson=sum((freq[i]-total/83)**2/(total/83) for i in range(83)),max_count=max(freq.values()))
def inv_checks(ms):
    return dict(lengths=ms['lengths'],forks=ms['forks']==36,no_doubles=ms['doubles']==0,all83=ms['labels']==83,flat=ms['pearson']<=180,max_count=ms['max_count']<=35,copies=ms['copies_found']>=12,detected=ms['detected']>=18,non_identity=ms['non_identity']>=18,merged=ms['merged']>=12,closures=ms['closures']>=7,noncommuting=ms['noncommuting']>=119)
def corpus_paths():
    paths=[]
    for bid in [11,84]:
        choices=[root/f'generated/{tag}/books/TRAIN{bid}.txt' for root in [ROOT,ROOT.with_name('NoitaEyePuzzle-lane3')] for tag in ['m91w1117','m93_1126']]
        paths.append(next(p for p in choices if p.exists()))
    return paths
def f_support(model,k,n=83,A=27,H=49):
    # Exact support exploration, stopping on a literal positive F witness.
    # No bounded negative is ever called UNSAT.
    states=[(initial(n,A),())];last={}
    for t in range(min(H,3)):
        layer={};nextstates=[]
        for state,word in states:
            for a in range(A):
                z,raw=emit(model,k,state,a,t,0,n,A);w=word+(a,);layer.setdefault(z,w)
                if t<2:nextstates.append((advance(model,k,state,a,z,raw,z,t,0,n,A),w))
        common=sorted(set(last)&set(layer))
        if common:
            z=common[0];words=[list(last[z]),list(layer[z])]
            ct=literal(model,[k,1,0],words,n,A);assert ct[0][-1]==ct[1][-1]==z
            return dict(status='SAT',clock=t-1,site=z,words=words,proof='Exact reset paths in two bodies at neighbouring clocks; no within-body double premise violated.')
        last=layer;states=nextstates
    return dict(status='UNKNOWN',reason='No Fwitness in first3clocks; no negative conclusion.')
def reduced_kernels(models):
    rows=[]
    for model in models:
        for case,n in enumerate([5,7]):
            A=2;H=3;k=case;words=list(itertools.product(range(A),repeat=H))
            # Complete reduced words; a literal independent encoder supplies
            # all supports, projected masks and physical edge relations.
            prod=[encode(model,[k,1,0],[list(w)],n,A,99)[0] for w in words]
            lit=[literal(model,[k,1,0],[list(w)],n,A,99)[0] for w in words];assert prod==lit
            supports=[{w[t] for w in lit} for t in range(H)]
            expected=any(supports[t]&supports[t+1] for t in range(H-1));r=f_support(model,k,n,A,H)
            assert (r['status']=='SAT')==expected
            edges={tuple(w[t:t+2]) for w in lit for t in range(H-1)}
            assert all(x!=y for x,y in edges)
            # Compare the entire two-body mask feasibility set, not a chosen
            # example. This qualifies the projected-mask witness kernel.
            pset={tuple(x==y for x,y in zip(a,b)) for a in prod for b in prod}
            lset={tuple(x==y for x,y in zip(a,b)) for a in lit for b in lit};assert pset==lset
            # Joint all-key core intersection, independently forward-named.
            facts=sorted(edges);actual=[];expected_keys=[]
            for u in range(1,n):
                if math.gcd(u,n)!=1:continue
                for v in range(n):
                    inv=pow(u,-1,n)
                    if all(((inv*(x-v))%n,(inv*(y-v))%n) in edges for x,y in facts):actual.append([u,v])
                    named={((u*x+v)%n,(u*y+v)%n) for x,y in edges}
                    if all(f in named for f in facts):expected_keys.append([u,v])
            assert actual==expected_keys
            rows.append(dict(model=model,case=case,n=n,A=A,complete_words=len(words),pair_masks=len(words)**2,F=expected,physical_edges=len(edges),core_keysets_equal=True,projected_mask_sets_equal=True))
    return rows
def core_screen(model):
    # CORESCREEN1133 accepts sound reachable-relation supersets. Every rule
    # has a proved no-double output rule, including the round2chart switch.
    # The all-distinct-pair envelope deliberately forgets hidden histories;
    # no passing count is called exact reachable feasibility.
    facts=read(ROOT/'results/derive_1125_20261106/CORE_INPUTS1125.json')['union_facts'];assert len(facts)==241
    kk=np.array(list(keys()),dtype=np.int16);pos=np.array([[(pow(int(u),-1,83)*(g-int(v)))%83 for g in range(83)] for k,u,v in kk],dtype=np.int16)
    ok=np.ones(len(kk),dtype=bool);counts=[]
    for f in facts:
        x,y,c,d=f['edge'];ok&=pos[:,x]!=pos[:,y];counts.append(int(ok.sum()))
    assert int(ok.sum())==27224
    # Unary projections of every endpoint are full83in this envelope; solve
    # their conjunction over the class, without per-member score selection.
    return dict(status='OPEN_NECESSARY_SCREEN',facts=241,domain=27224,survivors=int(ok.sum()),after_each_fact=counts,unary_endpoint_facts=482,unary_survivors=27224,exact_kernel=True,relation='Sound all-distinct physical-pair envelope; not exact joint reachability.',exclusion_credit=0,proof='For hole charts the previous site is deleted. For additive context moves the increment is1..82; the constant post49chart is shifted to fix the switch predecessor, preserving inequality even at48->49.')
def bridge_witness(model,k,n=83,A=27):
    # SAT witness search only. Its absence gives CAPPED, not UNSAT. The
    # quotient includes every history component the round2rule actually uses.
    if model not in ROUND2:return dict(status='CAPPED',reason='Complete49-clock two-trajectory solver not yet completed within bridge kernel domain; no exclusion.')
    pair=[[0]*24,[0]*24];tested=0
    for start,continuation in [(24,3),(32,12)]:
        _,tr=encode(model,[k,1,0],[pair[0]],n,A,99,True);entry=tr[0][-1]
        groups=collections.defaultdict(list);winner=None
        for head in itertools.product(range(A),repeat=3):
            word=(*head,0,1);s=entry;out=[]
            for t,a in enumerate(word,start):
                p,z=emit(model,k,s,a,t,0,n,A);out.append(p);s=advance(model,k,s,a,p,z,p,t,0,n,A)
            signature=(s[0],s[1],s[2],min(4,s[11]) if model=='RUN_EDGE' else 0)
            for other,cy in groups[signature]:
                if all(x!=y for x,y in zip(out[:4],cy[:4])) and out[4]==cy[4]:winner=(list(other),list(word));break
            tested+=1
            if winner:break
            groups[signature].append((word,out))
        if winner is None:return dict(status='CAPPED',tested=tested,reason='No witness in fixed27^3subdomain; arbitrary49-clock sources not excluded.')
        for branch in range(2):pair[branch]+=winner[branch]+[0]*continuation
    cy=literal(model,[k,1,0],pair,n,A,99)
    assert len(pair[0])==49 and [x==y for x,y in zip(*cy)]==MASK
    assert encode(model,[k,1,0],pair,n,A,99)==cy
    return dict(status='SAT',k=k,plaintext=pair,ciphertext=cy,tested=tested,full_state_rejoin_required=False,proof='Literal complete49-clock projected equality mask; quotient only used to find candidate, not to certify it.')
def screen_round(rows,roundno):
    clock('stage2_round_before',round=roundno)
    controls=reduced_kernels([r['id'] for r in rows]);write(R/f'REPLACEMENT_CONTROLS_ROUND{roundno}_1137.json',dict(rows=controls,disagreements=0,two_per_design=True))
    corpora=[p.read_text().strip()[:25000] for p in corpus_paths()]
    write(R/'DEVELOPMENT_SOURCES1137.json',dict(fresh=False,books=[dict(book=b,source=pin(p),characters_used=len(c)) for b,p,c in zip([11,84],corpus_paths(),corpora)],qualification='Already used training prose; no freshness or owner-gate credit. Public sources only; reservations precede content.'))
    results=[]
    for row in rows:
        model=row['id'];clock('stage2_design_before',model=model,round=roundno)
        F=[f_support(model,k) for k in range(4)];rec=dict(id=model,round=roundno,unary=dict(status='SAT' if any(r['status']=='SAT' for r in F) else 'UNKNOWN',members=F),stages=[])
        if not any(r['status']=='SAT' for r in F):rec.update(status='CAPPED_UNARY',killing_screen=None);results.append(rec);continue
        rec['stages'].append('UNARY_SAT');cases=[]
        for case,corpus in enumerate(corpora):
            seed=1137020000+100*row['index']+case;pt,source=base_source(corpus,seed)
            key=[case%4,1,0];ct=encode(model,key,pt);assert ct==literal(model,key,pt)
            ms,hits=measures(ct,COPIES);checks=inv_checks(ms)
            path=G/f'answers/development_Q_{model}_{case}.json';write(path,dict(model=model,seed=seed,key=key,plaintext=pt,ciphertext=ct,provenance=source,metrics=ms,hits=hits))
            cases.append(dict(case=case,seed=seed,key=key,metrics=ms,checks=checks,failed=[a for a,b in checks.items() if not b],artifact=pin(path)))
        rec['invariant_cases']=cases
        if any(c['failed'] for c in cases):
            rec.update(status='KILLED_SOURCE_CONTRACT',killing_screen='1054',killing_facts=sorted({f for c in cases for f in c['failed']}),scope='Two fixed natural-window source draws, no parameter/source redraw; not a general cipher exclusion.')
        else:
            rec['stages'].append('1054_PASS');rec['core']=core_screen(model);rec['stages'].append('CORESCREEN1133_OPEN')
            mask=[bridge_witness(model,k) for k in range(4)];rec['mask']=mask
            if any(x['status']=='SAT' for x in mask):rec.update(status='ADMITTED',killing_screen=None);rec['stages'].append('MASKSAT_SAT')
            else:rec.update(status='CAPPED_MASK',killing_screen=None,reason='No complete projected witness or UNSAT proof; UNKNOWN, no exclusion.')
        results.append(rec);write(R/f'ADMISSION_ROUND{roundno}_1137.json',dict(rows=results,Eye_reads=0))
        print('ADMISSION',model,rec['status'],rec.get('killing_facts',[]),flush=True)
    return results
def main():
    clock('stage2_before');build_detectors();rows=read(R/'PROPOSALS1137.json')['rows'];results=screen_round(rows,'1Q')
    write(R/'ADMISSION1137.json',dict(rows=results,admitted=[r['id'] for r in results if r['status']=='ADMITTED'],round2_required=all(r['status']=='KILLED_SOURCE_CONTRACT' for r in results),Eye_reads=0))
    clock('stage2_round1_complete');checkpoint('stage2 round1 ordered synthetic admission and exact kernel controls')
if __name__=='__main__':main()
