"""Finite-inventory decomposition. No target reads."""
import itertools
from collections import Counter
import math
import time
import main as m
from verify import read


def probability(counts,k):
    n = sum(counts)
    if n<k+2:
        return 0
    return sum(x*(x-1)*math.comb(n-x,k) for x in counts)/(
        n*(n-1)*math.comb(n-2,k))


def tiny():
    cases = 0
    for n in range(2,9):
        for j in range(1,n):
            for h in range(0,n-j+1):
                counts = (j,h,n-j-h)
                seq = tuple(x for x,c in enumerate(counts) for _ in range(c))
                words = set(itertools.permutations(seq))
                for k in range(min(n-1,6)):
                    val = sum(w[0]==w[k+1] and w[0] not in w[1:k+1] for w in words)/len(words)
                    assert val==probability(counts,k)
                    cases += 1
    return cases


def rebuild(src,top,phase,i,record):
    rng = m.stream(phase+'source',i)
    for _ in range(4096):
        result = m.plants.draw(rng,src,top)
        if isinstance(result,str):
            continue
        meta,cyclic = result
        if meta['offsets']==record['starts']:
            return meta,cyclic
    raise ValueError()


def alternate(n):
    size = {x:1 for x in n}
    for _ in range(83-len(n)):
        x = min(n,key=lambda x:(-n[x]/(size[x]+1),x))
        size[x]+=1
    return {x:[k//size[x]+(i<k%size[x]) for i in range(size[x])] for x,k in n.items()}


def split(lines,inv):
    ns = Counter(''.join(lines))
    assert {x:sum(v) for x,v in inv.items()}==ns
    total = sum(ns.values())
    pc = sum(x*(x-1) for x in ns.values())/(total*(total-1))
    allcounts = sum(inv.values(),[])
    globalpair = probability(allcounts,0)
    common = globalpair/pc
    table = {x:[probability(counts,k) for k in range(6)] for x,counts in inv.items()}
    terms = [[],[],[],[],[],[]]
    for d in range(2,7):
        opportunities = sum(len(s)-24-d for s in lines)
        pairs = [(s[i],s[i+1:i+d].count(s[i])) for s in lines for i in range(24,len(s)-d)
                 if s[i]==s[i+d]]
        G = opportunities*probability(allcounts,d-1)
        H = sum(table[x][k] for x,k in pairs)
        g = opportunities*globalpair
        h = sum(table[x][0] for x,k in pairs)
        a = (opportunities*pc-len(pairs))*common
        b = sum(common-table[x][0] for x,k in pairs)
        c = (G-g)+(h-H)
        assert abs(a+b-(g-h))<1e-10 and abs(a+b+c-(G-H))<1e-10
        for seq,t in zip(terms,[G,H,a,b,c,len(pairs)]):
            seq.append(t)
    return terms


def sim(lines,inv,rng):
    # Compare expected weighted returns to independent conditional and global deals.
    bags = {x:[(x,k) for k,c in enumerate(vals) for _ in range(c)] for x,vals in inv.items()}
    allbag = sum(bags.values(),[])
    for v in [*bags.values(),allbag]:
        rng.shuffle(v)
    def stat(key):
        hit = 0
        for s in lines:
            last = {}
            for i,c in enumerate(s):
                x = key[c].pop()
                if i>=24:
                    d = i-last.get(x,-100)
                    if 2<=d<=6:
                        hit += 7-d
                    last[x] = i
        return hit
    return stat(dict.fromkeys(inv,allbag)),stat(bags)


def weighted(v):
    return sum(a*b for a,b in zip(m.W,v))


def run():
    start = time.perf_counter()
    report = dict(tiny=tiny())
    for lang in ['EN','FI']:
        info,src = m.plants.source(lang)
        phase = 'test'+lang
        res = {a:[] for a in ['A','D','V','proportional']}
        checks = [[],[]]
        for i,r in enumerate(read(phase)):
            meta,cyclic = rebuild(src,info['top'],phase,i,r)
            for a,k in zip(res,[2,0,2,2]):
                lines = [''.join(w[k] for w in src[j:j+n])[:n] for j,n in zip(meta['offsets'],m.plants.L)]
                counts = Counter(sum(cyclic[k],[]))
                inv = {c:[counts[x] for x in pool] for c,pool in meta['keys'][k].items()}
                if a=='proportional':
                    inv = alternate(Counter(''.join(lines)))
                G,H,sites,rate,inner,num = split(lines,inv)
                z = dict(G=G,H=H,sites=sites,rate=rate,inner=inner,opportunities=num)
                if a!='proportional':
                    row = r[a]['full']
                    def both(key):
                        return [x+y for x,y in zip(row[key],row[key][5:])]
                    z['NminusG'] = [x/99-y for x,y in zip(both('null'),G)]
                    z['HminusO'] = [y-x for x,y in zip(both('obs'),H)]
                    assert abs(sum(weighted(z[key]) for key in ['sites','rate','inner','NminusG','HminusO'])-row['S']/99)<1e-8
                res[a].append(z)
                if a in 'AD':
                    rng = m.stream(phase+'check'+a,i)
                    for _ in range(128):
                        for q,(exp,obs) in enumerate(zip([G,H],sim(lines,inv,rng))):
                            checks[q].append(obs-weighted(exp))
        out = {}
        for a,v in res.items():
            mean = {k:[sum(y)/len(v) for y in zip(*(z[k] for z in v))] for k in v[0]}
            out[a] = dict(lags=mean,weighted={k:weighted(x) for k,x in mean.items()})
            print(lang,a,out[a]['weighted'])
        check = [dict(n=len(v),bias=sum(v)/len(v),se=math.sqrt(sum(x*x for x in v))/len(v)) for v in checks]
        print(check,flush=True)
        report[lang] = dict(summary=out,check=check)
    print(time.perf_counter()-start)
    m.save('source',report)


if __name__=='__main__':
    run()
