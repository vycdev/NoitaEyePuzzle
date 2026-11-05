"""Natural public-prose windows with explicit opening forks and copied spans."""
from m82_1061_deck import *
COPIES=[(i,[54,57,60][i],j,[54,57,60][j],34) for i,j in itertools.combinations(range(3),2)]
COPIES += [(i,50+2*(i-3),j,50+2*(j-3),34) for i,j in itertools.combinations(range(3,9),2)]
def target_lcp(i,j):
    if i in [0,1,2] and j in [0,1,2]:return 24
    if i in [6,7,8] and j in [6,7,8]:return 20
    if i in [4,6,7,8] and j in [4,6,7,8]:return 9
    if i>=3 and j>=3:return 5
    return 2
def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
def pattern(x):
    seen={};return [seen.setdefault(a,len(seen)) for a in x]
def plant(book,seed):
    corpus=(G/f'books/A27_{book}.txt').read_text();rng=random.Random(seed)
    off=[sum(L[:i]) for i in range(9)];parent=list(range(sum(L)))
    def root(a):
        while parent[a]!=a:parent[a]=parent[parent[a]];a=parent[a]
        return a
    def union(a,b):parent[root(b)]=root(a)
    forks=[];boundary=set()
    for i,j in itertools.combinations(range(9),2):
        f=target_lcp(i,j)
        for t in range(f):union(off[i]+t,off[j]+t)
        forks.append((off[i]+f,off[j]+f));boundary.update([off[i]+f,off[j]+f])
    for i,s,j,t,n in COPIES:
        for d in range(n):union(off[i]+s+d,off[j]+t+d)
    occ=collections.defaultdict(list)
    for j,n in enumerate(L):
        for p in range(n):occ[root(off[j]+p)].append((j,p))
    unequal=collections.defaultdict(set)
    for a,b in forks:
        a,b=root(a),root(b);assert a!=b;unequal[a].add(b);unequal[b].add(a)
    values={};windows=[];draws=0
    for j,n in enumerate(L):
        p=0
        while p<n:
            r=root(off[j]+p)
            if r in values:p+=1;continue
            seq=[r];locations=occ[r]
            while p+len(seq)<n:
                d=len(seq);nr=root(off[j]+p+d)
                if nr in values or nr in seq:break
                if occ[nr]!=[(b,s+d) for b,s in locations]:break
                if any(off[b]+s+d in boundary for b,s in locations):break
                seq.append(nr)
            for attempt in range(10000):
                start=rng.randrange(len(corpus)-len(seq)+1);chars=corpus[start:start+len(seq)];draws+=1
                local=dict(zip(seq,map(ALPH.index,chars)));combined=values|local
                if all(combined[r]!=combined[q] for r in seq for q in unequal[r] if q in combined):break
            else:raise RuntimeError('NATURAL_FORK_WINDOW_CONSTRUCTION_CAP')
            values.update(local)
            for b,s in locations:windows.append(dict(body=b,start=s,length=len(seq),offset=start,book=book))
            p+=len(seq)
    text=[[values[root(off[j]+p)] for p in range(n)] for j,n in enumerate(L)]
    assert all(text[w['body']][w['start']:w['start']+w['length']]==list(map(ALPH.index,corpus[w['offset']:w['offset']+w['length']])) for w in windows)
    assert all(lcp(text[i],text[j])==target_lcp(i,j) for i,j in itertools.combinations(range(9),2))
    return text,dict(book=book,seed=seed,windows=windows,draws=draws,
       law='Unedited normalized public prose windows, concatenated at disclosed seams to impose36 exact opening forks and18 shifted34-character copies. No Eye49-cell mask conditioning, language score, key/source redraw or claim of nine continuous documents.')
def facts(cipher):
    flat=sum(cipher,[]);ct=collections.Counter(flat);n=len(flat)
    return dict(lengths=list(map(len,cipher)),labels=len(ct),doubles=sum(a==b for row in cipher for a,b in zip(row,row[1:])),
        copies=sum(pattern(cipher[i][s:s+k])==pattern(cipher[j][t:t+k]) for i,s,j,t,k in COPIES),
        forks=sum(lcp(cipher[i],cipher[j])==target_lcp(i,j) for i,j in itertools.combinations(range(9),2)),
        pearson=sum((ct[i]-n/83)**2/(n/83) for i in range(83)),max_count=max(ct.values()),
        mask49=[a==b for a,b in zip(cipher[0][:49],cipher[1][:49])])
