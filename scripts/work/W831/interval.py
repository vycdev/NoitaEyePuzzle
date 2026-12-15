"""Allow arbitrary contiguous bins of the consumed draw. No extra calls."""
import wider as wide
wide.LIB='interval'
from model import *

@lru_cache(None)
def kernel():
    k=wide.kernel()
    k.intervals.argtypes=[C.c_int,C.c_char_p,C.c_int,C.c_void_p,C.c_void_p,C.c_double]
    return k

@lru_cache(None)
def ranks(stop,h,j,n=83):
    vals=[pow(16807,stop+(n-1)*u+j,P)*234899046%P for u in range(h)]
    assert len(set(vals))==h
    order=sorted(vals)
    code=bytes(order.index(x) for x in vals)
    s=234899046
    for _ in range(stop):s=s*16807%P
    other=[]
    for t in range(h):
        for i in range(1,n):
            s=16807*(s%127773)-2836*(s//127773)
            if s<0:s+=P
            if i==j:other.append(s)
    assert other==vals
    return code

def check(seq,rank,h):
    obs=[]
    path=[]
    for t in range(h):
        if len(path)==t:
            assert 2<=seq[t]<=16
            path.extend([t]*seq[t])
            obs.append((rank[t],seq[t]))
        else:assert not seq[t]
    # Also directly assign one constant on each reconstructed interval.
    cuts=[]
    for x,l in sorted(obs):
        if not cuts or cuts[-1][1]!=l:cuts.append((x,l))
    b=[max(0,sum(x<=pos for x,l in cuts)-1) for pos in rank]
    assert calendar([l for x,l in cuts],b)[0]==path[:h]
    return len(cuts),path[:h]

def decide(rank,q,stats):
    res=[]
    for i in (0,1):
        output=C.create_string_buffer(len(rank))
        out=(C.c_uint64*3)()
        status=kernel().intervals(i,rank,q,output,out,12.)
        assert status>=0,(i,q,stats)
        stats['nodes'+str(i)]+=out[0]
        if status:
            size,tr=check(output.raw,rank,len(rank))
            assert size<=q
            res.append(tr)
    assert len(res) in (0,2)
    stats['calls']+=1
    return res

def tiny():
    k=kernel()
    r=rng('arbitrary')
    stats=Counter()
    for h in range(6,14):
        for inv in (0,1):
            n=5
            stop=r.randrange(100)
            Q=c.generic(stop,inv,h,n,n-1)
            blocked=r.randrange(n)
            tr,_=c.uneven(h,r)
            g=[[Q[s][(t+blocked+1)%n] for t,s in enumerate(tr)] for j in range(2)]
            spans=[(0,1,1,3,h-4)]
            proj=tm.raw(g,spans,stop,inv,blocked,n=n,name='interval')
            wide.prepare(g,blocked,Q,proj,False)
            for draw in range(1,n):
                rank=ranks(stop,h,draw,n)
                feasible={}
                for mask in range(1<<(h-1)):
                    cuts=[0]+[j for j in range(1,h) if mask>>(j-1)&1]+[h]
                    if any(b-a==1 and b<h for a,b in zip(cuts,cuts[1:])):continue
                    path=tuple(a for a,b in zip(cuts,cuts[1:]) for i in range(a,b))
                    z=[[Q[s].index(x) for x,s in zip(row,path)] for row in g]
                    if c.failures(z,blocked) or not holes.ok(z,spans,set()):continue
                    obs=[(rank[a],b-a) for a,b in zip(cuts,cuts[1:])]
                    for last in range(max(2,obs[-1][1]),17):
                        seq=[x[1] for x in sorted(obs[:-1]+[(obs[-1][0],last)])]
                        size=1+sum(a!=b for a,b in zip(seq,seq[1:]))
                        feasible[path]=min(feasible.get(path,99),size)
                        stats['endings']+=1
                for q in range(1,7):
                    pair=decide(rank,q,stats)
                    assert bool(pair)==(min(feasible.values())<=q)
                    assert all(feasible[tuple(tr)]<=q for tr in pair)
                    stats['hits']+=bool(pair)
    return stats

def run_cell(wire,decks,cell,x):
    tic=time.process_time()
    stop,frame,inv=cell
    h=max(map(len,wire))-frame
    stats=Counter()
    info=wide.build(wire,decks,cell,x)
    checks=set()
    wins=[]
    for j in range(1,83):
        rank=ranks(stop,h,j)
        for q in range(1,9 if j in (1,82) else 7):
            pair=decide(rank,q,stats)
            if pair:
                wins.append((j,q))
                for tr in pair:
                    if tuple(tr) not in checks:
                        verify(wire,decks,cell,tr)
                        checks.add(tuple(tr))
                break
    single={}
    if wins:
        groups,reduced=holes.locations(frame)
        g=c.body(wire,frame)
        bar=d.bar(wire,decks[stop],frame)
        counts,trs,_=wide.batch.evaluate(g,reduced,groups,stop,inv,bar,budget=30)
        independent,_=holes.run_single('single',g,d.runs(frame,1),groups,stop,inv,bar,budget=30)
        assert independent and independent['counts']==counts
        for i,tr in trs.items():
            assert holes.verify(wire,decks,cell,tr,i)
            wide.build(wire,decks,cell,counts[i],i)
            results=[]
            for j,q in wins:
                pair=decide(ranks(stop,h,j),q,stats)
                if pair:
                    for alt in pair:assert holes.verify(wire,decks,cell,alt,i)
                    results.append((j,q))
            single[i]=results
    return dict(cell=cell,**info,minima=wins,stats=stats,single=single,checked=len(checks),cpu=time.process_time()-tic)

def run(eyes):
    start=time.monotonic()
    t=time.process_time()
    arm='eyes' if eyes else 'controls'
    rows=preflight()
    chk=read('interval_controls')['tiny'] if eyes else tiny()
    print('tiny',chk,flush=True)
    ref=read(arm)['packets']
    packets=[]
    tags=[('eyes',rows,w.DECKS)] if eyes else list(controls(rows))
    for (tag,wire,decks),packet in zip(tags,ref):
        assert tag==packet['tag']
        cases=[]
        for x in packet['cases']:
            if not x['ways']:continue
            if 'alias' in x:
                cases.append(dict(alias=x['alias'],cell=x['cell']))
                continue
            rec=run_cell(wire,decks,tuple(x['cell']),x)
            print(tag,x['cell'],Counter(q for j,q in rec['minima']),round(rec['cpu'],2),round(time.process_time()-t,2),flush=True)
            cases.append(rec)
            assert time.process_time()-t<(200 if not eyes else 480)
        packets.append(dict(tag=tag,cases=cases))
        save('interval_'+arm,dict(packets=packets,tiny=chk,cpu=time.process_time()-t,wall=time.monotonic()-start))

if __name__=='__main__':run(sys.argv[1]=='eyes')
