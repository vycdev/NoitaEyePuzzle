"""Decode the compact W703 first-contradiction files and check totals."""
from collections import Counter
import base64
import json
from statistics import median
import zlib
from inputs703 import OUT, PANELS, Q_MODES, RANGES, words, save


def load(name):
    return json.loads((OUT / (name+'.json')).read_text())


def expand():
    reg = load('registry')
    assert list(words()) == reg['keys']
    for mode in Q_MODES:
        for deck in ('D9', 'D'):
            block = load(f'first_{mode}_{deck}')
            data = zlib.decompress(base64.b64decode(block['data']))
            offset = 0
            for wi, word in enumerate(reg['keys']):
                for index in block['axes']:
                    m, inv, sel, (b, f, swap) = reg['axes'][index]
                    assert (m, b) == (mode, deck)
                    i, t, r, n = data[offset:offset+4]
                    offset += 4
                    errors = []
                    for panel in PANELS:
                        col = []
                        for ranks in RANGES:
                            length, x = data[offset:offset+2]
                            assert x not in ranks
                            col.append((length, x))
                            offset += 2
                        errors.append(col)
                    yield wi, index, (i,t,r,n), errors
            assert offset == len(data)


def report():
    main, reg = load('main'), load('registry')
    out, hits = {}, Counter()
    hists = [Counter() for _ in range(3)]
    tails = {k: [] for k in ('any', 'all', 'E1_E4')}
    for row in main['null_scores']:
        for name, value in zip(tails, row):
            tails[name].append(value)
    n = 0
    for wi, index, (i,t,r,u), errors in expand():
        n += 1
        mode, inv, sel, (b, f, swap) = reg['axes'][index]
        s = out.setdefault(b+str(f), dict(failures=Counter(), stop_offsets=Counter(),
                           first_pass=[0]*3, complete=0, prefix_max=[0]*3, joint=[0]*3,
                           common=[0]*3, longest=None, worst=None))
        reason = 'pass' if i == 255 else 'top' if r == 0 else '38'
        assert (u == 38) == (reason == '38')
        s['failures'][reason] += 1
        if reason == '38':
            s['stop_offsets'][f'{i}.{t}'] += 1
            if s['worst'] is None or s['worst'][:2] < (i, t):
                s['worst'] = (i,t,r,wi,index)
        hits[i] += 1
        for j, col in enumerate(zip(*errors)):
            lens = [a for a, _ in col]
            hists[j].update(lens)
            s['first_pass'][j] += int(min(lens) > 0)
            s['complete'] += sum(x == 255 for _, x in col)
            s['prefix_max'][j] = max(s['prefix_max'][j], max(lens))
            shared = min(lens[0], lens[6])
            s['joint'][j] = max(s['joint'][j], shared)
            s['common'][j] = max(s['common'][j], min(lens))
            if s['longest'] is None or s['longest'][0] < max(lens):
                p = lens.index(max(lens))
                s['longest'] = (lens[p], p, f+lens[p], col[p][1], wi, index, j)
    assert n == main['total']['runs']
    assert Counter({str(k): v for k,v in hits.items()}) == main['total']['stop_at']
    for j in range(3):
        assert {str(k): v for k,v in hists[j].items()} == main['total']['prefix'][j]
    summaries = {k: dict(target=v[0], median=median(v[1:]), ge=sum(x >= v[0] for x in v[1:]),
                          histogram=Counter(v[1:])) for k,v in tails.items()}
    save('audit.json', dict(strata=out, descriptive=summaries))
    for k,v in out.items():
        stops = v.pop('stop_offsets')
        print(k, v)
        if stops:
            print('first and last crossed', min(tuple(map(int,x.split('.'))) for x in stops),
                  max(tuple(map(int,x.split('.'))) for x in stops))
    print(summaries)


if __name__ == '__main__':
    report()
