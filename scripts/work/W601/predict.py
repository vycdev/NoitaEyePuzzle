"""Enumerate chronologically with forced repetitions and check continuation."""
import time,json
from collections import Counter
from replay import read,out
from census import T,BOUND


def main():
    start = time.monotonic()
    x = read()[4]
    cut = 49
    prefix = T[:18]
    n = len(prefix)
    assert all(T.count(c)==1 for c in T[18:] if c not in prefix)
    seen,extended = Counter(),Counter()
    # Candidate rows for the repeated letters do not use any suffix data.
    order = [i for i in range(n) if prefix.count(T[i])>1]+[i for i in range(n) if prefix.count(T[i])==1]
    path = {17:cut}
    def continuable(k,lo,used):
        if k==len(T):
            return True
        fresh = T[k] not in prefix
        for j in range(lo,len(x)-len(T)+k+1):
            if fresh:
                if x[j] not in used and continuable(k+1,j+1,used|{x[j]}):
                    return True
            elif x[j]==x[path[prefix.index(T[k])]]:
                return continuable(k+1,j+1,used)
        return False

    def visit(h):
        if h==n:
            signature = tuple(x[path[prefix.index(T[i])]] for i in BOUND)
            seen[signature]+=1
            j = cut
            for i,v in zip(BOUND,signature):
                j+=i-(17 if i==BOUND[0] else prev)
                while j<len(x) and x[j]!=v:
                    j+=1
                if j>=len(x):
                    return
                prev = i
            if continuable(n,cut+1,{x[j] for j in path.values()}):
                extended[signature]+=1
            return
        i = order[h]
        if i in path:
            visit(h+1)
            return
        lo = max([i+1]+[v+i-k for k,v in path.items() if k<i])
        hi = min(v+i-k for k,v in path.items() if k>i)
        for j in range(lo,hi+1):
            if all((T[i]==T[k])==(x[j]==x[v]) for k,v in path.items()):
                path[i]=j
                visit(h+1)
                del path[i]
    visit(0)
    ref = json.loads((out/'training.json').read_text())
    assert len(seen)==ref['tuples'] and sum(seen.values())==ref['training']
    assert len(extended)==ref['successful_tuples'] and sum(extended.values())==ref['extended']
    print(len(seen),sum(seen.values()),sorted(extended.values()),time.monotonic()-start)


if __name__=='__main__':
    main()
