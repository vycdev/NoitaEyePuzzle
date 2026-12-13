from trim import *
from itertools import permutations,zip_longest
lib=CDLL(str(TMP/'inventory.dylib'))

def score(z,y):
    p,q=[sorted(Counter(x).values(),reverse=True) for x in (z,y)]
    return sum(abs(a-b) for a,b in zip_longest(p,q,fillvalue=0))//2

def costs(x,y):
    n,m=len(x),len(y)
    out=(c_int*(2*max(0,n-m+1)))()
    args=(n,arr(codes(x)),m,arr(y),out)
    lib.inventory(*args)
    assert lib.audit(*args)
    return out[::2],out[1::2]

def tests():
    count=0
    for x in product(range(3),repeat=5):
        for y in product(range(2),repeat=4):
            kinds,distances=costs(x,y)
            for i,v in enumerate(distances):
                z=x[i:i+4]
                assert kinds[i]==len(set(z))
                ans=min(sum(sub[a]!=b for a,b in zip(p,y)) for p in set(permutations(z))
                        for sub in permutations(range(3)))
                assert v==ans==score(z,y)
                count+=1
    return count

def main():
    start=perf_counter()
    count=tests()
    _,yy,_=eyes()
    rows={}
    for lang in BOOKS:
        vv=verse(lang)
        for s,r in product(range(2),repeat=2):
            key=f'{lang}-{s}{r}'
            block=[[[0,0,0,0,999,0,0] for _ in yy] for _ in range(2)]
            for h,w in enumerate(vv,1):
                x,b=stream(w,s,r)
                for k,y in enumerate(yy):
                    n=len(set(y))
                    kinds,delta=costs(x,y)
                    for i,(q,v) in enumerate(zip(kinds,delta)):
                        z=block[int(i not in b or i+len(y) not in b)][k]
                        z[0]+=1
                        z[1]+=q<=83
                        z[2]+=q==n
                        z[3]+=v==0
                        if q<=83 and v<z[4]:z[4:]=v,h,i
            for c in range(2):
                for k,y in enumerate(yy):
                    _,feasible,_,_,best,h,i=block[c][k]
                    if not feasible:continue
                    x,b=literal(vv[h-1],s,r)
                    assert score(x[i:i+len(y)],y)==best
                    assert c==int(i not in b or i+len(y) not in b)
            rows[key]=block
            print(key,[[v[3] for v in group] for group in block],flush=True)
    save('inventory',dict(rows=rows,elapsed=perf_counter()-start,tiny=count))
if __name__=='__main__':
    main()
