"""Sorted-suffix bound. Hold the anonymous relaxed front sets in memory only."""
import sys
import subprocess
from collections import Counter
from itertools import combinations
from time import process_time
from common import (IDS, L, base, old, prepare, save, rng, clock, fmt, cuts, practice, tiny,
                    read, GEN, digest)
from runpy import run_path
from pathlib import Path
finite=run_path(str(Path(__file__).with_name('controls.py')))['finite']
from edits import emit
from decide import ind


def physical(c,w,ys,ks,front,first=-1):
    """Simulate each common history with a set of possible actual printing rows."""
    used=[i for i in range(c.A) if (front>>i)&1]
    rest=[i for i in range(c.A) if i not in used]
    def visit(ps,t):
        need={}
        for p in ps:
            h=need.setdefault(ys[p][t],[])
            if t+1<len(ys[p]):
                h.append(p)
        options={y:visit(kids,t+1) if kids else None for y,kids in need.items()}
        allowed=set()
        rows=([first] if first>=0 else range(c.A+1)) if not t else range(c.A)
        for r in rows:
            for y,children in options.items():
                x=c.D[r][y]
                if x<0:
                    break
                if w:
                    for p in ps:
                        if ys[p][t]!=y:
                            continue
                        j=c.frame+t
                        prev=c.B[0] if j==1 else w[p][j-1]
                        deck=list(c.B)
                        deck.remove(prev)
                        assert deck[c.Q[r][c.C[x]]]==w[p][j]
                if children is None:
                    continue
                k=ks[need[y][0]][t+1]
                if k==c.A:
                    ok=bool(children)
                else:
                    images=range(len(used)) if x in used else [len(used)+rest.index(x)]
                    ok=any((u+k)%c.A in children for u in images)
                if not ok:
                    break
            else:
                allowed.add(r)
        return allowed
    return bool(visit(list(range(len(ys))),0))


def invoke(side,k,inputs,remaining=None):
    data=''.join(f'{limit:.8f} {first} {packet}' for packet,limit,first in inputs)
    args=[GEN/'suffix',str(side),str(k)]
    if remaining is not None:
        args.append(str(remaining))
    p=subprocess.run(args,input=data,text=True,capture_output=True,check=True)
    lines=p.stdout.splitlines()
    assert len(lines)==len(inputs)
    for (packet,limit,_),line in zip(inputs,lines):
        tag,status,n,b,sec,wit=line.split()
        assert tag==packet.partition(' ')[0] and status in ['CAP','YES','NO']
        assert int(b)<=5000000 and (status!='YES' or bin(int(wit)).count('1')==k)
        yield dict(tag=tag,status=status,nodes=int(n),branches=int(b),sec=float(sec),limit=limit),int(wit)


def tests():
    t0=process_time()
    start=clock()
    book=base.book('FI30')
    report={}
    for k in (0,1,2,7):
        batch=[]
        if k<=2:
            samples=0
            for kind,c,ys,rule,pre,first in finite():
                if kind!='mixed':
                    continue
                ks=[cuts(c,tiny.body(y,c.B),rule) for y in ys]
                ok=any(physical(c,None,ys,ks,sum(1<<j for j in v),first)
                       for v in combinations(range(c.A),k))
                data=fmt(f't{samples}',c,ys,ks)
                batch.append(((data,.1,first),c,None,ys,ks,ok))
                samples+=1
                if samples==600:
                    break
        else:
            for cid in IDS:
                c=old.cell(cid)
                for rule in [0,1]:
                    tag=f'p{cid}_{rule}'
                    r=rng('suffix',cid,rule)
                    front=r.sample(range(30),7)
                    order=front+[x for x in range(30) if x not in front]
                    pi=[order.index(j) for j in range(30)]
                    js=practice.patterns(c,r,book)
                    rr={}
                    first=r.randrange(31)
                    w=[emit(c,[base.C0[p],66,5][:c.frame],first,pi,rule,j,rr,r)[0]
                       for p,j in enumerate(js)]
                    ys=[L.trace(c,v) for v in w]
                    ks=[cuts(c,v,rule) for v in w]
                    assert physical(c,w,ys,ks,sum(1<<j for j in front),first)
                    batch.append(((fmt(tag,c,ys,ks),1,-1),c,w,ys,ks,True))
        summary=dict(total=len(batch),yes=sum(b[-1] for b in batch))
        for side in range(2):
            recs=[]
            for (rec,wit),((_,_,first),c,w,ys,ks,ok) in zip(invoke(side,k,[b[0] for b in batch]),batch):
                if rec['status']=='YES':
                    assert physical(c,w,ys,ks,wit,first)
                assert rec['status']==('YES' if ok else 'NO') or (k==7 and rec['status']=='CAP'),rec
                recs.append(rec)
            summary[str(side)]=dict(cpu=sum(r['sec'] for r in recs),counts=Counter(r['status'] for r in recs))
        print(k,summary,flush=True)
        report[k]=summary
    save('suffix_tests',dict(start=start,end=clock(),data=report,python=process_time()-t0))


def cases(group):
    cids={i:ind.ref.setup(i) for i in IDS}
    wires=ind.ref.wires()
    info=read(group+'_inputs')['data']
    packets=['eyes'] if group=='eyes' else [n+str(i) for n in ('R','H') for i in range(8)]
    for name in packets:
        for cid in IDS:
            tag=f'{name}_{cid}'
            v=info[tag]
            if 'failure' in v:
                continue
            B,D,tape=cids[cid]
            B,obs=ind.packet(name,B,wires)
            decks=dict(base.decks())
            decks['D9' if cid<20 else 'D']=tuple(B)
            c=L.Cell(cid,decks)
            assert c.D==D and c.tape==tape
            ys=ind.ref.trace(B,obs,c.frame)
            for k in (0,1):
                ks=[cuts(c,z,k) for z in obs]
                data=fmt(tag+'_'+str(k),c,ys,ks)
                assert digest(data.partition(' ')[2].encode())==v['sha'][k]
                yield data,c,obs,ys,ks


def grid(group):
    start=clock()
    t0=process_time()
    batch=list(cases(group))
    budget=25 if group=='eyes' else 30
    status={}
    for side in [0,1]:
        spent=0.
        records=[]
        for i,(data,c,obs,ys,ks) in enumerate(batch):
            limit=(budget-spent)/(len(batch)-i)
            rec,wit=next(invoke(side,7,[(data,limit,-1)]))
            if rec['status']=='YES':
                assert physical(c,obs,ys,ks,wit)
                rec['physical']=True
            other=status.setdefault(rec['tag'],rec['status'])
            assert other==rec['status'] or 'CAP' in [other,rec['status']]
            records.append(rec)
            spent+=rec['sec']
        assert spent<=budget
        print(clock(),side,spent,Counter(r['status'] for r in records),flush=True)
        save('suffix_'+group+str(side),dict(start=start,end=clock(),records=records,cpu=spent,
                                            python=process_time()-t0))


if __name__=='__main__':
    group=sys.argv[1]
    prepare(group!='tests')
    if group=='tests':
        tests()
    else:
        grid(group)
