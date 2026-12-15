"""Average exact fair-bit ceilings stratified by every interior agreement pattern."""
import json
from time import perf_counter
from functools import lru_cache
import sys
import numpy as np
from shared import B, OUT, V, rng, book
from words import Lexicon, Paths
from interiors import PAIRS, EDITED, INTERIOR, targets

masks = B.selected('W778/bitspace.py',['masks'],dict(lru_cache=lru_cache))['masks']
PATTERNS = [(names[0],[(j,c) for j,a in enumerate(obs) for c in sorted(a-EDITED[j])])
            for obs,names in targets().items()]
KEYS = [name+str(m) for m in B.DEPTH for name,diff in PATTERNS]
ED = [(h,t) for h,row in enumerate(EDITED) for t in sorted(row)]
RET = [(h,c) for h,(p,q,i,j) in enumerate(PAIRS) for c in range(i,j+1) if c not in EDITED[h]]
OFFSET = [1/82**k for k in range(29)]


def slot_check():
    after = [[x for x in range(83) if x!=g] for g in range(83)]
    peak = 0
    for i,a in enumerate(after):
        for j,b in enumerate(after):
            positions = {x:r for r,x in enumerate(a)}
            count = sum(x in positions and positions[x]!=r for r,x in enumerate(b))
            assert count==max(0,abs(i-j)-1)
            peak=max(peak,count)
    assert peak==81
    return peak


def words_for(lex,h,mask):
    p,q,l,r = PAIRS[h]
    same = {t for d,(a,t) in enumerate(INTERIOR) if p==a and mask>>d & 1}
    return Paths(lex,17,r,[(c,1) for c in sorted(EDITED[h]-same)])


def graph(rows):
    edges = [(rows[h][0][c-17],rows[h][1][c-17]) for h,c in ED]
    # The first letter of each connected component is pinned to 0.
    pool = {}
    for pair in edges:
        u,v = pair
        a,b = pool.get(u,{u}),pool.get(v,{v})
        both=a|b
        for x in both:
            pool[x]=both
    free = sorted(k for k in pool if min(pool[k])!=k)
    d = len(free)
    assert d<=19
    universe,planes = masks(d)
    labels = dict(zip(free,planes))
    delta = {k:labels.get(u,0)^labels.get(v,0) for k,(u,v) in zip(ED,edges)}
    return edges,delta,universe,d


def histogram(valid,charges):
    """Bit-sliced binary count of distinct clocks for every assignment."""
    if not valid:
        return []
    bits=[]
    for z in charges:
        carry=z&valid
        if not carry:
            continue
        for j,b in enumerate(bits):
            bits[j] = b^carry
            carry &= b
            if not carry:
                break
        if carry:
            bits.append(carry)
    cells = [valid]
    for plane in bits:
        cells = [v&~plane for v in cells]+[v&plane for v in cells]
    return [v.bit_count() for v in cells]


def direct(edges,m,changed):
    """Independent exhaustive count using a spanning forest and XOR row reduction."""
    def insert(n):
        while n:
            lead=n.bit_length()
            if lead not in pivots:
                pivots[lead]=(n,1<<len(pivots))
                return
            n ^= pivots[lead][0]
    pivots={}
    for u,v in edges:
        insert((1<<u)^(1<<v))
    expressions={}
    for key,(u,v) in zip(ED,edges):
        n=(1<<u)^(1<<v)
        expr=0
        while n:
            a,b=pivots[n.bit_length()]
            n ^= a
            expr ^= b
        expressions[key]=expr
    totals=[0]*29
    equal={pos for pos,(a,b) in zip(ED,edges) if a==b}
    for bits in range(1<<len(pivots)):
        active={(h,c+i) for (h,c),e in expressions.items() if (bits&e).bit_count()%2
                for i in range(1,m+1)}
        if not equal<=active or not set(changed)<=active:
            continue
        cost=len({c for h,c in RET if (h,c) in active and (h,c) not in changed})
        totals[cost]+=1
    return totals


