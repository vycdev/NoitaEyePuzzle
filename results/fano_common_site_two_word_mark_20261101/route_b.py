"""New B: Fano incidence transport and card-to-site ownership."""
I=(1,2,4); S=(2,4,3); G=(S,(2,6,3))
def vec(m,x):return sum((sum(((m[c]>>r)&1)*((x>>c)&1) for c in range(3))%2)<<r for r in range(3))
def mul(m,n):return tuple(vec(m,x) for x in n)
def rank(m):return (0 if len({vec(m,x) for x in range(8)})==1 else (1 if len({vec(m,x) for x in range(8)})==2 else (2 if len({vec(m,x) for x in range(8)})==4 else 3)))
def code(m):return m[0]+8*m[1]+64*m[2]
def matrix(n):return (n%8,n//8%8,n//64)
def plane_set(y):return frozenset(x for x in range(1,8) if (x&y).bit_count()%2==0)
def action(m,rep,rate):
    points={x:vec(m,x) for x in range(1,8)}
    if rep=='point':first=[points[x]-1 for x in range(1,8)]
    else:
        ownership={plane_set(y):y for y in range(1,8)}
        first=[ownership[frozenset(points[x] for x in plane_set(y))]-1 for y in range(1,8)]
    return first+[7+(j+rate)%76 for j in range(76)]
def physical(word,A,rep,name,mode):
    naming=[q if name=='id' else (q**3+7)%83 for q in range(83)]
    positions=list(range(83));law=list(range(83));decoder=list(range(83));events=[];replay=[];out=[];bad=False
    readers=[0]+list(range(7,7+2*(A-1),2))
    maps=[action(g,'point' if mode=='M1' and rep=='plane' else rep,2 if mode=='M2' else 1) for g in G]
    norms=[action(g,rep,1) for g in G]
    backs=[[p.index(q) for q in range(83)] for p in maps]
    normbacks=[[p.index(q) for q in range(83)] for p in norms]
    for char in word:
        a=int(char);card=positions.index(readers[a]);label=naming[card]
        events.append([a,card,label]);replay.append(naming[law.index(readers[a])])
        if not bad:
            at=decoder[card]
            if at not in readers:bad=True
            else:
                b=readers.index(at);out.append(b)
                decoder=[normbacks[int(b==1)][p] for p in decoder]
        positions=[backs[a][p] for p in positions]
        law=[normbacks[a][p] for p in law]
    final=[naming[positions.index(q)] for q in range(83)]
    return {'events':events,'final':final,'inverse_final':[positions[naming.index(q)] for q in range(83)],
            'decoded':None if bad else out,'replay':replay,
            'source_bad':sum(e[2]!=z for e,z in zip(events,replay)),
            'source_ok':not bad and out==[int(c) for c in word], 'law_deck':positions==law}
