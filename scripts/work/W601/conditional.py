"""Freeze the earliest eligible training cutoff, including every tied binding."""
import time,subprocess,io,itertools,json
from collections import Counter,defaultdict
from train import anchors
from census import T,BOUND
from signs import OUT,base,rng


def prefixes(x):
    groups = defaultdict(list)
    for fixed in anchors(x,T[:18]):
        def visit(i,path,used):
            if i==18:
                y = tuple(x[j] for j in path)
                sig = tuple(y[T.index(T[j])] for j in BOUND)
                groups[sig].append(y)
                return
            lo = path[-1]+1 if path else 1
            if i in fixed:
                visit(i+1,path+[fixed[i]],used)
            else:
                j = min(k for k in fixed if k>i)
                for k in range(lo,fixed[j]-j+i+1):
                    if x[k] not in used:
                        visit(i+1,path+[k],used|{x[k]})
        visit(0,[],{x[j] for j in fixed.values()})
    return groups


def shuffle(xs,i):
    r = rng('N49',i)
    ys = []
    for x in xs:
        z = list(x[50:])
        while True:
            r.shuffle(z)
            if base.legal(x[:50]+tuple(z)):
                ys.append(z)
                break
    return ys[4]


def reverse_check(groups,x):
    # Enumerate placements of all compulsory repeats in the suffix first.
    index = defaultdict(list)
    for i,c in enumerate(x):
        index[c].append(i)
    total,num,necessary = 0,0,0
    for sig,g in groups.items():
        ways = []
        for split in [False,True]:
            fixed = dict(zip([1,3,5,8,9],sig))
            if split:
                fixed[4]=sig[1]
            slots = sorted(fixed)
            for path in itertools.product(*(index[fixed[j]] for j in slots)):
                assign = dict(zip(slots,path))
                assign[-1]=-1
                if all(assign[b]-assign[a]>=b-a+int(split and b==4)
                       for a,b in zip([-1]+slots,slots)):
                    ways.append(assign)
        if not ways:
            continue
        necessary+=1
        wins = 0
        for y in g:
            def fill(k,used):
                if k<0:
                    return True
                if k in loc:
                    return fill(k-1,used)
                low = max(j for j in loc if j<k)
                for i in range(loc[k+1]-1,loc[low]+k-low-1,-1):
                    if x[i] not in used:
                        loc[k]=i
                        hit = fill(k-1,used|{x[i]})
                        del loc[k]
                        if hit:
                            return True
                return False
            used = set(y)
            for loc in ways:
                slots = sorted(loc)
                if any(len(set(x[loc[a]+1:loc[b]])-used)<b-a-1 for a,b in zip(slots,slots[1:]) if b>a+1):
                    continue
                if fill(9,used):
                    wins+=1
                    break
        total+=wins
        num+=int(wins>0)
    return [num,total,necessary]


if __name__=='__main__':
    start = time.monotonic()
    xs = base.inputs()
    groups = prefixes(xs[4][:50])
    assert len(groups)==84 and sum(map(len,groups.values()))==33560
    buf = io.StringIO()
    print(len(groups),len(xs[4])-50,file=buf)
    for sig,g in groups.items():
        print(len(g),file=buf)
        for y in g:
            print(*sig,*y,file=buf)
    print(*xs[4][50:],file=buf)
    for i in range(1,10000):
        print(*shuffle(xs,i),file=buf)
    raw = subprocess.check_output(['generated/work_W601/conditional'],input=buf.getvalue(),text=True)
    scores = [list(map(int,r.split())) for r in raw.splitlines()]
    assert len(scores)==10000 and scores[0][:2]==[3,660]
    sample = sorted(set(range(21))|set([i for i,row in enumerate(scores) if row[0]>0][:8]))
    for i in sample:
        y = shuffle(xs,i) if i else xs[4][50:]
        assert reverse_check(groups,y)==scores[i]
    print(scores[0],len(sample),[sum(r[j]>=scores[0][j] for r in scores[1:]) for j in range(2)],
          sum(r[0]>0 for r in scores[1:]),time.monotonic()-start)
    (OUT/'conditional.json').write_text(json.dumps(dict(hist=sorted(Counter(map(tuple,scores[1:])).items()),
                                                     observed=scores[0],checks=sample)))
