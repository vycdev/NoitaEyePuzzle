"""Supplied synthetic 13-copy controls only. Does not read the Eye messages."""
import itertools
from collections import Counter
import json
from random import Random
import re
import time
from common import P,G,DM,FB,ROOT,OUT,L,Q,decks,save


def source(rng,tag):
    name,extra=('english_pg5186','') if tag=='EN' else ('finnish_pg7000','ÅÄÖ')
    text=(ROOT/f'data/reference_texts/kalevala_{name}.txt').read_text().upper()
    alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZ'+extra+' '
    clean=re.sub('[^'+alpha[:-1]+']+',' ',text)
    def draw(n):
        pos=rng.randrange(20000,len(clean)-20000)
        return [alpha.index(c) for c in clean[pos:pos+n]]
    for _ in range(100):
        x=draw(49)
        y=x[:24]+draw(12)+x[36:]
        if x[24]!=y[24]: return [x,y]
    raise AssertionError()


def seed_plant_only(pair,fb,extra):
    if not extra: return L.S
    def difference(s):
        x=y=s
        for a,b in zip(*pair):
            x=L.nxt(x*G%P,a,fb)
            y=L.nxt(y*G%P,b,fb)
        return (G*x-y)%P
    b=difference(0)
    return -b*pow(difference(1)-b,-1,P)%P


def plant(rng,bank,source_words,code,fb,extra,dm,sgn,blocks):
    B=bank
    slot={x:i for i,x in enumerate(B)}
    if extra:
        # Draw entirely fresh synthetic words, independent of the Eye wires.
        pool=rng.sample(range(1,84),37)
        a,b,tail=pool[:12],pool[12:24],pool[24:]
    else:
        a,b,tail=blocks[fb]
    assert all(x!=y for x,y in zip(a,b))
    start=seed_plant_only((a+tail[:1],b+tail[:1]),fb,extra)
    assert start
    card=lambda k:B[k-1] if code=='slot' else k-1
    tag=lambda c:1+(slot[c] if code=='slot' else c)
    prefix=rng.sample([i for i in range(83) if i not in (card(a[0]),card(b[0]),B[74],B[75])],24)
    s=start
    for v in reversed(prefix):
        z=tag(v)
        s=(s*pow(z,-1,P) if fb=='mul' else s-z*(G if fb=='addG' else 1))*pow(G,-1,P)%P
        assert s
    initial=s
    wires=[[B[74+i]]+prefix+list(map(card,z+tail)) for i,z in enumerate((a,b))]
    bindings={}
    draws=[]
    for i,w in enumerate(wires):
        s=initial
        trace=[0]
        for j,(prev,c) in enumerate(zip(w,w[1:]),1):
            if j==25: assert s==start
            assert prev!=c
            u=s*G%P
            trace.append(u)
            rank=([k for k in B if k!=prev].index(c)-sgn*L.dval(u,dm))%82
            x=source_words[i][j-1]
            row=bindings.setdefault((j,prev),{})
            assert row.setdefault(x,rank)==rank
            assert len(set(row.values()))==len(row)
            s=L.nxt(u,tag(c),fb)
            if extra and i==0 and j==37: s=G*s%P
            assert s
        draws.append(trace)
    assert draws[0][26]!=draws[1][26] and draws[0][38:]==draws[1][38:]
    assert (draws[0][37]!=draws[1][37])==extra
    assert wires[0][1:25]==wires[1][1:25] and wires[0][25]!=wires[1][25]
    assert wires[0][36]!=wires[1][36] and wires[0][37:]==wires[1][37:]
    assert source_words[0][36:]==source_words[1][36:]
    # Complete each touched row to a permutation. All untouched rows
    # are identity. A second implementation reconstructs the wires.
    for key,partial in bindings.items():
        available=iter(sorted(set(range(82))-set(partial.values())))
        bindings[key]=[partial[x] if x in partial else next(available) for x in range(82)]
    original=[]
    for i,w in enumerate(wires):
        s=no_skip=initial
        prev=w[0]
        for j,x in enumerate(source_words[i],1):
            r=bindings[j,prev]
            u=Q.step(s)
            assert u==draws[i][j]
            k=(r[x]+sgn*Q.drawd(u,dm))%82
            c=Q.glyph(B,slot,prev,k,'lin')
            assert c==w[j]
            y=slot[w[j]]-int(slot[prev]<slot[w[j]])
            assert r.index((y-sgn*Q.drawd(u,dm))%82)==x
            z=(c if code=='label' else B.index(c))+1
            s=Q.advance(u,z,fb)
            if extra and i==0 and j==37: s=Q.step(s)
            if j<=37: no_skip=Q.advance(Q.step(no_skip),z,fb)
            prev=c
        original.append(no_skip)
    assert (original[0]!=original[1])==extra


def main():
    start=time.monotonic()
    rng=Random(707)
    blocks=json.loads((OUT/'controls.json').read_text())['forged']['merger_words']
    bank=decks()
    counts=Counter()
    for lang in ('EN','FI'):
        words=source(rng,lang)
        for deck,code,sgn,dm,fb in itertools.product(('D9','D'),('label','slot'),(-1,1),DM,FB):
            for extra in ((False,True) if fb!='mul' else (False,)):
                plant(rng,bank[deck][0],words,code,fb,extra,dm,sgn,blocks)
                counts[f'{lang}/'+('extra' if extra else 'same')]+=1
    result=dict(pairs=counts,events=sum(counts.values())*98,
                lost_merge_without_skip=counts['EN/extra']+counts['FI/extra'],
                seconds=round(time.monotonic()-start,4))
    print(result)
    save('copies',result)


if __name__=='__main__': main()
