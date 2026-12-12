"""Exact shared return-bank feasibility on private machine catalogues."""
from memory import *


def indexed(left,right,k):
    # Bits index right-hand masks. Count their sites absent on the left,
    # saturating at one more than the maximum surplus.
    column=[0]*83
    for j,y in enumerate(right):
        while y:
            column[(y&-y).bit_length()-1]|=1<<j
            y&=y-1
    allrows=(1<<len(right))-1
    ans=Counter()
    for x in left:
        slack=k-pop(x)
        if slack<0:continue
        buckets=[allrows]+[0]*slack
        for i,col in enumerate(column):
            if (x>>i)&1 or not col:continue
            for j in range(slack,0,-1):
                buckets[j]=(buckets[j]&~col)|(buckets[j-1]&col)
            buckets[0]&=~col
            if not any(buckets):break
        for hits in buckets:
            while hits:
                j=(hits&-hits).bit_length()-1
                ans[x|right[j]]+=1
                hits&=hits-1
    return ans


def direct(left,right,k):
    return Counter(a|b for a in left for b in right if (a|b).bit_count()<=k) if hasattr(int,'bit_count') else Counter(
        x|y for x in left for y in right if bin(x|y).count('1')<=k)


def test_join():
    for k in range(1,6):
        a=list(range(32))
        assert indexed(a,a,k)==direct(a,a,k)
    for i in range(24):
        packet,_,table,starts,bank=plant(i)
        x,y=[reduce_rows(scan(packet[p],table,starts[p])[0])[0] for p in (4,5)]
        r=seed('join',i)
        a=[x]+[r.getrandbits(83)&x for j in range(64)]
        b=[y]+[r.getrandbits(83)&y for j in range(64)]
        assert x|y in indexed(a,b,len(bank))
        for k in (27,30):assert indexed(a,b,k)==direct(a,b,k)
    print('join checks passed',flush=True)


def read(p,m):
    out={}
    for j in range(1,m+1):
        path=BIN/f'masks_{p}_{j}.txt'
        if not path.exists():catalogue(w539.eyes()[p],j,p)
        part={int(a):b for a,b in (s.split() for s in path.read_text().splitlines())}
        summary=json.loads((OUT/f'cat_{p}_{j}.json').read_text())
        assert len(part)==summary['masks']
        assert hashlib.sha256(''.join(f'{x:021x}' for x in part).encode()).hexdigest()==summary['mask_digest']
        out.update(part)
    return out


def join():
    stats=[]
    for m in range(1,6):
        for k in [27,30]:
            t=time.monotonic()
            union=[0]
            for p in ORDER:
                right=[x for x in read(p,m) if pop(x)<=k]
                r=indexed(union,right,k)
                assert r==direct(union,right,k)
                assert len(r)<=10000000 and time.monotonic()-t<900
                stats.append([m,k,p,len(union),len(right),sum(r.values()),len(r),time.monotonic()-t])
                print(stats[-1],flush=True)
                union=list(r)
                if not union:break
            if union:raise RuntimeError('return survivor, needs interval replay')
    (OUT/'joins.json').write_text(json.dumps(stats)+'\n')


if __name__=='__main__':
    test_join()
    join()
