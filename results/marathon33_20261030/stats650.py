"""Frozen mask, concentration, phase and verdict consumers. Groups are units."""
import collections, itertools, json, math, pathlib, statistics
D=pathlib.Path(__file__).resolve().parent
P=json.loads((D/'PROTOCOL.json').read_text());ARMS=P['arms'];ORDER=P['row_order']
TARGET='1'*24+'0'*4+'1'*4+'0'*4+'1'*13
def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def routes(S):
    counts=[];runs=[];profile=[0]*4;mask=''.join('1' if x==y else '0' for x,y in zip(S[0],S[1]))
    for i,j in itertools.combinations(range(len(S)),2):
        d=lcp(S[i],S[j]);c=0;run=0
        for lag in range(1,66):
            t=d+lag;valid=lag<=64 and 0<d<min(len(S[i]),len(S[j])) and t<min(len(S[i]),len(S[j]))
            hit=valid and S[i][t]==S[j][t]
            if hit:
                run+=1
                if lag<=32:c+=1;profile[t%4]+=1
            elif run:runs.append(run);run=0
        counts.append(dict(pair=[i,j],returns=c))
    total=sum(v['returns'] for v in counts);fixed=sum(v['returns'] for v in counts if v['pair'] in ([0,1],[6,8]));top=sum(sorted([v['returns'] for v in counts],reverse=True)[:2])
    return dict(pair_counts=counts,S2=total,fixed_top_two_numerator=fixed,selected_top_two_numerator=top,fixed_share=fixed/total if total else None,selected_share=top/total if total else None,fixed_tail=bool(total and 66*fixed>=29*total),selected_tail=bool(total and 66*top>=29*total),Lmax=max(runs,default=0),run13=any(n>=13 for n in runs),exact_mask=mask[:49]==TARGET,mask49=mask[:49],return_mod4=profile)
def slow_routes(S):
    pairs=[];intervals=[];profile=collections.Counter()
    for i in range(len(S)):
        for j in range(i+1,len(S)):
            different=[t for t,(x,y) in enumerate(zip(S[i],S[j])) if x!=y];d=different[0] if different else min(map(len,(S[i],S[j])))
            positions=[t for t in range(d+1,min(d+65,len(S[i]),len(S[j]))) if d>0 and S[i][t]==S[j][t]]
            total=sum(t<=d+32 for t in positions);pairs.append(([i,j],total))
            profile.update(t%4 for t in positions if t<=d+32)
            starts=[t for t in positions if t-1 not in positions]
            for start in starts:
                end=start+1
                while end in positions:end+=1
                intervals.append(end-start)
    z=routes(S);assert z['pair_counts']==[dict(pair=p,returns=v) for p,v in pairs]
    assert z['Lmax']==max(intervals,default=0) and z['run13']==any(t>=13 for t in intervals)
    assert z['return_mod4']==[profile[i] for i in range(4)]
    assert z['exact_mask']==all((S[0][t]==S[1][t])==(TARGET[t]=='1') for t in range(49))
    return z
def residues(H):
    rows=[dict(i=h['i'],j=h['j'],start=h['start'],other_start=h['other_start'],length=h['length'],difference=h['other_start']-h['start'],residue=(h['other_start']-h['start'])%4) for h in H]
    c=[sum(r['residue']==j for r in rows) for j in range(4)]
    return dict(passages=len(H),counts=c,concentration=max(c)/len(H) if H else 0,passage_rows=rows)
def interval(k,n):
    from scipy.stats import beta
    return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def paired(a,b):
    w=sum(x and not y for x,y in zip(a,b));l=sum(y and not x for x,y in zip(a,b));n=w+l
    return dict(wins=w,losses=l,ties=len(a)-n,p=sum(math.comb(n,j) for j in range(w,n+1))/2**n)
def classify(rows,arm,status=None):
    if status:return status
    by=collections.defaultdict(list)
    for r in rows:by[r['id']].append(r)
    a,n,k=[sorted(by[c],key=lambda r:r['trial']) for c in (arm,arm+'_NULL','K0')]
    assert len(a)==len(n)==len(k)>0
    assert all(not r['corner'] or r['joint'] for r in a+n+k),'a corner must pass every floor'
    C=lambda v:sum(r['corner'] for r in v);J=lambda v:sum(r['joint'] for r in v)
    if any(r['doubles'] for r in a):return 'DOUBLES_KILL'
    if J(a)==0 and J(k)>=len(a)/8:return 'FLOOR_KILL'
    if C(a)>=1 and C(n)>=C(a):return 'NULL_REACHES'
    pk=paired([r['corner'] for r in a],[r['corner'] for r in k])['p'];pn=paired([r['corner'] for r in a],[r['corner'] for r in n])['p']
    joint=J(a)/len(a)>=J(k)/len(k)-.05
    above=C(a)>C(k) and pk<=.05
    if C(a)>=7*len(a)/64 and above and C(a)>C(n) and pn<=.05 and joint:return 'CANDIDATE'
    if above and joint:return 'PARTIAL'
    if above and not joint:return 'FLOOR_TRADEOFF'
    return 'NONE'
