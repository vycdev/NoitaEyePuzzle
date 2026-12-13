from trial import src,rng,OUT
from audit import wire
from functools import lru_cache
import time,subprocess,json
def packet(rule,Y,special):
    return ' '.join(map(str,[rule]+[x for y in Y for x in [len(y)]+y]+special))+'\n'
def generate(r,i):
    g=rng('subset'+str(r),i)
    labels=g.sample(range(83),83)
    Y=[]
    for n in src.lens:
        row=[]
        v=g.randrange(4)
        counts=[g.randrange(4) for _ in range(20)]
        for _ in range(n):
            x=g.randrange(23)
            if x>=20:
                row.append(labels[x+60])
                continue
            rank=labels[4*x+(counts[x] if r==2 else v)]
            v=(v+1+(x if r==0 else row[-1] if row else 66))%4
            row.append(rank)
            counts[x]=(counts[x]+1)%4
        Y.append(row)
    return packet(r,Y,labels[80:])
def run(t):
    return subprocess.check_output(['generated/work_W607/subsets'],input=t,text=True).splitlines()
def grade(legal):
    @lru_cache(None)
    def partition(mask):
        if not mask:return 0
        return 1+min((partition(mask^x) for x in legal if x&mask==x and x&(mask&-mask)),default=999)
    floor=partition(511)
    reachable={0}
    for i in range(10):
        if 511 in reachable:break
        reachable|={m|x for m in reachable for x in legal}
    assert (i==floor if floor<10 else 511 not in reachable)
    return dict(passing=legal,minimum=floor if floor<10 else None,
                sizes=[sum(bin(x).count('1')==i for x in legal) for i in range(1,10)],
                groups=[x in legal for x in (7,56,448)])
tic=time.perf_counter()
assert run(''.join(generate(r,i) for i in range(1,25) for r in range(3)))==['ok']*72
v=[grade(list(map(int,row.split()))) for row in run(packet(-1,wire()[1],[]))]
print(v,time.perf_counter()-tic)
(OUT/'subsets.json').write_text(json.dumps(v))
