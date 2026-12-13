"""Simultaneous segment feasibility for all subsets of each cyclic source window."""
import sys, time, json, itertools, random, math
from functools import lru_cache
from trial import OUT, inputs, encode, SIZE, MENU

def model(b):
    # Bit j encodes the subset whose little-endian bit mask is j.
    N=1<<b
    one=(1<<N)-1
    allowed=[sum(1<<j for j in range(N) if j>>i&1) for i in range(b)]
    card=[sum(1<<j for j in range(N) if bin(j).count('1')==i) for i in range(b+1)]
    need=[one]
    for i in range(1,N):
        need.append(need[i&(i-1)]&allowed[(i&-i).bit_length()-1])
    return one,card,need

@lru_cache(None)
def segments(row,w):
    n=len(row)
    q,r=divmod(n,w)
    if not q:
        q,r,w=1,0,n
    edges=[]
    for l in range(r+1):
        for s in range(w-r+1):
            t=(q+1)*l+q*s
            if t:
                pred=[]
                for used,h,back in ((s,q,1),(l,q+1,w-r+1)):
                    if used:
                        chunk=row[t-h:t]
                        a,b=(sum(1<<v for v in set((x-shift)%83 for x in chunk)) for shift in (h,t))
                        pred.append((back,a|(a<<83),b|(b<<83)))
                edges.append(pred)
    return edges

def windows(packet,w,b,scheme):
    one,card,need=scheme
    low=(1<<b)-1
    runs=[]
    dags=[segments(row,w) for row in packet]
    for j in range(83):
        H=C=M=one
        for dag in dags:
            d=[(H,C,M)]
            for preds in dag:
                a=c=m=0
                for back,h,z in preds:
                    x,y,u=d[-back]
                    ha=need[(h>>j)&low]
                    ca=need[(z>>j)&low]
                    a|=x&ha
                    c|=y&ca
                    m|=u&(ha|ca)
                d.append((a,c,m))
            H,C,M=d[-1]
        runs.append([next(i for i,v in enumerate(card) if v&ok) for ok in (H,C,M)])
    return runs

def brute(row,w,b):
    # All column permutations and every assignment of H/C in the mixed law.
    best=[[b]*3 for _ in range(83)]
    for order in itertools.permutations(range(w)):
        for mode in itertools.product((0,1),repeat=w):
            t=0
            used=set()
            for col,c in zip(order,mode):
                h=len(row[col::w])
                used.update((x-h-c*t)%83 for x in row[t:t+h])
                t+=h
            for j in range(83):
                count=sum((x-j)%83<b for x in used)
                if len(set(mode))==1:
                    best[j][mode[0]]=min(best[j][mode[0]],count)
                best[j][2]=min(best[j][2],count)
    return best

def main():
    start=time.monotonic()
    rng=random.Random(630)
    b=12
    scheme=model(b)
    for n in range(1,13):
        row=bytes(rng.randrange(83) for _ in range(n))
        for w in range(1,5):
            assert windows([row],w,b,scheme)==brute(row,w,b)
    for k in MENU[::6]+MENU[1::6]:
        p=[bytes(rng.randrange(30) for _ in range(n)) for n in SIZE]
        planted=[encode(row,k) for row in p]
        for j,cost in enumerate(windows(planted,k[0],b,scheme)):
            cap=sum((i-j)%83<b for i in range(30))
            assert cost[k[3]]<=cap and cost[2]<=cap
        segments.cache_clear()
    rows=inputs()[1]
    result=[]
    for w in range(1,136):
        data=windows(rows,w,b,scheme)
        minima=[math.ceil(sum(col)/b) for col in zip(*data)]
        # 83 singleton tests in parallel by forbidding one value per bit.
        forced=[]
        for law in range(3):
            reach=(1<<83)-1
            for row in rows:
                dp=[reach]
                for preds in segments(row,w):
                    ok=0
                    for back,h,c in preds:
                        ok|=dp[-back]&~(h,c,h&c)[law]
                    dp.append(ok)
                reach=dp[-1]
            forced.append(83-bin(reach).count('1'))
        assert all(x>=y for x,y in zip(minima,forced))
        result.append(dict(window=data,minima=minima,forced=forced))
        segments.cache_clear()
        if w in (5,6,11,15,22,33) or w%10==0:
            print(w,minima,forced,round(time.monotonic()-start,2),flush=True)
    for col in zip(*(x['minima'] for x in result)):
        print(min(col),col.index(min(col))+1,sum(x>30 for x in col),sum(x>45 for x in col))
    (OUT/'palette.json').write_text(json.dumps(dict(seconds=time.monotonic()-start,rows=result),separators=(',',':')))
if __name__=='__main__':
    main()
