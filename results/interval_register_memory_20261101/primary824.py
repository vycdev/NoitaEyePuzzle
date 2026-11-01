"""Primary: Fraction source intervals, direct threshold register and theorem."""
from fractions import Fraction as F
from itertools import product
import wire824 as W
def code(a,word):
    lo=F(0);hi=F(1);q=a+1
    for s in [*word,a]:
        step=(hi-lo)/q;lo,hi=lo+s*step,lo+(s+1)*step
    m=0;power=1
    while True:
        k=-((-lo.numerator*power)//lo.denominator)
        if F(k+1,power)<=hi:break
        m+=1;power*=82
        if m>len(word)+1:raise RuntimeError('length_bound')
    ds=[0]*m
    for i in range(m-1,-1,-1):ds[i]=k%82;k//=82
    return ds
def row(kind,N,a,word,p,naming='identity'):
    W.tick();ds=code(a,word) if kind=='S' else list(word);out=[];state=p
    for d in ds:
        state=d if d<state else d+1;out.append(W.name(state,N,naming))
    return {'kind':kind,'N':N,'a':a,'word':list(word),'p':p,'incoming':W.name(p,N,naming),
            'digits':ds,'labels':out,'counts':[[j,out.count(j)] for j in range(N) if j in out],
            'final':W.name(state,N,naming),'weight':str(F(1,(a+1)**(len(word)+1))) if kind=='S' else '1',
            'name':naming,'complete':True}
def catalogue(domain='full',naming='identity'):
    out=[]
    if domain=='full':
        for N in (3,4,5):
            for m in range(6):
                for ds in product(range(N-1),repeat=m):
                    for p in range(N):out.append(row('U',N,0,ds,p,naming))
        for a,D in ((2,5),(3,3)):
            for n in range(D+1):
                for word in product(range(a),repeat=n):
                    for p in range(83):out.append(row('S',83,a,word,p,naming))
        for ds in W.RECIPES:
            for p in range(83):out.append(row('R',83,0,ds,p,naming))
    else:
        for ds in ([],[0],[0,0],[0,0,0],[0,1],[0,0,1],[0,0,0,1],[2,2,1]):
            for p in range(5):out.append(row('U',5,0,ds,p,naming))
        for word in W.CONTROL_WORDS:
            for p in range(83):out.append(row('S',83,2,word,p,naming))
    return out
def unname(j,N,name):return (j-1)%N if name=='rotate1' else j
def summarize(rows,domain='full',wide=False):
    groups={};errors=[]
    for r in rows:
        key=(r['kind'],r['N'],r['a'],tuple(r['word']));groups.setdefault(key,[]).append(r)
    stats={'words':len(groups),'rows':len(rows),'retaining_words':0,'forgetting_words':0,'empty_words':0,'reward_dependent_words':0,'max_initial_run':0}
    for key,rr in groups.items():
        N=key[1];ds=rr[0]['digits'];m=len(ds);run=0
        while run<m and ds[run]==ds[0]:run+=1
        stats['max_initial_run']=max(stats['max_initial_run'],run)
        stats['empty_words' if m==0 else 'retaining_words' if run==m else 'forgetting_words']+=1
        stats['reward_dependent_words']+=int(run%2==1)
        ref=next((r for r in rr if r['p']==N-1),None)
        if ref is None:errors.append('missing_reference');continue
        cc=[0]*N
        for j,v in ref['counts']:cc[unname(j,N,ref['name'])]=v
        finals=set()
        for r in rr:
            count=[0]*N
            for j,v in r['counts']:count[unname(j,N,r['name'])]=v
            expected=cc.copy()
            if m and run%2 and r['p']<=ds[0]:expected[ds[0]]-=1;expected[ds[0]+1]+=1
            if count!=expected:errors.append('reward_identity')
            finals.add(r['final'])
        if len(rr)!=N or {r['p'] for r in rr}!=set(range(N)):errors.append('register_domain')
        if len(finals)!=(N if m==0 else 2 if run==m else 1):errors.append('state_class')
    laws=[]
    for a,D in ([(2,5),(3,3)] if domain=='full' else [(2,5)]):
        q=a+1;den=q**(D+1);K=[[0]*83 for _ in range(83)];G=[[0]*83 for _ in range(83)]
        co=[0]*82;ce=[0]*82;h=[0]*82;v=[0]*83;H=[0]*83;length=0;Z=0
        selected=[r for r in rows if r['kind']=='S' and r['a']==a]
        for r in selected:
            wt=F(r['weight'])*den
            if wt.denominator!=1:errors.append('weight_denominator');continue
            z=int(wt);p=r['p'];name=r['name'];f=unname(r['final'],83,name);K[p][f]+=z
            for j,n in r['counts']:G[p][unname(j,83,name)]+=z*n
            if p!=82:continue
            ds=r['digits'];m=len(ds);run=0
            while run<m and ds[run]==ds[0]:run+=1
            Z+=z;length+=z*m
            for j,n in r['counts']:H[unname(j,83,name)]+=z*n
            if run%2:h[ds[0]]+=z
            if run==m:(co if m%2 else ce)[ds[0]]+=z
            else:v[f]+=z
        beta=[e-o for e,o in zip(ce,co)]
        for p in range(83):
            kg=v.copy();gg=H.copy()
            for d in range(82):
                odd=d if d<p else d+1;even=d+1 if d<p else d
                kg[odd]+=co[d];kg[even]+=ce[d]
                if d>=p:gg[d]-=h[d];gg[d+1]+=h[d]
            if kg!=K[p]:errors.append('kernel_reduction')
            if gg!=G[p]:errors.append('reward_reduction')
            if sum(K[p])!=Z or sum(G[p])!=length:errors.append('conservation')
        contrast=[]
        for B in (1,2,5):
            # Eigenvector identity suffices for all finite B, without cubic powers.
            for d in range(82):
                expected=[0]*83;expected[d]=beta[d];expected[d+1]=-beta[d]
                if [x-y for x,y in zip(K[d],K[d+1])]!=expected:errors.append('eigen_identity')
            coefficients=[F(h[d],den)*sum((F(beta[d],den)**i for i in range(B)),F(0)) for d in range(82)]
            vector=[F(0)]*83
            for d,c in enumerate(coefficients):vector[d]-=c;vector[d+1]+=c
            contrast.append({'B':B,'coefficient_sum':str(sum(coefficients,F(0))),'endpoint_count_difference':list(map(str,vector))})
        R=F(a,q)**(D+1) if domain=='full' else 1-F(Z,den)
        T=R*(D+2+a) if domain=='full' else F(q)
        if domain=='full':
            if F(Z,den)+R!=1:errors.append('infinite_mass_tail')
            if any(F(x+y,den)>F(1,q) for x,y in zip(co,ce)):errors.append('prefix_free_constant_bound')
            if sum(h)>Z:errors.append('initial_run_partition')
        rat=lambda x:str(F(x,den))
        laws.append({'a':a,'D':D,'source_words':sum(r['p']==82 for r in selected),'rows':len(selected),
          'mass':rat(Z),'R':str(R),'T':str(T),'reward_tail_bound':str(T*(2 if wide else 1)),
          'length_partial':rat(length),'K':[[rat(x) for x in line] for line in K],
          'G':[[rat(x) for x in line] for line in G],'constant_odd':list(map(rat,co)),'constant_even':list(map(rat,ce)),
          'beta':list(map(rat,beta)),'odd_initial_run':list(map(rat,h)),'sync_final':list(map(rat,v)),
          'reference_reward':list(map(rat,H)),'finite_B_contrast_sums':contrast,
          'infinite_initialization_L1_bound':str(F(2*q,q-1)),
          'omitted_incoming_contrast_L1_bound':str(2*R)})
    return {'statistics':stats,'laws':laws,'errors':sorted(set(errors)),'catalogue_sha256':W.digest(rows),'row_status':{'complete':len(rows),'missing':0,'capped':0,'rejected':0}}
def decide(s):return {'status':'REGISTER_MEMORY_THEOREM/CARRIED_REWARD_REDUCTION' if not s['errors'] else 'FAILED_CONTROL','native_stationary_reward':'UNKNOWN','native_aggregate':'NOT_RUN','physical_concentration':'UNKNOWN','state_forgetting_implies_flatness':False,'digit_factorization':False}
def render(s,d):
    return 'REGISTER-MEMORY-824\nDECISION\t'+W.dump(d)+'SUMMARY\t'+W.dump(s)
def finish(rows,domain='full',wide=False):
    s=summarize(rows,domain,wide);d=decide(s)
    return {'domain':domain,'rows':rows,'summary':s,'decision':d},render(s,d)