def summarize(rows,status=None):
    z={}
    for c in ORDER:
        rr=[r for r in rows if r['id']==c]
        if not rr:continue
        n=len(rr);corners=sum(r['corner'] for r in rr)
        z[c]=dict(n=n,joints=sum(r['joint'] for r in rr),corners=corners,corner95=interval(corners,n),doubles=sum(r['doubles'] for r in rr))
    decisions={a:classify(rows,a,status) for a in ARMS if status or a in z}
    return dict(rows=z,decisions=decisions,status=status)
def render(z):
    text=['|Arm|n|Joints|Corners|Doubles|Verdict|','|---|---:|---:|---:|---:|---|']
    for c in ORDER:
        if c not in z['rows']:continue
        r=z['rows'][c];text.append(f"|{c}|{r['n']}|{r['joints']}|{r['corners']}|{r['doubles']}|{z['decisions'].get(c,'reference')}|")
    return '\n'.join(text)+'\n'
def finalizer_controls():
    cases=[];branches=['FAILED_CONTROL','UNPOWERED','NO_COVARIANT_ARM','DOUBLES_KILL','FLOOR_KILL','NULL_REACHES','CANDIDATE','PARTIAL','FLOOR_TRADEOFF','NONE','ZERO_TIE','NONSIGNIFICANT']
    for arm in ARMS:
        for branch in branches:
            rows=[]
            for t in range(512):
                ac=80 if branch in ('CANDIDATE','FLOOR_TRADEOFF') else 20 if branch=='PARTIAL' else 1 if branch in ('NULL_REACHES','NONSIGNIFICANT') else 0
                nc=1 if branch=='NULL_REACHES' else 0
                for c,corner,joint,double in [(arm,t<ac,t<(128 if branch=='FLOOR_TRADEOFF' else 256),branch=='DOUBLES_KILL' and t==0),('K0',False,t<256,False),(arm+'_NULL',t<nc,t<256,False)]:
                    if branch=='FLOOR_KILL' and c==arm:joint=False
                    rows.append(dict(id=c,trial=t,corner=corner,joint=joint,doubles=int(double)))
            # Exercise actual serialized consumers, including dictionary-order perturbation.
            rows=json.loads(json.dumps(rows,sort_keys=True));stop=branch if branch in ('FAILED_CONTROL','UNPOWERED','NO_COVARIANT_ARM') else None
            z=summarize(rows,stop);expected='NONE' if branch in ('ZERO_TIE','NONSIGNIFICANT') else branch
            assert z['decisions'][arm]==expected,(arm,branch,z['decisions'][arm])
            md=render(z);assert md==render(json.loads(json.dumps(z,sort_keys=True)))
            assert md==render(dict(reversed(list(z.items()))))
            cases.append(dict(arm=arm,branch=branch,expected=expected))
    return dict(status='PASS',cases=cases,row_order=ORDER,zero_tie='NONE',serialized_actual_finalizer=True)
def detector_controls():
    a=list(range(49));b=[x if TARGET[t]=='1' else 50+t%20 for t,x in enumerate(a)]
    S=[a,b]+[[75+i]*49 for i in range(7)]
    z=slow_routes(S);assert z['exact_mask'] and z['Lmax']==13 and z['S2']==17 and z['fixed_top_two_numerator']==17
    faulty=[r[:] for r in S];faulty[1][35]=faulty[0][35]
    assert not routes(faulty)['exact_mask']
    # Hand-worked66-return fixture:18 at01,11 at68,37 on remaining pairs.
    T=[[0]+[i+1]+[20*(t%2)+10+i for t in range(2,42)] for i in range(9)];used=collections.defaultdict(set)
    counts={(0,1):18,(6,8):11};other=[p for p in itertools.combinations(range(9),2) if p not in counts]
    for p in other:counts[p]=1
    for p in other[:3]:counts[p]+=1
    for (i,j),amount in counts.items():
        for _ in range(amount):
            t=next(t for t in range(2,34) if i not in used[t] and j not in used[t]);used[t].update((i,j));T[j][t]=T[i][t]
    zz=routes(T);assert zz['S2']==66 and zz['fixed_top_two_numerator']==29 and zz['selected_top_two_numerator']==29 and zz['fixed_tail'] and zz['selected_tail']
    wrong=dict(zz);wrong['fixed_top_two_numerator']-=1
    assert 66*wrong['fixed_top_two_numerator']<29*wrong['S2']
    return dict(status='PASS',mask=dict(S2=17,Lmax=13,exact=True,mutation_caught=True),concentration=dict(S2=66,pair01=18,pair68=11,background=37,fixed_share=29/66,selected_share=29/66,mutation_caught=True),fixtures={'mask':S,'concentration':T})
