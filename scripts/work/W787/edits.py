"""Follow-up 2. Compare independent alignment screens with tiny exact answers."""
from common import *
from w787 import packets
import hashlib
import resource

fn=C.CDLL(str(TMP/'alignment.dylib')).alignments
fn.argtypes=[C.c_int,C.c_char_p,C.c_int,C.c_void_p,C.c_int,C.c_void_p,C.c_int,C.c_int,C.c_void_p]
fn.restype=C.c_uint64


def test(other,book,idx,d,k):
    n=len(d)
    assert d.shape==(n,82) and d.dtype==np.uint8 and d.flags.c_contiguous
    assert idx.dtype==np.int32 and idx.flags.c_contiguous
    out=np.empty(len(idx),np.uint8)
    nodes=fn(other,book,len(book),idx.ctypes.data,len(idx),d.ctypes.data,n,k,out.ctypes.data)
    return out,nodes


def lookup(c,w):
    a,b=tables(c,w)
    n=len(w)-c.start
    d=np.zeros((n,82),np.uint8)
    e=np.zeros_like(d)
    for t in range(n):
        size=1<<min(t,3)
        for h in range(size,2*size):
            d[t,a[32*t+2*h]]=1
        for h in range(0,8,8//size):
            e[t,b[16*t+2*h]]=1
    assert np.array_equal(d,e)
    return d,e


def tiny_gold(text,d,k):
    # All columns, then ordinary edit distance DP with position-specific
    # zero substitution costs. No reset or diagonal frontier.
    n=len(d)
    m=len(text)
    for cols in it.product(range(3),repeat=3):
        cost=list(range(m+1))
        for t in range(n):
            new=[t+1]
            for i,c in enumerate(text):
                same=d[t,cols[c]]
                new.append(min(new[-1]+1,cost[i+1]+1,cost[i]+int(not same)))
            cost=new
        if min(cost[n-k:])<=k:
            return True
    return False


def controls(data):
    r=rng('gaps')
    total=[0,0,0]
    idx=np.array([0],np.int32)
    for i in range(1200):
        k=i%5
        n=r.randrange(5,16)
        m=r.randrange(n,n+k+1)
        x=bytes(r.choices(range(3),k=m))
        d=np.zeros((n,82),np.uint8)
        for v in d:
            v[r.randrange(3)]=1
            if r.random()<0.3:
                v[r.randrange(3)]=1
        gold=tiny_gold(x,d,k)
        a,b=[test(other,x,idx,d,k)[0][0] for other in (0,1)]
        assert a==b and (a==2)==gold,(i,n,m,k,a,b,gold)
        total[a]+=1
    good=0
    for book,start,cls in data.values():
        for i,c in enumerate(CELLS):
            member=cls[i%len(cls)]
            alphabet=len(member)
            for k in range(5):
                for change in ('insert','drop','replace','joint'):
                    base=int(r.choice(start[:-10]))
                    L=64+({'insert':-k,'drop':k}.get(change,0))
                    x=book[base:base+L]
                    assert len(x)==L
                    y=list(x)
                    if change=='joint':
                        for j in range(k//2):
                            y.pop(r.randrange(len(y)))
                            y.insert(r.randrange(len(y)+1),r.randrange(alphabet))
                        if k%2:
                            y[0]=(y[0]+1)%alphabet
                    else:
                        for _ in range(k):
                            if change=='drop':
                                y.pop(r.randrange(len(y)))
                            elif change=='insert':
                                y.insert(r.randrange(len(y)+1),r.randrange(alphabet))
                            else:
                                h=r.randrange(64)
                                y[h]=(y[h]+1)%alphabet
                    assert len(y)==64
                    cols=r.sample(range(82),alphabet)
                    tape=bytes(r.choices(range(2),k=64))
                    w=physical(c,c.frame(0),y,member,cols,tape)
                    for other,d in enumerate(lookup(c,w)):
                        assert test(other,book,np.array([base],np.int32),d,k)[0][0]==2
                    good+=1
    return dict(tiny_hist=total,plants=good)


def main(other):
    resource.setrlimit(resource.RLIMIT_CPU,(1050,1050))
    start=time.perf_counter()
    data=books()
    check=controls(data)
    print(other,check,flush=True)
    records={}
    nodes=0
    for tag,W,cells in packets():
        hist={}
        digest=hashlib.sha256()
        for c in cells:
            for i in (0,6):
                wire=W[i][:c.start+64]
                d=lookup(c,wire)[other]
                for lang,(book,idx,_) in data.items():
                    out,count=test(other,book,idx,d,4)
                    nodes+=count
                    digest.update(out)
                    hist[f'{lang}/{c.name}/E{1+i//2}']=np.bincount(out,minlength=3).tolist()
        records[tag]=dict(digest=digest.hexdigest(),cells=hist)
        print(other,tag,round(time.process_time(),2),np.sum(list(hist.values()),axis=0),
              nodes,digest.hexdigest()[:10],flush=True)
    save(['forward','backward'][other],dict(tests=check,packets=records,nodes=nodes,
                     cpu_s=time.process_time(),wall_s=time.perf_counter()-start))


if __name__=='__main__':
    main(int(sys.argv[1]))
