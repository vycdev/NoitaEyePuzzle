"""Training endpoints and number of possible reward predictions at body 49."""
import json,subprocess,time,itertools
from collections import Counter
from replay import out,read,panels
from census import T,BOUND
from signs import base
from padding import choices,ordered


def earliest(xs):
    inputs = []
    cases = []
    for key,t,pos,m,stages in json.loads((out/'padding.json').read_text()):
        for p,(tag,path) in enumerate(stages[0]):
            if tag!='yes':
                continue
            x = xs[p][:len(xs[p])-(pos[-1]-pos[m-1])]
            inputs.append(' '.join(map(str,[len(cases),len(x),t[:m],*x,*pos[:m]])))
            cases.append([key,t,pos,p,m])
    raw = subprocess.check_output(['generated/work_W601/train'],input='\n'.join(inputs)+'\n',text=True)
    records = []
    for line in raw.splitlines():
        i,j,*path = map(int,line.split())
        key,t,pos,p,m = cases[i]
        assert path[-1]==j and base.pairs_ok(t[:m],[xs[p][k] for k in path])
        assert all(b-a>=pos[h+1]-pos[h] for h,(a,b) in enumerate(zip(path,path[1:])))
        records.append([key,t,panels[p],j,path])
    assert len(records)==len(cases)==21
    return records


def anchors(x,t):
    # Training only. T must end at 49. E, flagged e and T repeat.
    pos = list(range(len(t)))
    lists = [choices(t,pos,x,c) for c in 'TEe']
    for (a,l),(b,r),(c,s) in itertools.product(*lists):
        if len({a,b,c})!=3:
            continue
        slots = sorted(l+r+s)
        if ordered(slots) and slots[-1][0]+1+slots[-1][1]==49:
            yield {j:j+1+slack for j,slack in slots}


def count_training(x):
    t = T[:18]
    byrank = Counter()
    raw = 0
    slots = set()
    for a in anchors(x,t):
        raw+=1
        used = {x[i] for i in a.values()}
        positions = [j for j in range(len(t)) if j not in a]
        domains = {}
        for j in positions:
            left = max([v+j-i for i,v in a.items() if i<j]+[j+1])
            right = min(v+j-i for i,v in a.items() if i>j)
            domains[j]=[p for p in range(left,right+1) if x[p] not in used]
        def fill(i,prev,seen):
            if i==len(positions):
                path = tuple(a[k] for k in range(len(t)))
                prediction = tuple(x[path[t.index(T[k])]] for k in BOUND)
                byrank[prediction]+=1
                slots.add(tuple(a[k] for k in (1,2,4,6,7,10,11,13,17)))
                return
            j = positions[i]
            for p in domains[j]:
                if p>prev and x[p] not in seen:
                    a[j]=p
                    fill(i+1,p,seen|{x[p]})
                    del a[j]
        fill(0,0,set())
    return raw,slots,byrank


def extend(x):
    # Full cases projected to the first 18 positions. Deduplicate prefix
    # embeddings even if multiple suffixes have the same continuation.
    from census import anchors as full
    matched = set()
    for a in full(x):
        locked = {x[i] for i in a.values()}
        def fill(i,path,used):
            if i==28:
                matched.add(tuple(path[:18]))
                return True
            if i in a:
                return fill(i+1,path+[a[i]],used)
            end = min(j for j in a if j>i)
            ok = False
            for j in range(path[-1]+1 if path else 1,a[end]-end+i+1):
                if x[j] not in used and fill(i+1,path+[j],used|{x[j]}):
                    if i>=18:
                        return True
                    ok = True
            return ok
        fill(0,[],locked)
    return matched


if __name__=='__main__':
    start = time.monotonic()
    xs = read()
    rows = earliest(xs)
    x = xs[4]
    raw,slots,counts = count_training(x[:50])
    matches = extend(x)
    predictions = {tuple(x[path[T.index(T[j])]] for j in BOUND) for path in matches}
    assert predictions<=set(counts)
    report = dict(earliest=rows,anchors=raw,live=len(slots),training=sum(counts.values()),tuples=len(counts),
                  extended=len(matches),successful_tuples=len(predictions),same_tuples=sum(counts[k] for k in predictions))
    (out/'training.json').write_text(json.dumps(report))
    print([(a,c,d) for a,b,c,d,e in rows])
    print({k:v for k,v in report.items() if k!='earliest'},time.monotonic()-start)
