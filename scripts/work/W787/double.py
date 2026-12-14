"""Follow-up 5. Two reusable columns and arbitrary fixed depth."""
from common import *
from memory import traces
from w787 import packets
import resource
import hashlib

lib=C.CDLL(str(TMP/'two.dylib'))
for fn in [lib.disjoint,lib.condition]:
    fn.argtypes=[C.c_char_p,C.c_int,C.c_void_p,C.c_int,C.c_char_p,C.c_char_p,
                 C.c_int,C.c_char_p,C.c_void_p]
    fn.restype=None


def solve(method,book,idx,m,trace):
    y,step=trace
    assert idx.flags.c_contiguous and idx.dtype==np.int32 and len(step)==164
    out=np.empty(len(idx),np.uint64)
    getattr(lib,method)(book,len(book),idx.ctypes.data,len(idx),m,y,len(y),step,out.ctypes.data)
    return out


def column_pair_plant(c,text,m,cols,tape):
    # Physical lists and switch-selected injective tables.
    prev=c.previous()
    out=bytearray(c.frame(0))
    for t,x in enumerate(text):
        history=[m[z]^tape[t] for z in text[max(0,t-c.width):t]]
        prev=M.physical(c,prev,history)[cols[tape[t]][x]]
        out.append(prev)
    return bytes(out)


def controls(data):
    r=rng('tables')
    cases=hits=0
    idx=np.array([0],np.int32)
    for i in range(256):
        n=r.randint(5,15)
        size=r.randint(3,8)
        text=bytes(r.choices(range(3),k=n))
        m=bytes(r.choices(range(2),k=3))
        y=bytes(r.choices(range(size),k=n))
        step=b''.join(bytes(r.sample(range(size),size))+bytes(82-size) for _ in range(2))
        expected=0
        for depth in range(n):
            opts={x:[] for x in set(text)}
            for t,x in enumerate(text):
                v=[y[t],y[t]]
                for a in text[max(t-depth,0):t]:
                    for b in (0,1):
                        v[b]=step[82*(m[a]^b)+v[b]]
                opts[x].append(set(v))
            if all(any(all(row.intersection(pair) for row in rows)
                       for pair in it.combinations(range(size),2)) for rows in opts.values()):
                expected|=1<<depth
        for method in ('disjoint','condition'):
            assert int(solve(method,text,idx,m,(y,step))[0])==expected
        cases+=n
        hits+=expected.bit_count()
    physical_count=0
    for book,start,cls in data.values():
        for i,c in enumerate(CELLS):
            m=cls[i%9]
            for depth in range(64):
                x=int(r.choice(start))
                text=book[x:x+64]
                tape=bytes(r.choices(range(2),k=64))
                cols=[r.sample(range(82),len(m)) for _ in (0,1)]
                w=column_pair_plant(c._replace(width=depth),text,m,cols,tape)
                for j,method in enumerate(('disjoint','condition')):
                    mask=int(solve(method,text,idx,m,traces(c,w)[j])[0])
                    assert mask>>depth&1
                    if j:
                        assert mask==first
                    first=mask
                physical_count+=1
    return dict(short=cases,short_yes=hits,plants=physical_count)


def main(method):
    # A full clean traversal needs no checkpoint. If a local process
    # stops early, retain only the complete terminal totals and process
    # the remaining packets under the unspent part of the same CPU cap.
    resume=len(sys.argv)>2 and sys.argv[2]=='--resume'
    bound=115 if resume else (600 if method=='disjoint' else 660)
    resource.setrlimit(resource.RLIMIT_CPU,(bound,bound))
    start=time.perf_counter()
    data=books()
    previous={}
    if resume:
        import ast
        assert method=='disjoint'
        first,*lines=(TMP/'checkpoint.txt').read_text().splitlines()
        check=ast.literal_eval(first.split(' ',1)[1])
        for line in lines:
            who,tag,used,passed=line.split()
            assert who==method and tag not in previous
            previous[tag]=[float(used),int(passed)]
    else:
        check=controls(data)
    print(method,check,flush=True)
    records={}
    for tag,W,cells in packets():
        if tag in previous:
            continue
        hist={}
        dig=hashlib.sha256()
        for c in cells:
            for i in (0,6):
                w=W[i][:c.start+64]
                trace=traces(c,w)[int(method=='condition')]
                for lang,(book,idx,classes) in data.items():
                    key=f'{lang}/E{1+i//2}'
                    total=hist.setdefault(key,[0]*64)
                    for m in classes:
                        ans=solve(method,book,idx,m,trace)
                        dig.update(ans)
                        for value in ans[ans!=0]:
                            mask=int(value)
                            while mask:
                                total[(mask&-mask).bit_length()-1]+=1
                                mask&=mask-1
        records[tag]=dict(counts=hist,sha=dig.hexdigest())
        print(method,tag,round(time.process_time(),2),sum(map(sum,hist.values())),flush=True)
    save(method,dict(tests=check,packets=records,terminal=previous,
                     cpu_s=(500 if resume else 0)+time.process_time(),
                     wall_s=time.perf_counter()-start))


if __name__=='__main__':
    main(sys.argv[1])
