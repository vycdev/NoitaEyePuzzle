"""Literal finite contract. No random generation or candidate search."""
from itertools import product

def domain():
    return [list(a) for n in range(6) for a in product(range(3),repeat=n)
            if all(a[p]!=a[p-1] for p in range(1,n))]

def native(k):
    copies={24:0,25:1,26:2,54:30,84:60,85:61,86:62}; a=[]; fresh=0
    for p in range(88):
        if p in copies: a.append(a[copies[p]])
        else: a.append(fresh); fresh+=1
    b=[(x+41)%83 for x in a]; c=b.copy(); c[54],c[k]=c[k],c[54]
    return [a,b],[a,c]

def repeat(n,classes,literal_classes=()):
    a=[p%classes for p in range(n)]
    return [a,[x if x in literal_classes else x+100 for x in a]]

def hand():
    return [
      dict(id='empty',bodies=[[],[]],L=3,R=1),
      dict(id='one_empty',bodies=[[],[0,1,0]],L=3,R=1),
      dict(id='terminal_cut',bodies=[[0,1],[0,1]],L=1,R=0),
      dict(id='forward',bodies=[[0,1,0],[3,4,5]],L=1,R=0),
      dict(id='inverse',bodies=[[0,1,2],[3,4,3]],L=1,R=0),
      dict(id='bijection',bodies=[[0,1,0],[3,4,3]],L=3,R=1),
      dict(id='no_repeat',bodies=[[0,1,2],[3,4,5]],L=3,R=1),
      dict(id='redundant',bodies=[[0,1,0,2,0],[3,4,5,6,7]],L=1,R=0),
      dict(id='pair_count',bodies=[[0,1,0,1,0],[3,4,3,4,3]],L=5,R=4),
      dict(id='predecessor_outside',bodies=[[0,1,0,2],[3,4,5,6]],L=3,R=1),
      dict(id='length23',bodies=repeat(23,20),L=24,R=3),
      dict(id='length24',bodies=repeat(24,21),L=24,R=3),
      dict(id='richness2',bodies=repeat(24,22),L=24,R=3),
      dict(id='richness3',bodies=repeat(24,21),L=24,R=3),
      dict(id='literal6',bodies=repeat(24,21,range(3,9)),L=24,R=3),
      dict(id='literal7',bodies=repeat(24,21,range(3,10)),L=24,R=3),
      dict(id='prefix_trim',bodies=[[0,1,2,0,1,2],[0,1,3,0,1,3]],L=1,R=0),
      dict(id='filter_order',bodies=[[0,1,0,1,2,3],[10,11,10,11,2,3]],L=3,R=1),
      dict(id='touching_general',bodies=[[0,1],[2,2]],L=1,R=0),
      dict(id='three_prefix',bodies=[[0,1,2],[0,1,3],[0,1,3]],L=1,R=0),
      dict(id='renaming',bodies=[[10,20,10],[30,40,30]],L=3,R=1),
    ]

def cases():
    strings=domain()
    for i,a in enumerate(strings):
        for j,b in enumerate(strings): yield f'tiny_{i:02}_{j:02}',[a,b],3,1
    for k in range(55,60):
        for side,b in zip(('before','after'),native(k)): yield f'native_{k}_{side}',b,24,3
