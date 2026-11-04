import sys;sys.dont_write_bytecode=True
"""Fresh verbatim-window plants, independent implementation of the declared source law."""
from cl1031_common import *
GEN=G
import random,itertools,collections
LENGTHS=[98,102,117,101,136,123,118,119,113]
SHAPE=[24,24,24,5,9,5,20,20,20]
COPIES=[(0,28,1,31,34),(0,28,2,34,34),(1,31,2,34,34),
 (0,64,1,67,34),(0,64,2,70,34),(1,67,2,70,34),
 (3,28,4,31,34),(3,28,5,34,34),(3,28,6,37,34),(3,28,7,40,34),
 (4,31,5,34,34),(4,31,6,37,34),(4,31,7,40,34),
 (5,34,6,37,34),(5,34,7,40,34),(6,37,7,40,34),
 (5,78,8,39,34),(3,65,8,73,34)]

def target_lcp(i,j):
    if i in [0,1,2] and j in [0,1,2]:return 24
    if i in [6,7,8] and j in [6,7,8]:return 20
    if i in [4,6,7,8] and j in [4,6,7,8]:return 9
    if i>=3 and j>=3:return 5
    return 2
def lcp(a,b):
    for i,(x,y) in enumerate(zip(a,b)):
        if x!=y:return i
    return min(len(a),len(b))

def plant_text(book,a,seed):
    corpus=(GEN/f'books/A{a}_{book}.txt').read_text();alphabet='abcdefghijklmnopqrstuvwxyz'+('äöå' if a==30 else '')+' '
    rng=random.Random(seed);off=[sum(LENGTHS[:i]) for i in range(9)];total=sum(LENGTHS)
    parent=list(range(total))
    def root(i):
        while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
        return i
    def union(i,j):parent[root(j)]=root(i)
    forks=[];boundary=set()
    for i,j in itertools.combinations(range(9),2):
        n=target_lcp(i,j)
        for k in range(n):union(off[i]+k,off[j]+k)
        forks.append((off[i]+n,off[j]+n));boundary.update([off[i]+n,off[j]+n,off[i]+n+1,off[j]+n+1])
    for i,s,j,t,n in COPIES:
        for k in range(n):union(off[i]+s+k,off[j]+t+k)
    occ=collections.defaultdict(list)
    for j,n in enumerate(LENGTHS):
        for p in range(n):occ[root(off[j]+p)].append((j,p))
    unequal=collections.defaultdict(set)
    for i,j in forks:
        ri,rj=root(i),root(j);assert ri!=rj;unequal[ri].add(rj);unequal[rj].add(ri)
    values={};windows=[];draws=0
    for j,n in enumerate(LENGTHS):
        p=0
        while p<n:
            r=root(off[j]+p)
            if r in values:p+=1;continue
            seq=[r];locations=occ[r]
            while p+len(seq)<n:
                delta=len(seq);nr=root(off[j]+p+delta)
                if nr in values or nr in seq:break
                if occ[nr]!=[(b,s+delta) for b,s in locations]:break
                if any(off[b]+s+delta in boundary for b,s in locations):break
                seq.append(nr)
            for attempt in range(100000):
                start=rng.randrange(len(corpus)-len(seq)+1);chars=corpus[start:start+len(seq)];draws+=1
                local=dict(zip(seq,[alphabet.index(c) for c in chars]));combined=values|local
                if all(combined[r]!=combined[q] for r in seq for q in unequal[r] if q in combined):break
            else:raise RuntimeError('source fork resampling exhausted')
            values.update(local)
            for b,s in locations:windows.append({'body':b,'start':s,'length':len(seq),'offset':start,'book':book})
            p+=len(seq)
    text=[[values[root(off[j]+p)] for p in range(n)] for j,n in enumerate(LENGTHS)]
    assert all(lcp(text[i],text[j])==target_lcp(i,j) for i,j in itertools.combinations(range(9),2))
    assert all(text[i][s:s+n]==text[j][t:t+n] for i,s,j,t,n in COPIES)
    assert all(text[w['body']][w['start']:w['start']+w['length']]==[alphabet.index(c) for c in corpus[w['offset']:w['offset']+w['length']]] for w in windows)
    return text,{'book':book,'A':a,'seed':seed,'windows':windows,'window_draws':draws,'opening_forks':36,'copied_passages':18,'seams':'verbatim windows over equality chains, fork collisions resampled; not continuous documents'}
