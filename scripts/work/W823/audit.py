"""Cross-check compact records and mark the boundary of the incomplete run."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys
import ast


s = Path('scripts/work/W823')
g = Path('generated/work_W823')
o = Path('results/work/W823')


def read(name):
    return json.loads((o/(name+'.json')).read_text())


def put(name, data):
    raw = json.dumps(data, ensure_ascii=False, indent=1).encode()+b'\n'
    assert len(raw) < 1 << 20
    (o/(name+'.json')).write_bytes(raw)


def stamp(path):
    return [path.stat().st_size, hashlib.sha256(path.read_bytes()).hexdigest()]


def check():
    assert __debug__ and Path.cwd() == s.resolve().parents[2]
    for script in s.glob('*.py'):
        ast.parse(script.read_text(), filename=str(script))
    inp = read('inputs')
    assert inp['barred'] == inp['aliases'] == []
    starts = {lang: v['starts'] for lang, v in inp['books'].items()}
    assert len(starts) == 2
    total = sum(starts.values())
    stats = {}
    primary = read('full')
    front = read('frontier')['rows']
    assert len(primary) == 24 and primary.keys() == front.keys()
    for name in ('full', 'subset', 'comparisons'):
        d = read(name)
        assert len(d) == inp[name]['cells'] == (384 if name == 'comparisons' else 24)
        assert stamp(g/(name+'.in'))[1] == inp[name]['input_sha']
        for route in 'AB':
            assert stamp(g/(name+route+'.txt'))[1] == inp[name]['support_sha']
        for tag, row in d.items():
            n = starts[tag[:2]] if name == 'full' else 1000
            assert set(row) == {'free', 'off', 'on'}
            for mode, cell in row.items():
                assert cell['joins'] == [[0, 0]]*3 and cell['tried'] == 0
                for p, side in enumerate(cell['sides']):
                    assert side['hits'] == [[0, 0, 0]]*3
                    assert sum(side['first'].values()) == n
                    if name == 'full':
                        key = tag[:2]+'-'+str(p)+'-'+mode
                        high = max(map(int, side['first']))
                        if mode == 'free':
                            assert front[tag]['best'][p] == high
                            assert sum(side['pair_drop'].values())+side['work'][1] == n
                        prior = stats.setdefault(key, [0, 0, 0, 0])
                        prior[0] += n
                        prior[3] += side['work'][1]
                        if high > prior[1]:
                            prior[1:3] = [high, 0]
                        if high == prior[1]:
                            prior[2] += side['first'][str(high)]
    still = [read('short')['rows'], read('loose')['full']['rows']]
    assert all(v[:2] == still[1][k][:2] for k, v in still[0].items())
    assert [sum(a) for a in zip(*still[0].values())] == [1395, 1, 0, 0, 0]
    assert len(read('cover')['rows']) == 24
    assert sum(v['unproved'] for v in read('cover')['rows'].values()) == 0
    data = read('controls')
    assert data['practice']['positive'] == 40 and data['practice']['cells'] == 48
    assert read('joins')['types'] == dict.fromkeys(['twin','mark','column','collision'], 24)
    fork = {}
    for key, hist in data['forks'].items():
        h = [sum(x) for x in zip(*hist)]
        assert sum(h) == 2000 and sum(hist[1][:-1]) == 0
        mid = [next(i for i in range(42) if sum(h[:i+1])>j) for j in (999,1000)]
        fork[key] = [sum(hist[0]),sum(hist[1]),sum(h[:5]),sum(h[5:41]),h[41],mid]
    timing = read('spacing')
    assert len(timing['rows']) == 32 and all(not row[0] for row in timing['rows'].values())
    distance = read('distance')
    assert distance['count'] == total*24
    assert stamp(g/'distanceA.bin') == stamp(g/'distanceB.bin') == [total*24, distance['sha']]
    freq = Counter()
    for key, cells in distance['rows'].items():
        assert sum(cells.values()) == starts[key[:2]]
        freq.update({int(k):v for k,v in cells.items()})
    assert sum(freq.values()) == total*24
    joint = read('shared')
    assert sum(v for k,v in freq.items() if k<=20) == joint['count']
    # The binary decisions of both minimum searches agree for these
    # levels since all completed objects were rejected at the ceiling.
    mini = read('minimum')
    floors = {}
    for route in 'AB':
        for level, lower, best, done, calls, hits, _, _, left, _ in mini[route]:
            assert best == 27 and not hits and done == calls == sum(freq[i] for i in range(level+1))
            assert left == sum(freq[i] for i in range(level+1, 27)) and lower == max(21, level+1)
        floors[route] = mini[route][-1][1]
    for name, count in [('shared',joint['count']), ('wide',total*24), ('truncated',total*12),
                        ('alignment',total*24), ('variants',total*48)]:
        record = read(name)
        assert record['count'] == count and record['hits'] == 0
        for route in 'AB':
            assert stamp(g/(name+route+'.bin')) == [count, record['sha']]
    phase = read('phase')
    for route in 'AB':
        assert len(phase['rows'][route]) == 16 and all(not v[-2] for v in phase['rows'][route].values())
    detail = read('stop_inputs')
    assert len({k for _, items in detail['aliases'] for k in items})+len(detail['barred']) == 300
    run = read('stops')
    assert run['completed'] == 600 and run['unique'] == detail['unique']*2 and run['hits'] == 0
    assert read('validate')['rows']['fullA/decision'] == 72
    return dict(starts=starts, ordered_offset_settings_per_rule=12*sum(k*k for k in starts.values()),
                individual_starts_per_rule=24*total,
                population_max_frequency_and_pair_pass=stats,
                joint_by_language={lang:dict(Counter(v['best'][2] for k,v in front.items() if k.startswith(lang)))
                                   for lang in starts},
                fork_equal_changed_fast_late_censored_middles=fork,
                private_costs=dict(sorted(freq.items())), checked_lower=min(floors.values()), lower_by_route=floors,
                unique_phase_start_cases=total*8*(131072+131073),
                stop_phase_start_cases=total*run['unique']*(83+32767-9+1))


def main():
    report = check()
    put('audit', report)
    external = [Path(p) for p in [
        'data/derived/messages.json', 'data/derived/trigrams.csv', 'results/work/W671/deck.json',
        'data/reference_texts/kalevala_english_pg5186.txt', 'data/reference_texts/kalevala_finnish_pg7000.txt',
        'scripts/work/W714/inputs.py', 'scripts/work/W714/join.hpp', 'scripts/work/W714/deck.hpp',
        'scripts/work/W721/w721lib.py', 'scripts/work/W733/shared.py', 'scripts/work/W735/w735lib.py',
        'scripts/work/W754/inputs.py', 'scripts/work/W675/screen.py', 'scripts/work/W675/replay.py',
        'scripts/work/W675/legal.py', 'scripts/work/W720/w720lib.py', 'scripts/work/W709/w709lib.py']]
    compact = [p for p in o.glob('*.json') if p.stem != 'manifest']
    bulk = [p for p in g.iterdir() if p.suffix in ('.txt', '.in', '.log', '.bin') and p.name != 'index.txt']
    files = external+compact+bulk+[p for p in s.iterdir() if p.is_file()]
    put('manifest', dict(python=sys.version.split()[0], files={str(p):stamp(p) for p in sorted(files)},
                         interrupted=['generated/work_W823/initial-truncatedA.log']))
    sizes = [p.stat().st_size for p in o.iterdir()]
    assert max(sizes)<1<<20 and sum(sizes)<5<<20
    print('All checks passed. Results files, total bytes, largest bytes', len(sizes), sum(sizes), max(sizes))


if __name__ == '__main__':
    main()
