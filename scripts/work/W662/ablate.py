"""Look for near misses after dropping either or both feedback components."""
import time
from collections import Counter
from draws import *


def masked(row,pair,mode,back,tail_only=False):
    a,b=pair
    u=v=0
    out=[]
    for x,y in zip(row[::2],row[1::2]):
        i,j=(u,v) if tail_only else (u if mode&1 else 0,v if mode&2 else 0)
        if back:
            w=(y-b*x)%82
            out.extend(((x-i-a*w)%82,(w-j)%82))
            u,v=x,y
        else:
            u=(x+i+a*(y+j))%82
            v=(y+j+b*u)%82
            out.extend((u,v))
    if len(row)%2:
        t=(u if mode&1 else 0)+(a*v if mode&2 else 0)
        out.append((row[-1]-t if back else row[-1]+t)%82)
    return out


def send(text,pair,mode):
    wire=[]
    for row in text:
        body=[66]
        for t,z in enumerate(masked(row[1:],pair,mode,False),1):
            body.append(audit.CHART[body[-1]][(z+17*t)%82])
        wire.append(body)
    return wire


def replay(wire,pair,mode,tail=False):
    a,b=pair
    result=[]
    for row in wire:
        ticks=[(audit.CHART[x].index(y)-17*t)%82 for t,(x,y) in enumerate(zip(row,row[1:]),1)]
        out=[]
        for j in range(0,len(ticks),2):
            u,v=ticks[j-2:j] if j else (0,0)
            last=j+1==len(ticks)
            if last or not tail:
                u*=mode%2
                v*=mode//2
            r=ticks[j]
            if last:
                out.append((r-u-a*v)%82)
            else:
                s=ticks[j+1]
                out.extend((((1+a*b)*r-a*s-u)%82,(s-b*r-v)%82))
        result.append(out)
    return result


def main():
    start=time.process_time()
    cases=generate(samples.load_books(),'development',False)
    hist=Counter()
    summary=[]
    for i,c in enumerate(cases):
        original=[row[1:] for row in c['plain']]
        h=c['key'][2]
        for p in running.PAIRS:
            full=send(c['plain'],p,3)
            assert full==emit(c['plain'],(*p,h))
            for mode in range(4):
                for tail in (False,True):
                    decoded=[masked(row,p,mode,True,tail) for row in running.ranks(full)]
                    assert replay(full,p,mode,tail)==decoded
                    diff=hamming(decoded,original)
                    ok=emit([[h]+r for r in decoded],(*p,h))==full
                    assert ok==(diff==0)
                    hist[mode,tail,diff]+=1
                if mode==3:
                    continue
                for source,target in ((mode,3),(3,mode)):
                    wire=send(c['plain'],p,source)
                    assert replay(wire,p,source)==original
                    x=dict(case=i,key=p,source=source,target=target,full=samples.full(wire))
                    if x['full']:
                        ranks=running.ranks(wire)
                        variants=[]
                        for q in running.PAIRS:
                            t=[masked(row,q,target,True) for row in ranks]
                            assert t==replay(wire,q,target)
                            variants.append((sum(x>=29 for r in t for x in r),hamming(t,original),q))
                        x.update(nonletters=min(variants),closest=min(variants,key=lambda v:v[1]))
                    summary.append(x)
        print(i,time.process_time()-start,flush=True)
    write(OUT/'ablate.json',dict(cpu=time.process_time()-start,rows=summary,
                                  fixed=[[*k,v] for k,v in sorted(hist.items())]))


if __name__=='__main__':
    main()
