"""Sharp same-text alias density under a letter alphabet."""
from draws import *
import itertools,time

def profile(a,n):
    # low bit flags the previous zero. Bits 0..11 answer lookbacks
    # 1..12. Bit 12 retained to check the full thirteen-cell memory.
    states={8191:(1,0,1)}
    report={}
    for length in range(1,5 if n==4 else 136):
        total=sum(v[0] for v in states.values())*n
        best=min(v[1] for v in states.values())
        count=sum(v[2] for v in states.values() if v[1]==best)*(n-1)
        assert best==max(0,(length-13+a-1)//a)
        if length<=4 and n==4:
            direct=[row.count(0) for row in itertools.product(range(n),repeat=length)
                    if running.mix(row,(a,1))==running.mix(row,(a,8))]
            assert (total,best,count)==(len(direct),min(direct),direct.count(best))
        if length+1 in LENGTHS:
            report[str(length)]=dict(total=total,zeros=best,minimum_count=count)
        new={}
        for mask,(ways,cost,opt) in states.items():
            npos=sum(bool(j and (mask>>(j-1))&1) for j in ((x+a)%13 for x in range(1,n)))
            for zero,mult in [(0,npos),(1,(mask>>(a-1))&1)]:
                if not mult:continue
                flag=((mask<<1)|zero)&8191
                w,c,o=new.get(flag,(0,1000,0))
                val=cost+zero
                new[flag]=(w+ways*mult,min(c,val),o if c<val else mult*opt+(o if c==val else 0))
        states=new
    return report

def draw(a):
    rng=rng_for('W646','sparse',a)
    for k in range(256):
        text=[]
        for m in LENGTHS:
            n=m-1
            zeros=set(range(n-13,0,-a))
            row=[0]
            for j in range(1,n+1):
                if j in zeros:
                    row.append(0)
                else:
                    def valid(x):
                        i=j-(x+a)%13
                        return j==n or i<=0 or i in zeros
                    row.append(rng.choice([x for x in range(1,26) if valid(x)]))
            text.append(row)
        w=emit(text,(a,1,0))
        if samples.full(w):
            packet_shape(w)
            for b in range(1,9):
                key=a,b,0
                assert w==emit(text,key)==audit.forward(text,key)
                assert audit.invert(w,key)==text
            return dict(trial=k+1,sha=digest(dumps(text)),zeros=sum(r[1:].count(0) for r in text))
    return None

start=time.process_time()
rows=[]
for a in range(1,9):
    profile(a,4)
    en,fi=profile(a,26),profile(a,29)
    witness=draw(a)
    if witness:assert witness['zeros']==sum(v['zeros'] for v in en.values())
    print(a,sum(v['zeros'] for v in en.values()),witness,flush=True)
    rows.append(dict(a=a,en=en,fi=fi,witness=witness))
write(OUT/'sparse.json',dict(cpu=time.process_time()-start,rows=rows))
