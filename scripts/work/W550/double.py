"""Doubleton diagnostic with exact conditioning on endpoint roles."""
from main import *
from functools import lru_cache
from itertools import permutations, product

def dense_dp(where,u,v):
    # count placements of two designated ranks among free positions, with
    # identical placeholders for others. Reject boundary hits at the end.
    L=len(where)
    @lru_cache(None)
    def ways(i,a,b,last):
        if a<0 or b<0 or a+b>L-i: return 0
        if i==L: return 1
        if not i or where[i-1]+1!=where[i]: last=0
        return (ways(i+1,a,b,0)+(ways(i+1,a-1,b,1) if last!=1 else 0)
                +(ways(i+1,a,b-1,2) if last!=2 else 0))
    total=ways(0,u,v,0)
    def unpack(z):
        a,b,last=u,v,0
        path=[]
        for i in range(L):
            if not i or where[i-1]+1!=where[i]: last=0
            k=ways(i+1,a,b,0)
            if z<k:
                last=0
            else:
                z-=k
                k=ways(i+1,a-1,b,1) if last!=1 else 0
                if z<k:
                    a-=1
                    last=1
                else:
                    z-=k
                    assert last!=2 and z<ways(i+1,a,b-1,2)
                    b-=1
                    last=2
            path.append(last)
        assert not z and not a and not b
        return path
    return total,unpack

def fastN(x,runs):
    prepared=[]
    for p,m in enumerate(x):
        intervals=[(a,b) for j,a,b in runs if p==j]
        where=[i for a,b in intervals for i in range(a,b)]
        vals=[m[i] for i in where]
        (h,u),(g,v)=Counter(vals).most_common(2)
        heavy=u*5>len(vals)
        if heavy:
            total,unpack=dense_dp(where,u,v)
            other=[a for a in vals if a not in (h,g)]
        else:
            total,unpack,other=0,None,vals
        prepared.append((m,intervals,where,other,h,g,total,unpack))
    def draw(r):
        out=[]
        for m,intervals,where,other,h,g,total,unpack in prepared:
            y=m[:]
            while True:
                v=other[:]
                r.shuffle(v)
                if total:
                    ids=unpack(r.randrange(total))
                    v=[(h if j==1 else g) if j else v.pop() for j in ids]
                for i,t in zip(where,v): y[i]=t
                if all(t!=u for t,u in zip(y,y[1:])): break
            assert Counter(y)==Counter(m)
            out.extend(tuple(y[a:b]) for a,b in intervals)
        return out
    return draw

def roles(s,after):
    eligible={t for t,k in Counter(s).items() if k==2 and t!=after}
    active=[]
    widths=[]
    n=c=0
    for i,t in enumerate(s):
        if t not in eligible: continue
        if t in active:
            j=active.index(t)
            width=len(active)-int(s[i-1] in active)
            assert j<width
            widths.append(width)
            n+=j
            c+=len(active)-1-j
            active.pop(j)
        else:
            active.append(t)
    assert not active and (n,c)==quad([t for t in s if t in eligible])
    return n,c,widths

def poly(widths):
    h=[1]
    for w in widths:
        f=[0]*(len(h)+w-1)
        for i,m in enumerate(h):
            for j in range(w): f[i+j]+=m
        h=f
    return h

def check():
    for where in [[0,1,2,3,4,5,6],[1,2,5,7,8,9,10]]:
        for u,v in [(3,3),(4,1),(1,1),(2,0)]:
            k,unpack=dense_dp(where,u,v)
            exact={s for s in permutations([1]*u+[2]*v+[0]*(7-u-v))
                   if all(not s[i] or s[i]!=s[i+1] or where[i]+1!=where[i+1] for i in range(6))}
            assert len(exact)==k and exact=={tuple(unpack(j)) for j in range(k)}
    # All opening/closing schedules with 5 pairs. Enumerate legal close labels.
    checks=0
    for openings in combinations(range(10),5):
        h=Counter()
        for perm in permutations(range(5)):
            a,b=iter(range(5)),iter(perm)
            s=[next(a) if j in openings else next(b) for j in range(10)]
            if any(s[j] in s[:j] for j in openings) or any(t==u for t,u in zip(s,s[1:])): continue
            n,c,w=roles(s,None)
            h[n]+=1
            checks+=1
        if h: assert h==dict(enumerate(poly(w)))
    return checks

def analyze(x,runs,arm,case,B):
    after=[x[p][b] if b<len(x[p]) else None for p,a,b in runs]
    obs=[tuple(x[p][a:b]) for p,a,b in runs]
    gen=fastN(x,runs)
    samplers=[EulerSampler(s) for s in obs]
    def stats(seqs):
        rows=[roles(s,end) for s,end in zip(seqs,after)]
        n,c,w=zip(*rows)
        return sum(n),sum(c),sum(w,[]),rows
    n,c,w,local=stats(obs)
    t=score(n,c)
    hist=poly(w)
    assert sum(hist)==math.prod(w)
    tail=sum(hist[n:])
    mean=score((len(hist)-1)/2,n+c-(len(hist)-1)/2)
    res=dict(nc=(n,c),S=t,role=dict(p=tail/sum(hist),mean=mean,delta=t-mean,
             numerator=tail,denominator=sum(hist),widths=sorted(Counter(w).items())))
    if arm=='eye': res.update(local=local,role_hist=hist)
    for kind in ['N','D']:
        values=[]
        drops=[]
        for j in range(B):
            r=rng(f'C.{arm}.{case}.{kind}',j)
            paths=gen(r) if kind=='N' else [tuple(o.draw(r)) for o in samplers]
            a,b,_,rows=stats(paths)
            values.append(score(a,b))
            if arm=='eye':
                drops.append([score(a-sum(i for (i,_,_),z in zip(rows,runs) if z[0]==p),
                                    b-sum(i for (_,i,_),z in zip(rows,runs) if z[0]==p)) for p in range(9)])
        res[kind]=infer(t,values)
        if arm=='eye':
            for p,col in enumerate(zip(*drops)):
                a,b=[sum(t[k] for t,r in zip(local,runs) if r[0]!=p) for k in (0,1)]
                res[kind].setdefault('loo',{})[names[p]]=infer(score(a,b),list(col))
    tables=[res[k] for k in ['N','D','role']]
    res['both']=decision(tables[:2])
    if res['both'] is None:
        res['call']=None
    else:
        res['call']=all(v['delta']>0 for v in tables) and all(
            p<=.05/j for p,j in zip(sorted(v['p'] for v in tables),(3,2,1)))
    return res

if __name__=='__main__':
    start=time.monotonic()
    out={'checks':check()}
    x,_,runs=load()
    for arm in ['pos','neg','eye']:
        if arm=='eye':
            out[arm]=analyze(x,runs,arm,0,999)
            e=out[arm]
            print(e['nc'],e['S'],[(k,e[k]['mean'],e[k]['p']) for k in ['N','D','role']])
        else:
            out[arm]=[analyze(plant(x,runs,arm,'C'+str(i)),runs,arm,i,199) for i in range(24)]
            print(arm,Counter((z['both'],z['call']) for z in out[arm]),flush=True)
        out['seconds']=time.monotonic()-start
        (OUT/'double.json').write_text(json.dumps(out,indent=1)+'\n')
        print(out['seconds'],flush=True)
