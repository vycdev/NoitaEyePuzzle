"""Reproduce the W696 primary scan from the repository root with Python 3 -B."""
import time
from collections import Counter

import inputs as inp
from checks import indices, tiny, plants
from match import tiers


def summary():
    return dict(settings=0, caps=0, pairs=[0,0,0], checks=0, top=0, sides=[
        dict(fail=[0]*n, why=[0]*4, passed=0, visits=0, tried=0, max=0, windows=0)
        for n in (24,20)])


def add(out, result):
    details, counts, checks, cap = result
    out['settings'] += 1
    out['caps'] += cap
    out['checks'] += checks
    for j,c in enumerate(counts):
        out['pairs'][j] += c
        if c:
            out['top'] = max(out['top'], [24,32,48][j])
    for side, data in zip(out['sides'], details):
        side['windows'] += sum(data['fail']) + data['passed']
        for field in ('passed','visits','tried'):
            side[field] += data[field]
        for field in ('fail','why'):
            for j,c in enumerate(data[field]):
                side[field][j] += c
        depth = len(data['fail']) if data['passed'] else max(
            (j for j,c in enumerate(data['fail']) if c), default=0)
        side['max'] = max(side['max'], depth)


def nulls(banks, ix, ct, extra=()):
    stats = summary()
    reps = []
    observed_decks = set()
    for i,d in enumerate(inp.controls(extra),1):
        rep = summary()
        observed_decks.add(d)
        for tag, b in banks.items():
            for names in inp.namings(b.n, b.read):
                trial = tiers(ix[b.n], ct, d, b, names, 0)
                add(stats, trial)
                add(rep, trial)
        reps.append([48 if rep['caps'] else rep['top'], rep['caps'],
                     *rep['pairs'], *[x['max'] for x in rep['sides']]])
        if i % 25 == 0:
            print('controls', i, 'pairs', stats['pairs'], flush=True)
    assert len(observed_decks) == 199
    return dict(all=stats, reps=reps, maxima=Counter(x[0] for x in reps))


def eye(banks, ix, ct):
    rows, meta = inp.selected(banks)
    settings = []
    stats = {}
    seen = set()
    for r in rows:
        b = banks[r['tag']]
        safe = r['safe']
        for j,names in enumerate(inp.namings(b.n, b.read)):
            result = tiers(ix[b.n], ct, inp.D, b, names, safe)
            seen.add((names,tuple(b.acts),safe))
            for group in ('all', str(b.n), 'safe'+str(safe), inp.LABELS[j], 'C2p_'+r['C2p']):
                if group not in stats:
                    stats[group] = summary()
                add(stats[group], result)
            settings.append([r['idx'], j, result])
    meta.update(unique_settings=len(seen))
    return dict(meta=meta, stats=stats, settings=settings)


def main():
    start = time.perf_counter()
    meta = dict(deal=inp.deal(), books={})
    banks, meta['banks'] = inp.banks()
    books, ix = {}, {}
    for n in inp.BOOKS:
        books[n], meta['books'][n] = inp.source(n)
        ix[n] = indices(books[n])
    mark = time.perf_counter()
    meta['setup_s'] = mark-start
    meta['tiny'] = tiny()
    meta['plants'] = plants(banks, books, ix)
    print(meta['plants'], flush=True)
    meta['validation_s'] = time.perf_counter()-mark
    ct, meta['inputs'] = inp.panels()
    mark = time.perf_counter()
    null = nulls(banks, ix, ct)
    meta['null_s'] = time.perf_counter()-mark
    inp.save('controls.json', null)
    mark = time.perf_counter()
    target = eye(banks, ix, ct)
    meta['eye_s'] = time.perf_counter()-mark
    inp.save('eye.json', target)
    top = target['stats']['all']['top']
    meta.update(tier=top, upper_p=(1+sum(x[0]>=top for x in null['reps']))/200,
                total_s=time.perf_counter()-start)
    inp.save('run.json', meta)
    print(meta, target['stats']['all'], null['all'], flush=True)


if __name__ == '__main__':
    main()
