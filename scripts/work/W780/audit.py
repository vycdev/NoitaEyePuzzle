"""Independent statistic paths, coupled contiguous slots and physical updates."""
from collections import Counter,defaultdict
import itertools
import json
import random

from model import L, D, W, TMP, CELLS, INPUT, save, stream, build, encode, nc_key, scores
from generate import label


def kernel(w):
    return [w.index(x) for x in w]


def masks(rows):
    return [''.join('1' if x==y else '0' for x,y in zip(rows[p][i:j],rows[q][i:j]))
            for p,q,i,j in [(0,1,25,50),(6,8,21,32)]]


def independent(rows):
    ab,ef = masks(rows)
    returns = sum(('1'*need in m[1:need+deadline])
                  for m,need,deadline in [(ab,4,4),(ab[8:],13,4),(ef,3,4),(ef[7:],3,1)])
    longest = max(len(run) for mask in [ab,ef] for run in mask.split('0')[1:]+[''])
    # Enumerate eligible panel pairs, dedupe using actual byte prefixes.
    ev = set()
    br = [bytes(r[1:]) for r in rows]
    for p,q in itertools.combinations(range(9),2):
        cut = 55 if q<=2 else (42 if p>=6 else 2)
        u,v = br[p],br[q]
        for i in range(cut,min(len(u),len(v))):
            if u[i]==v[i] and u[:i]!=v[:i]:
                ev.add(frozenset((u[:i+1],v[:i+1])))
    loc = defaultdict(list)
    for r in br:
        for i in range(len(r)-2):
            loc[r[i:i+3]].append(i)
    triples = sum(i!=j for clocks in loc.values() for i,j in itertools.combinations(clocks,2))
    distinct = sum(sum(i in r for i in range(83)) for r in br)
    strict = 0
    for row in ATLAS:
        wa,wb = [br[L.NAMES.index(n)][a:b] for n,(a,b) in zip(row['bodies'],row['coordinates'])]
        ka,kb = kernel(wa),kernel(wb)
        strict+=ka==kb and sum(i!=v for i,v in enumerate(ka))>=row['repeat_constraints']
    moved = [0]*83
    for x,y in zip(br[6][24:42],br[8][24:42]):
        if x!=y:
            moved[x]=moved[y]=1
    return returns,len(ev),triples,distinct,strict,longest,sum(moved)


ATLAS = json.loads(INPUT['ATLAS.json'].read_text())['rows']


def check_text(tx,m,k,atlas=None):
    assert L.shared_prefix([[None]+r for r in tx])==L.SPRE
    for _,p,a,q,b,n in (L.ATLAS if atlas is None else atlas):
        assert tx[p][a-1:a+n-1]==tx[q][b-1:b+n-1]
    aa = [(25,k[0]),(33,k[1])]
    bb = [(21,k[2])]
    if m!='one':
        bb.append((28,1))
    if m=='five':
        assert k[2]==4
        bb.extend([(32,3),(36,2),(41,1)])
    for p,q,last,ed in [(0,1,49,aa),(6,8,31 if m=='P' else 42,bb)]:
        diff = {i+1 for i,(u,v) in enumerate(zip(tx[p][:last],tx[q][:last])) if u!=v}
        assert diff<={c+i for c,n in ed for i in range(n)}
        assert {t for c,n in ed for t in (c,c+n-1)}<=diff
        if last!=42:
            assert tx[p][last]!=tx[q][last]


def recover_draws(state,n,activity,key):
    """Regenerate the conditional permutation and swap list from the plant RNG."""
    r = random.Random(0)
    r.setstate(state)
    readers = r.sample(range(83),n)
    assert readers == key['slots']
    other = sorted(set(range(83))-set(readers))
    images = r.sample(other,n)
    spare = sorted(set(range(83))-set(images))
    r.shuffle(spare)
    base = dict(zip(readers+other,images+spare))
    assert set(base)==set(base.values())==set(range(83))
    assert set(images).isdisjoint(readers)
    trans = []
    rejected = 0
    for u,a in zip(key['U'],readers):
        t = None
        if r.random()<activity/100:
            while True:
                i,j = r.sample(range(83),2)
                if (i in readers and base[j]==a) or (j in readers and base[i]==a):
                    rejected+=1
                else:
                    t = (i,j)
                    break
        trans.append(t)
        expected = [base[j] for j in range(83)]
        if t:
            expected[i],expected[j] = expected[j],expected[i]
        assert list(u(range(83)))==expected
    if activity!=75:
        orig = random.Random(0)
        orig.setstate(state)
        k = W.make_key('NC%d'%activity,n,orig)
        assert k['slots']==readers and k['Ulist']==[list(f(range(83))) for f in key['U']]
    return readers,base,trans,r.getstate(),rejected


def replay(tx,readers,base,trans):
    # Push cards into their new positions, then transpose. Independently
    # propagate a deck with consecutive sites via conjugation.
    slots = readers+sorted(set(range(83))-set(readers))
    h = [slots.index(i) for i in range(83)]
    b = {D[i]:D[h[i]] for i in range(83)}
    inv = [None]*83
    for j,k in base.items():
        inv[k]=j
    conj = [h[base[i]] for i in slots]
    out = []
    for line in tx:
        deck = D.copy()
        alt = D.copy()
        glyphs = [-1]
        for x in line:
            g = deck[readers[x]]
            glyphs.append(g)
            assert alt[x]==b[g]
            nxt = [0]*83
            for i,z in enumerate(deck):
                nxt[inv[i]]=z
            deck=nxt
            alt = [alt[j] for j in conj]
            if trans[x]:
                a,c = trans[x]
                deck[a],deck[c] = deck[c],deck[a]
                a,c = h[a],h[c]
                alt[a],alt[c] = alt[c],alt[a]
        assert [alt[h[i]] for i in range(83)]==[b[z] for z in deck]
        out.append(glyphs)
    return out


def unpack(f):
    return [[-1]+list(f.read(n-1)) for n in L.LENS]


def check_cell(cell):
    name = label(cell)
    m,lang,a = cell
    rng = stream('ref',*cell)
    res = json.loads((TMP/(name+'_ref.json')).read_text())
    rejects = active = 0
    with (TMP/(name+'_ref.bin')).open('rb') as f:
        for i in range(100):
            tx,k,_,_ = build(rng,lang,m)
            check_text(tx,m,k)
            state = rng.getstate()
            n = len(L.TEXT[lang][1])
            key = nc_key(n,rng,a/100)
            sites,base,trans,after,re = recover_draws(state,n,a,key)
            rejects += re
            active += trans.count(None)==0
            assert after==rng.getstate()
            rows = unpack(f)
            assert rows == replay(tx,sites,base,trans)
            assert list(independent(rows))+list(k)==res[i]
            assert L.shared_prefix(rows)==L.SPRE
            assert L.s5(rows)==1
    return dict(packets=100,swap_redraws=rejects,all_active=active)
