"""Audit projected minima. Use integer powers to avoid log rounding assumptions."""
import itertools
from functools import lru_cache
import time
from openscan import data,jobs
from draws import *

SIZES=(36,38,44,46,47,49,55)
CAPS=(11,11,15,15,15,15,19)
PENALTY=(10**144).bit_length()-1


@lru_cache(None)
def cost(num,den):
    return ((den**16-1)//num**16).bit_length()


def source_bounds(language,books,model):
    n,f,c=model
    weights=[cost(1,n)]*(n**4)
    for k in c:
        i=sum(q*n**(3-j) for j,q in enumerate(k))
        weights[i:i+n]=[cost(f[k+bytes([a])]+1,c[k]+n) for a in range(n)]
    # Value functions on trigram states, independently in opposite directions.
    up=down=[0]*(n**3)
    for _ in range(25):
        up=[max(up[j*n**2+q//n]+w for j,w in enumerate(weights[q::n**3])) for q in range(n**3)]
        down=[max(a+b for a,b in zip(weights[n*q:n*q+n],down[n*(q%n**2):n*(q%n**2+1)]))
              for q in range(n**3)]
        assert max(up)==max(down)
    limits=[]
    for band in DEVELOPMENT:
        maxima=[0]*9
        for song in band:
            t=books[language][song]
            w=[cost(f[t[i:i+4]]+1,c[t[i:i+3]]+n) for i in range(len(t)-3)]
            accum=list(itertools.accumulate(w,initial=0))
            for j,size in enumerate(LENGTHS):
                m=size-28
                mx=max(y-x for x,y in zip(accum,accum[m:]))
                high=sum(w[:m])
                s=high
                for l,h in zip(w,w[m:]):
                    s+=h-l
                    high=max(high,s)
                assert mx==high
                maxima[j]=max(maxima[j],mx)
        limits.append(dict(head=max(up),tails=maxima,packet=sum(maxima)+9*max(up)))
    return limits


def witness(key,band,record,tags,cache):
    j,t,p,q=record[7:11]
    if not j:
        assert tuple(record[:7])==CAPS
        return False
    song=tags[band,j]
    a,b,rail,d=key
    # Invert the two homogeneous offsets and replay the actual transformation.
    if key not in cache:
        entries={}
        for r,w in itertools.product(range(82),repeat=2):
            s=w+b*r
            tag=(d*(r if rail else w)%82,d*(r+a*s if rail else s)%82)
            entries[tag]=((r-a*w)%82,w)
        cache[key]=entries
    u,v=cache[key][p,q]
    base=running.mix(song[t%2:t],(a,b))
    if base:
        u,v=(u+base[-2])%82,(v+base[-1])%82
    block=song[t:t+110]
    z=audit.scan(block,a,b,False,(u,v))
    rival=(a,b-d) if rail else (a-d,b)
    out=running.restore(z,rival,(u,v))
    assert running.mix(out,rival,(u,v))==z
    fail=[y>=29 for y in out[rail::2]]
    scores=[sum(x or y for x,y in zip(fail[:m-1],fail[1:m])) if 2*m<=len(block) else None for m in SIZES]
    assert any(score==target<cap for score,target,cap in zip(scores,record,CAPS))
    return True


def main():
    start=time.process_time()
    books,_,model=sources()
    bounds=sum((source_bounds(lang,books,model[lang]) for lang in ('EN','FI')),[])
    print(bounds,flush=True)
    records=[]
    files=[BULK/(name+'.dat') for name in ('open','open_back')]
    cpu=[]
    for path in files:
        lines=path.read_text().splitlines()
        assert len(lines)==4*len(jobs())+1
        cpu.append(float(lines.pop()))
        records.append([list(map(int,t.split())) for t in lines])
    assert [r[:7] for r in records[0]]==[r[:7] for r in records[1]]
    tags={(b,j):s for b,j,s in data()}
    checked=0
    for i,key in enumerate(jobs()):
        cache={}
        for b in range(4):
            checked+=witness(key,b,records[0][i*4+b],tags,cache)
    for b in range(4):
        values=[]
        for key,row in zip(jobs(),records[0][b::4]):
            bysize=dict(zip(SIZES,row))
            terms=sum(2*bysize[(n-25)//2]-int(key[2] and n%2==1) for n in LENGTHS)
            values.append((terms,key,row[:7]))
        terms,key,row=min(values)
        gap=terms*PENALTY-bounds[b]['packet']
        bounds[b].update(terms=terms,key=key,counts=row,gap_bits=gap/16)
        print(b,terms,key,row,gap/16,flush=True)
    write(OUT/'price.json',dict(cpu=cpu,python=time.process_time()-start,
        bounds=bounds,files=list(map(pin,files)),examples=checked,
        minima=[r[:7] for r in records[0]],penalty=PENALTY))


if __name__=='__main__':
    main()
