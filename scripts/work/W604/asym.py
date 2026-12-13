"""Repeat the asymmetric bound in both directions and two rank orders."""
import json,random,sys,subprocess
from itertools import product
from common import OUT,TMP,seed,eyes
from free import check

def run(rows,n,k,mode):
    packet=' '.join(map(str,[n,k]+[z for r in rows for z in (len(r),*r)]))
    lines=subprocess.check_output([TMP/'asym',str(mode)],input=packet,text=True).splitlines()
    def parse(s):return tuple(map(int,s.rstrip(',').split(',')))
    got=[tuple(map(parse,l.split())) for l in lines[:-1]]
    tag,visits,passed,subtrees,matched,hits,t,cap,*sizes=lines[-1].split()
    assert len(set(got))==len(got)==int(hits)
    assert all(check(rows,p) for p in got)
    return sorted(got),dict(visits=int(visits),passed=int(passed),subtrees=int(subtrees),
                            matched=int(matched),hits=int(hits),seconds=float(t),cap=int(cap),
                            bySize=list(map(int,sizes)))

def tiny(method):
    found=0
    for i in range(24):
        rng=random.Random(seed('asym',i))
        n=6+i%3
        letters=rng.sample(range(n),n)
        a,b,c,d=letters[:4]
        rows=[[a,rng.choice(letters[4:]),c] for _ in range(3)]
        rows+=[[a,b,rng.choice(letters[4:]),c,d] for _ in range(3)]
        rows+=[letters[4:]]+[rng.choices(letters[4:],k=4) for _ in range(2)]
        if i%2:rows=[r[::-1] for r in rows]
        for broken in (False,True):
            if broken:rows[1].pop(1)
            exact=[]
            for roles in product(range(3),repeat=n):
                if not 1<=roles.count(0)<=3 or 1 not in roles:continue
                pair=tuple(tuple(j for j,x in enumerate(roles) if x==k) for k in (0,1))
                if check(rows,pair):exact.append(pair)
            got,s=run(rows,n,3,method)
            assert got==sorted(exact) and not s['cap']
            found+=len(got)
    return found

if __name__=='__main__':
    method=int(sys.argv[1])
    score=tiny(method)
    print('tiny',score,flush=True)
    rows,_=eyes()
    letters=list(range(83))
    if method:random.Random(seed('order',0)).shuffle(letters)
    data={'tiny':score}
    for direction in (0,1):
        inputs=[[letters[x] for x in r[::1-2*direction]] for r in rows[::1-2*method]]
        got,stats=run(inputs,83,6,method)
        normalized=sorted(tuple(tuple(sorted(letters.index(x) for x in g))
                             for g in p[::1-2*direction]) for p in got)
        assert all(check(rows,p) for p in normalized)
        data[str(direction)]=dict(stats=stats,types=normalized)
        print(direction,stats,flush=True)
        (OUT/f'asym{method}.json').write_text(json.dumps(data)+'\n')
