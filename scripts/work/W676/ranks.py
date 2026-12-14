"""Cardinality and occurrence bounds. No alphabet ordering is optimized."""
from collections import Counter
import json
from time import perf_counter
from random import Random
from itertools import product
from programs import draw_source, prose, M, Q, OUT, MOD
from replay import csv_rows, slots, ORDER
from schedules import rng_rows, ORIGINS


def inverse(row, mode, turns, d):
    ranks = []
    pos = d.index(5)
    if mode == 'J':
        d[pos],d[-1] = d[-1],5
    if mode == 'close':
        d.append(d.pop(pos))
    for label,turn in zip(row,turns):
        p = d.index(label)
        if mode == 'G':
            gap = (p-pos)%83
            assert gap != 0
            ranks.append((gap-1-turn)%82)
            pos = p
        else:
            assert p < 82
            ranks.append(p)
            d[p],d[82] = d[82],label
            t = turn%82
            d[:] = d[t:82]+d[:t]+d[82:]
    return ranks


def forward(xs, mode, turns, inv):
    # label -> position, updating positions without rotating a list
    held = 5
    output = []
    if mode == 'J':
        inv[inv.index(82)] = inv[5]
        inv[5] = 82
    if mode == 'close':
        inv = [82 if y==5 else p-int(p>inv[5]) for y,p in enumerate(inv)]
    for x,r in zip(xs,turns):
        if mode == 'G':
            p = (inv[held]+1+(r+x)%82)%83
            held = inv.index(p)
        else:
            y = inv.index(x)
            inv[held] = x
            inv[y] = 82
            inv = [82 if i==82 else (i-r)%82 for i in inv]
            held = y
        output.append(held)
    assert len(xs) == len(output)
    return output


def metrics(rows):
    c = Counter(x for row in rows for x in row)
    freq = sorted(c.values(),reverse=True)
    return dict(support=len(c), per_message=[len(set(w)) for w in rows],
                max_space=freq[0], min_nonletters=[sum(freq[q:]) for q in (26,29,52,58)])


def menu(wires):
    yield 'zero', [[0]*(len(w)-3) for w in wires]
    for origin in ORIGINS:
        states = rng_rows(wires,3,origin)
        for style,sign in product(['floor','round'], [1,-1]):
            def conv(z):
                j = int((z*4.656612875e-10)*82) if style=='floor' else (81*z+MOD//2)//MOD
                return sign*j
            yield f'{origin}/{style}/{sign}', [[conv(z) for z in zs] for zs in states]


def run():
    t0 = perf_counter()
    d = draw_source()[0]
    inv = slots()[0]
    ref = json.loads((OUT/'literal.json').read_text())['runs']
    wires = csv_rows()
    sources = {}
    for lang in ['en','fi']:
        s = prose(lang,Q)
        sources[lang] = [[Q.index(c) for c in s[60000+800*m:60000+800*m+len(w)-3]]
                         for m,w in enumerate(wires)]
    rand = Random(67605)
    sources['uniform'] = [[rand.randrange(82) for _ in w[3:]] for w in wires]
    checks = 0
    results = {}
    for tag,shifts in menu(wires):
        for mode in ['G','J','close']:
            for rows in sources.values():
                for x,r in zip(rows,shifts):
                    y = forward(x,mode,r,inv[:])
                    assert inverse(y,mode,r,d[:])==x
                    checks += 1
            recovered = []
            for name,w,r in zip(ORDER,wires,shifts):
                x = inverse(w[3:],mode,r,d[:])
                assert forward(x,mode,r,inv[:]) == w[3:]
                if tag == 'common/floor/1' and mode in 'GJ':
                    expected = ref[mode]['rows'][name[0].upper()+name[-1]]['text']
                    assert [M.index(c) for c in expected] == x
                recovered.append(x)
            results[mode+'/'+tag] = metrics(recovered)
    assert len(results) == 75
    out = dict(controls={k:metrics(v) for k,v in sources.items()}, positive_checks=checks,
               menu=results, seconds=perf_counter()-t0)
    print(out['controls'],checks)
    for k in ['G','J','close']:
        part = [r for tag,r in results.items() if tag.startswith(k+'/')]
        print(k,results[k+'/common/floor/1'])
        for key in ['support','per_message','max_space']:
            vals = [q for z in part for q in z[key]] if key=='per_message' else [z[key] for z in part]
            print(key,min(vals),max(vals))
        print('min_nonletters',[(min(a),max(a)) for a in zip(*(z['min_nonletters'] for z in part))])
    (OUT/'ranks.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out['seconds'])


if __name__ == '__main__':
    run()
