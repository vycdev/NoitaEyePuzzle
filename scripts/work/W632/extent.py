"""Verify C via sets of machine states without key selection or plaintext storage."""
from pathlib import Path
import sys
import time
sys.path.insert(0,str(Path(__file__).parent.resolve()))
import ticket
from physical import rebuild

g,_,_ = ticket.check()
start = time.process_time()
wire,_,_ = rebuild()
assert g.digest(g.dumps(wire))==g.read(ticket.OUT/'start.json')['wire']
receipt = g.read(ticket.OUT/'windows.json')
import local632
local632.g = g
from local632 import pack, transitions, scan

def edges(n):
    from math import gcd
    units = [m for m in range(82) if gcd(m,82)==1]
    trans = [{} for _ in range(82)]
    for p in range(n):
        for k in range(64):
            m = units[((k//8+1)*p+k%8)%40]
            for x in range(n):
                trans[m*x%82][64*p+k] = 64*x+k
    return trans


def verify(w,n,d,maps,ref):
    points = sorted(d['cover'])
    gap = max(j-i-1 for i,j in zip([-1]+points,points+[len(w)]))
    assert gap<=17
    longest = 0
    count = 0
    survivors = 0
    for i in range(len(w)-1):
        pool = set(range(64*n if i else 64))
        for j in range(i+1,min(i+17,len(w))):
            rank = sum(1 for x in range(w[j]) if x!=w[j-1])
            e = maps[(rank+65*j)%82]
            pool = {e[s] for s in pool.intersection(e)}
            assert (not pool)==((i,j) in ref)
            if pool:
                longest = max(longest,j-max(1,i)+1)
                survivors += int(j-i==16)
            count += 1
    assert len(ref)==d['obstructions'] and pack(ref)==dict(d,packed=list(map(tuple,d['packed'])))
    return dict(count=count,max_gap=gap,open16=survivors,upper=longest if not survivors else None)

results = {}
for n in (29,30):
    maps = edges(n)
    trans = transitions(n)
    rows = [verify(w,n,d,maps,scan(w,n,trans)) for w,d in zip(wire,receipt['rows'][str(n)])]
    results[n] = rows
    print(n,rows,flush=True)
g.write(ticket.OUT/'extent.json',dict(utc=g.utc(),rows=results,cpu=time.process_time()-start))
