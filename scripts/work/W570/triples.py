"""Upper support of a shuffled-title control, using no key reconstruction."""
from itertools import product, permutations, combinations
import time, json
from functools import lru_cache
import trial570 as t
import replay, directions as d, power

def matcher(k):
    # Copies of each letter have distinct slots.
    @lru_cache(maxsize=40000)
    def feasible(row):
        free=[None]*len(k)
        def place(bits,visited):
            for i in range(len(k)):
                if bits>>i&1 and i not in visited:
                    visited.add(i)
                    if free[i] is None or place(free[i],visited):
                        free[i]=bits
                        return True
            return False
        return all(place(m,set()) for m in sorted(row,key=lambda y:bin(y).count('1')))
    return feasible

def available(xs,k,b,chars):
    allowed=[sum(1<<j for j,c in enumerate(k) if t.A[(i-t.A.index(c))%83] in chars) for i in range(83)]
    return [[allowed[x[j]] for j in t.inverse(len(x),b)] for x in xs]

def supports(data,k,width,feasible):
    m=len(k)
    panels=[]
    for masks in data:
        opts=set()
        for start in range(len(masks)-width+1):
            row=[(1<<m)-1]*m
            for i in range(start,start+width):
                row[i%m]&=masks[i]
                if not row[i%m]: break
            else:
                if feasible(tuple(row)): opts.add(tuple(row))
        if opts: panels.append(sorted(opts))
    def intersection(a,b):
        row=[]
        for u,v in zip(a,b):
            if not u&v: return None
            row.append(u&v)
        return tuple(row)
    for a,b,c in combinations(sorted(panels,key=len),3):
        for x,y in product(a,b):
            pair=intersection(x,y)
            if pair and feasible(pair):
                for z in c:
                    row=intersection(pair,z)
                    if row and feasible(row): return True
    return False

def independent(xs,k,b,chars,width):
    # All windows stay in a bitset; weight by panel, not by window.
    letters=sorted(set(k))
    m=len(k)
    valid={replay.alphabet.index(v) for v in chars}
    reach=[{(ord(c)-65+v)%83 for v in valid} for c in letters]
    test=[[0]*len(letters) for _ in range(m)]
    occupied=[]
    nxt=0
    for x in xs:
        v=[0]*len(x)
        for j,c in zip(t.route(len(x),b),x): v[j]=c
        start=nxt
        for s in range(len(x)-width+1):
            for j in range(m):
                phase=set(v[s+(j-s)%m:s+width:m])
                for i,u in enumerate(reach):
                    if phase<=u: test[j][i]|=1<<nxt
            nxt+=1
        occupied.append((1<<nxt)-(1<<start))
    test.sort(key=lambda col:sum(bin(x).count('1') for x in col))
    @lru_cache(maxsize=50000)
    def go(live,counts):
        if sum(bool(live&mask) for mask in occupied)<3: return False
        if not sum(counts): return True
        choices=test[m-sum(counts)]
        return any(go(live&choices[j],counts[:j]+(v-1,)+counts[j+1:])
                   for j,v in enumerate(counts) if v and live&choices[j])
    result=go((1<<nxt)-1,tuple(k.count(c) for c in letters))
    go.cache_clear()
    return result

def direct(data,k):
    # Independent over orders, on the same allowed-cell table.
    best=0
    orders=permutations(range(6)) if len(k)==6 else [range(len(k))]
    for order in orders:
        hits=[]
        bits=[1<<i for i in order]*24
        for panel in data:
            run=peak=0
            for bit,mask in zip(bits,panel):
                if bit&mask:
                    run+=1
                    peak=max(peak,run)
                else: run=0
            hits.append(peak)
        best=max(best,sorted(hits)[-3])
    return best

def main():
    before=time.monotonic()
    report={}
    for _,v in power.texts():
        for k,b in product(t.keys,t.routes):
            _,packet=power.make(v,k,b)
            chars=d.alphabets['L']
            w=sorted(power.LENGTHS)[-3]
            assert supports(available(packet,k,b,chars),k,w,matcher(k))
            assert independent(packet,k,b,chars,w)
    xs=replay.source()
    for tag,chars in d.alphabets.items():
        rows=[]
        for k in t.keys:
            feasible=matcher(k)
            for b in t.routes:
                masks=available(xs,k,b,chars)
                low,high=0,sorted(map(len,xs))[-3]+1
                while low+1<high:
                    mid=(low+high)//2
                    if supports(masks,k,mid,feasible): low=mid
                    else: high=mid
                assert independent(xs,k,b,chars,low)
                assert not independent(xs,k,b,chars,high)
                check=direct(masks,k)
                assert check<=low and (len(k)!=6 or check==low)
                rows.append(dict(key=k,kind=b,bound=low))
            print(tag,k,[w['bound'] for w in rows[-4:]],flush=True)
        report[tag]=rows
    report['seconds']=time.monotonic()-before
    (t.out/'triples.json').write_text(json.dumps(report)+'\n')
    print(report['seconds'])

if __name__=='__main__': main()
