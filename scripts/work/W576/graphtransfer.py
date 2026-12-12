"""Mechanism and oracle powers across independently drawn reference banks."""
from transfer import *
import resource
from bisect import bisect_right

def cpu():
    return time.process_time()+sum(resource.getrusage(resource.RUSAGE_CHILDREN)[:2])

def factor(t):
    return math.prod(math.factorial(m) for m in Counter(zip(t,t[1:])).values())

def contracted_words(t,e,cap):
    occ=Counter(t)
    z=[a for i,a in enumerate(t) if i in (0,len(t)-1) or occ[a]>1]
    h=native_words(z,e,cap)
    if h is None:return
    num,den=factor(z),factor(t)
    assert num%den==0
    return Counter({w:m*(num//den) for w,m in h.items()})

def prepare(seq,ends):
    cache={}
    small=[]
    samplers=list(map(old.EulerSampler,seq))
    for j,(s,e) in enumerate(zip(seq,ends)):
        if j==11:continue
        if j==8:
            h,info=native(s,e)
        else:
            keep={a for a,n in Counter(s).items() if n==2 and a!=e}
            by_role=defaultdict(Counter)
            h=Counter()
            for t in support.trails(s):
                by_role[role(t,e,False)][tuple(a for a in t if a in keep)]+=1
                h[quadruples(t,e)]+=1
            for key,words in by_role.items():
                cache[j,key]=greedy(words)
        assert sum(h.values())==support.count(s)
        small.append(h)
    dist=convolve(small)
    items=sorted(dist)
    weights=list(accumulate(dist[a] for a in items))
    def score_draw(r):
        r1,c1=items[bisect_right(weights,r.randrange(weights[-1]))]
        r2,c2=sweep(samplers[11].draw(r),ends[11])
        return ratio((r1+r2,c1+c2))
    return cache,samplers,score_draw

def rates(parts,threshold):
    base={0:1}
    alt={0:1.}
    pairs=0
    for h,a,q in parts:
        base=combine(base,h)
        alt=combine(alt,a)
        pairs+=q
    total=sum(base.values())
    assert pairs and abs(sum(alt.values())-1)<1e-9
    return [sum(v for r,v in base.items() if Fraction(2*r-pairs,pairs)>threshold)/total,
            sum(v for r,v in alt.items() if Fraction(2*r-pairs,pairs)>threshold),
            int(Fraction(2*max(base)-pairs,pairs)>threshold)]

def run():
    start=time.monotonic()
    t0=cpu()
    x,_,runs=old.load()
    draw=old.n_sampler(x,runs)
    ends=[e for _,e in rows()]
    check=json.loads((OUT/'backwards.json').read_text())['rows']
    for i,(s,e) in enumerate(rows()):
        h,a,q=greedy(contracted_words(s,e,60))
        assert h==Counter({u:m for u,v,m in check[i]['h']})
    data=[]
    for j in range(64):
        for i in range(24):
            if cpu()-t0>=2100:return data,start,t0
            if j==0:
                if i==0:graphs=[]
                graphs.append(prepare(draw(rng('N',i)),ends))
            cache,samplers,score_draw=graphs[i]
            stream=rng('Gshape.'+str(i),j)
            parts=[]
            for l,(sampler,e) in enumerate(zip(samplers,ends)):
                t=sampler.draw(stream)
                key=l,role(t,e,False)
                if key not in cache:
                    assert l in (8,11)
                    budget=2100-(cpu()-t0)
                    if budget<=0:return data,start,t0
                    h=contracted_words(t,e,budget)
                    if h is None:return data,start,t0
                    cache[key]=greedy(h)
                parts.append(cache[key])
            ref=rng('Gref.'+str(i),j)
            scores=sorted(score_draw(ref) for k in range(199))
            threshold=max(scores[-10],sum(scores)/199)
            sel=rng('Gsel.'+str(i),j)
            best=max(score_draw(sel) for k in range(64))
            row=rates(parts,threshold)+[int(best>threshold)]+evaluate(parts)[3:]
            data.append(row)
        print(j,len(data),time.monotonic()-start,cpu()-t0,flush=True)
    return data,start,t0

if __name__=='__main__':
    data,start,t0=run()
    n=1536
    margin=math.sqrt(math.log(14/.01)/(2*n))
    result=[]
    for k in range(7):
        a=math.fsum(t[k] for t in data)/n
        b=a+(n-len(data))/n
        result.append([a,b,max(a-margin,0),min(b+margin,1)])
    summary=dict(n=len(data),margin=margin,rates=result,seconds=time.monotonic()-start,cpu=cpu()-t0)
    print(summary)
    save('graphtransfer',dict(summary,rows=data))
