"""Block relaxation for all vowel-retention choices."""
import itertools, json, time
from collections import Counter
import screen, replay


def modal(s,x,size=17):
    # State indexes how many spare carrier cells have already been spent.
    budget = len(x)-len(s)
    dp = [0]+[len(x)]*budget
    trace = []
    for i in range(0,len(x),size):
        block = x[i:i+size]
        repeated = {a for a in block if block.count(a)>1}
        new = [len(x)]*(budget+1)
        for k in range(budget+1):
            for keep in itertools.combinations(range(len(block)),len(block)-k):
                shared = [(h,block[j]) for h,j in enumerate(keep) if block[j] in repeated]
                for used in range(budget-k+1):
                    end = used+k
                    if dp[used] >= new[end] or i+len(block)-end > len(s):
                        continue
                    groups = {}
                    for h,v in shared:
                        groups.setdefault(v,[]).append(s[i-used+h])
                    cost = sum(len(g)-max(Counter(g).values()) for g in groups.values())
                    new[end] = min(new[end], dp[used]+cost)
        dp = new
        trace.append(dp)
    return trace


def pair_bound(s,x,width=17):
    # Read right-to-left. Pair consecutive occurrences of each label
    # (before any removals). One bad disjoint pair costs at least one error.
    spare = len(x)-len(s)
    values = {0:0}
    history = []
    for stop in range(len(x),0,-width):
        start = stop-width
        pairs = []
        seen = {}
        for j in range(start,stop):
            if x[j] in seen:
                pairs.append((seen.pop(x[j]),j))
            else:
                seen[x[j]]=j
        costs = {}
        for right,cost in values.items():
            for n in range(spare-right+1):
                left = spare-right-n
                if left>start:
                    continue
                best = costs.get(right+n,len(x))
                if cost>=best:
                    continue
                for skip in itertools.combinations(range(start,stop),n):
                    loss=0
                    for a,b in pairs:
                        if a in skip or b in skip:
                            continue
                        m = a-left-sum(j<a for j in skip)
                        p = b-left-sum(j<b for j in skip)
                        loss += s[m]!=s[p]
                    best=min(best,cost+loss)
                    if best==cost:
                        break
                costs[right+n]=best
        history.append(costs)
        values=costs
    return history


def main():
    t=time.monotonic()
    s=screen.project(screen.source(),False)[0]
    assert s==replay.spell(replay.lines(),0)[0]
    x=screen.eyes()[0]['east3']
    assert x==replay.physical()[0]['east3']
    assert len(s)==129 and len(x)==136
    inserted=list(s)
    for i in [0,11,34,58,87,111,135]:
        inserted.insert(i,'?')
    results={}
    for name,y in [('positive',inserted),('negative',[0]*136),('forward',x),('reverse',x[::-1])]:
        a=modal(s,y)
        b=pair_bound(s,y)
        print(name,a[-1][-1],b[-1][7],time.monotonic()-t,flush=True)
        assert a[-1][-1]>=b[-1][7]
        if name=='positive':
            assert a[-1][-1]==0
        if name=='negative':
            assert b[-1][7]>0
        results[name]=[a,b]
    (screen.OUT/'interleave.json').write_text(json.dumps(results)+'\n')


if __name__=='__main__':
    main()
