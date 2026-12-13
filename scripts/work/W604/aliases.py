import subprocess,json,random
from itertools import combinations
from common import eyes,TMP,OUT,seed
from parse import grammar,stack

def decode(v):
    out=[]
    while v:
        out.append((v&127)-1)
        v>>=7
    return tuple(reversed(out))

def solve(rows,n,k):
    packet=' '.join(str(x) for r in [[n,k]]+[[len(r),*r] for r in rows] for x in r)
    def run(mode):
        lines=subprocess.check_output([TMP/'aliases',mode],input=packet,text=True).splitlines()
        pairs=sorted(tuple(map(decode,map(int,l.split()))) for l in lines[:-1])
        size,equal,digest,ok=map(int,lines[-1].split())
        assert len(set(pairs))==len(pairs)==ok
        return dict(subsets=size,equal_unordered=equal,signature=digest,valid_types=pairs)
    ans=run('forward')
    assert ans==run('rev')
    pairs=ans['valid_types']
    def parse(p,q=((),())):
        roles={x:i for i,g in enumerate((*p,*q)) for x in g}
        states=[]
        for r in rows:
            translated=[roles.get(x,-1) for x in r]
            a=grammar(translated,(0,1),(2,3))
            assert a==stack(translated,(0,1),(2,3))
            states.append(a)
        return states
    for p in pairs:
        assert all(parse(p))
    hits=[]
    for p,q in combinations(pairs,2):
        groups=(*p,*q)
        if sum(map(len,groups))!=len(set().union(*groups)): continue
        if not all(set(r).intersection(*[set(p[0])|set(q[0])]) for r in rows): continue
        s=parse(p,q)
        if all(s) and 2 in s: hits.append((p,q))
    ans['hits']=hits
    return ans

for i in range(24):
    rng=random.Random(seed('alias',i))
    ranks=list(range(12))
    rng.shuffle(ranks)
    a,b,c,d=[tuple(sorted(ranks[j:j+2])) for j in range(0,8,2)]
    rows=[]
    for j in range(9):
        x,y,z=rng.sample(ranks[8:],3)
        rows.append([a[j%2],x,c[(j//2)%2],y,d[(j//3)%2],z,b[(j//4)%2]])
    target=tuple(sorted(((a,b),(c,d))))
    assert target in solve(rows,12,2)['hits']
    rows[0][4],rows[0][6]=rows[0][6],rows[0][4]
    assert target not in solve(rows,12,2)['hits']
rows,_=eyes()
out=solve(rows,83,5)
print(out)
(OUT/'aliases.json').write_text(json.dumps(out)+'\n')
