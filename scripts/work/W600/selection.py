"""Follow-up E. Selection risk as the candidate menu grows."""
import hashlib
import math
import time
import prose as p
from contrast578 import judge

SIZES = (1,4,16,64,199)


def summaries(data):
    margin = math.sqrt(math.log(1000)/(2*len(data)))
    result = []
    for arm in (0,1):
        block = [row[arm][0] for row in data]
        counts = []
        for n in SIZES:
            # First occurrence of G loss, D loss, false G call, both strictly beaten, severe dual.
            a,b,c,d,e = [sum(t<=n for t in col) for col in zip(*block)]
            counts.append([len(data)-a,len(data)-b,c,d,e,d/len(data)-margin])
        result.append(counts)
    return dict(n=len(data),margin=margin,counts=result)


def severe(cuts,order,width):
    different = broken = slots = edges = 0
    for (w,a,b),idx in zip(cuts,order):
        z = idx[a:b]
        slots += b-a
        edges += b-a-1
        different += sum(w[i]!=w[j] for i,j in enumerate(z,a))
        broken += sum(j!=i+1 for i,j in zip(z,z[1:]))
    return different*5>=4*slots and 100*broken>=(80 if width==1 else 35)*edges


def trial(i,v,score):
    rng = p.seed('choose',i)
    _,cuts = p.draw(v,rng)
    indices = [(list(range(len(w))),a,b) for w,a,b in cuts]
    g,d = score([w for w,a,b in cuts])
    out = []
    for width,f in [(1,p.j.permute),(2,p.pairs)]:
        first = [200]*5
        weak = [0,0,0]
        sig = hashlib.sha256()
        for k in range(1,200):
            order = f(indices,rng)
            z = [[w[h] for h in ix] for (w,a,b),ix in zip(cuts,order)]
            x,y = score(z)
            dual = x>g and y>d
            weak[0] += x>=g
            weak[1] += y>=d
            weak[2] += x>=g and y>=d
            hits = [x>=g,y>=d,x>=p.CUT,dual,dual and severe(cuts,order,width)]
            for j,hit in enumerate(hits):
                if hit and first[j]==200:
                    first[j] = k
            sig.update(f'{y},{sum(1<<j for j,h in enumerate(hits) if h)};'.encode())
        out.append([first,sig.hexdigest(),weak])
    return out


if __name__=='__main__':
    t = time.monotonic()
    v = p.source()
    _,(pooled,a,b) = p.train()
    g = judge('FI',a,b)
    d = p.d.scorer('FI',pooled['FI'])
    rows = []
    for k in range(4):
        rows.extend(trial(i,v,lambda z:(g(z),d(z))) for i in range(256*k,256*k+256))
        p.save('choose'+str(k),rows[-256:])
        print(k,time.monotonic()-t,flush=True)
    stats = summaries(rows)
    stats['seconds'] = time.monotonic()-t
    print(stats)
    p.save('selection',stats)
