"""Reset robustness, arbitrary replacement lower bounds and explicit upper witnesses."""
from draws import *
import itertools
import math
import time
from functools import lru_cache

N=range(9)
RANGE=[-running.PENALTY*(n-3) for n in LENGTHS]


def cycles(books,tables):
    out=[]
    for lang in ('EN','FI'):
        size=samples.PALETTES[lang]
        best=None
        seen=set()
        for r in range(1,17):
            t=books[lang][r]
            for i in range(len(t)-3):
                for j in range(i+1,min(i+17,len(t)-2)):
                    if t[i:i+3]!=t[j:j+3] or t[i:j] in seen:
                        continue
                    seen.add(t[i:j])
                    score=math.fsum(running.term(tuple(t[k:k+4]),size,tables[lang])
                                    for k in range(i,j))/(j-i)
                    best=min(best or (-score,t[i:j]),(-score,t[i:j]))
        out.append(list(best[1]))
    return out


def body(row,lang,tables):
    return math.fsum(running.term(q,samples.PALETTES[lang],tables[lang])
                     for q in zip(row,row[1:],row[2:],row[3:]))


@lru_cache(maxsize=16384)
def panel(row,lang):
    t=TABLES[lang]
    n=samples.PALETTES[lang]
    return (body(row,lang,TABLES),[running.term((h,*row[:3]),n,t) for h in range(29)])


def select(rows,tables):
    best=(-math.inf,None)
    for lang in ('EN','FI'):
        points=[panel(bytes(r),lang) for r in rows]
        base=math.fsum(r[0] for r in points)
        for h in range(29):
            head=math.fsum(r[1][h] for r in points)
            best=max(best,(base+head,(lang,h)))
    return best


def bounds(wire,c,p,tables,replay):
    plain=c['plain']
    true=[body(b,c['language'],tables) for b in plain]
    size,freq,ctx=replay[c['language']]
    for t,b in zip(true,map(bytes,plain)):
        check=sum(math.log((1+freq[b[i:i+4]])/(size+ctx[b[i:i+3]])) for i in range(len(b)-3))
        assert abs(check-t)<1e-8
    costs=[{} for _ in range(10)]
    loose=[-math.inf]*10
    ranks=running.ranks(wire)
    for q in running.PAIRS:
        if q==p: continue
        rows=[running.restore(r,q) for r in ranks]
        alt=audit.invert(wire,(*q,0))
        assert [b[1:] for b in alt]==rows
        rough=[running.PENALTY*sum(max(b[i:i+4])>=29 for i in range(1,len(b)-3))-t
               for b,t in zip(alt,true)]
        exact=[]
        for lang in ('EN','FI'):
            diff=[body(r,lang,tables)-t for r,t in zip(rows,true)]
            exact.append(diff)
            order=sorted(N,key=lambda j:diff[j]-RANGE[j])
            for k in range(10):
                swap=tuple(sorted(order[:k]))
                costs[k][q,swap]=max(costs[k].get((q,swap),-math.inf),
                               sum(RANGE[j] if j in swap else diff[j] for j in N))
        # Explicit subset sums: replace or retain each panel.
        masks=[0.]
        for j in N:
            masks=[s+rough[j] for s in masks]+[s+RANGE[j] for s in masks]
        for mask,s in enumerate(masks):
            k=bin(mask).count('1')
            if s>=-.01 and max(costs[k].values())<-.01:
                # Check the critical mask independently by counts.
                for lang,(n,fr,co) in replay.items():
                    val=0.
                    for j,r in enumerate(map(bytes,alt)):
                        if mask>>j&1:
                            val+=RANGE[j]
                        else:
                            val-=true[j]
                            val+=sum(math.log((1+fr[r[i:i+4]])/(n+co[r[i:i+3]])
                                              if max(r[i:i+4])<n else 1e-9)
                                     for i in range(1,len(r)-3))
                    assert val<-.01
            loose[k]=max(s,loose[k])
    peaks=[max(v.values()) for v in costs]
    assert all(a<=b+1e-7 for a,b in zip(peaks,loose))
    lower=next(i for i,v in enumerate(peaks) if v>=-.01)
    return lower,peaks,loose,costs


def seek(c,p,wire,k,ranking,texts,tables):
    for (q,swap),bound in sorted(ranking.items(),key=lambda z:(-z[1],z[0]))[:64]:
        if bound<-.01: break
        for num,text in enumerate(texts):
            changed=emit([text[j] for j in swap],(*q,text[0][0]))
            packet=wire.copy()
            for j,r in zip(swap,changed):
                packet[j]=r
            if not samples.full(packet): continue
            assert sum(a!=b for a,b in zip(wire,packet))==k
            ranks=running.ranks(packet)
            win=select([running.restore(r,q) for r in ranks],tables)
            lose=select([running.restore(r,p) for r in ranks],tables)
            if win[0]-lose[0]>.01:
                for pair,score in [(p,lose),(q,win)]:
                    lang,h=score[1]
                    decoded=audit.invert(packet,(*pair,h))
                    assert audit.forward(decoded,(*pair,h))==packet
                    assert abs(sum(body(b,lang,tables) for b in decoded)-score[0])<1e-7
                return dict(q=q,swap=swap,text=num,win=win,lose=lose),packet
    return None,None


def main():
    start=time.process_time()
    books,counts,replay=sources()
    tables=running.tables_for(counts)
    global TABLES
    TABLES=tables
    rings=cycles(books,tables)
    print(rings,flush=True)
    for i,c in enumerate(generate(books,'development',False)):
        if (OUT/f"robust{i}.json").exists(): continue
        records=[]
        texts=[c['plain']]
        for ring in rings:
            for t in range(len(ring)):
                texts.append([(ring*140)[t:t+n] for n in LENGTHS])
        extreme=None
        for p in running.PAIRS:
            wire=emit(c['plain'],(*p,c['key'][2]))
            if not samples.full(wire): continue
            lo,peaks,loose,ranking=bounds(wire,c,p,tables,replay)
            witness=None
            for k in range(lo,6):
                witness,packet=seek(c,p,wire,k,ranking[k],texts,tables)
                if witness:
                    if extreme is None or k<extreme[0]:
                        extreme=(k,p,packet)
                    break
            records.append(dict(p=p,lo=lo,peaks=peaks,loose=loose,witness=witness))
        replayed=None
        if extreme:
            k,p,packet=extreme
            out=running.solve(packet,tables)
            audit.verify(packet,out,replay)
            assert all(tuple(x[:2])!=p for x in out['winners'])
            replayed=dict(p=p,k=k,winners=out['winners'],sha=digest(dumps(packet)))
        cpu=time.process_time()-start
        print(i,len(records),replayed,cpu,flush=True)
        write(OUT/f'robust{i}.json',dict(cpu=cpu,records=records,cycles=rings,replay=replayed))

if __name__=='__main__':
    main()
