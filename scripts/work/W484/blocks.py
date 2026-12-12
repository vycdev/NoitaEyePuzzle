"""Cross-fit disjoint runo blocks. Both carriers share word starts per case."""
from collections import Counter
from math import comb
from time import perf_counter
from run import (LANG,ARMS,plants,rng,observed,features,dump,vowel_set,MID)
from solve import fit,support
from replay import tables
from transferfit import fit as linear

ORDER = ['alpha','random']


class Offsets:
    """Supply nine prechosen starts, then forward random operations."""
    def __init__(self,gen,starts):
        self.gen = gen
        self.starts = iter(starts)

    def randrange(self,n):
        v = next(self.starts)
        assert v<n
        return v

    def sample(self,*args):
        return self.gen.sample(*args)

    def shuffle(self,*args):
        return self.gen.shuffle(*args)


def joint(lang,j,i,src,top,reject):
    gen = rng(lang+'-block-'+str(j),i)
    for it in range(4096):
        starts = [gen.randrange(len(src)-136+1) for _ in plants.L]
        spans = sorted((x,x+n) for x,n in zip(starts,plants.L))
        if any(b>c for (a,b),(c,d) in zip(spans,spans[1:])):
            reject['overlap'] += 1
            continue
        arms = []
        for randomized in [False,True]:
            r = plants.draw(Offsets(gen,starts),src,top,randomized)
            if isinstance(r,str):
                reject[str(int(randomized))+r]+=1
                break
            assert r[0]['offsets']==starts
            arms.append(r)
        if len(arms)==2:
            assert arms[0][0]['counts']==arms[1][0]['counts']
            return arms,it+1
    raise RuntimeError(('cap',lang,j,i))


def dataset(lang):
    info,src = plants.source(lang)
    edges = [0]+[len(src)-len(plants.words(lang,i)[1]) for i in [24,32,41]]+[len(src)]
    blocks = []
    stats = []
    for j,(a,b) in enumerate(zip(edges,edges[1:])):
        reject = Counter()
        data = []
        maximum = 0
        block = src[a:b]
        for i in range(512):
            pair,n = joint(lang,j,i,block,info['top'],reject)
            maximum = max(n,maximum)
            for order,(m,panels) in zip(ORDER,pair):
                for arm,rows,key in zip(ARMS,panels,m['keys']):
                    vs = vowel_set(key,lang)
                    k = m['reserved']
                    obs = observed(rows)
                    vec = features(obs)
                    tables(obs)
                    bits = [x in vs and z in vs for x,y,z in obs[1] if y in k]
                    call = 3*sum(bits)>2*len(bits)
                    parent = {r:c for c,p in key.items() for r in p}
                    vowels = 'aeiou' if lang=='EN' else 'aeiouyäö'
                    score = sum(1 if parent[r[t-1]] in vowels and parent[r[t+1]] in vowels
                                else -2 for r,g in zip(rows,MID) for t in g if r[t] in k)
                    assert call==(score>0)
                    data.append((i,order,arm,vec,int(call)))
        rng(lang+'-block-'+str(j),'order').shuffle(data)
        blocks.append(data)
        stats.append([len(block),maximum,reject])
        print(lang,j,len(block),maximum,sum(reject.values()),flush=True)
    return blocks,stats


def classify(train,test):
    out = []
    for f in [lambda x:x,support]:
        tr = [(a,f(v)) for a,v in train]
        model = fit(tr)
        compare = linear(tr,range(len(tr[0][1])))
        preds = [model(f(v))=='D' for v in test]
        assert all(p==(compare(f(v))>=0) for v,p in zip(test,preds))
        out.append(''.join(str(int(x)) for x in preds))
    return out


def evaluate(lang):
    blocks,stats = dataset(lang)
    predictions = {}
    for j,held in enumerate(blocks):
        for order in ORDER:
            train = [(a,v) for b,block in enumerate(blocks) if b!=j
                     for i,o,a,v,c in block if o==order]
            predictions[str(j)+order] = classify(train,[v for i,o,a,v,c in held])
    seal = dump('blocks_'+lang+'.json',predictions)
    output = dict(stats=stats,seal=seal,blocks=[])
    discord = {arm:[0,0] for arm in ARMS}
    for j,held in enumerate(blocks):
        oracle = {(i,o,a):c for i,o,a,v,c in held}
        block = {}
        for arm in ARMS:
            for i in range(512):
                x,y = [oracle[i,o,arm] for o in ORDER]
                if x!=y:
                    discord[arm][y] += 1
                if arm=='D':
                    assert x==y
        for o in ORDER:
            def hits(bits):
                return [sum(int(v) for v,(i,s,b,x,c) in zip(bits,held) if s==o and b==a)
                        for a in ARMS]
            block[o] = dict(oracle=hits([c for i,s,b,x,c in held]))
            for origin in ORDER:
                block[o][origin] = [hits(bits) for bits in predictions[str(j)+origin]]
        output['blocks'].append(block)
        print(lang,j,block,flush=True)
    output['discord'] = {}
    for a,(x,y) in discord.items():
        n = x+y
        output['discord'][a] = [x,y,min(1,2*sum(comb(n,k) for k in range(min(x,y)+1))/2**n)]
    print(lang,output['discord'],flush=True)
    return output


if __name__=='__main__':
    start = perf_counter()
    dump('blocks.json',{l:evaluate(l) for l in LANG})
    print(perf_counter()-start)
