"""Average exact conditional powers over random E-graph sign sequences."""
from reverse import *
from functools import lru_cache

def normalize(h):
    total=sum(h.values())
    return Counter({k:v/total for k,v in h.items()})

def greedy(words):
    # At a first visit take all branches weighted by their numbers of completions.
    # At a close keep the most recently opened feasible branch.
    def go(paths,k,live,p):
        if k==width:
            out[paths[0][2]]+=p
            return
        if len(paths)==1:
            out[paths[0][2]]+=p
            return
        d=defaultdict(list)
        for t,m,r in paths:d[t[k]].append((t,m,r))
        a=paths[0][0][k]
        if a in live:
            j=next(v for v in reversed(live) if v in d)
            go(d[j],k+1,tuple(v for v in live if v!=j),p)
        else:
            den=sum(m for t,m,r in paths)
            for v,w in d.items():
                go(w,k+1,live+(v,),p*sum(m for t,m,r in w)/den)
    width=len(next(iter(words)))
    out=Counter()
    records=[]
    h=Counter()
    counts=set()
    for t,m in words.items():
        r,c=sweep(t,None)
        h[r]+=m
        counts.add(r+c)
        records.append((t,m,r))
    assert len(counts)==1
    go(records,0,(),1.)
    assert abs(sum(out.values())-1)<1e-10
    return h,out,counts.pop()

def combine(h,k):
    z=Counter()
    for a,v in h.items():
        for b,w in k.items():z[a+b]+=v*w
    return z

def native_words(s,e,cap):
    args=[len(s),-1 if e is None else e,0,cap]+list(s)
    lines=subprocess.check_output([str(TMP/'shape'),'emit'],input=' '.join(map(str,args))+'\n',text=True).splitlines()
    stop,nodes,cpu,total=lines[0].split()
    if int(stop):return None
    h=Counter()
    for line in lines[1:]:
        m,*w=map(int,line.split())
        h[tuple(w)]+=m
    return h

def evaluate(pieces):
    base={0:1}
    alt={0:1.}
    pairs=0
    for h,a,q in pieces:
        base=combine(base,h)
        alt=combine(alt,a)
        pairs+=q
    total=sum(base.values())
    size=0
    for r in sorted(base,reverse=True):
        if 20*(size+base[r])>total:
            threshold=r+1
            break
        size+=base[r]
    assert abs(sum(alt.values())-1)<1e-9 and set(alt)<=set(base)
    assert pairs
    vals=[]
    for limit in ((206*pairs+369)//370,threshold):
        vals.extend((sum(v for r,v in base.items() if r>=limit)/total,
                     sum(v for r,v in alt.items() if r>=limit),int(max(base)>=limit)))
    return vals

def main():
    import resource
    def cpu():
        return time.process_time()+sum(resource.getrusage(resource.RUSAGE_CHILDREN)[:2])
    start=time.monotonic()
    t0=cpu()
    seq,ends=zip(*rows())
    samplers=[old.EulerSampler(s) for s in seq]
    small=defaultdict(Counter)
    for i,(s,e) in enumerate(zip(seq,ends)):
        if i in (8,11):continue
        ok={v for v in set(s) if s.count(v)==2 and v!=e}
        for t in support.trails(s):
            small[i,role(t,e,False)][tuple(a for a in t if a in ok)]+=1
    cache={k:greedy(h) for k,h in small.items()}
    backwards_check=json.loads((OUT/'backwards.json').read_text())['rows']
    assert json.loads((OUT/'exact.json').read_text())['eye']['cut']=='21/185'
    data=[]
    for j in range(-1,1024):
        r=rng('transfer',j)
        pieces=[]
        for i,(s,e) in enumerate(zip(seq,ends)):
            t=tuple(s if j==-1 else samplers[i].draw(r))
            key=(i,role(t,e,False))
            if key not in cache:
                assert i in (8,11)
                budget=1800-(cpu()-t0)
                if budget<=0:break
                words=native_words(t,e,budget)
                if words is None:break
                cache[key]=greedy(words)
            piece=cache[key]
            if j==-1:
                audit=backwards_check[i]
                assert piece[0]==Counter({u:m for u,v,m in audit['h']})
                g={int(u):float(Fraction(v)) for u,v in audit['greedy'].items()}
                assert set(piece[1])==set(g) and all(abs(piece[1][u]-v)<1e-10 for u,v in g.items())
            pieces.append(piece)
        if len(pieces)!=len(seq):break
        row=evaluate(pieces)
        if j==-1:
            print('E',row,flush=True)
            actual=row
        else:data.append(row)
        if j%50==0:print(j,time.monotonic()-start,cpu()-t0,flush=True)
    margin=math.sqrt(math.log(12/.01)/2048)
    rates=[]
    for k in range(6):
        lo=math.fsum(t[k] for t in data)/1024
        hi=lo+(1024-len(data))/1024
        rates.append([lo,hi,max(lo-margin,0),min(hi+margin,1)])
    out=dict(eye=actual,n=len(data),rates=rates,margin=margin,seconds=time.monotonic()-start,cpu=cpu()-t0)
    print(out)
    save('transfer',dict(out,rows=data))
if __name__=='__main__':main()