def analyze(rows,n,verify):
    edges,delta,universe,d = graph(rows)
    out = []
    matches = [z for z,e in zip(ED,edges) if e[0]==e[1]]
    for m in B.DEPTH:
        live = {}
        for h,c in RET+matches:
            z=0
            for t in range(c-m,c):
                z|=delta.get((h,t),0)
            live[h,c]=z
        preserved=universe
        for key in RET:
            preserved &= ~live[key]
        required = [e for (h,t),e in zip(ED,edges) if any((h,t+r) in RET for r in range(1,m+1))]
        if verify or m==4:
            rank = d if m==4 else n-V(n,required,[])[0]
            assert preserved.bit_count()==1<<(d-rank)
        valid=universe
        for key in matches:
            valid &= live[key]
        for name,change in PATTERNS:
            use=valid
            charges={}
            for key in RET:
                z=live[key]
                if key in change:
                    use &= z
                elif z:
                    t=key[1]
                    charges[t]=charges.get(t,0)|z
            bins=histogram(use,charges.values())
            assert sum(bins)==use.bit_count()
            if verify:
                ref = direct(edges,m,change)
                assert [*bins[:29],*([0]*max(0,29-len(bins)))]==ref
            a = bins[0] if bins else 0
            b = sum(k*p for k,p in zip(bins[1:],OFFSET[1:]))
            out.append(((a+b)/(1<<d),b/(1<<d)))
    return out,d


def summary(mass,unc,names,lang):
    # SD G contains the joint event H,G. For D9 the additional SD bound costs 82^-2.
    h = json.loads((OUT/('joint_word_'+lang+'.json')).read_text())
    out = {}
    for j,key in enumerate(names):
        if '.SD' not in key:
            continue
        r=h['depths'][key[-1]]
        i=h['events'].index('glyph')
        den,se = r['joint'][i],r['joint_se'][i]
        factor = 82**(-2) if key.startswith('D9') else 1.
        ratio = mass[j,0]*factor/den
        err = factor*np.hypot(unc[j,0],mass[j,0]*se/den)/den
        out[key]=dict(lower_mass=den,eff=r['effective'][i],ratio=ratio,se=err)
    return out


def run(lang,n,pilot):
    t = perf_counter()
    a = slot_check()
    cnt,_,alpha = book(lang)
    lex = Lexicon(cnt,alpha)
    weights = json.loads((OUT/('interior_'+lang+'.json')).read_text())
    w = weights['laws']['word']['weights']
    prob = np.array([v/sum(w) for v in w])
    paths = [{k:words_for(lex,h,k) for k in (range(16) if h==0 else range(0,128,16))}
             for h in range(2)]
    ready = perf_counter()
    means,var,squares=[],[],[]
    largest = 0
    replayed = 0
    for mask,weight in enumerate(w):
        p,q=paths[0][mask&15],paths[1][mask&112]
        assert p.suffix[17]*q.suffix[17]==weight
        values = np.zeros((n,len(KEYS),2))
        if weight:
            g = rng('ceiling','pilot' if pilot else 'study',lang,mask)
            for i in range(n):
                rows = (p.draw(g),q.draw(g))
                if i==0:
                    same = sum(1<<d for d,(side,c) in enumerate(INTERIOR)
                               if rows[side//6][0][c-17]==rows[side//6][1][c-17])
                    assert same==mask
                verify = i==0 and mask in (0,15,51,85,127)
                values[i],d = analyze(rows,len(alpha),verify)
                replayed += int(verify)
                largest=max(largest,d)
            for j,key in enumerate(KEYS):
                cost = weights['rows'][key]['costs'][mask]
                limit = OFFSET[cost] if cost!=99 else 0
                assert values[:,j,0].max()<=limit*(1+1e-12)
        means.append(values.mean(0))
        var.append(values.var(0,ddof=1)/n)
        squares.append((values**2).sum(0)/(n*n))
    z = prob[:,None,None]
    mass = (z*means).sum(0)
    se = np.sqrt((z*z*var).sum(0))
    eff = mass**2/np.maximum((z*z*squares).sum(0),1e-200)
    sec=perf_counter()-ready
    rec = dict(seconds=perf_counter()-t,draw_seconds=sec,supported=int((prob>0).sum()),n=n,largest=largest,
        slot_max=a,exhaustive=replayed,keys=KEYS)
    if not pilot:
        rec.update(mean=mass,se=se,effective=eff,SD=summary(mass,se,KEYS,lang),by_mask=means)
    print(lang,n,round(sec,3),replayed,largest,flush=True)
    B.dump(('pilot_ceiling_' if pilot else 'ceiling_')+lang,rec)


if __name__=='__main__':
    pilot = sys.argv[2]=='pilot'
    run(sys.argv[1],4 if pilot else int(sys.argv[2]),pilot)
