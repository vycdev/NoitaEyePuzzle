"""Follow-up 4: a repeated-letter test covering every fixed history depth."""
from common import *
from w787 import packets
import forks787 as forks
import resource
import hashlib

lib=C.CDLL(str(TMP/'depth.dylib'))
for fn in [lib.repeats,lib.depths]:
    fn.argtypes=[C.c_char_p,C.c_int,C.c_void_p,C.c_int,C.c_char_p,C.c_char_p,
                 C.c_int,C.c_char_p,C.c_void_p]
    fn.restype=None
lib.returns.argtypes=[C.c_int,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p,
                      C.c_char_p,C.c_void_p,C.c_char_p,C.c_void_p]
lib.returns.restype=None


def traces(c,w):
    y=bytes(S.w21.y_sd(list(c.B),list(w),c.start)[0])
    z=bytearray()
    last=c.B[0] if c.start==1 else w[2]
    for g in w[c.start:]:
        assert g!=last
        z.append(c.B.index(g)-(c.B.index(last)<c.B.index(g)))
        last=g
    assert y==z
    step=b''.join(bytes(map(row.index,range(82))) for row in c.rows)
    raw=ROWS[c.name][0]
    other=b''.join(bytes(map(p.index,range(82))) if c.direction=='g' else p for p in raw)
    assert step==other
    return (y,step),(bytes(z),other)


def scan(method,book,idx,m,trace):
    y,step=trace
    assert idx.flags.c_contiguous and idx.dtype==np.int32 and len(step)==164
    out=np.empty(len(idx),np.uint64)
    getattr(lib,method)(book,len(book),idx.ctypes.data,len(idx),m,y,len(y),step,out.ctypes.data)
    return out


def exhaustive(text,member,trace):
    y,T=trace
    ok=0
    for depth in range(len(text)):
        possible=False
        for tape in it.product(range(2),repeat=len(text)):
            d={}
            for t,x in enumerate(text):
                v=y[t]
                for prev in text[max(t-depth,0):t]:
                    v=T[82*(member[prev]^tape[t])+v]
                if d.setdefault(x,v)!=v:
                    break
            else:
                possible=True
        if possible:
            ok|=1<<depth
    return ok


def controls(data):
    r=rng('memory')
    gold=cases=matched=0
    idx=np.array([0],np.int32)
    for book,start,cls in data.values():
        for i,c in enumerate(CELLS):
            m=cls[i%9]
            cols=r.sample(range(82),len(m))
            for depth in range(64):
                x=int(r.choice(start))
                text=book[x:x+64]
                tape=bytes(r.choices(range(2),k=64))
                w=physical(c._replace(width=depth),c.frame(0),text,m,cols,tape)
                for j,method in enumerate(('depths','repeats')):
                    tr=traces(c,w)[j]
                    bits=int(scan(method,text,idx,m,tr)[0])
                    assert bits>>depth&1
                    if j:
                        assert bits==prev
                    prev=bits
                cases+=1
                if depth<8:
                    sample=text[:8]
                    q=tr[0][:8],tr[1]
                    for p in (sample,bytes(r.choices(range(4),k=8))):
                        expected=exhaustive(p,m,q)
                        for method in ('depths','repeats'):
                            assert int(scan(method,p,idx,m,q)[0])==expected
                        matched+=expected.bit_count()
                        gold+=8
    return dict(physical=cases,short=gold,short_yes=matched)


def run(method):
    resource.setrlimit(resource.RLIMIT_CPU,(390,390))
    start=time.perf_counter()
    data=books()
    check=controls(data)
    print(method,check,flush=True)
    records={}
    for tag,W,cells in packets():
        hist={}
        dig=hashlib.sha256()
        for c in cells:
            for i in (0,6):
                w=W[i][:c.start+64]
                trace=traces(c,w)[int(method=='repeats')]
                for lang,(book,idx,classes) in data.items():
                    key=f'{lang}/E{1+i//2}'
                    total=hist.setdefault(key,[0]*64)
                    for m in classes:
                        ans=scan(method,book,idx,m,trace)
                        dig.update(ans)
                        for value in ans[ans!=0]:
                            mask=int(value)
                            while mask:
                                total[(mask&-mask).bit_length()-1]+=1
                                mask&=mask-1
        records[tag]=dict(counts=hist,sha=dig.hexdigest())
        print(method,tag,round(time.process_time(),2),sum(map(sum,hist.values())),flush=True)
    save(method,dict(tests=check,packets=records,cpu_s=time.process_time(),
                     wall_s=time.perf_counter()-start))


def fork_check():
    resource.setrlimit(resource.RLIMIT_CPU,(180,180))
    primary=json.loads((OUT/'forks.json').read_bytes())['cells']
    result={}
    for lang,src in books().items():
        for k in range(1,5):
            x,y,cols,free=forks.sample(lang,k,src)
            for c in CELLS:
                initial=0 if c.start==1 else c.B.index(5)
                fixed=np.tile(np.frombuffer(ROWS[c.name][1],np.uint8),(len(x),1))
                for j,m in enumerate(src[2]):
                    for arm,bits in [('fixed',fixed),('free',free)]:
                        out=np.empty_like(x)
                        lib.returns(len(x),len(m),initial,x.ctypes.data,y.ctypes.data,
                                    cols.ctypes.data,m,bits.ctypes.data,b''.join(c.rows),out.ctypes.data)
                        tag=f'{lang}/{c.name}/{j}/{arm}/{k}'
                        assert np.bincount(out[:,3]).tolist()==primary[tag][3]
                        # Check another depth per cell by reconstructing both lists.
                        depth=(k+17*j+11*CELLS.index(c)+int(arm=='free'))%64
                        cell=c._replace(width=depth)
                        a,b=[physical(cell,c.frame(0),s[0],m,cols[0],bits[0])[c.start+20:]
                             for s in (x,y)]
                        assert out[0,depth]==next((t for t in range(40)
                                                   if a[t:t+4]==b[t:t+4]),40)
                        med=np.median(out,axis=0)
                        assert np.all(2*med==np.rint(2*med))
                        # Store twice each median as integers. Split by language.
                        result[tag]=[(2*med).astype(int).tolist(),(out<=4).sum(0).tolist()]
            print(lang,k,round(time.process_time(),2),flush=True)
        save('returns_'+lang,dict(cells=result,cpu_s_cumulative=time.process_time()))
        result={}


if __name__=='__main__':
    if sys.argv[1]=='forks':
        fork_check()
    else:
        run(sys.argv[1])
