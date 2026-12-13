"""Common repeated-only projection, no singleton spacing."""
import time,subprocess,json,itertools as it
from collections import Counter,defaultdict
import crib as c
from replay import controls,raw
from erase import family
from check import possible


def options(bs):
    by=defaultdict(list)
    for v in sorted(set(bs[0])):
        choices=[j for j,z in enumerate(bs[0]) if z==v and j!=10]
        if len(choices)>1: by[v]=[()]+[p for k in range(2,len(choices)+1) for p in it.combinations(choices,k)]
    menu=defaultdict(list)
    for pieces in it.product(*by.values()):
        ids=sorted(it.chain.from_iterable(pieces))
        menu[len(ids)].append(ids)
    return menu


def run(rows,bs,menu,cmd):
    start=time.monotonic()
    out={}
    with subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True) as proc:
        for y in rows:
            proc.stdin.write(' '.join(map(str,[len(y)]+y))+'\n')
        for n,sets in sorted(menu.items()):
            # One response line per size, indexed by first surviving arm.
            data=[str(len(sets))]
            for ids in sets:
                pats=family(bs,ids)
                assert all(len(s)==n and all(z>=2 for z in Counter(s).values()) for s in pats)
                data.append(' '.join(t or '-' for t in pats))
            proc.stdin.write('\n'.join(data)+'\n')
            proc.stdin.flush()
            ids=list(map(int,proc.stdout.readline().split()))
            assert len(ids)==len(sets)
            out[n]=dict(trials=len(ids),first=Counter(ids),fail=[s for s,j in zip(sets,ids) if j<0])
            print(cmd[-1],n,len(ids),ids.count(-1),flush=True)
            if time.monotonic()-start>720: raise TimeoutError
            if -1 in ids:break
        proc.stdin.close()
    return out,time.monotonic()-start


if __name__=='__main__':
    rows=c.eyes()
    _,_,bs=controls(0,'E',raw())
    menu=options(bs)
    cmd=['generated/work_W615/project']
    a,t=run(rows,bs,menu,cmd)
    b,u=run(rows,bs,menu,cmd+['second'])
    assert a==b
    best=a[max(a)]['fail']
    examples=[]
    for ids in best:
        pats=family(bs,ids)
        examples.append(pats)
        for t0 in pats:
            for y in rows: assert not possible(t0,y,set(t0))
    out=dict(first=t,second=u,summary=a,examples=examples)
    print(t,u,examples[:3])
    (c.OUT/'project.json').write_text(json.dumps(out,indent=1)+'\n')
