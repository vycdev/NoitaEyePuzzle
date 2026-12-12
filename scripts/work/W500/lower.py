"""Independent lower bound by cutting *before* projecting."""
import json, time
from functools import lru_cache
import replay

bodies=replay.physical()[0]


@lru_cache(None)
def valid(n):
    return {frozenset(replay.edges(b[j:j+n][::d]))
            for b in bodies.values() for j in range(len(b)-n+1) for d in (1,-1)}


def costs(raw):
    # Every global spelling can be cut at raw positions that realize the
    # desired output boundaries. Allow arbitrary local collapses at joins.
    INF=len(raw)+1
    dp=[[INF]*22 for _ in range(len(raw)+1)]
    dp[0][0]=0
    for i in range(len(raw)):
        options={''}
        for j in range(i,len(raw)):
            c=raw[j]
            vowel=c in 'AEIOUYÄÖ'
            nxt=options.copy() if vowel else set()
            for word in options:
                z=word+c if word[-1:]!=c else word
                if frozenset(replay.edges(z)) in valid(len(z)):
                    nxt.add(z)
            if not nxt:
                break
            options=nxt
            cost=min((sum(x in 'AEIOUYÄÖ' for x in z) for z in nxt if z),default=INF)
            for k in range(1,22):
                dp[j+1][k]=min(dp[j+1][k],dp[i][k-1]+cost)
    return dp


if __name__=='__main__':
    t=time.monotonic()
    expected=json.loads((replay.OUT/'frontier.json').read_text())
    raw=[''.join(line) for line in replay.lines()]
    dp=costs(''.join(raw))
    out={}
    for n in [13,14]:
        arr=dp[len(''.join(raw[:n]))]
        result=[[i,v] for i,v in enumerate(arr) if i and v<min(arr[:i])]
        print(n,result,time.monotonic()-t)
        assert result==[p[:2] for p in expected[str(n)]]
        out[n]=result
    (replay.OUT/'lower.json').write_text(json.dumps(out)+'\n')
