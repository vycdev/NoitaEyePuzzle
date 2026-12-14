"""Follow-up 8. Two interrupted templates and an endpoint-free comparison."""
from collections import Counter,defaultdict
from concurrent.futures import ThreadPoolExecutor
from itertools import product
from pathlib import Path
import io
import json
import os
import struct
import subprocess
import time

from audit import ATLAS
from epochs import patterns
from estimate import POLICIES,evaluate
from generate import label
from local import COLUMNS,WINDOWS
from model import CELLS,L,TMP,OUT,plan,build,save,stream,scores,receipt
from precision import inputs,verify
from reduced import ATLAS12,KEPT
from test import MENUS,SEVEN

N=100000
OWN=1000
REC=struct.Struct('<BHIHBBBBBIIIHH')
MODES=['base','three','four']
EXE=TMP/'moving'
OFFSETS=[(6,7,3),(6,8,1),(7,8,-2)]


def intervals(rows,p,q,d):
    # Grow a full pair of dictionaries anew at each start. Earliest
    # right conflict gives right maximality. Retain only new record ends.
    left=max(21,21-d)
    right=min(len(rows[p]),len(rows[q])-d)
    record=left
    for a in range(left,right):
        f,g={},{}
        literal=0
        b=a
        while b<right:
            x,y=rows[p][b],rows[q][b+d]
            if f.get(x,y)!=y or g.get(y,x)!=x:
                break
            f[x]=y
            g[y]=x
            literal+=x==y
            b+=1
        if b>record:
            w=b-a
            if w>=24 and w-len(f)>=3 and 4*literal<=w:
                yield a,b
            record=b
        if b==right:
            break


def overlap(rows):
    result=0
    for p,q,d in OFFSETS:
        groups=[]
        for a,b in intervals(rows,p,q,d):
            if groups and groups[-1][1]>a:
                groups[-1]=(groups[-1][0]+1,b)
            else:
                groups.append((1,b))
        result+=max((n-1 for n,_ in groups),default=0)
    return result


def selection():
    out={'base':[None],'three':[],'four':[]}
    for cost,z,_ in patterns(L.EYES):
        out[{3:'three',4:'four'}[cost]].append(z)
    assert list(map(len,out.values()))==[1,1,26]
    return out


def rewrite(ids,breaks):
    if breaks is None:
        return ids,{}
    uf=L.UF()
    extra=defaultdict(list)
    for (p,i,q,j),(a,b),cut in zip(COLUMNS,WINDOWS,breaks):
        for c in range(a,b+1):
            if c in cut:
                extra[q].append((p,c+j,c+i))
            else:
                uf.union(ids[p][c+i],ids[q][c+j])
    new=[[uf.find(t) for t in row] for row in ids]
    for q,tests in extra.items():
        assert all(new[p][d]!=new[q][c] for p,c,d in tests)
    assert all(new[p][:44]==ids[p][:44] for p in range(9))
    return new,extra


def verify_links(tx,breaks):
    if breaks is None:
        return
    for (p,i,q,j),(a,b),cut in zip(COLUMNS,WINDOWS,breaks):
        assert {c for c in range(a,b+1) if tx[p][c+i-1]!=tx[q][c+j-1]}==cut


def setup(options):
    env=dict(os.environ,TMPDIR=str(TMP),CLANG_MODULE_CACHE_PATH=str(TMP/'modules'))
    subprocess.run(['clang++','-std=c++17','-DRELAX','-DOVERLAP','-O3',Path(__file__).with_name('fast.cpp'),
                    '-o',EXE],env=env,check=True)
    full=L.ATLAS
    plan.cache_clear()
    try:
        L.ATLAS=ATLAS12
        for m in POLICIES:
            for k in product(range(1,5),range(1,5),[4] if m=='five' else range(1,5)):
                plan(m,k)
    finally:
        L.ATLAS=full
    for mode,choices in options.items():
        for m,l in product(POLICIES,('EN','FI')):
            path=TMP/('moving_'+label((mode,m,l)))
            inputs(m,l,True,(path,len(choices),lambda ids,h:rewrite(ids,choices[h])))
    assert plan.cache_info().misses==144


