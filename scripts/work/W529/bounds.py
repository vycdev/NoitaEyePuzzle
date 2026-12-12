"""Route-free feasibility via matching lower and Hall upper bounds on clean cells."""
import itertools
import json
import time
from functools import cache
from collections import Counter
from test import ABC,A,B,MENU,OUT,scatter,verse
from replay import inputs

ALLOWED = {30:ABC[:30],45:ABC[:30]+ABC[68:]}
ALLOWED[54] = ALLOWED[45]+",.?!:;'-\""
SETS = {n:frozenset(map(ABC.index,v)) for n,v in ALLOWED.items()}
assert all(len(s)==n for n,s in SETS.items())

@cache
def bound(row,shifts,q):
    # Return cardinalities only. No route is used to decode.
    n = len(row)
    assert len(shifts)==n
    choices = {s:[j for j,x in enumerate(row) if (x-s)%83 in SETS[q]] for s in set(shifts)}
    owners = {}
    def place(s,seen):
        if s in seen:
            return False
        seen.add(s)
        for j in choices[s]:
            if j not in owners or place(owners[j],seen):
                owners[j] = s
                return True
        return False
    for s in shifts:
        place(s,set())
    assert all(j in choices[s] for j,s in owners.items())
    assert not (Counter(owners.values())-Counter(shifts))
    loss = n-len(owners)
    if not loss:
        return 0
    T = set(Counter(shifts)-Counter(owners.values()))
    while True:
        new = T | {owners[j] for s in T for j in choices[s]}
        if T==new:
            break
        T = new
    covered = {(s+v)%83 for s in T for v in SETS[q]}
    assert sum(s in T for s in shifts)-sum(x in covered for x in row)==loss
    return loss

def total(row,key,q):
    shifts = tuple(sorted(itertools.islice(itertools.cycle(key),len(row))))
    return bound(tuple(sorted(row)),shifts,q)

def checks(rows):
    for n in range(1,8):
        for h in range(12):
            row = tuple((h*7+i*19)%83 for i in range(n))
            shifts = tuple((h+i*i)%27 for i in range(n))
            for q in SETS:
                exact = min(sum((x-y)%83 not in SETS[q] for x,y in zip(row,p))
                            for p in itertools.permutations(shifts))
                assert bound(row,shifts,q)==exact
    for lang in ['EN','FI']:
        text = verse(lang)
        for d,k in MENU.values():
            j = 0
            for row in rows:
                wire = scatter(text[j:j+len(row)],d,k)
                j += len(row)
                for q in SETS:
                    assert total(wire,list(map(ABC.index,k)),q)==0

def main():
    start = time.perf_counter()
    rows,_ = inputs()
    checks(rows)
    out = {}
    for q,s in SETS.items():
        tab = {}
        for label,word in [('A',A),('B',B)]:
            for sign in [1,-1]:
                scores = []
                for direction in [1,-1]:
                    for phase in range(len(word)):
                        key = [sign*ABC.index(word[(phase+t*direction)%len(word)])%83
                               for t in range(len(word))]
                        scores.append([total(row,key,q) for row in rows])
                tab[label+str(sign)] = dict(original=scores[0],low=list(map(min,zip(*scores))),
                                            joint=min(map(sum,scores)),count=len(scores))
        union = {(x+y)%83 for x in s for y in range(29)}
        free = [[sum((c-off)%83 not in union for c in r) for r in rows] for off in range(83)]
        out[q] = dict(tab=tab,union=len(union),lo=list(map(min,zip(*free))),joint=min(map(sum,free)))
        print(q,out[q])
    out['seconds'] = time.perf_counter()-start
    print(bound.cache_info(),out['seconds'])
    (OUT/'bounds.json').write_text(json.dumps(out,indent=1)+'\n')

if __name__=='__main__':
    main()
