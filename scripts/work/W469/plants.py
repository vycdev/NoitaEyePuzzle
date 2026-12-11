"""Full-menu plant discrimination and one-cell sensitivity."""
from collections import Counter
from itertools import permutations
import json
from math import factorial, prod
from random import Random
from time import perf_counter
from screen import OUT, NAMES, formats, check, replay, run, load


def packet(layout,rng,mode,variants):
    panels = {}
    calls = set()
    for k,name in enumerate(NAMES):
        length,joins = layout[name]
        y = [(66+i)%83 for i in range(length)]
        if k<len(variants):
            p,ss = formats()[mode]
            v = variants[k]
            x = p+ss[v]
            letters = list(dict.fromkeys(x))
            chart = dict(zip(letters,rng.sample(range(83),len(letters))))
            j = joins[k]
            y[j-len(p):j+len(ss[v])] = [chart[a] for a in x]
            calls.add((name,j,mode,'AB'[v]))
        panels[name] = y,y[:],['%d%d%d'%(i//25,i//5%5,i%5) for i in y],joins
    return panels,calls


def sensitivity(p,ss,v,c,j):
    y = c[j-len(p):j+len(ss[1])]
    s = ss[v]
    unbound = [i for i,a in enumerate(s) if a not in p]
    allowed = 0
    for order in sorted(set(permutations(s[i] for i in unbound))):
        test = list(s)
        for i,a in zip(unbound,order):
            test[i] = a
        z = ''.join(test)
        a = check(p,z,y[:len(p+s)])
        assert a==replay(p,z,y[:len(p+s)])
        allowed+=a[0]
    assert allowed==prod(factorial(n) for n in Counter(Counter(s[i] for i in unbound).values()).values())
    total = factorial(len(s))//prod(factorial(n) for n in Counter(s).values())
    rival = ss[1-v]
    witness = check(p,rival,y[:len(p+rival)])[1]
    assert witness[1]-len(p)==s.index('I')+1
    assert y[witness[0]] != y[witness[1]] or (p+rival)[witness[0]]!=(p+rival)[witness[1]]
    changes = Counter()
    for i,old in enumerate(y):
        for new in range(83):
            if new==old:
                continue
            z = y.copy()
            z[i] = new
            tests = [check(p,t,z[:len(p+t)]) for t in ss]
            assert tests == [replay(p,t,z[:len(p+t)]) for t in ss]
            changes[''.join(str(int(ok)) for ok,_ in tests)]+=1
    return dict(allowed=allowed,total=total,reject_offset=witness[1]-len(p),changes=changes)


def main():
    start = perf_counter()
    layout = {name:(len(c),joins) for name,(c,_,_,joins) in load().items()}
    rng = Random(46904)
    rows = []
    draws = Random(469)
    nullarms = [[(p,[''.join(draws.sample(s,len(s))) for s in ss]) for p,ss in formats()] for _ in range(999)]
    for mode,(p,ss) in enumerate(formats()):
        for variants in ([[],[0],[1],[0,0],[1,1],[0,1]] if mode==0 else [[0],[1],[0,0],[1,1],[0,1]]):
            panels,expected = packet(layout,rng,mode,variants)
            receipt = []
            score = max(run(panels,formats(),receipt))
            calls = {(r['body'],r['join'],int(r['spaces']),r['variant']) for r in receipt if r['pass_call']}
            assert expected==calls and score==len(variants)
            audit = [sensitivity(p,ss,v,panels[NAMES[k]][0],layout[NAMES[k]][1][k])
                     for k,v in enumerate(variants)]
            null = Counter(max(run(panels,arms)) for arms in nullarms)
            tail = (1+sum(n for v,n in null.items() if v>=score))/1000
            assert (score>=2 and tail<=.05)==(len(variants)==2)
            rows.append(dict(mode=mode,variants=variants,score=score,tail=tail,null=null,audit=audit))
            print(mode,variants,score,tail,null,audit[:1],flush=True)
    (OUT/'plants.json').write_text(json.dumps(rows,indent=2)+'\n')
    print('seconds',perf_counter()-start)


if __name__=='__main__':
    main()
