"""Exact scans, two independent implementations, two complete reference ensembles."""
from collections import Counter
from time import perf_counter
from common import *
from calibrate import check_words

DIRECT=c.CDLL(str(BULK/'replay.dylib'))
DIRECT.replay.restype=None


def replay(src,y,mask,detail):
    status=c.create_string_buffer(src.n) if detail else None
    costs=c.create_string_buffer(3*src.n) if detail else None
    counts=ints([0,0])
    DIRECT.replay(mask,src.ends,len(src.ends),y,len(y),status,costs,counts)
    return tuple(counts),status.raw if detail else None,costs.raw if detail else None


def bit_minima(y,src):
    # For each sign, tabulate exact hit multiplicity as disjoint bitsets.
    # Three binary adders then count minority cells, impure classes and their mass.
    groups=[[i for i,v in enumerate(y) if v==x] for x in set(y) if y.count(x)>1]
    result=[len(y)]*3
    for run in src.runos:
        starts=len(run)-len(y)+1
        full=(1<<starts)-1
        spaces=int(''.join('1' if x==' ' else '0' for x in reversed(run)),2)
        planes=[[0]*8 for _ in result]
        for group in groups:
            hits=[full]
            for i in group:
                row=spaces>>i
                hits=[(a&~row)|(b&row) for a,b in zip(hits+[0],[0]+hits)]
            for k,subset in enumerate(hits[1:-1],1):
                if not subset: continue
                for cost,bits in zip((min(k,len(group)-k),1,len(group)),planes):
                    while cost:
                        j=(cost&-cost).bit_length()-1
                        carry=subset
                        while carry:
                            bits[j],carry=bits[j]^carry,bits[j]&carry
                            j+=1
                        cost&=cost-1
        for i,bits in enumerate(planes):
            candidates=full
            score=0
            for b in reversed(bits):
                score*=2
                if candidates&~b: candidates&=~b
                else: score+=1
            result[i]=min(result[i],score)
    return result


def detail(src,packet):
    pairs,flags=src.scan(packet,detail=True)
    stats={}
    for i,(name,y) in enumerate(zip(PANELS,packet)):
        pair,status,costs=replay(src,y,src.mask,True)
        assert pairs[i]==pair and flags[i*src.n:(i+1)*src.n]==status
        hist=[Counter() for _ in range(3)]
        hits=[]
        start=0
        for r,end in enumerate(src.ends,1):
            stop=end-len(y)+1
            for k in range(3): hist[k].update(costs[3*start+k:3*stop:3])
            s=status.find(b'\1',start,stop)
            for value in (1,2):
                s=status.find(bytes([value]),start,stop)
                while s>=0:
                    m=src.mask[s:s+len(y)]
                    assert explicit(y,m)==(True,value==2)
                    hits.append([r,s-start,sum(m),len({v for v,t in zip(y,m) if t}),value==2])
                    s=status.find(bytes([value]),s+1,stop)
            start=end
        minima=list(map(min,hist))
        assert bit_minima(y,src)==minima
        total=sum(hist[0].values())
        assert total==src.n-len(src.ends)*(len(y)-1) and hist[0][0]==len(hits)==pair[0]
        stats[name]=dict(width=len(y),starts=total,counts=pair,minima=minima,
                         hist=[dict(sorted(h.items())) for h in hist],hits=sorted(hits))
        print(name,total,pair,minima,flush=True)
    return stats


def evaluate(src,packet,mask):
    pairs,_=src.scan(packet,mask)
    for y,pair in zip(packet,pairs):
        assert replay(src,y,mask,False)[0]==pair
    return pairs


def holm(p):
    ordered=sorted(p,key=p.get)
    running=0
    q={}
    for i,k in enumerate(ordered):
        running=max(running,min(1,(len(p)-i)*p[k]))
        q[k]=running
    return q


def main():
    t=perf_counter()
    head,packet,hashes=eyes()
    sources={l:Source(verse(l)) for l in BOOKS}
    observed={}
    for lang,src in sources.items():
        hashes[BOOKS[lang].name]=sha256(BOOKS[lang].read_bytes()).hexdigest()
        print(lang,src.n,src.wordends[-1])
        observed[lang]=detail(src,packet)
    dump('exact.json',dict(inputs=hashes,editions=observed,seconds=perf_counter()-t))
    draws={l:{'N1':[],'words':[]} for l in BOOKS}
    for rep in range(199):
        shuffled=n1(head,packet,seed('N1',rep))
        for lang,src in sources.items():
            mask=src.shuffle(seed('words-'+lang,rep))
            check_words(src,mask)
            draws[lang]['N1'].append(evaluate(src,shuffled,src.mask))
            draws[lang]['words'].append(evaluate(src,packet,mask))
        if rep%25==0: print('draw',rep,round(perf_counter()-t,3),flush=True)
    report={}
    for lang,arms in draws.items():
        for i,rule in enumerate(('pure','alternating')):
            obs=sum(row['counts'][i]>0 for row in observed[lang].values())
            stats=dict(observed=obs)
            for name,rows in arms.items():
                scores=[sum(pair[i]>0 for pair in draw) for draw in rows]
                stats[name]=dict(hist=dict(sorted(Counter(scores).items())),
                                 p200=1+sum(v>=obs for v in scores))
            stats['p']=max(stats[k]['p200'] for k in arms)/200
            report[lang+'-'+rule]=stats
    adjusted=holm({k:v['p'] for k,v in report.items()})
    for k,row in report.items(): row['holm']=adjusted[k]
    print(report)
    dump('references.json',dict(report=report,draws=draws,seconds=perf_counter()-t))


if __name__=='__main__': main()
