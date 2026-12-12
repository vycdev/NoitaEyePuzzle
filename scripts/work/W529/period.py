"""Necessary covering condition only. Never return the location of a best translate."""
import itertools
import json
import math
import time
from functools import cache
from test import OUT,ABC,verse,walk
from replay import inputs,inverse
from bounds import SETS

ALPH = {**SETS,73:frozenset(i for i,c in enumerate(ABC) if not c.isdigit())}
assert len(ALPH[73])==73

@cache
def intervals(q):
    spans = []
    for _,g in itertools.groupby(enumerate(sorted(ALPH[q])),lambda p:p[1]-p[0]):
        v = [x for i,x in g]
        spans.append((v[0],v[-1]+1))
    return spans

def deficit(block,q):
    # All cyclic translates via a circular range update per ciphertext occurrence.
    diff = [0]*167
    for x in block:
        for lo,hi in intervals(q):
            diff[x+84-hi] += 1
            diff[x+84-lo] -= 1
    counts = list(itertools.accumulate(diff))
    loss = len(block)-max(a+b for a,b in zip(counts[:83],counts[83:166]))
    # Independent sliding interval sums on the doubled value histogram.
    hist = [0]*83
    for x in block:
        hist[x] += 1
    pref = list(itertools.accumulate(hist*2,initial=0))
    alt = max(sum(pref[i+b]-pref[i+a] for a,b in intervals(q)) for i in range(83))
    assert loss==len(block)-alt
    return loss

def clock(n,d,m,mode):
    cycle = n//math.gcd(n,d)
    times = list(range(n)) if mode=='wire' else inverse(n,d)
    return [(t%cycle if mode=='orbit' else t)%m for t in times]

def group(rows,d,m,mode):
    all_blocks = []
    for row in rows:
        n = len(row)
        blocks = [[] for _ in range(m)]
        residues = clock(n,d,m,mode)
        for j,t in enumerate(walk(n,d)):
            if mode=='wire':
                r = t
            elif mode=='orbit':
                r = j%(n//math.gcd(d,n))
            else:
                r = j
            assert residues[t]==r%m
            blocks[r%m].append(row[t])
        all_blocks.append(blocks)
    return all_blocks

def verify(rows,d,m,mode):
    for lang in ['EN','FI']:
        text = verse(lang)
        wires = []
        u = 0
        for row in rows:
            n = len(row)
            wire = [None]*n
            for t,j in enumerate(walk(n,d)):
                r = j if mode=='wire' else (t%(n//math.gcd(n,d)) if mode=='orbit' else t)
                wire[j] = (ABC.index(text[u+t])+11+37*(r%m))%83
            u += n
            wires.append(wire)
        for b in zip(*group(wires,d,m,mode)):
            for q in ALPH:
                assert deficit(sum(b,[]),q)==0

def main():
    start = time.perf_counter()
    rows,_ = inputs()
    for q in ALPH:
        base = list(ALPH[q])
        assert deficit(base,q)==0
        assert deficit(base+[next(i for i in range(83) if i not in base)],q)==1
    out = {}
    for d,m in [(20,22),(-20,22),(22,20),(-22,20)]:
        for mode in ['sequential','orbit','wire']:
            if mode=='wire' and d<0:
                continue
            verify(rows,d,m,mode)
            blocks = group(rows,d,m,mode)
            data = {}
            for q in ALPH:
                def losses(indices):
                    ans = []
                    for r in range(m):
                        group_r = [x for i in indices for x in blocks[i][r]]
                        loss = deficit(group_r,q)
                        if len(indices)==9:
                            assert loss==min(sum((x-j)%83 not in ALPH[q] for x in group_r)
                                             for j in range(83))
                        ans.append(loss)
                    return ans
                all_loss = losses(range(9))
                triples = [sum(losses(ids)) for ids in itertools.combinations(range(9),3)]
                solo = [sum(losses([i])) for i in range(9)]
                data[q] = dict(all=sum(all_loss),residues=all_loss,solo=solo,
                               triple=min(triples),zero_triples=triples.count(0))
            out[f'{d}/{mode}'] = data
            print(d,mode,[(info['all'],info['triple'],info['zero_triples'],min(info['solo']))
                          for info in data.values()],flush=True)
    out['seconds'] = time.perf_counter()-start
    print(out['seconds'])
    (OUT/'period.json').write_text(json.dumps(out,indent=1)+'\n')

if __name__=='__main__':
    main()
