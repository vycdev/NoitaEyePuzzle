"""Price the smallest departure count per table rule. No path is saved."""
import wider as wide
wide.LIB='depart'
from model import *

@lru_cache(None)
def kernel():
    k=wide.kernel()
    k.overrides.argtypes=[C.c_int,C.c_char_p,C.c_void_p,C.c_void_p,C.c_double,C.c_int]
    return k

def price(tr,b,q):
    starts=sorted(set(tr))
    # Enumerate each possible length separately, directly counting violations.
    end=starts[1:]+[len(tr)]
    return sum(min(sum(d<e-s if e==len(tr) else d!=e-s
                       for s,e in zip(starts,end) if b[s]==k)
                   for d in range(2,17)) for k in range(q))

def solve_min(b,b2,q):
    assert b==b2
    pairs=[]
    work=[]
    for i,seq in ((1,b2),(0,b)):
        out=C.create_string_buffer(len(seq))
        stats=(C.c_uint64*3)()
        got=kernel().overrides(i,seq,out,stats,20,99 if not pairs else score+1)
        assert 0<=got<99
        if not pairs:score=got
        assert got==score
        tr=[]
        for t,length in enumerate(out.raw):
            if t==len(tr):
                assert 2<=length<=16
                tr.extend([t]*length)
            else:assert not length
        tr=tr[:len(b)]
        assert price(tr,b,q)==got
        pairs.append(tr)
        work.append(list(stats))
    return score,pairs,work

def tiny():
    kernel()
    r=rng('departure')
    stats=Counter()
    for h in range(6,15):
        for inv in (0,1):
            stop=r.randrange(100)
            n=5
            blocked=r.randrange(n)
            Q=c.generic(stop,inv,h,n,n-1)
            tr,_=c.uneven(h,r)
            g=[[Q[s][(t+blocked+1)%n] for t,s in enumerate(tr)] for j in range(2)]
            spans=[(0,1,1,3,h-4)]
            proj=tm.raw(g,spans,stop,inv,blocked,n=n,name='depart')
            wide.prepare(g,blocked,Q,proj,False)
            paths=[]
            for mask in range(1<<(h-1)):
                cuts=[0]+[j for j in range(1,h) if mask>>(j-1)&1]+[h]
                if any(b-a==1 and b<h for a,b in zip(cuts,cuts[1:])):continue
                path=[a for a,b in zip(cuts,cuts[1:]) for i in range(a,b)]
                z=[[Q[s].index(x) for x,s in zip(row,path)] for row in g]
                if c.failures(z,blocked) or not holes.ok(z,spans,set()):continue
                paths.append(path)
            for q in (1,2,3):
                b=bytes(r.randrange(q) for i in range(h))
                score,pair,_=solve_min(b,b,q)
                assert all(x in paths for x in pair)
                assert min(price(p,b,q) for p in paths)==score
                stats['paths']+=len(paths)
                stats['rules']+=1
                stats['positive']+=score>0
    assert stats['positive']
    return stats

def arm(wire,decks,cell,x,exception=None):
    tic=time.process_time()
    stop,frame,inv=cell
    h=max(map(len,wire))-frame
    wide.build(wire,decks,cell,x,exception)
    results={}
    checks={}
    work=[]
    for rule in RULES:
        b=bins(stop,h,rule)
        score,pairs,stats=solve_min(b,bins2(stop,h,rule),rule[-1])
        assert score>=1
        results[name(rule)]=score
        work.append(stats)
        for tr in pairs:
            path=tuple(tr)
            if path not in checks:
                if exception is None:checks[path]=verify(wire,decks,cell,tr)
                else:checks[path]=holes.verify(wire,decks,cell,tr,exception)
    return dict(cell=cell,exception=exception,scores=results,checked=len(checks),work=work,cpu=time.process_time()-tic)

def run(eyes):
    start=time.monotonic()
    t=time.process_time()
    mode='eyes' if eyes else 'controls'
    rows=preflight()
    chk=read('depart_controls')['tiny'] if eyes else tiny()
    print('tiny',chk,flush=True)
    ref=read(mode)['packets']
    packets=[]
    singles=read('wider_'+mode)['packets']
    tags=[('eyes',rows,w.DECKS)] if eyes else list(controls(rows))
    for (tag,wire,decks),packet,prior in zip(tags,ref,singles):
        assert tag==packet['tag']==prior['tag']
        cases=[]
        for x in packet['cases']:
            if not x['ways']:continue
            if 'alias' in x:
                cases.append(dict(alias=x['alias'],cell=x['cell']))
                continue
            cell=tuple(x['cell'])
            rec=arm(wire,decks,cell,x)
            refcase=next(p for p in prior['cases'] if p['cell']==x['cell'])
            assert refcase['hits'] and 'single' in refcase
            for i,v in refcase['single'].items():
                s=arm(wire,decks,cell,v['ways'],int(i))
                assert all(s['scores'][k]>=v0 for k,v0 in rec['scores'].items())
                cases.append(s)
            print(tag,x['cell'],min(rec['scores'].values()),round(rec['cpu'],2),round(time.process_time()-t,2),flush=True)
            cases.append(rec)
            assert time.process_time()-t<(120 if not eyes else 480)
        packets.append(dict(tag=tag,cases=cases))
        save('depart_'+mode,dict(packets=packets,tiny=chk,cpu=time.process_time()-t,wall=time.monotonic()-start))

if __name__=='__main__':run(sys.argv[1]=='eyes')
