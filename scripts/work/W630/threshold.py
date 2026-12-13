"""Recompute mixed exclusions at widths left open by averages and graph tests."""
from palette import segments
from trial import OUT, inputs, encode, SIZE
import random,json,time
from functools import lru_cache

def project(rows,w,b):
    # All allowed subsets of a B-window in parallel, low bit is first rank.
    N=1<<b
    every=(1<<N)-1
    @lru_cache(None)
    def covers(x):
        if not x:
            return every
        lo=x&-x
        # Columns with this rank present alternate runs of lo zeroes and ones.
        return covers(x^lo)&((every//((1<<lo)+1))<<lo)
    edges=[segments(row,w) for row in rows]
    valid=[]
    for j in range(83):
        reach=every
        for dag in edges:
            dp=[reach]
            for preds in dag:
                mask=0
                for back,h,c in preds:
                    mask|=dp[-back]&(covers((h>>j)%(1<<b))|covers((c>>j)%(1<<b)))
                dp.append(mask)
            reach=dp[-1]
        valid.append(reach.to_bytes(N//8,'little'))
    covers.cache_clear()
    segments.cache_clear()
    return valid

def suffix(valid,b,cut):
    # Index by the B-1 initial bits of the suffix and count *appended*
    # ones only. Cost of the initial B-1 is added at the end.
    n=1<<(b-1)
    dp=[0]*n
    for i in reversed(range(84-b)):
        flags=valid[(cut+i)%83]
        step=[]
        for x in range(n):
            zero=dp[x>>1] if flags[x//8]>>(x%8)&1 else 100
            one=1+dp[(x+n)>>1] if flags[(x+n)//8]>>(x%8)&1 else 100
            step.append(min(zero,one))
        dp=step
    return min(d+bin(x).count('1') for x,d in enumerate(dp))

def main():
    start=time.monotonic()
    rng=random.Random(630)
    palette=json.loads((OUT/'palette.json').read_text())['rows']
    graphs=json.loads((OUT/'conflict.json').read_text())
    overlap=json.loads((OUT/'overlap.json').read_text())
    result={}
    for b in (12,16):
        rows=[encode(bytes(rng.randrange(30) for _ in range(n)),(47,0,1,1)) for n in SIZE]
        assert suffix(project(rows,47,b),b,0)<=30
    rows=inputs()[1]
    for w in range(1,136):
        if palette[w-1]['minima'][2]>30:
            continue
        graph=graphs['wide'] if w>=68 else graphs['detail'][str(w)]
        if graph[2]<23:
            continue
        o=overlap[f'{w}/2']
        b=16 if '16' in o else 12
        valid=project(rows,w,b)
        for cut in range(83):
            bound=suffix(valid,b,cut)
            assert bound<=o[str(b)][1]
            if bound>30:
                break
        assert bound>30
        result[w]=[b,cut,bound]
        print(w,result[w],flush=True)
    (OUT/'threshold.json').write_text(json.dumps(dict(seconds=time.monotonic()-start,certificates=result)))
if __name__=='__main__':
    main()
