import math
import time
import subprocess
from draws import *

import sys
pairs = [(i,j) for i in range(9) for j in range(i)]
loss_mode = 'loss' in sys.argv
pair_mode = 'pairs' in sys.argv
start = time.process_time()
books,counts,replay = sources()
cases = generate(books,'development',False)
data = []
for lang in ['EN','FI']:
    data.append(str(len(counts[lang])))
    data.extend(' '.join(map(str,row)) for row in counts[lang])
for case in cases:
    data.append(' '.join(map(str,sum(case['plain'],[]))))
run = subprocess.run([str(BULK/'census') ]+(['pairs'] if pair_mode else []),input='\n'.join(data)+'\n',text=True,
                     capture_output=True,check=True)
records = {}
for line in run.stdout.splitlines():
    k,a,n,*cells = line.split()
    assert len(cells)==(144 if pair_mode else 40)
    records[int(k),int(a)] = (int(n),[(int(c),float(gap),int(s),int(r))
        for c,gap,s,r in zip(*[cells[j::4] for j in range(4)])])
assert len(records)==2880
orders = running.ORDERS

def labels(case,a):
    return audit.forward(case['plain'],(orders[a],case['key'][1]))

def structural(a,s,b):
    rows = range(9) if b==9 else [b]
    keep = 0
    for i in rows:
        n = LENGTHS[i]
        p,q = (audit.path(n,orders[o]) for o in (a,s))
        indices = [u for _,u in sorted(zip(q,p))]
        keep += sum(indices[t:t+4]==list(range(indices[t],indices[t]+4)) for t in range(n-4))
    return keep

def high(wire,p,b):
    rows = audit.invert(wire,(orders[p],0))
    assert audit.forward(rows,(orders[p],0))==wire
    if pair_mode:
        rows = [rows[i] for i in pairs[b]]
    elif b<9:
        rows = [rows[b]]
    pts = []
    for size,freq,ctx in replay.values():
        def val(q):
            return math.log((1+freq[q])/(size+ctx[q[:3]]) if max(q)<size else 1e-9)
        tails = [val(bytes(r[i:i+4])) for r in rows for i in range(1,len(r)-3)]
        for h in range(29):
            pts.append(math.fsum(tails+[val(bytes([h]+r[1:4])) for r in rows]))
    return max(pts)

if loss_mode:
    import collections
    prior=read(OUT/('pairs.json' if pair_mode else 'census.json'))
    assert prior['digest']==digest(run.stdout.encode())
    hist=collections.Counter()
    examples={}
    n=0
    worst=0
    for (k,a),(support,groups) in records.items():
        if support!=83:
            continue
        for b,(c,gap,_,_) in enumerate(groups):
            if gap>=-1e-7:
                continue
            n+=1
            wire=labels(cases[k],a)
            assert abs(high(wire,a,b)-high(wire,c,b)-gap)<1e-7
            same=len({(x-y)%6 for x,y in zip(orders[a],orders[c])})==1
            linear=True
            damage=0
            for i in pairs[b] if pair_mode else [b]:
                m=LENGTHS[i]
                p,q=(audit.path(m,orders[o]) for o in (a,c))
                delta=[u-v for v,u in sorted(zip(q,p))]
                d=collections.Counter(delta).most_common(1)[0][0]
                linear &= 0<abs(d)<=5 and set(delta[6:-6])=={d}
                damage=max(damage,sum(x!=d for x in delta))
            worst=max(worst,damage)
            category=f'{same}/{linear}'
            hist[category]+=1
            examples.setdefault(category,[k,a,b,c,gap,damage])
    print(n,hist,examples,worst)
    write(OUT/('pairloss.json' if pair_mode else 'loss.json'),
          dict(losses=n,hist=hist,examples=examples,worst=worst,
               cpu=time.process_time()-start,native=run.stderr))
    sys.exit()

report = []
for k,case in enumerate(cases):
    full = []
    for a in range(720):
        assert len(set(sum(labels(case,a),[])))==records[k,a][0]
        if records[k,a][0]==83:
            full.append(a)
    results = []
    for b in range(36 if pair_mode else 10):
        z = [records[k,a][1][b] for a in range(720)]
        if pair_mode:
            u = max(full,key=lambda i:z[i][3])
            assert sum(structural(u,z[u][2],i) for i in pairs[b])==z[u][3]
        else:
            assert all(structural(a,r[2],b)==r[3] for a,r in enumerate(z))
        a = min(full,key=lambda i:z[i][1])
        c,gap,s,r = z[a]
        wire = labels(case,a)
        checked = high(wire,a,b)-high(wire,c,b)
        assert abs(checked-gap)<1e-7
        win = lambda i:z[i][1]>1e-7
        results.append(dict(all_wins=sum(map(win,range(720))),wins=sum(map(win,full)),
                            worst=[a,c,checked],near=sum(abs(z[i][1])<=1e-7 for i in full),
                            max_links=max(v[3] for v in z)))
    entry = dict(full=len(full),results=results)
    report.append(entry)
    print(k,len(full),[v['wins'] for v in results],results[-1],flush=True)
shifts = {}
if pair_mode:
    for n in LENGTHS:
        left = set()
        paths = {tuple(audit.path(n,o)):i for i,o in enumerate(orders)}
        for a,p in enumerate(orders):
            flat = tuple(i+1 for col in p for i in range(col,n-1,6))
            assert paths[flat]==a
            candidate = tuple((x-2)%(n-1)+1 for x in flat)
            if candidate in paths:
                left.add((a,paths[candidate]))
        expected = {(a,orders.index(tuple((x-1)%6 for x in p)))
                    for a,p in enumerate(orders) if p.index(0)==p.index((n-1)%6)+1}
        assert left==expected and len(left)==120
        shifts[n]=left | {(c,a) for a,c in left}
    assert all(len(shifts[i]&shifts[j])==(240 if (i-j)%6==0 else 0)
               for i in LENGTHS for j in LENGTHS)
write(OUT/('pairs.json' if pair_mode else 'census.json'),dict(data=report,cpu=time.process_time()-start,native=run.stderr,
                             digest=digest(run.stdout.encode())))
