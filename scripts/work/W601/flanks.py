"""Find short necessary rank subsequences in all E3 embeddings."""
import json,itertools,time
from census import T,anchors
from replay import read,out,panels,match


def test(x,seq):
    i = 0
    for v in x[1:]:
        if v==seq[i]:
            i+=1
            if i==len(seq):
                return True
    return False


def backward(x,seq):
    end = len(x)
    for v in reversed(seq):
        options = [j for j in range(1,end) if x[j]==v]
        if not options:
            return False
        end = options[-1]
    return True


def joint(x,y,shared,domains):
    for a in anchors(x):
        used = {x[j] for j in a.values()}
        path = []
        path2 = []
        def visit(i,last):
            if i==len(T):
                z = [x[j] for j in path]
                assert match(T,z) and [z[j] for j in shared]==[y[j] for j in path2]
                return True
            for j in ([a[i]] if i in a else domains[i]):
                if path and j<=path[-1]:
                    continue
                rank = x[j]
                if i not in a and rank in used:
                    continue
                k = last
                if i in shared:
                    k = next((h for h in range(last+1,len(y)) if y[h]==rank),None)
                    if k is None:
                        continue
                    path2.append(k)
                path.append(j)
                if i not in a:
                    used.add(rank)
                if visit(i+1,k):
                    return True
                path.pop()
                if i not in a:
                    used.remove(rank)
                if i in shared:
                    path2.pop()
            return False
        if visit(0,0):
            return [path,path2]


def main():
    start = time.monotonic()
    xs = read()
    x = xs[4]
    census = json.loads((out/'census.json').read_text())
    domains = census['supports']
    left = list(range(10))
    right = list(range(18,28))
    result = {}
    for name,slots in [('A',left),('C',right),('AC',left+right)]:
        fixed = [i for i in slots if len(domains[i])==1]
        rows = []
        best = None
        for n in range(1,len(fixed)+1):
            for subset in itertools.combinations(fixed,n):
                seq = [x[domains[i][0]] for i in subset]
                other = []
                for p,y in enumerate(xs):
                    if p==4:
                        continue
                    ok = test(y,seq)
                    assert ok==backward(y,seq)
                    if ok:
                        other.append(panels[p])
                if not other and best is None:
                    best = subset
                rows.append([subset,other])
        candidates = rows[-1][1]
        matches = {}
        for panel in candidates:
            z = joint(x,xs[panels.index(panel)],slots,domains)
            if z:
                matches[panel]=z
        print(name,fixed,best,candidates,matches)
        result[name]=[rows,matches]
    path = census['best'][0][1]
    for i in range(1,25):
        a,b = [x[j] for j in path[:10]],[x[j] for j in path[18:]]
        mid = [v for v in range(83) if v not in set(a+b)][:i]
        y = [66]+a+mid+b
        assert joint(x,y,left+right,domains)
        assert test(y,a+b) and backward(y,a+b)
    (out/'flanks.json').write_text(json.dumps(result))
    print(time.monotonic()-start)


if __name__=='__main__':
    main()