def simulate(arg):
    mode,c,options=arg
    m,l,a=c
    seed=stream('moving',mode,*c).getrandbits(64)
    key=label((mode,*c))
    dest=TMP/('moving_'+key+'.dat')
    path=TMP/('moving_'+label((mode,m,l)))
    start=time.monotonic()
    pipe=io.BytesIO(subprocess.check_output([EXE,path,TMP/l,str(seed),str(a),str(N+OWN),dest]))
    elapsed=round(time.monotonic()-start,3)
    def additional(tx,k,rows,rec):
        verify_links(tx,options[rec[-2]%len(options)])
        assert rec[-1]==overlap(rows)
    verify(pipe,m,l,REC,ATLAS12,additional)
    pan,red,swap=map(int,pipe.read().split())
    assert dest.stat().st_size==REC.size*(N+OWN)
    print(key,elapsed,flush=True)
    return key,dict(seconds=elapsed,file=dest.name,seed=seed,checked=100,panel=pan,redraw=red,swap=swap,
                    **receipt(dest))


def controls():
    result={}
    orig=json.loads((OUT/'controls.json').read_text())
    for l in ['EN','FI']:
        rng=stream('g8','P',l)
        alt=[]
        for expected in orig['G8']['P_'+l]:
            tx,*_=build(rng,l,'P')
            ct,_=L.encode_packet('G8',rng,tx,l)
            assert list(scores(ct))==expected
            alt.append(overlap(ct))
        result[l]=alt
    rng=stream('n3')
    z=[]
    for expected in orig['N3']:
        ct=L.n3_packet(rng)
        assert list(scores(ct))==expected
        z.append(overlap(ct))
    return orig,result,z


def summary(mode,c,control,eye):
    old,g,z=control
    name=label((mode,*c))
    m,l,a=c
    f=TMP/('moving_'+name+'.dat')
    buf=f.read_bytes()
    hist=[Counter() for _ in range(7)]
    h=Counter()
    nall=0
    for row in REC.iter_unpack(memoryview(buf)[:N*REC.size]):
        assert row[11]&KEPT==KEPT
        nall+=row[11]==(1<<18)-1
        h[row[-1]]+=1
        for col,x in zip(hist,row):
            col[x]+=1
    own=list(REC.iter_unpack(memoryview(buf)[N*REC.size:]))
    other=dict(own=[row[:7] for row in own],G8=old['G8']['P_'+l],N3=old['N3'])
    stats=evaluate(hist,other,MENUS,eye)
    def replace(v,w):
        return (*v[:4],w,*v[5:7])
    hhist=hist[:]
    hhist[4]=h
    new={k:[replace(row,w) for row,w in zip(other[k],u)]
         for k,u in [('own',[row[-1] for row in own]),('G8',g[l]),('N3',z)]}
    moved=evaluate(hhist,new,dict(H=SEVEN),replace(eye,6))
    stats.update(H=moved['H'],distribution=h,iso18=nall,strict18=hist[4][18],
                 h_ge6=sum(v for w,v in h.items() if w>=6))
    for k in ['seven','six','H']:
        s=stats[k]['reject_n']
        stats[k]['powered']=s['own'][0]<=20 and s['G8'][0]>=400
    return stats


if __name__=='__main__':
    begin=time.monotonic()
    ctrl=controls()
    assert overlap(L.EYES)==6
    for p,q,d in OFFSETS:
        actual=list(intervals(L.EYES,p,q,d))
        fixed=[(a,a+w) for _,i,a,j,b,w in L.ATLAS if (p,q,d)==(i,j,b-a)]
        assert sorted(actual)==sorted(fixed)
    options=selection()
    setup(options)
    with ThreadPoolExecutor(max_workers=2) as pool:
        samples=dict(pool.map(simulate,[(mode,c,options[mode]) for mode in MODES for c in CELLS]))
    eye=scores(L.EYES)
    cells={label((mode,*c)):summary(mode,c,ctrl,eye) for mode in MODES for c in CELLS}
    save('moving',dict(samples=samples,cells=cells,elapsed=round(time.monotonic()-begin,3),
                       control_H={k:Counter(v) for k,v in [*ctrl[1].items(),('N3',ctrl[2])]}))
