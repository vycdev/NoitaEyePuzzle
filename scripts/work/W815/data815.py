"""Paired case construction and exhaustive four-panel group selection."""
import itertools as it
import json
from collections import defaultdict
from ctypes import c_int
from prepare import load, ROOT, TMP, OUT
base = load()
from base import L, model, physical, change, source, stream, CELLS, w780_function
import detector
import replay
from main import inputs

EDGES = tuple(it.combinations(range(4), 2))
FOURS = tuple(it.combinations(range(9), 4))
CORE = ((4, 63), (6, 72), (7, 75), (8, 73))
ARMS = ('long', 'short', 'absent')


def packet(lang, act, i, section='W815', n=35):
    args = (section, lang, act, i)
    alphabet = len(L.TEXT[lang][1])
    tx, fails, redo = source(lang, *args)
    rng = stream(*args, 'place')
    panels = starts = 0
    while True:
        order = rng.sample(range(9), 4)
        if all(L.LENS[p] >= 50+n for p in order):
            break
        panels += 1
    while True:
        origins = [rng.randint(50, L.LENS[p]-n) for p in order]
        if len(set(origins)) == 4:
            break
        starts += 1
    loc = tuple(zip(order, origins))
    key = model.nc_key(alphabet, stream(*args, 'key'), act/100)
    rng = stream(*args, 'edit')
    cuts = tuple(rng.sample(range(n), 4))
    a = origins[0]-1
    tpl = tx[order[0]][a:a+n]
    assert len(tpl) == n
    texts = {arm:[r[:] for r in tx] for arm in ARMS}
    for p,c in loc:
        texts['long'][p][c-1:c-1+n] = tpl
        first = (n-28)//2
        texts['short'][p][c-1+first:c-1+first+28] = tpl[first:first+28]
    for (p,c), t in zip(loc, cuts):
        change(texts['long'], p, c+t, alphabet, rng)
    for (p,c), t in zip(loc, cuts):
        assert [j for j in range(n) if texts['long'][p][c-1+j]!=tpl[j]] == [t]
        assert texts['short'][p][c-1+first:c-1+first+28] == tpl[first:first+28]
        for x,start,end in [('short',first,first+28), ('long',0,n)]:
            assert texts[x][p][:c-1+start] == tx[p][:c-1+start]
            assert texts[x][p][c-1+end:] == tx[p][c-1+end:]
    assert L.shared_prefix([[None]+r for r in tx]) == L.SPRE
    return texts, loc, cuts, key, (fails, redo, panels, starts)


def quartets(g, width=28):
    """Intersection of six spans, measured on the first panel's clock."""
    found = {}
    for ps in FOURS:
        if not all((ps[i],ps[j]) in g for i,j in EDGES):
            continue
        tables = [g[ps[i],ps[j]] for i,j in EDGES]
        for tail in it.product(*tables[:3]):
            d = (0, *tail)
            if len(set(d)) != 4:
                continue
            choices = [e.get(d[j]-d[i], ()) for e,(i,j) in zip(tables, EDGES)]
            for groups in it.product(*choices):
                low = max(u[0]-d[i] for u,(i,j) in zip(groups, EDGES))
                high = min(u[1]-d[i] for u,(i,j) in zip(groups, EDGES))
                if high-low >= width:
                    loc = tuple((p,low+s) for p,s in zip(ps,d))
                    assert loc not in found
                    found[loc] = high-low
    return found


def independent_hits(ct):
    buf = (c_int*(5*4096))()
    raw = b''.join(bytes([0,*r[1:]]) for r in ct)
    k = replay.slide(raw, (c_int*9)(*map(len,ct)), buf, 4096)
    assert k >= 0
    return [tuple(buf[i:i+5]) for i in range(0,5*k,5)]


def independent_join(hits, width=28):
    """No diagonal joins. Build a graph of raw positions connected by
    co-membership in an interval, then intersect four-clique column sets."""
    spans = defaultdict(list)
    for p,q,d,a,b in reversed(hits):
        bucket = spans[p,q,d]
        this = set(range(a,b))
        while bucket and this & bucket[-1]:
            this |= bucket.pop()
        bucket.append(this)
    # A vertex is a possible start of a width-column subinterval. Keep
    # the group identity to distinguish touching (non-overlapping) spans.
    graph = defaultdict(dict)
    for (p,q,d),groups in spans.items():
        for u,span in enumerate(groups):
            for t in range(min(span), max(span)+2-width):
                graph[p,t][q,t+d] = u
    runs = defaultdict(set)
    for a in list(graph):
        for b in list(graph[a]):
            common = graph[a].keys() & graph[b].keys()
            for c in common:
                for d in common & graph[c].keys():
                    v = a,b,c,d
                    key = (tuple((p,t-d[1]) for p,t in v),
                           tuple(graph[v[i]][v[j]] for i,j in EDGES))
                    runs[key].add(d[1])
    out = {}
    for (key,_), clocks in runs.items():
        assert len(clocks) == max(clocks)-min(clocks)+1
        loc = tuple((p,t+min(clocks)) for p,t in key)
        assert loc not in out
        out[loc] = len(clocks)+width-1
    return out


def select(ct, slow=False):
    hits, g, triangles = detector.detect(ct, slow)
    anchors = quartets(g)
    other = independent_hits(ct)
    assert hits == other and anchors == independent_join(other)
    return anchors, [len(hits), sum(len(v) for e in g.values() for v in e.values()),
                     len(triangles), len(anchors)], triangles


def examples():
    import short, examples, unrestricted, joint
    prior = json.loads((ROOT/'results/work/W799/examples.json').read_text())['records']
    for saved in prior:
        i = saved['index']
        assert i in (0,124)
        args = ('FI', 50, i, 'agreement')
        tx, org, p, t, key = short.make(*args)
        texts = short.variant(tx,org,p,t,'short',*args)
        short.validate(tx,texts,org,p,t,'short')
        ct = model.encode(texts,key)
        assert ct == physical(texts,key)
        anchors, menu, j = select(ct, True)
        strong = unrestricted.all_tests(ct,True)[1]
        passed = set()
        for loc in strong:
            name = base.alignment(dict(loc))
            if name not in passed and any(joint.joint(ct,loc,cut)=='pass' for cut in joint.patterns(ct,loc)):
                passed.add(name)
        check = dict(peak=detector.summary(j,base.alignment(org)),
                     triangles=sorted({k[:5] for k in j}),joint=sorted(passed),
                     actual_runs=examples.common(texts,org,p,t))
        assert all(saved[k]==v for k,v in json.loads(json.dumps(check)).items())
        planted = tuple(sorted((q,c+15) for q,c in {**org,p:t}.items()))
        yield i,ct,planted,check
