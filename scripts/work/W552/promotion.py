"""Regression and synthetic inclusion checks for anonymous packing constraints."""
from collections import Counter
import json
import time
from test_screen import L, LANG, OUT, eye, c
from rare import matching,by_runs
from partitions import panel
from partitions_check import inventories,verify


def compare(w):
    a,menu = panel(w)
    b,tiers = inventories(w)
    assert list(a)==b
    for cap in range(1,6):
        actual = {v for f,v in menu[cap]}
        expected = {tuple(v) for tier,group in enumerate(tiers[:cap+1]) for v in group
                    if cap==1 or sum(v[:-3])==tier}
        assert actual==expected
    return sum(map(len,menu.values()))


def testlang(lang):
    texts,par = c.parameters(lang)
    stats = Counter()
    for i in range(10000):
        r = c.rng(f'{lang}-20261203552-W552-promotion-packet',i)
        words,banks = c.design(r,texts[14:],'packet',par)
        wires = [c.emit(r,x,b) for x,b in zip(words,banks)]
        if len(set(b''.join(wires)))!=83:
            continue
        freq = Counter(''.join(words))
        for w,y,n in zip(words,wires,L):
            obs,menus = panel(y)
            charge = pairs = 0
            for x,p in freq.items():
                counts = Counter(v for letter,v in zip(w,y) if letter==x)
                profile = list(counts.values())
                bins = tuple(profile.count(k) for k in range(1,len(obs)-2))
                cap = min(5,(p*n+3080)//3081)
                repaired = len(profile)>cap
                if repaired:
                    assert x+x in w and len(profile)==2
                    stats['repairs'] += 1
                    stats['mixed_heavy'] += min(profile)==1 and max(profile)>=3
                bonus = max(0,4-sum(profile)) if repaired else 0
                charge += bonus
                pairs += bonus==2
                assert (w.count(x),bins+(-w.count(x),-bonus,-int(bonus==2))) in menus[cap]
                stats['type_panels'] += 1
            assert charge<=matching(y)[0]==-obs[-2] and pairs<=-obs[-1]
        if stats['cases']<4:
            price = []
            for y in wires:
                price.extend([100]*max(Counter(y).values())+[20,11,7])
            cert = verify(wires,price)
            assert cert['total']<=len(freq)*cert['upper']
            stats['complete'] += 1
        stats['cases'] += 1
        if stats['cases']==256:
            stats['attempts'] = i+1
            return stats
    raise RuntimeError('cap')


def main():
    before = time.perf_counter()
    # The compatible pair (1,3) must not use a charge from the graph.
    example = [0,1,2,1,3,1]
    obs,menus = panel(example)
    assert (4,(1,0,1,-4,0,0)) in menus[1]
    assert matching(example)[0]==by_runs(example)[0]==0
    compare(example)
    wires = eye()
    result = dict(entries=sum(map(compare,wires)))
    # Use arbitrary integer reward and position/weight charges compatible
    # with the dimensions of each synthetic packet.
    for lang in LANG:
        result[lang] = testlang(lang)
        print(lang,result[lang],flush=True)
    result['seconds'] = time.perf_counter()-before
    (OUT/'promotion.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()
