"""Strict public block null law, preserving all detected parent spans/borders."""
import collections
import ctypes
import random
import subprocess
from rg1146_admin import ROOT,BULK
from rg1146_model import LENGTHS
from rg1146_source import structure,lcp,pattern


def detector(packet):
    binary=BULK/'rg1146_detect.dylib'
    if not binary.exists():
        subprocess.run(['clang++','-O2','-std=c++17','-dynamiclib',str(ROOT/'scripts/rg1146_detect.cpp'),'-o',str(binary)],check=True)
    library=ctypes.CDLL(str(binary));fn=library.rg1146_detect
    fn.argtypes=[ctypes.POINTER(ctypes.c_int),ctypes.POINTER(ctypes.c_int),ctypes.POINTER(ctypes.c_int),ctypes.c_int]
    flat=sum(packet,[]);array=(ctypes.c_int*len(flat))(*flat);lengths=(ctypes.c_int*9)(*map(len,packet))
    out=(ctypes.c_int*(8192*6))();size=fn(array,lengths,out,8192);assert size>=0
    return [dict(zip(('i','j','s','t','u','v'),out[k*6:k*6+6])) for k in range(size)]


def strict_null(parent,seed):
    tree,_,mask=structure();hits=detector(parent)
    fixed=[set(range(max(f for i,j,f in tree if b in (i,j))+1)) for b in range(9)]
    for b in (0,1):fixed[b].update(range(49))
    for h in hits:
        for b,start,end in [(h['i'],h['s'],h['t']),(h['j'],h['u'],h['v'])]:
            fixed[b].update(range(max(0,start-1),min(len(parent[b]),end+1)))
    runs=[]
    for b,row in enumerate(parent):
        pos=0
        while pos<len(row):
            if pos in fixed[b]:pos+=1;continue
            end=pos+1
            while end<len(row) and end not in fixed[b]:end+=1
            if end-pos>=5:runs.append((b,pos,end))
            pos=end
    rng=random.Random(seed);oldpattern=pattern(sum(parent,[]))
    for attempt in range(10000):
        child=[list(row) for row in parent]
        for b,start,end in runs:
            blocks=[parent[b][pos:min(pos+4,end)] for pos in range(start,end,4)]
            rng.shuffle(blocks);child[b][start:end]=sum(blocks,[])
        if any(a==b for row in child for a,b in zip(row,row[1:])):continue
        if pattern(sum(child,[]))==oldpattern:continue
        changes=sum(a!=b for a,b in zip(sum(parent,[]),sum(child,[])))
        if changes<30:continue
        checks=dict(lengths=tuple(map(len,child))==LENGTHS,
                    histograms=all(collections.Counter(a)==collections.Counter(b) for a,b in zip(parent,child)),
                    forks=all(lcp(child[i],child[j])==f for i,j,f in tree),
                    mask49=[a==b for a,b in zip(child[0][:49],child[1][:49])]==mask,
                    no_doubles=not any(a==b for row in child for a,b in zip(row,row[1:])),
                    fixed=all(child[b][t]==parent[b][t] for b in range(9) for t in fixed[b]),
                    spans=all(pattern(child[h['i']][h['s']:h['t']])==pattern(child[h['j']][h['u']:h['v']]) for h in hits),
                    different_equality=pattern(sum(child,[]))!=oldpattern)
        assert all(checks.values()),checks
        return child,dict(seed=seed,attempt=attempt,changes=changes,checks=checks,runs=runs,
                          fixed_positions=[sorted(v) for v in fixed],detected_spans=hits,
                          first_change=next(i+1 for i,(a,b) in enumerate(zip(sum(parent,[]),sum(child,[]))) if a!=b),
                          law='1084 strict law: all parent detected spans/borders and first49E1/W1 locked; exact forks,histograms,no doubles; four-cell blocks in unlocked runs; >=30 changes and changed global equality; 10000 deterministic attempts; no solver conditioning.')
    raise RuntimeError('FROZEN_STRICT_NULL_10000_ATTEMPTS_EXHAUSTED')
