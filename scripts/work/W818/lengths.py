"""Price every nonempty subset of nominal lengths, by two routes on the eyes."""
from timing import *
import hashlib

K=32768
def lengths(m):
    return [i for i in range(2,17) if m>>(i-2)&1]

def unpack_counts(out):
    return [out[2*i]+(out[2*i+1]<<64) for i in range(K)]

def digest(counts):
    return hashlib.sha256(b''.join(n.to_bytes(16,'little') for n in counts)).hexdigest()

def direct(wire,cell,pos,budget,lower=1,upper=K):
    fn=lib('lengths').repeat
    p=C.c_char_p
    i=C.c_int
    fn.argtypes=[p,p,i,p,i,i,i,p,i,i,C.c_double,C.c_void_p]
    out=(C.c_uint64*(2*K))()
    stop,frame,inv=cell
    g=c.body(wire,frame)
    b=bar(wire,w.DECKS[stop],frame)
    locs,reduced=locations(frame)
    flags=bytearray(len(wire)*N)
    if pos is None:spans=basis(frame)
    else:
        spans=reduced
        for v in locs[pos]:flags[v]=1
    end=fn(bytes(map(len,g)),w.flat(g),len(spans),w.flat(spans),stop,inv,b,bytes(flags),lower,upper,budget,out)
    return end,unpack_counts(out)

def minset(counts):
    return [i for i,x in enumerate(counts) if x and all(counts[i^(1<<(d-2))]==0 for d in lengths(i))]

def ranges(counts):
    return [[a,b,x] for a in range(2,17) for b in range(a,17)
            for x in [counts[(1<<(b-1))-(1<<(a-2))]] if x]

def tables(wire,decks,cell,pos,rec,check=False):
    d=project(wire,decks,cell,pos,name='lengths')
    assert d['ways']==rec['projection']['ways']
    fn=lib('lengths').menus
    fn.argtypes=[C.c_int,C.c_double,C.c_void_p,C.c_void_p]
    out=(C.c_uint64*(2*K))()
    h=max(map(len,wire))-cell[1]
    cap=1024 if check else 0
    tr=C.create_string_buffer(1+h*cap)
    num=fn(cap,5,tr,out)
    assert num>=0
    counts=unpack_counts(out)
    simple=minset(counts)
    if check:
        assert num==len(simple)
        for i,m in enumerate(simple):
            path=list(tr.raw[h*i:h*(i+1)])
            steps=list(Counter(path).values())
            assert set(steps[:-1])<=set(lengths(m)) and steps[-1]<=max(lengths(m))
            if pos is None:assert replay(wire,decks,cell,path,2)
            else:verify(wire,decks,cell,path,pos)
    k=min(len(lengths(m)) for m in simple)
    best=[m for m in simple if len(lengths(m))==k]
    assert rec['menu']==dict(minimum=k,menus=len(best),menu_paths=sum(counts[m] for m in best))
    drops=[counts[(K-1)^(1<<i)] for i in range(15)]
    data=dict(pos=pos,hash=digest(counts),passing=K-counts.count(0),minimal=len(simple),
              min_size=k,essential=[i+2 for i,x in enumerate(drops) if not x],
              ranges=ranges(counts))
    if check:data.update(drops=drops,all_minimal=[[lengths(m),counts[m]] for m in simple])
    return data

def run():
    t=time.process_time()
    ref=json.loads((OUT/'fast.json').read_text())['packets']
    rows=inputs()
    aliases={}
    data=[]
    for d,(tag,wire,decks) in zip(ref,list(controls(rows))+[('eyes',rows,w.DECKS)]):
        assert tag==d['tag']
        tic=time.process_time()
        cases=[]
        for rec in d['cases']:
            cell=tuple(rec['cell'])
            pos=rec['exception']
            key=(rec['source'],cell,pos)
            if key not in aliases:
                if tag!='eyes' and time.process_time()-t>23:aliases[key]=None
                else:aliases[key]=tables(wire,decks,cell,pos,rec,tag=='eyes')
            cases.append(dict(cell=cell,result=aliases[key]))
        data.append(dict(tag=tag,cases=cases,cpu=time.process_time()-tic))
        print(tag,round(time.process_time()-t,2),[(x['result']['essential'],x['result']['minimal']) for x in cases if x['result']],flush=True)
        save('lengths',dict(packets=data,cpu=time.process_time()-t))

def repeat():
    rows=inputs()
    cell=(83,1,1)
    t=time.process_time()
    results=[]
    for pos in (22,53,None):
        tic=time.process_time()
        end,counts=direct(rows,cell,pos,220)
        print(pos,end,round(time.process_time()-tic,2),flush=True)
        results.append(dict(pos=pos,end_exclusive=end,hash=digest(counts[:end]),cpu=time.process_time()-tic))
        save('restricted',dict(results=results,cpu=time.process_time()-t))

if __name__=='__main__':
    if sys.argv[1:]==['repeat']:repeat()
    else:run()
