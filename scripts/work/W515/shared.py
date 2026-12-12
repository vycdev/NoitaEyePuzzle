"""Common-root obstruction and exact equality-preserving null."""
import itertools as it
import json
import time
from collections import Counter
import echo as e
from bounds import score


def roots():
    digits = list(map(e.digits,range(125)))
    report = []
    for conv in e.CONV:
        seq,k,mode = conv
        roots = []
        for role in range(2):
            order = e.RECIPES[role][0][0]
            key = e.coords((0,1),e.RECIPES[role][0],conv)[:6]
            candidates = [pair for pair in it.product(digits,repeat=2)
                          if e.read([pair],key)==e.TARGET[:6]]
            u = e.inverse(order) if mode=='direct' else order
            implied = ['','']
            for i,s in zip(seq,['001','123']):
                implied[int(i)] = ''.join(s[int(j)] for j in u)
            assert candidates==[tuple(implied)]
            roots.append(candidates[0])
        assert roots[0]!=roots[1]
        report.append([conv,roots])
    return report


def named_free(body):
    return [any(e.read(body,e.coords(pair,o,e.CONV[0]))==e.TARGET for o in e.FREE)
            for pair in e.NAMED]


def main():
    start = time.perf_counter()
    obstruction = roots()
    body = e.inputs()
    alphabet = set(it.chain.from_iterable(body))
    assert len(alphabet)==83
    fixed = set(body[2][:2]+[body[3][5]])
    available = sorted(alphabet-fixed)
    needed = sorted(s for s in available if sorted(s)==list('234'))
    # One free legal rotation makes the complete projection enumerable.
    assert needed==['243']
    counts = Counter()
    witnesses = []
    for preimage in available:
        # Representative of the fiber, all other label choices are irrelevant.
        exchange = {preimage:'243','243':preimage}
        trial = [[exchange.get(s,s) for s in line] for line in body]
        n = sum(row[5] in ('234','243') for row in trial)
        a,b = min(2,n),min(3,n)
        assert a==e.independent_max(trial,e.CONV[0])
        assert b==score(trial,5)[0]
        flags = named_free(trial)
        assert flags[0] and not all(flags)
        assert not e.evaluate(trial)['named']
        counts[(a,b,*flags[1:])] += 1
        if n>1:
            witnesses.append(preimage)
    plant = [row[:] for row in body]
    for _,y in e.NAMED[1:]:
        plant[y][5] = '243'
    assert all(named_free(plant)) and score(plant,5)[0]==3
    assert e.independent_max(plant,e.CONV[0])==2 and not e.evaluate(plant)['named']
    plant[8][5]='242'
    assert not all(named_free(plant))
    result = dict(roots=obstruction,alphabet=sorted(alphabet),fixed=sorted(fixed),
                  counts=[[*key,v] for key,v in counts.items()],witnesses=witnesses,
                  seconds=time.perf_counter()-start)
    (e.OUT/'shared.json').write_text(json.dumps(result,indent=2)+'\n')
    print({k:v for k,v in result.items() if k!='alphabet'})


if __name__=='__main__':
    main()
