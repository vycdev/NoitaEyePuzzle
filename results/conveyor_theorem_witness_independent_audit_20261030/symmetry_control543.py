#!/usr/bin/env python3
from itertools import permutations
from collections import Counter
import json
from controls543 import inv,comp

def pat(a,b,r):
    d=comp(inv(a),b); x=r[0]; v=0
    for t in range(8):
        if d[x]==x:v|=1<<t
        x=a[x]
    return v

def ok(a,r): return all(a[x] not in r for x in r)
def main():
    n=4; ps=list(permutations(range(n))); literal=Counter()
    for r in permutations(range(n),2):
        for a in ps:
            if not ok(a,r):continue
            for b in ps:
                if ok(b,r):literal[pat(a,b,r)]+=1
    r=(0,1); valid=[p for p in ps if ok(p,r)]; group=[p for p in ps if p[:2]==r]; seen=set(); reduced=Counter(); orbits=[]
    for a in valid:
        if a in seen:continue
        orb={comp(comp(g,a),inv(g)) for g in group}; seen.update(orb);orbits.append(len(orb))
        for b in valid:reduced[pat(a,b,r)]+=len(orb)*n*(n-1)
    assert reduced==literal and len(seen)==len(valid)
    print(json.dumps({'N':n,'labelled_total':sum(literal.values()),'valid_permutation_count':len(valid),'orbit_sizes':orbits,'patterns':dict(sorted(literal.items())),'equal':True},indent=2))
if __name__=='__main__':main()
