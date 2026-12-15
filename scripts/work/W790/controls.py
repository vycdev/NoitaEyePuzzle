"""Cross-check W790 routes on packets with known feasibility or tiny enumerable truth."""
import io
import itertools
import subprocess
import sys
import time
from types import SimpleNamespace
from inputs import (L, OUT, GEN, IDS, rng, cell, plants, replay, prepare, load, save)


def fmt(tag,c,ys,pre=()):
    f=io.StringIO()
    L.write_case(f,tag,c,ys,'S',preset=pre)
    return f.getvalue()


def invoke(route,batch):
    data=''.join(f'{limit:.8f} {first} {packet}' for packet,limit,first in batch)
    p=subprocess.run([GEN/route],input=data,text=True,stdout=subprocess.PIPE,check=True)
    records=[]
    for (packet,limit,first),line in zip(batch,p.stdout.splitlines()):
        tag,status,sec,nodes,branches,conflicts,extra,depth,*wit=line.split()
        assert tag==packet.partition(' ')[0] and status in ('YES','NO','CAP')
        assert (status=='YES')==bool(wit)
        records.append((dict(tag=tag,status=status,sec=float(sec),limit=limit,
                             nodes=int(nodes),branches=int(branches),conflicts=int(conflicts),
                             extra=int(extra),depth=int(depth)), list(map(int,wit))))
    assert len(records)==len(batch)==len(p.stdout.splitlines())
    return records


def oracle(A,D,k,ys,pre):
    hits=0
    for pi in itertools.permutations(range(A)):
        if any(pi[x]!=u for x,u in pre):
            continue
        for a in range(A+1):
            good=True
            for y in ys:
                b=a
                for t,v in enumerate(y):
                    x=D[b][v]
                    if x<0:
                        good=False
                        break
                    if t+1<len(y):
                        b=(pi[x]+k[t+1])%A
                if not good:
                    break
            hits+=int(good)
    return hits


def tiny(routes):
    old=load(756,'tiny')
    r=rng('tiny')
    batch=[]
    truth=[]
    # Enumerate every packet of two length-2 messages on one 2-letter, 3-rank toy.
    D=[[0,1,-1],[-1,0,1],[1,-1,0]]
    for y in itertools.product(range(3),repeat=4):
        for k in (0,1):
            ys=[y[:2],y[2:]]
            c=SimpleNamespace(A=2,D=D,tape=[1,k])
            batch.append((fmt('t'+str(len(batch)),c,ys),.5,-1))
            truth.append(oracle(2,D,c.tape,ys,[]))
    # W756 generators, with longer chains and deliberate partial assignments added.
    for i in range(5000):
        obj=old.make(r)
        a=obj['A']
        pre=list(zip(r.sample(range(a),i%a),r.sample(range(a),i%a))) if i%3==1 else []
        c=SimpleNamespace(A=a,D=obj['D'],tape=obj['tape'])
        ys=obj['yss']
        if i%5==1:
            c.tape=[r.randrange(a) for _ in range(13)]
            order=r.sample(range(a),a)
            reset=r.randrange(a+1)
            ys=[]
            for _ in range(r.randrange(1,5)):
                seq=[]
                row=reset
                for t in range(r.randrange(3,14)):
                    x=r.randrange(a)
                    seq.append(c.D[row].index(x))
                    if t+1<len(c.tape):
                        row=(order[x]+c.tape[t+1])%a
                ys.append(seq)
            if r.randrange(2):
                ys[-1][-1]=r.randrange(obj['N'])
        batch.append((fmt('t'+str(len(batch)),c,ys,pre),.5,-1))
        truth.append(oracle(a,c.D,c.tape,ys,pre))
    out=dict(total=len(batch),yes=sum(v>0 for v in truth),unique=truth.count(1),
             all_toy=len(batch)-5000,checks={})
    for route in routes:
        if route in ('layer','dfs'):
            data=''.join(p for p,_,_ in batch)
            proc=subprocess.run([GEN/route,'5000000','5'],input=data,text=True,stdout=subprocess.PIPE,check=True)
            replies=[s.split()[1] for s in proc.stdout.splitlines()]
            assert len(replies)==len(truth)
            assert all(x==('FOUND' if v else 'EMPTY') for x,v in zip(replies,truth))
            out['checks'][route]=len(replies)
            continue
        res=invoke(route,batch)
        for i,((rec,wit),v) in enumerate(zip(res,truth)):
            assert rec['status']==('YES' if v else 'NO'),(route,i,rec,v,batch[i])
        assert invoke(route,[(batch[1][0],0,-1)])[0][0]['status']=='CAP'
        out['checks'][route]=dict(cpu=sum(r['sec'] for r,w in res),
                                  nodes=sum(r['nodes'] for r,w in res),zero_cap=True)
    return out


