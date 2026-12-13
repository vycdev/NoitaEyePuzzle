"""All ordered rival prefix lengths. Direct scan kernel checked by shifted bitsets."""
import subprocess
import time
from functools import lru_cache
from draws import *

HERE = running.Path(__file__).parent
KEYS = running.PAIRS
SIZES = [0,26,29]


def bands(books):
    for lang in ('EN','FI'):
        for band in DEVELOPMENT:
            yield lang+str(band.start), {n:books[lang][n] for n in band}


def audit_band(runos):
    # Bit j represents a candidate head at absolute offset j.
    stream = b''.join(runos.values())
    offsets = []
    legal = [0]*136
    for n,r in runos.items():
        base = len(offsets)
        offsets.extend((n,i) for i in range(len(r)))
        for t in range(1,136):
            legal[t] |= ((1 << max(0,len(r)-max(t,97)))-1) << base
    @lru_cache(maxsize=2048)
    def bits(chars):
        tr = bytes(int(x in chars) for x in range(256))
        return int(
            stream.translate(bytes(48+c for c in tr))[::-1],2)
    pop=bytes(bin(i).count('1') for i in range(256))
    def tally(x):
        return sum(x.to_bytes((x.bit_length()+7)//8,'little').translate(pop))
    best = [0]*3
    examples = [None]*3
    paths = [dict() for _ in SIZES]
    histogram = [[0]*136 for _ in SIZES]
    for pi,p in enumerate(KEYS):
        for qi,q in enumerate(KEYS):
            if p==q:
                continue
            live = [legal[1]]*3
            for t in range(1,136):
                src = audit.chart(*p,t%41)
                alt = audit.chart(*q,t%41)
                same = bytes(sorted(i for i,j in zip(src,alt) if i==j and i<29))
                letters = [bytes(sorted(i for i,j in zip(src,alt) if i<29 and j<n))
                           for n in SIZES[1:]]
                for k,chars in enumerate([same]+letters):
                    if not live[k]: continue
                    live[k] &= (bits(chars)>>t) & legal[t]
                    if live[k]:
                        histogram[k][t]+=tally(live[k])
                        if best[k]<t:
                            best[k]=t
                            examples[k]=[pi,qi,*offsets[(live[k]&-live[k]).bit_length()-1]]
                        if t==97: paths[k][pi,qi]={}
                        if t+1 in LENGTHS: paths[k][pi,qi][t+1]=live[k]
                if not any(live): break
    return dict(starts=tally(legal[1]),best=best,examples=examples,histogram=histogram,
                eligible=[tally(legal[n-1]) for n in LENGTHS],
                pairs=[len(d) for d in paths]),paths


def check_paths(paths,runos,lines):
    from collections import Counter
    counts=[Counter() for _ in paths]
    winners=[set() for _ in paths]
    sample=[None]*3
    stream=b''.join(runos.values())
    offsets=[(n,i) for n,r in runos.items() for i in range(len(r))]
    heads=[int(bytes(48+(v==h) for v in reversed(stream)),2) for h in range(29)]
    pending={(k,p,q,h) for k,d in enumerate(paths) for (p,q),sizes in d.items()
             if 136 in sizes for h,valid in enumerate(heads) if sizes[136]&valid}
    for line in lines:
        k,p,q,h,code,nodes,*loc=map(int,line.split()[1:])
        pending.remove((k,p,q,h))
        counts[k][['empty','interval','support','hit','cap'][code]]+=1
        if code==3:
            winners[k].add((p,q))
            sizes=paths[k][p,q]
            assert len(loc)==9
            plain=[]
            for l,i in zip(LENGTHS,loc):
                assert (sizes[l] & heads[h])>>i&1
                plain.append(list(stream[i:i+l]))
            assert all(i+l<=j for (i,l),(j,m) in zip(sorted(zip(loc,LENGTHS)),sorted(zip(loc,LENGTHS))[1:]))
            if sample[k] is None:
                wire=emit(plain,(*KEYS[p],h))
                packet_shape(wire)
                alt=audit.invert(wire,(*KEYS[q],h))
                assert audit.forward(alt,(*KEYS[q],h))==wire
                if k: assert max(map(max,alt))<SIZES[k]
                else: assert alt==plain
                sample[k]=[p,q,h,[offsets[i] for i in loc],hamming(plain,alt)]
    assert not pending
    return [dict(counts=dict(c),pairs=len(w),example=e) for c,w,e in zip(counts,winners,sample)]


if __name__=='__main__':
    start=time.process_time()
    books=sources()[0]
    result={}
    for name,r in bands(books):
        raw=subprocess.check_output([BULK/'windows'],input=b''.join(x+b'\n' for x in
            [bytes(c+65 for c in row) for row in r.values()]))
        lines=raw.decode().splitlines()
        print(name,len(lines),lines[-1],flush=True)
        data,paths=audit_band(r)
        assert [list(map(int,l.split())) for l in lines[-4:-1]]==data['histogram']
        data.update(native_cpu=float(lines[-1]),feasibility=check_paths(paths,r,lines[:-4]))
        print(name,data['starts'],data['best'],data['pairs'],data['feasibility'],flush=True)
        result[name]=data
    write(OUT/'windows.json',dict(bands=result,cpu=time.process_time()-start))
