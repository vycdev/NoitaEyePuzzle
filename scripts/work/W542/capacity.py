"""Capacity certificates only. No label-to-rank matching on real data."""
import hashlib
import itertools
import json
import random
import time
from collections import Counter

from grille import KEY, OUT, packet
from placement import PROFILES


def certificates(rows,allowed,mod,key):
    shifts = sorted(set(key))
    counts = {k:[0]*mod for k in shifts}
    for row in rows:
        for i,x in enumerate(row):
            counts[key[i%len(key)]][x] += 1
    # Rank types are specified only by which shifts can never give legal text.
    groups = {}
    for r in range(mod):
        forbidden = tuple(k for k in shifts if (r-k)%mod not in allowed)
        groups[forbidden] = groups.get(forbidden,0) | 1<<r
    freq = sorted(map(sum,zip(*counts.values())))
    support = sum(freq[:bin(groups.get(tuple(shifts),0)).count('1')])
    costs = []
    for group,mask in groups.items():
        if group:
            costs.append((mask,[sum(counts[k][i] for k in group) for i in range(mod)]))
    total = 0
    witnesses = []
    for t in range(1,max(freq)+1):
        # Same union permits the same future extensions, so keep largest demand.
        dp = {0:(0,0)}
        for mask,cost in costs:
            eligible = sum(1<<i for i,x in enumerate(cost) if x<t)
            if eligible==(1<<mod)-1:
                continue
            weight = bin(mask).count('1')
            for prev,(size,used) in list(dp.items()):
                new = prev | eligible
                if size+weight>dp.get(new,(-1,0))[0]:
                    dp[new] = (size+weight,used|mask)
        shortage,chosen = max((size-bin(neighbors).count('1'),used)
                              for neighbors,(size,used) in dp.items())
        if shortage==0:
            break
        total += shortage
        witnesses.append((hex(chosen),shortage))
    assert total>=support
    return support,total,witnesses


def replay(rows,p,entry):
    # Rebuild allowed wire ranks by forward addition and check only the
    # declared rank subsets. No choice of a chart is needed for this proof.
    support,total,wit = entry
    valid = [{(a+k)%83 for a in p} for k in [10,0,11,4,21,0,11,0]]
    count = Counter(x for row in rows for x in row)
    assert support==sum(sorted(count[i] for i in range(83))[:83-len(set.union(*valid))])
    hist = [Counter() for _ in range(83)]
    for row in rows:
        for i,x in enumerate(row):
            hist[x][i%8]+=1
    observed = 0
    for t,(ranks,claim) in enumerate(wit,1):
        group = [r for r in range(83) if int(ranks,16)>>r&1]
        elig = set()
        for bad in {tuple(i for i,v in enumerate(valid) if r not in v) for r in group}:
            for x in range(83):
                if sum(hist[x][i] for i in bad)<t:
                    elig.add(x)
        assert len(group)-len(elig)==claim
        observed += claim
    assert observed==total


def tiny():
    tight = 0
    for case in range(1,85):
        gen = random.Random(int(hashlib.sha256(f'W542|capacity|{case}'.encode()).hexdigest(),16))
        n = 2+case%6
        key = [gen.randrange(n) for _ in range(4)]
        allowed = set(gen.sample(range(n),gen.randrange(1,n)))
        row = [gen.randrange(n) for _ in range(3*n)]
        _,bound,_ = certificates([row],allowed,n,key)
        actual = min(sum((perm[x]-key[i%4])%n not in allowed for i,x in enumerate(row))
                     for perm in itertools.permutations(range(n)))
        assert bound<=actual
        tight += bound==actual
    return tight


def run():
    t = time.perf_counter()
    tight = tiny()
    rows = packet()[2]
    output = {}
    for n in range(1,10):
        items = []
        for subset in itertools.combinations(range(9),n):
            selected = [rows[i] for i in subset]
            entries = [certificates(selected,p,83,KEY) for p in PROFILES]
            for p,entry in zip(PROFILES,entries):
                replay(selected,p,entry)
            output[''.join(map(str,subset))] = entries
            items.append(entries)
        print(n,[(min(v[j][0] for v in items),min(v[j][1] for v in items),
                  max(v[j][1] for v in items),sum(v[j][1]==0 for v in items)) for j in range(2)],flush=True)
    elapsed = time.perf_counter()-t
    print(tight,elapsed)
    (OUT/'capacity.json').write_text(json.dumps(dict(subsets=output,tiny_tight=tight,seconds=elapsed))+'\n')


if __name__=='__main__':
    run()
