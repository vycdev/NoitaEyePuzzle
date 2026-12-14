"""Follow-up 1. Count supported positions for arbitrary words of up to three rows."""
from common import *
from w787 import packets
import hashlib
import resource

lib=C.CDLL(str(TMP/'erase.dylib'))
for fn in [lib.masks,lib.tally]:
    fn.argtypes=[C.c_char_p,C.c_int,C.c_int,C.c_void_p,C.c_void_p]
    fn.restype=None


def allwords(c,wire):
    # W725 uses a literal 5 at c3. For relabelled packets the external
    # predecessor must be the actual relabelled c2, as in W721.
    ranks=S.w21.y_sd(list(c.B),list(wire),c.start)[0]
    if c.start==1 or wire[2]==5:
        assert bytes(ranks)==M.slots(c,wire)
    inverse=M.tables(c)[1:]
    positions=np.array([[p[y] for p in inverse] for y in ranks],np.int32)
    a=np.zeros((len(ranks),82),np.uint8)
    a[np.arange(len(ranks))[:,None],positions]=1
    # Alternative constructs full forward lists for every row word.
    raw=ROWS[c.name][0]
    prev=c.B[0] if c.start==1 else wire[2]
    b=np.zeros_like(a)
    for t,g in enumerate(wire[c.start:]):
        levels=[[v for v in c.B if v!=prev]]
        for j in range(3):
            new=[]
            for row in levels:
                b[t,row.index(g)]=1
                for p in raw:
                    if c.direction=='g':
                        L=[row[i] for i in p]
                    else:
                        L=[None]*82
                        for i,v in enumerate(row):
                            L[p[i]]=v
                    new.append(L)
            levels=new
        for row in levels:
            b[t,row.index(g)]=1
        prev=g
    assert np.array_equal(a,b)
    return a,b


def scores(method,book,A,tab):
    assert tab.shape==(64,82) and tab.dtype==np.uint8 and tab.flags.c_contiguous
    out=np.empty(len(book)-63,np.uint8)
    getattr(lib,method)(book,len(book),A,tab.ctypes.data,out.ctypes.data)
    return out


def controls(data):
    r=rng('erase')
    tiny=0
    for _ in range(24):
        alphabet=3
        text=bytes(r.randrange(alphabet) for _ in range(73))
        tab=np.zeros((64,82),np.uint8)
        for t in range(64):
            for z in r.sample(range(4),r.randint(1,4)):
                tab[t,z]=1
        gold=[64-max(sum(int(tab[t,cols[x]]) for t,x in enumerate(text[i:i+64]))
                     for cols in it.product(range(4),repeat=alphabet)) for i in range(10)]
        for method in ('masks','tally'):
            assert scores(method,text,alphabet,tab).tolist()==gold
        tiny+=len(gold)
    clean=damaged=0
    for lang,(book,idx,classes) in data.items():
        for i,c in enumerate(CELLS):
            j=r.choice(idx)
            x=book[j:j+64]
            m=classes[i%9]
            A=len(m)
            cols=r.sample(range(82),A)
            tape=bytes(r.choices([0,1],k=64))
            w=physical(c,c.frame(0),x,m,cols,tape)
            a,b=allwords(c,w)
            for k in range(0,33,4):
                y=bytearray(x)
                for t in r.sample(range(64),k):
                    y[t]=(y[t]+r.randrange(1,A))%A
                v=np.frombuffer(y,np.uint8)
                loss=64-sum(int(a[v==u].sum(0).max()) for u in set(y))
                assert 0<=loss<=k
                assert scores('masks',bytes(y),A,a)[0]==scores('tally',bytes(y),A,b)[0]==loss
                clean+=int(k==0)
                damaged+=int(k!=0)
    return [tiny,clean,damaged]


def main(method):
    resource.setrlimit(resource.RLIMIT_CPU,(1350,1350))
    start=time.perf_counter()
    data=books()
    tests=controls(data)
    print(method,tests,flush=True)
    records={}
    for tag,W,cells in packets():
        d=hashlib.sha256()
        results={}
        for c in cells:
            for i in (0,6):
                wire=W[i][:c.start+64]
                if c.start==1 and wire[1]==c.B[0]:
                    raise RuntimeError('invalid deletion')
                tab=allwords(c,wire)[int(method=='tally')]
                for lang,(book,idx,classes) in data.items():
                    sc=scores(method,book,len(classes[0]),tab)
                    d.update(sc)
                    mn=int(sc.min())
                    results[f'{lang}/{c.name}/E{1+i//2}']=[mn,int((sc==mn).sum()),int(sc[idx].min())]
        records[tag]=dict(scores_sha=d.hexdigest(),cells=results)
        print(method,tag,round(time.process_time(),2),min(x[0] for x in results.values()),
              d.hexdigest()[:10],flush=True)
    save(method,dict(tests=tests,packets=records,cpu_s=time.process_time(),
                     wall_s=time.perf_counter()-start))


if __name__=='__main__':
    main(sys.argv[1])
