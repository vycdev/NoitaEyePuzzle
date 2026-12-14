"""Small independent replay of the unrestricted W740 decision. Python 3.9+, repo root."""
import csv
import json
from collections import Counter
from pathlib import Path
from time import process_time

start = process_time()
p = 2147483647
s = 234899046
root = Path('results/work')
w = root/'W718'
out = root/'W740'
names = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
wire = [[] for _ in names]
with open('data/derived/trigrams.csv') as fp:
    for r in csv.DictReader(fp):
        path = wire[names.index(r['message'])]
        assert len(path)==int(r['index'])
        path.append(int(r['digits_base5'],5))

# Rebuild each deck by swap-pop, and rank by physical deletion.
inputs = {}
pool = list(range(83))
tail = []
for k in range(1,83):
    j = (2*(83-k)*(s*pow(16807,k,p)%p)+p)//(2*p)
    tail.insert(0,pool[j])
    pool[j] = pool[-1]
    pool.pop()
    if k not in (9,82):
        continue
    deck = pool+tail
    assert deck[74:]==[msg[0] for msg in wire]
    for c in (1,3):
        streams = []
        for msg in wire:
            hold = deck[0] if c==1 else 5
            values = []
            for v in msg[c:]:
                scratch = deck.copy()
                scratch.remove(hold)
                values.append(scratch.index(v))
                hold=v
            streams.append(values)
        inputs[('D9' if k==9 else 'D')+'/c'+str(c)] = (c,list(zip(*streams)))

# Project compact, spread, compact, spread to short circular intervals.
codes = [(82,1,27),(82,55,27),(82,1,30),(41,15,15)]
labels = ['EN','ENspread','FI','FIspread','R4','R13','both']
hist = {f+'/'+mode:{k:Counter() for k in labels} for f in inputs for mode in 'yz'}
free = json.loads((w/'simple.json').read_text())['records'][-1]['backwards']
cases = json.loads((w/'precision.json').read_text())['rows']
assert len(cases)==167
for case in cases:
    d,a,b = case['grid']
    h = case['hold']
    x = case['seed']
    table = []
    calls = 0
    for i in reversed(range(82)):
        hold = free[i]['hold'] if h==['free'] else (h[0]+i*h[1])%83
        unused = [v for v in range(83) if v!=hold]
        slots = {v:j for j,v in enumerate(unused)}
        order = []
        while len(unused)>1:
            x=(16807*x)%p
            calls+=1
            r=(82*x*d+a*x+b*p)//(d*p)
            if r in unused:
                unused.remove(r)
                order.append(slots[r])
        table.append(bytes(order+[slots[unused[0]]]))
    assert x==s and calls==case['draws']
    inv = [bytes(row.index(v) for v in range(82)) for row in table]
    for q in (inv, inv[::-1], table, table[::-1]):
        for key,(c,path) in inputs.items():
            assert len(path)+c==99
            for mode in 'yz':
                dist = hist[key+'/'+mode]
                # The shortest panel runs through c98. Require a
                # contradiction by then or stop without certifying.
                for init in range(82):
                    rows = [init]*9
                    pending = set(range(4))
                    miss = ['pass']*2
                    for t,col in enumerate(path,c):
                        z = [q[r][y] for r,y in zip(rows,col)]
                        for i,(lo,hi) in enumerate(((29,32),(37,49))):
                            if lo<=t<=hi and miss[i]=='pass' and z[0]!=z[1]:
                                miss[i]=str(t)
                        for j in tuple(pending):
                            m,u,width = codes[j]
                            projected = sorted(set((v*u)%m for v in z))
                            gaps = [b-a for a,b in zip(projected,projected[1:]+[m+projected[0]])]
                            if max(gaps)<=m-width:
                                dist[labels[j]][str(t)]+=1
                                pending.remove(j)
                        if not pending and t>=49:
                            break
                        rows = col if mode=='y' else z
                    assert not pending
                    dist['R4'][miss[0]]+=1
                    dist['R13'][miss[1]]+=1
                    dist['both'][min(miss)]+=1
    assert process_time()-start<1500

original = json.loads((out/'decision.json').read_text())['first_failure_c']
for key,cell in hist.items():
    for label,counts in cell.items():
        assert counts==original[key][label],(key,label,counts)
summary = dict(matched_histograms=len(hist)*len(labels),cpu=round(process_time()-start,4))
print(summary)
(out/'replay.json').write_text(json.dumps(summary)+'\n')
