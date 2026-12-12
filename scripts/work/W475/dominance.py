"""Backward dynamic projection checks independent of forward subsets."""
import csv
import json
from collections import defaultdict
from itertools import product, combinations
from time import monotonic
from bounds import source, ROOT, OUT


def choices(s,y,c,cap):
    states = {frozenset():len(y)-len(s)}
    for t in reversed(range(len(s))):
        if s[t]!=c:
            continue
        new = {}
        for used,d in states.items():
            for j in range(d,-1,-1):
                g = y[t+j]
                if g in used:
                    key = used
                elif len(used)<cap:
                    key = used.union([g])
                else:
                    continue
                if j>new.get(key,-1):
                    new[key]=j
        states = new
    return list(states)


def check(s,y,letters,cap=3):
    domains = [choices(s,y,c,cap) for c in letters]
    total = feasible = 0
    for tup in product(*domains):
        if len(set().union(*tup))!=sum(map(len,tup)):
            continue
        total+=1
        allowed = dict(zip(letters,tup))
        j = len(y)-1
        for c in reversed(s):
            if c in allowed:
                while j>=0 and y[j] not in allowed[c]:
                    j-=1
            if j<0:
                break
            j-=1
        else:
            feasible+=1
    return [list(map(len,domains)),total,feasible]


def main():
    start = monotonic()
    count = 0
    for x in product('AB',repeat=4):
        for y in product(range(2),repeat=6):
            expected = any(all((x[i]==x[j])==(y[at[i]]==y[at[j]])
                               for i in range(4) for j in range(i)) for at in combinations(range(6),4))
            assert expected==bool(check(x,y,sorted(set(x)),1)[2])
            count+=1
    _,s = source()
    plant = []
    for i,c in enumerate(s):
        if i%5==1:
            plant.append(0)
        plant.append(3*ord(c)+i%3)
    assert check(s,plant,'EA')[2]>0
    data = defaultdict(list)
    with open(ROOT/'data/derived/trigrams.csv') as f:
        for r in csv.DictReader(f):
            if int(r['index']):
                data[r['message']].append(int(r['value']))
    results = {}
    for key,record in json.loads((OUT/'subsequence.json').read_text())['cases'].items():
        name,way = key.split()
        y = data[name][::1 if way=='forward' else -1]
        a = check(s,y,record['group'])
        assert record['primary']==bool(a[-1])
        results[key]=a
        print(key,a)
    print(monotonic()-start)
    (OUT/'dominance.json').write_text(json.dumps(dict(seconds=monotonic()-start,
        tiny=count,cases=results),indent=2)+'\n')

if __name__=='__main__':
    main()
