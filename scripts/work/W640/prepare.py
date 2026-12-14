"""Necessary masks when a starting grid is already changed. Clocks encoded as 6*i+j-30."""
from collections import Counter
from itertools import combinations,product
from time import process_time as cpu
from unittest.mock import patch
import trial,maps,rivals
from inputs import out,save
from screen640 import data
from solve import timed,menu
from joint import prefixes
from verify_joint import tables
from continuations import canonical

def signatures(p,m):
    _,worlds,reads=prefixes(p,m)
    out=[]
    for s,orig in worlds:
        deck={x:g for g,x in orig.items()}
        out.append(canonical([deck.get(d[s[t]],83+d[s[t]]) for c,t,d in reads if t in s]))
    return out

def reverse(p,m):
    worlds,reads,_=tables(p,m)
    return [canonical([d.get(row[s[t]],83+row[s[t]]) for t,row in reads if t in s]) for s,d in worlds]

def conflicts(a,b,old,edit):
    hit=set()
    for i,(x,y) in enumerate(zip(a,b)):
        if x!=y and min(x,y)<83: hit.add(old[i])
    if len(hit)>3 or hit-edit: return []
    edges=[]
    for i,j in combinations(range(len(a)),2):
        if (a[i]==a[j])!=(b[i]==b[j]):
            edges.append({old[i],old[j]})
    masks={frozenset(hit)}
    for e in edges:
        nxt=set()
        for mask in masks:
            if mask&e: nxt.add(mask)
            elif len(mask)<3:
                for x in e&edit: nxt.add(mask|{x})
        masks=nxt
    return [x for x in masks if not any(y<x for y in masks)]

def independent(a,b,old,edit):
    # Repeatedly align the retained positions, branching only on a failing implication.
    def dfs(lost):
        x={}
        y={}
        for c,i,j in zip(old,a,b):
            if c in lost: continue
            if min(i,j)<83:
                if i==j: continue
                need={c}
            elif i in x and x[i][0]!=j: need={c,x[i][1]}
            elif j in y and y[j][0]!=i: need={c,y[j][1]}
            else:
                x[i]=j,c
                y[j]=i,c
                continue
            if len(lost)<3:
                for z in need&edit: yield from dfs(lost|{z})
            break
        else: yield frozenset(lost)
    masks=set(dfs(set()))
    return {x for x in masks if not any(y<x for y in masks)}

def main():
    start=cpu()
    rows={}
    for i,(p,r) in enumerate(data(),1):
        if len(r['offers'])==1: continue
        top=set(t for row in p['crib'] for t in row[:30])
        old=[6*a+b-30 for a,row in enumerate(p['crib']) for b,t in enumerate(row) if b>=30 and t in top]
        edit={6*a+b-30 for a,b in menu(p,27,30)}
        sig=[]
        for m in r['offers']:
            f=timed(signatures,p,m)[0]
            assert sorted(f)==sorted(timed(reverse,p,m)[0])
            sig.append(f)
        groups=[]
        for j,k in combinations(range(len(sig)),2):
            sets=set()
            for a,b in product(sig[j],sig[k]):
                masks=conflicts(a,b,old,edit)
                assert set(masks)==independent(a,b,old,edit)
                sets.update(masks)
            if sets: groups.append([j+1,k+1,sorted(sorted(x) for x in sets)])
        rows[i]=groups
        print(i,Counter(len(x) for j,k,ms in groups for x in ms),cpu()-start,flush=True)
    save('prepare.json',dict(cpu=cpu()-start,rows=rows))
if __name__=='__main__':
    with patch.object(maps,'components',rivals.faster()): main()
