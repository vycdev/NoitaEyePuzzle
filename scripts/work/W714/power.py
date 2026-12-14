"""Known-key controls for the floor in the W714 specificity statistic."""
from inputs import SEED,books,cells,packets,wires,save
from search import Budget,Index,Position,test
from checks import encode
from local import bounds
from collections import Counter
import random,time


def plant(rng,cell,source,starts,details=False):
    for _ in range(100000):
        i,j = rng.sample(starts,2)
        x,y = source[i:i+66],source[j:j+66]
        if cell.frame==1:
            if x[:2]==y[:2] and x[0]!=x[1] and x[2]!=y[2]:
                break
        elif x[0]!=y[0]:
            break
    else:
        raise AssertionError('no eligible pair')
    if cell.frame==3:
        x,y = x[:64],y[:64]
    names = range(max(source)+1)
    key = {}
    if cell.frame==1:
        d = list(cell.deck)
        r = d.index(66)
        a = rng.randrange(2)
        key[x[0]]=r,a
        d[0],d[r]=d[r],d[0]
        q = [d[v] for v in cell.q[a]]
        s = q.index(5)
        assert s and s!=r
        key[x[1]]=s,rng.randrange(2)
    unused = [k for k in names if k not in key]
    sites = rng.sample(sorted(set(range(1,83))-{r for r,a in key.values()}),len(unused))
    for k,r in zip(unused,sites):
        key[k]=(r,rng.randrange(2))
    assert len({a for r,a in key.values()})==2 and max(sites)>37
    raw = []
    position = Position(cell,Budget())
    for plaintext,slot in ((x,74),(y,80)):
        w = encode(cell,plaintext,key)
        assert len(list(position.extend(w,plaintext,0,0,len(w),position.start,key)))==1
        row = bytes([cell.deck[slot]])+(bytes([66,5]) if cell.frame==3 else b'')+w
        assert len(row)==67 and row[1:3]==bytes([66,5])
        raw.append(row)
    assert raw[0][3]!=raw[1][3]
    if details:
        return raw,(i,j),key
    return raw


def trial(lang,name,outside,indices,rng):
    cell = next(c for c in cells() if c.name==name)
    _,source,starts,_ = next(r for r in books() if r[0]==lang)
    if outside:
        low,high = bounds(lang,source)
        eligible = [i for i in starts[512:] if low<=i and i+66<=high]
    else:
        eligible = starts[:512]
    rows = plant(rng,cell,source,eligible)
    if outside:
        full = test(cell,Index(source,starts),wires(rows,cell))
        assert not full['cap'] and full['score']==64
    maxima = []
    hist = Counter()
    highVisits = highJoins = 0
    for rep,order in packets(0 if outside else 199):
        best = 0
        for c in cells(order):
            for l,index in indices.items():
                res = test(c,index,wires(rows,c))
                assert not res['cap']
                if not outside and rep==0 and c==cell and l==lang:
                    assert res['score']==64
                best = max(best,res['score'])
                hist[res['score']]+=1
                highVisits = max(highVisits,res['visits'])
                highJoins = max(highJoins,res['joins'])
        maxima.append(best)
    r = dict(planted=lang+'-'+name,outside=outside,cells=hist,maximum=maxima[0],
             nulls=Counter(maxima[1:]),peak_visits=highVisits,peak_joins=highJoins)
    if outside:
        r['full']=full['score']
    else:
        r['p']=sum(v>=maxima[0] for v in maxima)/200
        r['pass']=maxima[0]==64 and r['p']<=.01
    print(r,flush=True)
    return r


if __name__=='__main__':
    t = time.perf_counter()
    rng = random.Random(SEED)
    indices = {lang:Index(src,starts[:512]) for lang,src,starts,_ in books()}
    keys = [('EN','D9-g-1'),('FI','D-s-1'),('EN','D1-s-3'),('FI','D9-g-3')]
    rows = [trial(l,k,False,indices,rng) for l,k in keys]
    rows += [trial(l,k,True,indices,rng) for l,k in keys[:2]]
    save('power',dict(controls=rows,seconds=time.perf_counter()-t))
