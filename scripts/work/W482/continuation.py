"""Nested synthetic continuation checks. Supply charts only where specified."""
from overlap import planted, count_overlap, Limit
from cycles import enumerate_bases, Cap
from graph import components, equations, trajectory
from wrong import contradiction
from tree import (OUT, TMP, save, load, audit, replay, inverse, legal, canonical,
                  flatten, perf_counter, w)
from evaluate import revealed
from local import neighbors
from calibrate import read_physical


def physical(base, reset, wires):
    ib = inverse(base)
    rows = [read_physical(base, ib, reset, wire) for wire in wires]
    audit(base,reset,wires,rows)
    replay(base,reset,wires,rows)
    return rows


def labels(words,edit):
    chars = [list(word) for word in words]
    if edit:
        (a,t),(b,u) = (divmod(x,25) for x in edit)
        chars[a][t],chars[b][u] = chars[b][u],chars[a][t]
    return chars


def first_miss(rows,b,chars):
    used = {r[0] for r in rows}
    forbidden = {0,b.index(0)}
    bank = chart = None
    fwd,rev = {},{}
    for t in range(1,max(map(len,rows))):
        for r,seq in zip(rows,chars):
            if t>=len(r):
                continue
            c,x = seq[t-1],r[t]
            used.add(x)
            if not chart and (fwd.setdefault(c,x)!=x or rev.setdefault(x,c)!=c):
                chart = t
        if not bank and (used & forbidden or len(used)>27):
            bank = t
            chart = chart or bank
    assert (chart or 999)>25 and (bank or 999)>25
    return bank,chart


def nested(b,reset,rows,wires,chars):
    result = []
    for width in (32,50,136):
        short = [r[:width+1] for r in rows]
        raw = [x[:width+1] for x in wires]
        path = trajectory(b,width+1)
        classes = [w.LETTERS.index(c) if c else None for s in chars
                   for c in s[:width]+[None]*max(0,width-len(s))]
        p = dict(reset=reset,classes=classes,wires=raw)
        groups = equations(p,path)
        other = planted(b,short,classes,width)
        bad = any(contradiction(loc,g) for loc,g,m in components(groups))
        assert bad==any(contradiction(loc,g) for loc,m,g in other)
        if bad:
            result.extend([0]*(3-len(result)))
            break
        try:
            n,alt,_ = enumerate_bases(groups,83,27,prune=True)
            hist,_ = count_overlap(83,other)
            size = len(set(classes)-{None})
            assert n == sum(v for e,v in hist.items() if e+size<=27)
        except (Limit,Cap):
            result.append(None)
            continue
        if not n:
            result.extend([0]*(3-len(result)))
            break
        assert trajectory(alt,width+1)==path
        decoded = physical(alt,reset,raw)
        assert all(legal(alt,decoded,27))
        assert canonical(flatten(r[1:] for r in decoded))==canonical(c for c in classes if c is not None)
        result.append(n)
    return result


def run():
    t = perf_counter()
    records = []
    for (p,_,key),local,wrong in zip(revealed(),load(TMP/'local.json'),load(OUT/'wrong.json')['records']):
        b, reset = p['menu'][key['index']],p['reset']
        rows = [[h]+[key['bank'][w.LETTERS.index(c)] for c in word]
                for h,word in zip(key['heads'],key['words'])]
        wires = [w.emit_physical(b,reset,row) for row in rows]
        assert [x[:26] for x in wires]==p['wires']
        assert physical(b,reset,wires)==rows
        menu = list(neighbors(b))
        tests = []
        for idx,edit in ([(i,None) for i in local['legal']]+[(i,es[0]) for i,es in local['wrong']]):
            alt = menu[idx]
            decoded = physical(alt,reset,wires)
            tests.append([idx,edit,*first_miss(decoded,alt,labels(key['words'],edit))])
        positive = nested(b,reset,rows,wires,labels(key['words'],None))
        negatives = []
        for rec in wrong['escapes']:
            # At 25, two edits may agree up to renaming. With extra cells
            # they need not, so retain every positional exchange.
            for edit in rec['edits']:
                negatives.append([edit,nested(b,reset,rows,wires,labels(key['words'],edit))])
        records.append(dict(rune=p['rune'],local=tests,positive=positive,negative=negatives))
        print(p['rune'],positive,sum(1 for _,v in negatives if v[-1]),flush=True)
    save(OUT/'continuation.json',dict(records=records,seconds=perf_counter()-t))


if __name__ == '__main__':
    run()
