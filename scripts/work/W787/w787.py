"""One independently rerunnable traversal per implementation. Anonymous counts only."""
from common import *
import collections
import hashlib
import resource


def packets():
    w=M.wires()
    assert w==list(map(bytes,S.w9.load_wires()))==list(map(bytes,S.w21.load_trigrams()))
    assert w==list(map(bytes,S.w21.load_messages()))
    assert S.deals()==S.w21.decks()
    yield 'eye',w,CELLS
    for family,n in [('label',83),('head',74)]:
        r=rng(family)
        for rep in range(8):
            p=list(range(n))
            r.shuffle(p)
            if family=='label':
                W=[wire[:1]+wire[1:].translate(bytes(p)+bytes(range(n,256))) for wire in w]
                cells=CELLS
            else:
                W=w
                cells=[c._replace(B=bytes(c.B[j] for j in p)+c.B[74:]) for c in CELLS]
            yield family+str(rep),W,cells


def one(eng,src,c,wire,m,first,tab,digest,hist):
    book,idx,_=src
    fixed=ROWS[c.name][1]
    if tab is None:
        res=np.zeros((len(idx),2),np.uint8)
    else:
        res=eng.scan(book,idx,m,tab,fixed)
    digest.update(res)
    assert (res[:,0]<=res[:,1]).all() and res.max()<=64
    out=[]
    win=np.flatnonzero(res[:,1]>=first)
    for j in win:
        i=int(idx[j])
        for a,N in enumerate(res[j]):
            # A longer witness also checks all shorter checkpoints.
            n=int(N)
            if n<first:
                continue
            x=book[i:i+n]
            e=events(eng.name,x,m,tab)
            tape=eng.decide(e,n) if a else fixed
            assert tape is not None
            replay(c,[wire],[x],m,e,tape)
    for a in range(2):
        freq=np.bincount(res[:,a],minlength=65)
        hist[a]+=freq
        counts=[int(freq[t:].sum()) for t in (first,40,64)]
        out.append([int(res[:,a].max()),*counts])
    pool=collections.Counter()
    for j in np.flatnonzero(res[:,1]==64):
        i=int(idx[j])
        pool[book[i:i+64]]+=1
    return out,pool


def join(eng,c,pools,m,tabs,wires):
    fixed=ROWS[c.name][1]
    total=len(pools[0])*len(pools[1])
    if total>CAP:
        raise RuntimeError('distinct join cap, UNKNOWN')
    counts=[0,0,0,0]
    for x,y in it.product(*pools):
        e=events(eng.name,x,m,tabs[0])+events(eng.name,y,m,tabs[1])
        sol=eng.decide(e,64)
        ok=evaluate(e,fixed) is not None
        assert not ok or sol is not None
        for a,tape in enumerate([fixed if ok else None,sol]):
            if tape is not None:
                replay(c,wires,[x,y],m,e,tape)
                counts[a*2]+=1
                counts[a*2+1]+=pools[0][x]*pools[1][y]
    return [total,*counts]


def packet(eng,srcs,tag,W,cells):
    d=hashlib.sha256()
    cellsout={}
    hist=np.zeros((2,2,65),dtype=np.int64)
    assert len({(c.B,tuple(sorted(c.rows)),c.start) for c in cells})==12
    impossible=[]
    for c in cells:
        wires=[W[i][:c.start+64] for i in [0,6]]
        tabs=[]
        for wire in wires:
            if c.start==1 and wire[1]==c.B[0]:
                impossible.append(c.name)
                tabs.append(None)
            else:
                tabs.append(tables(c,wire)[eng.j])
        for lang,src in srcs.items():
            for j,m in enumerate(src[2]):
                row=[]
                pools=[]
                for b in range(2):
                    data,pool=one(eng,src,c,wires[b],m,[24,20][b],tabs[b],d,hist[b])
                    row.extend(data)
                    pools.append(pool)
                row.append(join(eng,c,pools,m,tabs,wires))
                cellsout[f'{lang}/{c.name}/{j}']=row
    assert len(cellsout)==216
    return dict(boundary_sha=d.hexdigest(),deletion_fail=impossible,cells=cellsout,
                first_failure=hist.tolist())


def main(arm):
    resource.setrlimit(resource.RLIMIT_CPU,(1500,1500))
    started=time.perf_counter()
    eng=Engine(arm)
    src=books()
    info={l:[len(b),len(idx),len(set(b[i:i+64] for i in idx))] for l,(b,idx,_) in src.items()}
    result={}
    for tag,w,cells in packets():
        result[tag]=packet(eng,src,tag,w,cells)
        print(arm,tag,round(time.process_time(),2),result[tag]['boundary_sha'][:12],
              max(max(v[1][0],v[3][0]) for v in result[tag]['cells'].values()),flush=True)
    save(arm,dict(data=S.files(),classes=CLASSES,books=info,packets=result,
                  cpu_s=time.process_time(),wall_s=time.perf_counter()-started))


if __name__=='__main__':
    main(sys.argv[1])