def practice():
    book=L.base.book('FI30')
    for cid in IDS:
        c=cell(cid)
        for j in range(3):
            r=rng('practice',cid,j)
            order=r.sample(range(30),30)
            first=[30,0,r.randrange(1,30)][j]
            js=plants.texts(r,book,c)
            # Impose the entire 5-fork structure in letter coordinates.
            if j==2:
                js=[[r.randrange(30) for x in seq] for seq in js]
            for a in range(9):
                js[a]=js[a][:plants.LENGTHS[a]-(c.frame-1)]
            for group,col in [(list(range(9)),3),([3,4,5,6,7,8],6),([4,6,7,8],10),
                              ([6,7,8],21),([0,1,2],25)]:
                t=col-c.frame
                for p in group[1:]:
                    js[p][:t]=js[group[0]][:t]
                offsets={3:[0,0,0,1,1,1,1,1,1],6:[0,1,2,1,1,1],10:[0,1,1,1],
                         21:[0,1,2],25:[0,1,2]}[col]
                vals=r.sample(range(30),max(offsets)+1)
                for p,m in zip(group,offsets):
                    js[p][t]=vals[m]
            w=[L.encode_wire(c,[L.base.C0[i],66,5][:c.frame],first,order,c.tape,seq)
               for i,seq in enumerate(js)]
            replay(c,w,first,order,js)
            ys=[L.trace(c,z) for z in w]
            assert ys==[L.emit_y(c,first,order,c.tape,seq) for seq in js]
            yield f'p{cid}_{j}',c,ys,w,first,order


def joins():
    # A two-way fork on the first observation gives different letters. Force
    # their next images to coincide by intersecting emission sets on both sides.
    for cid in IDS:
        c=cell(cid)
        r=rng('join',cid)
        a=30
        for attempt in range(1000):
            x1,x2=r.sample(range(30),2)
            v1,v2=(c.Q[a][c.C[x]] for x in (x1,x2))
            u=r.randrange(30)
            row=(u+c.tape[1])%30
            target=set(range(30))
            vals=[]
            for x in r.sample(range(30),30):
                v=c.Q[row][c.C[x]]
                cover={b for b in range(30) if c.D[b][v]>=0}
                if len(target&cover)<len(target):
                    target &= cover
                    vals.append(v)
                if len(target)==1:
                    break
            if len(vals)<=4 and target=={row}:
                break
        assert target=={row}
        halves=[[[v,z] for z in vals] for v in [v1,v2]]
        for k,ys in enumerate([*halves,halves[0]+halves[1]]):
            yield f'j{cid}_{k}',c,ys,k!=2


def controls(routes,seconds):
    batch=[]
    for tag,c,ys,w,first,order in practice():
        partial=rng('partial',tag).sample(range(30),20)
        for mode,pre,a,cap in [('true',list(enumerate(order)),first,1),
                               ('partial',[(x,order[x]) for x in partial],-1,2),
                               ('open',[],-1,seconds)]:
            batch.append(((fmt(tag+'_'+mode,c,ys,pre),cap,a),c,w,True,mode))
    for tag,c,ys,ok in joins():
        w=[L.w721lib.enc_sd(c.B,seq,c.frame,[L.base.C0[i],66,5][:c.frame])
           for i,seq in enumerate(ys)]
        batch.append(((fmt(tag,c,ys),1,-1),c,w,ok,'join'))
    for route in routes:
        records=[]
        for (rec,wit),(_,c,w,ok,mode) in zip(invoke(route,[x[0] for x in batch]),batch):
            assert rec['status']==('YES' if ok else 'NO') or (mode=='open' and rec['status']=='CAP'),rec
            if wit and w:
                replay(c,w,wit[0],wit[1:])
            records.append(rec)
        save('controls_'+route,records)
        print(route,[(mode,[(s,sum(rec['status']==s for rec,x in zip(records,batch) if x[-1]==mode))
                            for s in ('YES','NO','CAP')]) for mode in ('true','partial','open','join')])


if __name__=='__main__':
    prepare()
    routes=sys.argv[2:]
    if sys.argv[1]=='tiny':
        out=tiny(routes)
        print(out)
        save('tiny',out)
    else:
        controls(routes,float(sys.argv[1]))
