"""One common rule on the rounded-deal null, plus planted and whole-period controls."""
from fractions import Fraction as F
import json
import random
import subprocess
from collections import Counter
from model import S, M, P, OUT, Budget, base, save, sha, holds, POLICIES, MENU, make
from census import BIN


def physical(rec,p,m):
    x,nodes,steps,unk,span,a,k,h,f,g,d,n,*vertices=rec
    assert len(vertices)==n*3
    shape=[(F(u,w),F(v,w*p)) for u,v,w in zip(*[iter(vertices)]*3)]
    pt=base.center(shape)
    assert base.area(shape)>0 and min(pt)>0 and sum(pt)<1
    seed=x*pow(m,-d,p)%p
    y=seed
    orders=[]
    lengths=[]
    for hold in holds(k,POLICIES[h]):
        y,t,seq=base.forward(y,82+(hold is not None),pt,f,hold,p,m)
        lengths.append(t)
        orders.append(bytes(seq))
    assert y==x*pow(m,-g,p)%p and sum(lengths)+g==d
    width=a if g<81 else 82
    pool=list(range(width))
    for j in range(width-1,width-1-g,-1):
        y=y*m%p
        z=int((j+pt[0])*y/p+pt[1])
        pool[j],pool[z]=pool[z],pool[j]
    assert x==y
    deck=list(range(83))
    for j in range(82,73,-1):
        y=y*m%p
        z=int((j+pt[0])*y/p+pt[1])
        assert z==(j*y+p//2)//p
        deck[j],deck[z]=deck[z],deck[j]
    return [seed,*map(str,pt),sha(b''.join(orders)),sha(bytes(pool))]


def call(which,mode,targets,b):
    proc=subprocess.run([BIN/which,str(mode)],input=''.join('%d\n'%x for x in targets),
                        text=True,capture_output=True,check=True)
    cpu=float(proc.stderr.split()[-1])
    assert cpu<1500
    p,m=(167,5) if which=='tiny' else (P,M)
    rows=[]
    for x,line in zip(targets,proc.stdout.splitlines(),strict=True):
        data=list(map(int,line.split()))
        assert data[0]==x and data[4]<=4096
        if data[10]:
            rows.append(data[:11]+physical(data,p,m))
        else:
            rows.append(data[:5])
        b.report()
    print(which,mode,Counter(label(row) for row in rows),cpu,b.report(),flush=True)
    return rows,cpu


def label(row):
    return 'yes' if len(row)>5 else 'UNKNOWN' if row[3] else 'no'


def run():
    b=Budget()
    tiny=list(range(1,167))
    assert len({pow(5,d,167) for d in range(166)})==166
    mini=[call('tiny',mode,tiny,b) for mode in (0,1)]
    verdicts=[label(row) for row in mini[0][0]]
    assert verdicts==list(map(label,mini[1][0]))
    plants=[]
    rng=random.Random(750012)
    for cell in MENU:
        if cell[3]==1:
            seed=rng.randrange(1,P)
            plants.append(make(seed,cell)[0])
    source=json.loads((OUT/'null.json').read_text())['trials']
    natural=[x for x,rows in source if any(MENU[i][3]==1 for i,l,h in rows)]
    targets=[S]+[x for x,rows in source]+plants
    out=[]
    for mode in (0,1):
        rows,cpu=call('triangle',mode,targets,b)
        assert all(label(r)=='yes' for r in rows if r[0] in natural+[S]+plants)
        result=dict(mode=mode,mini_cpu=mini[mode][1],cpu=cpu,mini=mini[mode][0],
            screen=rows[:1000],plants=rows[1000:],R_only=len(natural),time=b.report())
        save('matched'+str(mode),result)
        out.append(list(map(label,rows)))
    assert out[0]==out[1]
    print('agreement',len(natural),Counter(out[0][1:1000]),b.report())


if __name__=='__main__':
    run()
