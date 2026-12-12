"""Fresh calibration across feasible designs, no alternate Eye screen."""
from exact import *
import bisect

def order(runs,g):
    return [(6+g.index(j) if j in g else 0,a,w) for j,a,w in runs]

def reference(runs,P,g):
    def group(held):
        I=[k for k,(j,a,w) in enumerate(runs) if (j in g)==held]
        return distribution([runs[k] for k in I],[P[k] for k in I])
    choices=Counter()
    for row,w in group(False):
        z=squared(row)
        d=z.index(max(z))
        choices[d,1 if row[d][0]>=0 else -1]+=w
    mass=Counter()
    for row,w in group(True):
        z=squared(row)
        for (d,s),p in choices.items():
            mass[s*signed(row[d][0])*z[d]]+=p*w
    levels=[]
    tail=0
    n=sum(mass.values())
    for q in sorted(mass,reverse=True):
        tail+=mass[q]
        levels.append([signed(q)*math.sqrt(abs(q)),tail/n])
    return levels

def summarize(rows,positive):
    return [sum(r[k] for r in rows) for k in
            (['correct','real','panels','N05','E05','holm','passed','detected'] if positive else ['passed'])]

def make_refs(groups,runs):
    P=json.load(open(OUT/'projection.json'))['P']
    refs=[]
    for g in groups:
        ref=reference(runs,P,g)
        refs.append(ref)
        print(g,len(ref),flush=True)
    return refs

def screen_splits(runs,base,groups,refs,arm,i):
    positive=arm.endswith('positive')
    rr=euler(runs,rng(arm,i),i%3 if positive else None)
    obs=[evaluate(order(rr,g),True) for g in groups]
    R=rng(arm+'-N',i)
    ge=[0]*len(groups)
    for k in range(999):
        r=shuffle(runs,R,base,[0]*9)
        for l,g in enumerate(groups):
            t=evaluate(order(r,g))
            ge[l]+=t>=obs[l]['t']-EPS
    rows=[]
    for l,g in enumerate(groups):
        q=obs[l]
        N=(ge[l]+1)/1000
        if refs:
            E=next(p for v,p in refs[l] if abs(q['t']-v)<EPS)
        else:
            R=rng(arm+'-E',i)
            E=(1+sum(evaluate(order(euler(runs,R),g))>=q['t']-EPS for _ in range(999)))/1000
        holm=min(E,N)<=.025 and max(E,N)<=.05
        panels=q['good']>=2
        passed=holm and panels
        correct=q['d']==i%3 and q['sign']==1
        real=all(q[s][i%3]['r']>EPS for s in ('train','test'))
        rows.append(dict(d=q['d'],s=q['sign'],t=q['t'],N=N,E=E,N05=N<=.05,E05=E<=.05,
                    correct=correct,real=real,panels=panels,holm=holm,passed=passed,detected=passed and real and correct))
    return rows

if __name__=='__main__':
    start=time.monotonic()
    runs=source()
    base=bodies()
    mode=sys.argv[1]
    if mode=='refs':
        groups=[g for g,perm in json.load(open(OUT/'exact.json'))['splits'] if all(perm[0])]
        ans=dict(groups=groups,refs=make_refs(groups,runs))
    else:
        if mode=='split':
            ref=json.load(open(OUT/'refs.json'))
            groups,refs=ref['groups'],ref['refs']
            n=24
        else:
            groups=[json.load(open(OUT/'split.json'))['passing'][0]]
            refs=None
            n=96
        ans=dict(groups=groups)
        for a in ('positive','blank'):
            rows=[]
            for i in range(n):
                rows.append(screen_splits(runs,base,groups,refs,mode+'-'+a,i))
                if i%4==3: print(a,i+1,time.monotonic()-start,flush=True)
            ans[a]=rows
            ans[a+'Summary']=[summarize(L,a=='positive') for L in zip(*rows)]
        ans['passing']=[g for g,p,b in zip(groups,ans['positiveSummary'],ans['blankSummary']) if p[-1]>=n*3//4 and b[0]<=n//12]
        print(ans['passing'])
    ans['seconds']=time.monotonic()-start
    (OUT/(mode+'.json')).write_text(json.dumps(ans,separators=(',',':'))+'\n')
