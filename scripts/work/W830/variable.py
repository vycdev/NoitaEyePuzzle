"""Free step by visit and space direction by word."""
from base import *
mod=C.CDLL(str(TMP/'variable.dylib'))
mod.variable.argtypes=[ptr,ptr,ptr,ip,ip,ptr,vp,ip,ptr,ip,ip,vp,vp,C.c_double]
mod.variable.restype=ip

def check(m,a,book,starts,w,rem):
    assert max(starts)+len(w)<=len(book)
    copies=[]
    cost=[]
    for r in range(2):
        N=len(starts)
        out=C.create_string_buffer(N)
        visits=C.c_uint64()
        tic=time.process_time()
        fail=mod.variable(m.b,m.s,m.q,len(m.b),a,book,(ip*N)(*starts),N,w,len(w),r,out,C.byref(visits),rem[r])
        dt=time.process_time()-tic
        rem[r]-=dt
        if fail or rem[r]<=0: raise TimeoutError
        copies.append(out.raw)
        cost.append([visits.value,dt])
    assert copies[0]==copies[1]
    return copies[0],cost

def oracle(m,t,w,a):
    actions=[old.power(m.s,i) if i>=0 else old.power(inv(m.s),-i) for i in range(-2,3)]+[m.q,inv(m.q)]
    paths=defaultdict(lambda:[set() for _ in t])
    total=0
    exact=False
    for moves in itertools.product(*(range(5,7) if x==a-1 else range(5) for x in t)):
        tag=[]
        deck=m.b
        slots=[]
        h=0
        for g,i in zip(w,moves):
            slots.append(deck.index(g))
            deck=bytes(deck[j] for j in actions[i])
            if i>=5:
                tag.append((h,i))
                h=0
            else:
                h+=i-2
        for row,v in zip(paths[tuple(tag)],slots): row.add(v)
        total+=1
        exact|=len(set(zip(t,slots)))==len(set(t))
    ok=any(all(set.intersection(*(row for x,row in zip(t,rows) if x==u)) for u in set(t))
           for rows in paths.values())
    assert ok or not exact
    return ok,exact,total

def practice():
    tic=time.process_time()
    rand=rng('variable')
    totals=Counter()
    for _ in range(300):
        n=rand.randint(3,8)
        m=Model('',*[bytes(rand.sample(range(n),n)) for _ in range(3)],())
        a=rand.randint(2,min(n,4))
        L=rand.randint(3,5)
        t=bytes(rand.choices(range(a),k=L))
        w=bytes(rand.choices(range(n),k=L))
        ok,exact,total=oracle(m,t,w,a)
        assert check(m,a,t,[0],w,[10.,10.])[0][0]==ok
        totals['tiny']+=1
        totals['exact']+=exact
        totals['relaxed']+=ok
        totals['assignments']+=total
    for a,(book,starts,_) in books().items():
        for m in menu()[0]*2:
            slots=rand.sample(range(83),a)
            i=rand.choice(starts)
            t=book[i:i+64]
            deck=m.b
            w=[]
            spaces=0
            for x in t:
                w.append(deck[slots[x]])
                if x==a-1:
                    spaces+=1
                    step=m.q if spaces%2 else inv(m.q)
                else:
                    d=rand.randrange(-2,3)
                    step=old.power(m.s,d) if d>=0 else old.power(inv(m.s),-d)
                deck=bytes(deck[r] for r in step)
            assert spaces>=2 and check(m,a,book,[i],bytes(w),[10.,10.])[0][0]
            totals['legal']+=1
    return dict(cpu=time.process_time()-tic,counts=totals)

def run():
    data=dict(practice=practice(),packets={})
    print(data['practice'],flush=True)
    rows,_=old.common.messages()
    rem=[[45.,45.],[90.,90.]]
    for tag,rr,head in packets(rows):
        clock=int(tag in ('matched','full'))
        cells={}
        for a,(book,starts,_) in books().items():
            subset=starts if tag=='full' else starts[:1000]
            for m in menu()[0]:
                if not m.name.endswith('.12+'): continue
                if head is not None:
                    m=m._replace(b=bytes(m.b[j] for j in head)+m.b[74:])
                for f in (1,3):
                    name=f'{a}/{m.name}/c{f}'
                    cell=[]
                    for side in (0,6):
                        bits,cost=check(m,a,book,subset,rr[side][f:f+64],rem[clock])
                        cell.append([len(bits),sum(bits),sha(bits),cost])
                        if not sum(bits): break
                    cells[name]=cell
        data['packets'][tag]=cells
        print(tag,rem[clock],sum(c[0][1] for c in cells.values()),flush=True)
        save('variable',data)
if __name__=='__main__': run()
