"""Independent certificates using endpoint subpatterns and projected letters."""
import csv, json, time
from itertools import combinations
from functools import lru_cache
from screen import OUT, save, eye
from bounds import subsets

start = time.monotonic()
with open('data/derived/trigrams.csv') as f:
    g = bytes(int(x[4],5) for x in list(csv.reader(f))[1:]
              if x[0]=='east1' and 40<=int(x[1])<77)
assert g==eye()
end = list(range(9))+list(range(28,37))
double = [0,2,4,5,7,8]
for i in double:
    a,b = g[i],g[i+28]
    # The projection onto two members of one fixed cycle must alternate.
    p = [x for x in g if x in (a,b)]
    assert a!=b and any(x==y for x,y in zip(p,p[1:]))
obs = json.loads((OUT/'screen.json').read_text())
ref = json.load(open('results/work/W495/words.json'))['rows']
assert len(ref)==len(obs['null'])==999
for own,w495 in zip(obs['null'],ref):
    assert own[5:]==[w495[i][j] for i in [0,2] for j in [1,5]]


def test(k,n,limit):
    # One bit per mandatory source class, one bit per endpoint in masks.
    classes = [i-28 if i>=28 and (i-28 in double or n==9) else i for i in end]
    bit = [1<<sorted(set(classes)).index(x) for x in classes]
    full = (1<<len(set(classes)))-1
    same = [(i,j) for i,j in combinations(range(18),2) if g[end[i]]==g[end[j]]]
    assert len(same)==8
    costs = {}
    blocks = [[] for _ in range(full.bit_length())]
    for s in range(1,full+1):
        chosen = [i for i in range(18) if bit[i]&s]
        split = [(1<<i)|(1<<j) for i,j in same if bool(s&bit[i])!=bool(s&bit[j])]
        for b in range(k):
            # Realize dummies at the word boundary to rotate each cyclic queue.
            tape = [i for i in chosen if i<9]+[-1]*b+[i for i in chosen if i>=9]
            pred = set()
            cross = 0
            for j in range(k):
                for x,y in combinations(tape[j::k],2):
                    if x>=0 and y>=0:
                        pred.add((x,y))
                    elif max(x,y)>=0:
                        cross += 1
            delta = cross+len(pred)-2*len(pred.intersection(same))
            costs[s] = min(costs.get(s,100),delta)
            bad = split+[(1<<i)|(1<<j) for i,j in combinations(chosen,2)
                         if ((i,j) in same)!=((i,j) in pred)]
            if len(bad)<=limit*17:
                blocks[(s&-s).bit_length()-1].append((s,bad))

    @lru_cache(None)
    def score(rem):
        return min(costs[s]+score(rem^s) for s in subsets(rem)) if rem else 0
    pair = 8+score(full)
    assert pair=={2:6,3:7}[k]
    for row in blocks:
        row.sort(key=lambda t:len(t[1]))
    checked = 0
    for size in range(limit):
        for d in combinations(range(18),size):
            mask = sum(1<<i for i in d)
            @lru_cache(None)
            def possible(rem):
                if not rem:
                    return True
                idx = (rem&-rem).bit_length()-1
                for s,bad in blocks[idx]:
                    if s&rem==s and all(mask&e for e in bad) and possible(rem^s):
                        return True
                return False
            if possible(full):
                return dict(pair=pair,checked=checked,exception=d)
            checked += 1
    return dict(pair=pair,checked=checked,cell_lower=limit)


out = {}
for k in (2,3):
    for n in (6,9):
        key = f'{k}-{n}'
        out[key] = test(k,n,k+1)
        print(key,out[key],flush=True)
save('certify.json',dict(replay=out,seconds=time.monotonic()-start,
                         shuffled_count_checks=3996,impossible_single_ties=double))
