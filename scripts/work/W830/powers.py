"""Free nonspace steps. Local decision only, on supplied text."""
from base import *
import sys
import math
FAST=True
WORDS=False

def local(route,m,a,book,starts,w,deadline):
    lib=C.CDLL(str(TMP/('power.dylib' if route==0 else 'other.dylib')))
    fn=lib.power_a if route==0 else lib.power_b
    if WORDS:
        lib=C.CDLL(str(TMP/('word.dylib' if route==0 else 'lazy.dylib')))
        fn=lib.word_a if route==0 else lib.word_b
    fn.argtypes=[ptr,ptr,ptr,ip,ip,ptr,vp,ip,ptr,ip,vp,vp,C.c_double,ip]
    fn.restype=ip
    N=len(starts)
    out=C.create_string_buffer(N)
    stats=(C.c_uint64*4)()
    assert len(w)<=64 and min(starts)>=0 and max(starts)+len(w)<=len(book)
    mod=fn(m.b,m.s,m.q,len(m.b),a,book,(ip*N)(*starts),N,w,len(w),out,stats,deadline-time.process_time(),int(FAST))
    if mod<0 or time.process_time()>=deadline:
        raise TimeoutError
    return out.raw,mod,list(stats)

def exercise(route):
    start=time.process_time()
    rand=rng('word' if WORDS else 'unbounded')
    n=0
    def trial(m,a,t):
        nonlocal n
        order=old.Rings(m.b,m.s).order
        key=rand.sample(range(len(m.b)),a)
        moves=[old.power(m.s,rand.randrange(order)) for _ in range(a-1)]+[m.q]
        deck=m.b
        if WORDS:
            extra=old.power(m.s,rand.randrange(order))
            deck=bytes(deck[j] for j in old.power(m.s,rand.randrange(order)))
        w=[]
        for x in t:
            w.append(deck[key[x]])
            if WORDS and x==a-1:
                deck=bytes(deck[j] for j in extra)
            deck=bytes(deck[j] for j in moves[x])
            if WORDS and x==a-1:
                deck=bytes(deck[j] for j in old.power(m.s,rand.randrange(order)))
        assert local(route,m,a,t,[0],bytes(w),time.process_time()+10)[0]==b'\1'
        n+=1
    for _ in range(600):
        size=rand.randrange(3,10)
        a=rand.randrange(2,size+1)
        while True:
            b,s,q=[bytes(rand.sample(range(size),size)) for _ in range(3)]
            if s!=bytes(range(size)):
                break
        t=bytes(rand.choices(range(a),k=rand.randrange(3,16)))
        trial(Model('',b,s,q,()),a,t)
    for a,(book,starts,_) in books().items():
        for m in menu()[0][:]:
            for _ in range(2):
                j=rand.choice(starts)
                trial(m,a,book[j:j+64])
    return dict(positive=n,cpu=time.process_time()-start)

def run(route,mode):
    data={'practice':exercise(route),'cells':{}}
    print(data['practice'],flush=True)
    rows,_=old.common.messages()
    models=[m for m in menu()[0] if '.12' in m.name]
    file=('word' if WORDS else 'power')+f'_{mode}_{route}'
    limits={'fast':60,'pilot':60,'controls':450,'full':1400}
    if WORDS: limits.update(controls=250,full=850)
    left=limits[mode]
    for tag,rr,head in packets(rows):
        if mode in ('pilot','fast') and tag!='matched': continue
        if mode=='controls' and tag in ('matched','full'): continue
        if mode=='full' and tag!='full': continue
        for a,(book,starts,_) in books().items():
            subset=starts if mode=='full' else starts[:1000]
            for m in models:
                if head is not None:
                    m=m._replace(b=bytes(m.b[j] for j in head)+m.b[74:])
                for f in (1,3):
                    name=f'{tag}/{a}/{m.name}/c{f}'
                    cell=[]
                    for side in (0,6):
                        start=time.process_time()
                        bits,p,stats=local(route,m,a,book,subset,rr[side][f:f+64],start+left)
                        dt=time.process_time()-start
                        left-=dt
                        hits=sum(bits)
                        cell.append([len(bits),hits,p,sha(bits),stats,dt])
                        if not hits: break
                    data['cells'][name]=cell
                    print(name,[(z[1],z[4][0],round(z[-1],4)) for z in cell],round(left,3),flush=True)
                    save(file,data)

if __name__=='__main__':
    FAST='slow' not in sys.argv
    WORDS='words' in sys.argv
    run(int(sys.argv[1]),sys.argv[2])
