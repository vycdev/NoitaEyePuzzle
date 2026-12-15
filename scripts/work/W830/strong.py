"""Follow-up 4 extension. Check remaining factors and trailing word."""
from base import *
import powers
import sys

lib=C.CDLL(str(TMP/'strong.dylib'))
lib.strong.argtypes=[ptr,ptr,ptr,ip,ip,ptr,ptr,ip,ip,vp,C.c_double]
lib.strong.restype=ip
powers.WORDS=True

def both(m,a,t,w,rem):
    stats=(C.c_uint64*2)()
    hits=[]
    for r in range(2):
        tic=time.process_time()
        v=lib.strong(m.b,m.s,m.q,len(m.b),a,t,w,len(t),r,stats,rem[r])
        rem[r]-=time.process_time()-tic
        if v<0 or rem[r]<0: raise TimeoutError
        hits.append(v)
    assert hits[0]==hits[1]
    return hits[0],list(stats)

def exercise():
    start=time.process_time()
    count=Counter()
    rand=rng('suffix')
    for n in (3,5):
        a=2
        for t in (bytes([0,1,0,1,0]),bytes([0,0,1,0,0])):
            b,q=[bytes(rand.sample(range(n),n)) for _ in range(2)]
            s=bytes(list(range(1,n))+[0])
            m=Model('',b,s,q,())
            admitted=set()
            for rx,rs,d,h,k,j in itertools.product(range(n),repeat=6):
                deck=b[h:]+b[:h]
                vals=iter((k,j))
                y=[]
                for x in t:
                    if x==0:
                        y.append(deck[rx])
                        deck=deck[d:]+deck[:d]
                    else:
                        y.append(deck[rs])
                        deck=bytes(deck[j] for j in q)
                        shift=next(vals)
                        deck=deck[shift:]+deck[:shift]
                admitted.add(bytes(y))
            for w in itertools.product(range(n),repeat=len(t)):
                ok,_=both(m,a,t,bytes(w),[10.,10.])
                assert bool(ok)==(bytes(w) in admitted)
                count['exact']+=1
                count['accepted']+=ok
    for _ in range(1200):
        n=rand.choice([3,5,6,7,10])
        a=rand.randint(2,min(n,6))
        b,q=[bytes(rand.sample(range(n),n)) for _ in range(2)]
        if n==10:
            s=bytes([1,2,3,4,0,6,7,5,9,8])
        else:
            s=bytes(list(range(1,n))+[0])
        m=Model('',b,s,q,())
        t=bytes(rand.choices(range(a),k=rand.randint(3,14)))
        w=bytes(rand.choices(range(n),k=len(t)))
        ok,_=both(m,a,t,w,[10.,10.])
        count['mixed']+=1
        count['mixed_ok']+=ok
    for a,(book,starts,_) in books().items():
        for m in menu()[0]:
            if m.name.startswith('D9'): continue
            o=rand.choice(starts)
            order=old.Rings(m.b,m.s).order
            t=book[o:o+64]
            move=[old.power(m.s,rand.randrange(order)) for _ in range(a-1)]
            deck=m.b
            slots=rand.sample(range(83),a)
            w=[]
            def extra(b):
                return bytes(b[i] for i in old.power(m.s,rand.randrange(order)))
            prior=old.power(m.s,rand.randrange(order))
            deck=extra(deck)
            for x in t:
                w.append(deck[slots[x]])
                if x==a-1:
                    deck=extra(bytes(deck[prior[i]] for i in m.q))
                else:
                    deck=bytes(deck[i] for i in move[x])
            ok,_=both(m,a,t,bytes(w),[15.,15.])
            assert ok
            count['full']+=1
    print(count,flush=True)
    save('strongcheck',dict(cpu=time.process_time()-start,counts=count))

def locate(rows,models,cells,other,rem):
    # Rebuild sparse pass lists from supplied excerpts in priority order.
    # Agreement of the full 0/1-vector digest ensures no pass is omitted.
    cache={}
    order={}
    result={}
    for name,pair in sorted(cells.items(),key=lambda z:z[1][0][1]):
        if not pair[0][1]: continue
        if name in other:
            assert [v[:4] for v in pair]==[v[:4] for v in other[name]]
        _,a,move,frame=name.split('/')
        a=int(a);f=int(frame[1:])
        m=models[move]
        book,starts,_=books()[a]
        assert move.startswith(('D.','D1.'))
        w=rows[0][f:f+64]
        n,h,p,digest=pair[0][:4]
        if a not in order:
            def priority(i):
                t=book[starts[i]:starts[i]+64]
                complete=t[:t.rfind(bytes([a-1]))+1]
                return len(complete)-complete.count(a-1)-len(set(complete))
            order[a]=sorted(range(n),key=priority)
        tic=time.process_time()
        if digest not in cache:
            selected=[]
            for j in range(0,n,128):
                ids=order[a][j:j+128]
                bits,_,_=powers.local(1,m,a,book,[starts[i] for i in ids],w,tic+rem[1])
                selected.extend(i for i,v in zip(ids,bits) if v)
                if len(selected)>=h: break
            assert len(selected)==h
            cache[digest]=selected
        selected=cache[digest]
        bits=bytearray(n)
        for i in selected: bits[i]=1
        assert sha(bits)==digest and n==len(starts) and sum(bits)==h
        rem[1]-=time.process_time()-tic
        checks=[]
        for i in selected:
            t=book[starts[i]:starts[i]+64]
            for r in (0,1):
                tic=time.process_time()
                assert powers.local(r,m,a,t,[0],w,tic+rem[r])[0]==b'\1'
                rem[r]-=time.process_time()-tic
            ok,stats=both(m,a,t,w,rem)
            checks.append([ok,stats,64-t.rfind(bytes([a-1]))-1,t.count(a-1)])
        result[name]=[digest,checks]
        print(name,checks,rem,flush=True)
    return result

def run(limit):
    rem=[limit,limit]
    a,b=[json.loads((OUT/f'word_full_{r}.json').read_text())['cells'] for r in (0,1)]
    rows,_=old.common.messages()
    data=locate(rows,{m.name:m for m in menu()[0]},b,a,rem)
    save('strong',dict(cells=data,cpu=[limit-x for x in rem]))

if __name__=='__main__':
    if sys.argv[1]=='practice': exercise()
    else: run(float(sys.argv[1]))
