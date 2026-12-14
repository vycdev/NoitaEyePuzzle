"""Follow-up 2. Run past, future, compare, in that order. Query all 1,000 screens."""
import json
from collections import defaultdict
from itertools import product
from math import isqrt
from pathlib import Path
import subprocess
import sys
import time
from model import P,M,S,POLICIES,MENU,OUT,make,save

H=1<<18
BIN=Path('generated/work_W750')


def coordinates(p,m,targets,reverse):
    # A small jump table locates individual already-scored states on either walk.
    b = 1+isqrt(p-1)
    if reverse:
        m = pow(m,-1,p)
    step = pow(m,-b,p)
    index = {pow(m,j,p):j for j in range(b)}
    out = []
    for i,x in enumerate(targets):
        v=x
        for j in range(b):
            if v in index:
                t = j*b+index[v]
                assert t<p-1 and pow(m,t,p)==x
                sign,tick=divmod(t,(p-1)//2)
                out.append((tick+H+1,sign,i))
                break
            v = v*step%p
        else:
            raise ValueError('not full period')
    return ''.join('%d %d %d\n'%s for s in sorted(out))


def brute(p):
    rows = [(a,a+extra,h,r,f,m,s)
            for a,extra,h,r,f in product((2,3,4),range(2),POLICIES,(1,0),range(2))
            for m,s in product((a,5),range(2))]
    profile = [{} for _ in range(p-1)]
    for i,c in enumerate(rows):
        for seed in range(1,p):
            end,_,_,ds,_,_=make(seed,c,5,p,3)
            d = sum(ds)+c[-2]-1+c[-1]
            profile[end-1].setdefault(i,[]).append(d)
    source = []
    hist = defaultdict(lambda:[0,0])
    mask = {k:[0,0] for k in range(16)}
    cell = defaultdict(lambda:[0,0])
    for end,b in enumerate(profile,1):
        supports = 0
        total = 0
        out = []
        for i,v in b.items():
            assert sorted(v)==list(range(min(v),max(v)+1))
            out.append([i,min(v),max(v)])
            total += len(v)
            supports |= 1<<(i%4)
            if i%4==0:
                cell[i//4][0]+=1
                cell[i//4][1]+=len(v)
        source.append((end,out))
        for a,k in [(hist,len(b)),(mask,supports)]:
            a[k][0]+=1
            a[k][1]+=total
    return source,dict(hist=hist,mask=mask,cell=cell)


def call(method,p,m,source):
    args = [BIN/method,str(p),str((p-1)//2)]
    queries = coordinates(p,m,[e for e,hits in source],method=='future')
    start = time.monotonic()
    proc = subprocess.run(args,input=queries,text=True,stdout=subprocess.PIPE,check=True)
    elapsed = time.monotonic()-start
    observed = [[] for _ in source]
    d = dict(hist={},mask={},cell={})
    for line in proc.stdout.splitlines():
        key,*data=line.split()
        if key=='cpu':
            cpu=float(data[0])
        elif key=='scan':
            scan=int(data[0])
        else:
            i,*vals=map(int,data)
            if key=='probe':
                observed[i].append(vals)
            else:
                d[key][i]=vals
    for (x,want),got in zip(source,observed):
        assert sorted(got)==want,(method,p,x,want,got)
    for k in ('hist','mask'):
        assert sum(v[0] for v in d[k].values())==p-1
        assert sum(v[1] for v in d[k].values())==480*(p-1)
    assert sum(i*v[0] for i,v in d['hist'].items())==4*sum(v[0] for v in d['cell'].values())
    assert len(d['cell'])==120 and all(v[1]==p-1 for v in d['cell'].values())
    print(method,p,scan,elapsed,cpu,len(source),sum(map(len,observed)),flush=True)
    return d,dict(cpu=cpu,wall=elapsed,max_window=scan,probes=len(source),nonempty=sum(map(len,observed)))


def run(method):
    if method=='compare':
        past,other=[json.loads((OUT/(k+'.json')).read_text()) for k in ('past','future')]
        assert past['results']==other['results']
        stats = past['results']
        print('agreement',stats['hist'].get('0'),stats['hist'].get('1'),stats['mask'])
        return
    assert method in ('past','future')
    controls=[]
    for p in (31,43):
        source,correct=brute(p)
        found,rep=call(method,p,3,source)
        assert correct==found
        controls.append(rep)
    ref = json.loads((OUT/'null.json').read_text())
    eye = json.loads((OUT/'eye.json').read_text())
    assert not eye['survivors']
    assert [list(c) for c in MENU]==eye['cells']
    data,rep = call(method,P,M,[(S,[])]+ref['trials'])
    save(method,dict(results=data,controls=controls,receipt=rep))


if __name__=='__main__':
    run(sys.argv[1])
