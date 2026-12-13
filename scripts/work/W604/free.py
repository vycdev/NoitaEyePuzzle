from common import OUT,TMP,eyes,seed
from parse import grammar,stack
from itertools import product,combinations
import sys,json,random,subprocess

def search(rows,n,mode):
    packet=' '.join(map(str,[n]+[z for r in rows for z in (len(r),*r)]))
    run=subprocess.check_output([TMP/'free',str(mode)],input=packet,text=True)
    lines=run.splitlines()
    def parse(g):return tuple(map(int,g.rstrip(',').split(',')))
    result=sorted(tuple(map(parse,l.split())) for l in lines[:-1])
    end,nodes,rounds,count,seconds,cap=lines[-1].split()
    assert len(result)==len(set(result))==int(count)
    return result,dict(nodes=int(nodes),rounds=int(rounds),seconds=float(seconds),cap=int(cap))

def check(rows,p,q=((),())):
    role={x:i for i,g in enumerate((*p,*q)) for x in g}
    if len(role)!=sum(map(len,(*p,*q))):return False
    states=[]
    for r in rows:
        t=[role.get(x,4) for x in r]
        if q[0] and 0 not in t and 2 not in t:return False
        state=grammar(t,(0,1),(2,3))
        assert state==stack(t,(0,1),(2,3))
        if not state:return False
        states.append(state)
    return 2 in states if q[0] else sum(bool(set(r)&set(p[0])) for r in rows)>=3

def tiny(mode):
    tot=0
    for i in range(24):
        rng=random.Random(seed('free',i))
        n=6+i%3
        letters=rng.sample(range(n),n)
        a,b,c,d=letters[:4]
        p=tuple(sorted((a,b))),tuple(sorted((c,d)))
        rows=[]
        for j in range(9):
            r=rng.choices(letters[4:],k=rng.randint(2,7))
            if j<6:r=[rng.choice([a,b])]+r+[rng.choice([c,d])]
            rows.append(r)
        rows[-1]=letters[4:]
        rows[0]=[a,b,letters[4],c,d]
        for broken in (False,True):
            if broken:rows[0].pop()
            brute=[]
            for roles in product(range(3),repeat=n):
                if 0 not in roles or 1 not in roles:continue
                pair=tuple(tuple(j for j,x in enumerate(roles) if x==k) for k in (0,1))
                if check(rows,pair):brute.append(pair)
            assert (p in brute)!=broken
            got,stats=search(rows,n,mode)
            assert got==sorted(brute) and not stats['cap']
            tot+=len(got)
    return tot

if __name__=='__main__':
    mode=int(sys.argv[1])
    score=tiny(mode)
    print('tiny',score,flush=True)
    rows,_=eyes()
    if mode:
        rows=[tuple(82-x for x in r[::-1]) for r in rows[::-1]]
    got,stats=search(rows,83,mode)
    assert all(check(rows,p) for p in got)
    if mode:
        got=sorted(tuple(tuple(sorted(82-x for x in g)) for g in p[::-1]) for p in got)
        rows,_=eyes()
        assert all(check(rows,p) for p in got)
    hits=[(p,q) for p,q in combinations(got,2) if check(rows,p,q)]
    print(stats,len(got),len(hits),flush=True)
    out=dict(stats=stats,tiny=score,types=got,hits=hits)
    (OUT/f'free{mode}.json').write_text(json.dumps(out)+'\n')
