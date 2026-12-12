"""Minimum subset preserving the full chart filter within the local menu."""
from collections import Counter
from itertools import combinations
from tree import TMP, OUT, load, digest, save, perf_counter, canonical, flatten, inverse
from evaluate import revealed
from local import neighbors
from model import read_trace

MASKS = sorted(range(512),key=lambda x:(bin(x).count('1'),x))
PANELS = {m:[j for j in range(9) if m>>j&1] for m in MASKS}


def failures(src, rows):
    # Every partition mismatch has a pair of cells as a certificate.
    bad = [1<<j for j in range(9) if canonical(src[j])!=canonical(rows[j])]
    rest = [j for j in range(9) if 1<<j not in bad]
    edges = [(1<<j)|(1<<k) for j,k in combinations(rest,2)
             if canonical(src[j]+src[k])!=canonical(rows[j]+rows[k])]
    fwd,back = {},{}
    for t in range(25):
        for x,y in zip(src,rows):
            a,b = x[t],y[t]
            if fwd.setdefault(a,b)!=b or back.setdefault(b,a)!=a:
                return sum(bad),tuple(edges),t+1
    assert not bad and not edges
    return 0,(),26


def sample(p,key,local):
    reset = inverse(p['reset'])
    src = [p['classes'][k:k+25] for k in range(0,225,25)]
    menu = list(neighbors(p['menu'][key['index']]))
    frequencies = Counter()
    saved = []
    legal = set(local['legal'])
    for idx in local['pair_legal']:
        ib = inverse(menu[idx])
        rows = [read_trace(ib,reset,wire)[1:] for wire in p['wires']]
        bad,edges,t = failures(src,rows)
        assert (idx in legal)==(t==26)
        frequencies[bad,edges,t]+=1
        saved.append((rows,t))
    pooled = [0]*512
    separate = [0]*512
    widths = [0]*26
    for (bad,edges,t),n in frequencies.items():
        for m in MASKS:
            if bad&m:
                continue
            separate[m] += n
            if not any(e&m==e for e in edges):
                pooled[m] += n
        for width in range(t):
            widths[width] += n
    assert widths[-1]==pooled[-1]==len(legal)
    return dict(rune=p['rune'],pooled=pooled,separate=separate,widths=widths), (src,saved)


def optimal(totals):
    ok = [m for m in MASKS if totals[m]==totals[-1]]
    return [m for m in ok if len(PANELS[m])==len(PANELS[ok[0]])]


def check(data,info,mask):
    src,rows = data
    panels = PANELS[mask]
    def signature(xs):
        return canonical(flatten(xs[j] for j in panels))
    ref = signature(src)
    assert sum(signature(x)==ref for x,t in rows)==info['pooled'][mask]


def run():
    t = perf_counter()
    assert digest(TMP/'local.json')==load(OUT/'local.json')['lists']
    cases = [sample(p,key,local) for (p,_,key),local in zip(revealed(),load(TMP/'local.json'))]
    total = {k:list(map(sum,zip(*(info[k] for info,_ in cases)))) for k in ('pooled','separate','widths')}
    best = optimal(total['pooled'])
    stats = []
    for info,data in cases:
        counts = info['pooled']
        chosen = optimal([a-b for a,b in zip(total['pooled'],counts)])[0]
        per = optimal(counts)
        for mask in set(per+best+[chosen]):
            check(data,info,mask)
        src,rows = data
        w = info['widths'].index(counts[-1])
        for width in {w,max(0,w-1)}:
            chart = canonical(flatten(row[:width] for row in src))
            assert sum(canonical(flatten(row[:width] for row in x))==chart for x,t in rows)==info['widths'][width]
        stats.append(dict(rune=info['rune'],best=per,width=w,heldout=chosen,excess=counts[chosen]-counts[-1]))
    print(best, total['widths'],[(x['rune'],len(PANELS[x['best'][0]]),x['width'],x['heldout'],x['excess']) for x in stats])
    save(OUT/'disclosure.json',dict(records=stats,best=best,totals=total,
                menus=[info for info,_ in cases],seconds=perf_counter()-t))


if __name__ == '__main__':
    run()
