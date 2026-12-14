from trial663 import Counter, detail, inputs, math, old, rng, save, time


def independent():
    x,h,r=old.load()
    free=[[i for i in range(len(m)) if i not in mask] for m,mask in zip(x,h)]
    def draw(arm,i):
        g=rng(arm,i)
        y=[m[:] for m in x]
        for m,idx in zip(y,free):
            cells=[m[j] for j in idx]
            while True:
                g.shuffle(cells)
                for j,v in zip(idx,cells):
                    m[j]=v
                if all(a!=b for a,b in zip(m,m[1:])):
                    break
        return [m[a:b] for p,a,b in r for m in [y[p]]]
    return draw


def sample(draw,arm,n):
    start=time.monotonic()
    h=Counter()
    counts=[Counter() for _ in inputs()[0]]
    for i in range(n):
        seq=draw(arm,i)
        k=0
        for row,s in zip(counts,seq):
            a=len(s)-1-len(set(zip(s,s[1:])))
            assert a==sum(len(v)-1 for u,w,v in detail(s))
            row[a]+=1
            k+=a
        h[k]+=1
    rate=1-h[0]/n
    bound=min(1,rate+math.sqrt(math.log(100)/(2*n)))
    tail=sum(math.comb(24,j)*bound**j*(1-bound)**(24-j) for j in range(18,25))
    result=dict(n=n,h=sorted(h.items()),rate=rate,bound=bound,tail=tail,seconds=time.monotonic()-start)
    print(arm,result,flush=True)
    return dict(**result,local=[sorted(c.items()) for c in counts])


if __name__=='__main__':
    save('incidence',dict(incidence=sample(inputs()[1],'incidence',19999),
                          direct=sample(independent(),'direct',4096)))
