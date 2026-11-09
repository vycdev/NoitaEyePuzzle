"""Pure TC puzzle definitions and corpus-projected repeated passages."""
from tk1229_common import *
import functools, unicodedata
defs('scripts/kc1152_models.py',{'readers','banks','encode','decode'},globals())
defs('scripts/tc2_1165_models.py',{'defect','endpoint','canonical_tape','legal','pulls','physical','uniform_key'},globals())
defs('scripts/rj1224_models.py',{'compose','inverse','cycle_type','trace','union_source','permutation_word'},globals())
SK=read(ROOT/'results/coreskel3_1225_20261109/SKELETON1225.json')
W=SK['windows']
TARGETS=sorted({(w['j'],w['other_start']+t) for w in W for t in range(w['length'])})
VARIANTS={tuple(c) for v in SK['variants'].values() for c in v}
POOLS={'P_S3':[c for c in TARGETS if c in VARIANTS],'P_ALL':TARGETS}
@functools.lru_cache(None)
def corpus(lang):
    rows=[]
    for b in read(R/'SOURCES1229.json')['books']:
        if b['language']==lang:
            s=unicodedata.normalize('NFKD',(ROOT/b['body']['path']).read_text().lower()).encode('ascii','ignore').decode()
            rows.append((b['book'],re.sub('[^a-z]+',' ',s).strip()))
    assert rows,lang
    return rows
def edges(windows=W):
    return [((w['i'],w['start']+t),(w['j'],w['other_start']+t)) for w in windows for t in range(w['length'])]
def plant(lang,seed,count,pool='P_ALL',windows=W,variants=None):
    rng=random.Random(seed); es=edges(windows); choices=POOLS[pool]
    for attempt in range(10000):
        V=set(rng.sample(choices,count)) if variants is None else set(map(tuple,variants))
        retained=[dict(i=a[0],start=a[1],j=b[0],other_start=b[1],length=1) for a,b in es if b not in V]
        groups=union_source(retained);root={p:g[0] for g in groups for p in g}
        if all(root[a]!=root[b] for a,b in es if b in V):break
        assert variants is None,'VARIANTS_NOT_FREE'
    else:raise RuntimeError('VARIANT_SELECTION_CAP')
    pt=[];prov=[]
    for n in L:
        bid,s=rng.choice(corpus(lang));off=rng.randrange(len(s)-n);pt.append([ABC.index(c) for c in s[off:off+n]]);prov.append(dict(book=bid,offset=off,length=n))
    vals={g[0]:pt[g[0][0]][g[0][1]] for g in groups}
    for _ in range(100):
        bad=[(root[a],root[b]) for a,b in es if b in V and vals[root[a]]==vals[root[b]]]
        if not bad:break
        for a,b in bad:vals[b]=rng.randrange(27)
    assert all(vals[root[a]]!=vals[root[b]] for a,b in es if b in V)
    pt=[[vals[root[b,t]] for t in range(n)] for b,n in enumerate(L)]
    key=uniform_key(seed+10000)
    ct,states=trace(pt,key['T'],key['q'])
    assert ct==physical(pt,key['T'],key['q'])
    assert all(pt[a[0]][a[1]]==pt[b[0]][b[1]] for a,b in es if b not in V)
    return ct,dict(seed=seed,language=lang,plaintext=pt,T=key['T'],q=key['q'],V=sorted(V),source=prov,selection_attempts=attempt+1),states
def unrelated(lang,seed):
    rng=random.Random(seed);pt=[];prov=[]
    for n in L:
        bid,s=rng.choice(corpus(lang));off=rng.randrange(len(s)-n);pt.append([ABC.index(c) for c in s[off:off+n]]);prov.append(dict(book=bid,offset=off,length=n))
    key=uniform_key(seed+10000);ct=physical(pt,key['T'],key['q'])
    return ct,dict(seed=seed,language=lang,plaintext=pt,T=key['T'],q=key['q'],source=prov)
def clause_null(ct,seed):
    rng=random.Random(seed);rows=[]
    for w in W:
        names=rng.sample(range(83),83)
        rows.append([(ct[w['i']][w['start']+t],names[ct[w['j']][w['other_start']+t]]) for t in range(w['length'])])
    return rows
