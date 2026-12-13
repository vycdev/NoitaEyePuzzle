"""Preserve suffix equality structure and the cutoff link frequencies."""
import io,time,json,subprocess
from collections import Counter,defaultdict
from conditional import prefixes,reverse_check
from signs import rng,base,OUT


def strata(x,arm):
    left,right = Counter(x[:50]),Counter(x[50:])
    groups = defaultdict(list)
    for c in sorted(right):
        groups[(right[c],left[c] if arm=='J49' else 0)].append(c)
    return [groups[g] for g in sorted(groups)]


def draw(xs,lists,arm,i):
    r = rng(arm,i)
    packet = []
    for x,groups in zip(xs,lists):
        while True:
            d = {}
            for g in groups:
                y = g.copy()
                r.shuffle(y)
                d.update(zip(g,y))
            z = [d[v] for v in x[50:]]
            if z[0]!=x[49]:
                if i<=20:
                    assert base.code(z)==base.code(x[50:])
                    assert sorted(z)==sorted(x[50:])
                    if arm=='J49':
                        assert all(x[:50].count(k)==x[:50].count(v) for k,v in d.items())
                packet.append(z)
                break
    return packet[4]


def run(arm,xs,groups):
    lists = [strata(x,arm) for x in xs]
    sizes = {v:len(g) for g in lists[4] for v in g}
    sizeprofiles = Counter(tuple(sizes.get(v,0) for v in sig) for sig in groups)
    buf = io.StringIO()
    print(len(groups),len(xs[4])-50,file=buf)
    for sig,g in groups.items():
        print(len(g),file=buf)
        for y in g:
            print(*sig,*y,file=buf)
    for i in range(1,10000):
        print(*draw(xs,lists,arm,i),file=buf)
    raw = subprocess.check_output(['generated/work_W601/conditional'],input=buf.getvalue(),text=True)
    scores = [list(map(int,r.split())) for r in raw.splitlines()]
    assert len(scores)==9999
    for i in range(1,11):
        assert scores[i-1]==reverse_check(groups,draw(xs,lists,arm,i))
    exceed = [sum(r[j]>=threshold for r in scores) for j,threshold in enumerate([3,660])]
    hits = sum(r[0]>0 for r in scores)
    print(arm,exceed,hits,sorted(map(len,lists[4])),flush=True)
    return dict(hist=sorted(Counter(map(tuple,scores)).items()),exceed=exceed,hits=hits,
                group_sizes=list(map(len,lists[4])),prediction_classes=sorted(sizeprofiles.items()))


if __name__=='__main__':
    start = time.monotonic()
    xs = base.inputs()
    groups = prefixes(xs[4][:50])
    data = {a:run(a,xs,groups) for a in ('S49','J49')}
    (OUT/'strata.json').write_text(json.dumps(data))
    print('elapsed',time.monotonic()-start)
