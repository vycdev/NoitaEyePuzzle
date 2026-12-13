"""Family bounds on ragged-column readout without selecting any order."""
import itertools, json, time, random
from functools import lru_cache
from trial import inputs, OUT, SIZE, MENU, encode

# Each triple: exceptions among 30, among 45, smallest initial segment.
def metrics(values):
    return sum(x>=30 for x in values),sum(30<=x<68 for x in values),max(values,default=-1)+1

@lru_cache(None)
def edge(row,t,h):
    vals=row[t:t+h]
    if not vals:
        return (0,)*12
    a,b=[metrics([(x-z)%83 for x in vals]) for z in (h,t+h)]
    # For free shifts, an optimal covering arc can start at an observed value.
    free=[metrics([(x-z)%83 for x in vals]) for z in set(vals)]
    # Last triple covers any contiguous 30 or 45 ranks, then minimum circular span.
    free=(min(x[0] for x in free),min(sum((x-z)%83>=45 for x in vals) for z in vals),
          min(x[2] for x in free))
    return a+b+tuple(map(min,a,b))+free

def forward(row,w):
    q,r=divmod(len(row),w)
    dp={(0,0):(0,)*12}
    for l in range(r+1):
        for s in range(w-r+1):
            t=(q+1)*l+q*s
            for i,j,h in ((l+1,s,q+1),(l,s+1,q)):
                if i>r or j>w-r:
                    continue
                prev=dp[l,s]
                cost=edge(row,t,h)
                dest=dp.get((i,j),(999,)*12)
                dp[i,j]=tuple(min(d,max(p,e) if a%3==2 else p+e)
                              for a,(p,e,d) in enumerate(zip(prev,cost,dest)))
    return dp[r,w-r]

@lru_cache(None)
def check_cost(chunk,end):
    if not chunk:
        return [0]*12
    count=[0]*83
    for z in chunk:
        count[z]+=1
    prefix=[0]
    for v in count*2:
        prefix.append(prefix[-1]+v)
    def misses(z,k):
        z%=83
        return len(chunk)-prefix[z+k]+prefix[z]
    def fixed(z):
        return [misses(z,30),misses(z-15,45),
                next(k for k in range(1,84) if not misses(z,k))]
    H=fixed(len(chunk))
    C=fixed(end)
    best=lambda k:min(misses(z,k) for z in range(83))
    # Circular span equals 83 minus the longest empty arc.
    gap=g=0
    for x in count*2:
        g=0 if x else g+1
        gap=max(gap,g)
    return H+C+list(map(min,H,C))+[best(30),best(45),83-gap]

def backward(row,w):
    q,r=divmod(len(row),w)
    # Strip the first chunk from each suffix, indexed by remaining size
    # and number of columns. At q=0 zero-length columns may be present.
    scores={0:[0]*12}
    for slots in range(1,w+1):
        nxt={}
        for size,v in scores.items():
            stop=len(row)-size
            for h in (q,q+1):
                n=size+h
                if not (q*(w-slots)<=len(row)-n<=(q+1)*(w-slots)):
                    continue
                c=check_cost(row[stop-h:stop],stop)
                a=nxt.setdefault(n,[999]*12)
                for k in range(0,12,3):
                    a[k]=min(a[k],c[k]+v[k])
                    a[k+1]=min(a[k+1],c[k+1]+v[k+1])
                    a[k+2]=min(a[k+2],max(c[k+2],v[k+2]))
        scores=nxt
    return tuple(scores[len(row)])

def tiny(row,w):
    best=[999]*12
    for order in itertools.permutations(range(w)):
        acc=[0]*12
        pos=0
        for col in order:
            h=len(row[col::w])
            vals=row[pos:pos+h]
            pos+=h
            H,C=[metrics([(x-z)%83 for x in vals]) for z in (h,pos)]
            all_shifts=[[(x-z)%83 for x in vals] for z in range(83)]
            free=[min(sum(x>=k for x in ys) for ys in all_shifts) for k in (30,45)]
            free.append(min(max(ys,default=-1)+1 for ys in all_shifts))
            for i,v in enumerate(list(H)+list(C)+list(map(min,H,C))+free):
                acc[i]=max(acc[i],v) if i%3==2 else acc[i]+v
        best=list(map(min,best,acc))
    return tuple(best)

def combine(rows):
    return [(max if i%3==2 else sum)(col) for i,col in enumerate(zip(*rows))]

def main():
    start=time.monotonic()
    rng=random.Random(630)
    for n in range(1,16):
        row=bytes(rng.randrange(83) for _ in range(n))
        for w in range(1,6):
            assert forward(row,w)==backward(row,w)==tiny(row,w)
    for k in MENU:
        for n in SIZE:
            packet=encode(bytes(rng.randrange(30) for _ in range(n)),k)
            v=forward(packet,k[0])
            assert v==backward(packet,k[0]) and v[3*k[-1]]==0 and v[6]==0 and v[9]==0
    rows={}
    for i,x in enumerate(inputs()[1]):
        rows[i]=[]
        for w in range(1,136):
            v=forward(x,w)
            assert v==backward(x,w)
            rows[i].append(v)
    common=[combine(cols) for cols in zip(*rows.values())]
    independent=combine([list(map(min,zip(*tab))) for tab in rows.values()])
    elapsed=time.monotonic()-start
    print('seconds',elapsed)
    for w in (5,6,11,15,22,33):
        print(w,common[w-1])
    print('common minima',[(min(col),col.index(min(col))+1) for col in zip(*common)])
    print('independent',independent)
    (OUT/'bounds.json').write_text(json.dumps(dict(seconds=elapsed,common=common,
            independent=independent,panels=rows),separators=(',',':')))
if __name__=='__main__':
    main()
