"""Disjoint runos. Compute bounded diagnostics with supplied side information."""
from run import (plants,LANG,ARMS,FREE,MID,rng,observed,features,dump,vowel_set,
                 HERE)
from transferfit import labels,subsets
from collections import Counter
from math import comb,isclose
from fractions import Fraction as Q
import hashlib,json,subprocess,sys
from time import perf_counter
from replay import tables

FULL = [list(range(n)) for n in plants.L]
INTERIOR = [list(range(1,n-1)) for n in plants.L]


def summaries(obs,k,vs):
    freq,sites = obs
    n = Counter(y for x,y,z in sites)
    eligible = {x for x in n if 2<=n[x]<=8}
    high = {i for i,f in enumerate(freq) if f*83>sum(freq)}
    def vowel(pool,v):
        b = [x in v and z in v for x,y,z in sites if y in pool]
        return sum(b)/max(len(b),1)
    flanks = [freq[r] for x,y,z in sites if y in k for r in (x,z)]
    return [sum(flanks)/max(1,len(flanks)),vowel(eligible.intersection(k),vs),
            vowel(k,vs),vowel(eligible,vs),vowel(k,high)]


def replay_extras(rows,free,mid,k,key,lang):
    f = Counter(r[i] for r,g in zip(rows,free) for i in g)
    m = Counter(r[i] for r,g in zip(rows,mid) for i in g)
    parent = {u:c for c,seq in key.items() for u in seq}
    high = sum(f.values())/83
    v = 'aeiou' if lang=='EN' else 'aeiouyäö'
    sums,den = [0]*5,[0]*5
    for row,g in zip(rows,mid):
        for i in g:
            x,y,z = row[i-1:i+2]
            both = parent[x] in v and parent[z] in v
            chosen = y in k
            rare = m[y] in range(2,9)
            ok = [chosen,chosen and rare,chosen,rare,chosen]
            for j in range(5):
                if ok[j]:
                    den[j] += 1
                    sums[j] += [Q(f[x]+f[z],2),both,both,both,min(f[x],f[z])>high][j]
    return [float(Q(x,max(1,n))) for x,n in zip(sums,den)]


def corpus(lang):
    info,src = plants.source(lang)
    cut = len(plants.words(lang,33)[1])
    return info['top'],[src[:-cut],src[-cut:]]


def cohort(lang,part,src,top,size=256,exp='transfer',randomized=True):
    split = exp+'-'+part
    reject = Counter()
    for i in range(size):
        gen = rng(lang+'-'+split,i)
        for _ in range(1024):
            x = plants.draw(gen,src,top,randomized)
            if isinstance(x,str):
                reject[x]+=1
            else:
                meta,panels = x
                yield i,meta,panels,reject
                break
        else:
            raise RuntimeError(('cap',lang,part,i))


def dataset(lang):
    top,sources = corpus(lang)
    data = {'masked':[],'full':[]}
    stats = []
    for part,src in zip(['train','blind'],sources):
        entries = []
        for i,meta,panels,reject in cohort(lang,part,src,top):
            entries.extend((i,a,rows,meta['reserved'],key)
                           for a,rows,key in zip(ARMS,panels,meta['keys']))
        stats.append([len(src),reject])
        rng(lang+'-transfer-'+part,'order').shuffle(entries)
        for name,free,mid in [('masked',FREE,MID),('full',FULL,INTERIOR)]:
            group = []
            for i,a,rows,k,key in entries:
                obs = observed(rows,free=free,mid=mid)
                extras = summaries(obs,k,vowel_set(key,lang))
                assert extras==replay_extras(rows,free,mid,k,key,lang)
                vec = features(obs)
                tables(obs)
                group.append((a,vec+extras,i))
            data[name].append(group)
    return data,stats


def verify(train,blind,pred,margins):
    # Independent uncentered linear contrast, population variance via sums.
    n = len(train)
    s = [sum(col)/n for col in zip(*(v for a,v in train))]
    var = [sum((x-t)**2 for x in col)/n for col,t in zip(zip(*(v for a,v in train)),s)]
    mus = [[sum(col)/256 for col in zip(*(v for a,v in train if a==b))] for b in ARMS]
    def scores(x):
        d = mus[0]
        return [min(sum((d[j]-m[j])*(2*x[j]-m[j]-d[j])/var[j] for j in cols if var[j])
                    for m in mus[1:]) for cols in subsets.values()]+x[16:]
    rivals = [[scores(x) for a,x in train if a==b] for b in 'OA']
    thresholds = [[sorted(col)[-21] for col in zip(*r)] for r in rivals]
    for x,p,m in zip(blind,pred,margins):
        y = scores(x)
        assert isclose(y[0],m,abs_tol=1e-10)
        bits = []
        for j,z in enumerate(y):
            if j<4:
                bits.append(z>=0)
            bits.append(all(z>t[j] for t in thresholds))
        assert ''.join(str(int(b)) for b in bits)==p


def win_test(diff):
    w = sum(x>1e-10 for x in diff)
    n = w+sum(x< -1e-10 for x in diff)
    return [w,n,sum(comb(n,k) for k in range(w,n+1))/2**n]


def interval(lang,name,d):
    gen = rng(lang+'-'+name,'boot')
    vals = sorted(sum(gen.choices(d,k=len(d))) for _ in range(1999))
    return [sum(d),vals[49],vals[1949]]


def evaluate(lang,name,data):
    train = [(a,x) for a,x,i in data[0]]
    blind = [x for a,x,i in data[1]]
    body = json.dumps([train,blind],separators=(',',':')).encode()
    calls,margins,cuts = json.loads(subprocess.check_output(
        [sys.executable,'-BI',str(HERE/'transferfit.py')],input=body))
    seal = dump('transfer_'+lang+'_'+name+'.json',[calls,margins,cuts])
    verify(train,blind,calls,margins)
    mapping = {(i,a):(p,m) for (a,x,i),p,m in zip(data[1],calls,margins)}
    counts = {label:[sum(int(mapping[i,a][0][j]) for i in range(256)) for a in ARMS]
              for j,label in enumerate(labels)}
    paired = [win_test([mapping[i,'D'][1]-mapping[i,b][1] for i in range(256)]) for b in 'OA']
    changes = [interval(lang,name,[int(mapping[i,'D'][0][labels.index(x)])-
                                  int(mapping[i,'D'][0][labels.index(y)]) for i in range(256)])
               for x,y in [('full','support'),('allV','eligibleV')]]
    print(lang,name,counts,paired,changes,flush=True)
    return dict(counts=counts,wins=paired,intervals=changes,seal=seal,
                packet_sha256=hashlib.sha256(body).hexdigest(),
                ids=[(i,a) for a,x,i in data[1]])


if __name__=='__main__':
    start = perf_counter()
    res = {}
    for lang in LANG:
        data,stats = dataset(lang)
        res[lang] = dict(stats=stats,**{name:evaluate(lang,name,d) for name,d in data.items()})
    dump('transfer.json',res)
    print(perf_counter()-start)
