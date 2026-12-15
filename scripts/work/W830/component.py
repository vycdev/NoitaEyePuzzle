"""Additional local necessary test for components outside the nine deal cards."""
from anchors import *

def roots(m,text,w,K):
    edges=defaultdict(set)
    for x,g in zip(text,w):
        edges[83+x].add(g)
        edges[g].add(83+x)
    seen=set()
    out=[]
    for g in sorted(set(w)):
        if g in seen: continue
        part={g}
        while True:
            bigger=part.union(*(edges[k] for k in part))
            if bigger==part: break
            part=bigger
        seen.update(part)
        cards=part.intersection(w)
        if cards.isdisjoint(m.b[K:]):
            out.append((sum(w.count(k) for k in cards)-len(part),
                        min(cards,key=lambda k:(-w.count(k),k))))
    return [g for _,g in sorted(out,reverse=True)]

def component(m,a,K,text,w,rem):
    tried=0
    for g in roots(m,text,w,K):
        # The free part is unordered, so swap the chosen candidate slot
        # with K-1 in the coordinate system of B,S,Q. Keep its actual
        # physical address by conjugating both gathers.
        orig=bytes([c for c in m.b[:K] if c!=g])+bytes([g])+m.b[K:]
        for r in range(K):
            p=bytearray(range(len(m.b)))
            p[r],p[K-1]=p[K-1],p[r]
            def rename(d): return bytes(p[d[j]] for j in p)
            mm=m._replace(b=orig,s=rename(m.s),q=rename(m.q))
            results=[]
            for route in (0,1):
                tic=time.process_time()
                bits,_=screen(route,mm,a,K-1,text,[0],w,rem[route])
                rem[route]-=time.process_time()-tic
                if rem[route]<=0: raise TimeoutError
                results.append(bits[0])
            assert results[0]==results[1]
            tried+=1
            if results[0]: break
        else: return False,tried
    return True,tried

def exercise():
    tic=time.process_time()
    rand=rng('extra_pin')
    rem=[30.,30.]
    a=30
    book,starts,_=books()[a]
    count=0
    for m in menu()[0]*2:
        plant=m._replace(b=bytes(rand.sample(m.b[:74],74))+m.b[74:])
        key=draw(m,a,rand)
        i=rand.choice(starts)
        t=book[i:i+64]
        w=encode(plant,t,key)
        ok,n=component(m,a,74,t,w,rem)
        assert ok
        count+=n
    result=dict(cpu=time.process_time()-tic,trials=count,positive=24)
    save('pin_extra_check',result)
    print(result,flush=True)

if __name__=='__main__':exercise()
