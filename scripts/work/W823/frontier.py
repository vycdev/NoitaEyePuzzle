from common import *
from practice import valid


def short_truth():
    toks = iter((tmp/'tiny.in').read_text().split())
    def vec(n):
        return [int(next(toks)) for _ in range(n)]
    ref = {}
    for case in range(1024):
        assert vec(3) == [5, 1, 0]
        words = []
        for p in (0, 1):
            assert vec(2) == [10, 2]
            words.append(vec(10)[:5])
            assert vec(2) == [0, 5]
        tag = next(toks)
        s, ori = vec(2)
        y = []
        for p in (0, 1):
            vec(3)
            y.append(vec(5))
        best = [0]*3
        for b in itertools.product(range(2), repeat=2):
            sets = [set(), set()]
            a = [0, 0]
            for i in range(5):
                for p in (0, 1):
                    c = words[p][i]
                    x = tables(s)[1-ori][81*i+a[p], y[p][i]]
                    sets[p].add((c, x, b[c]))
                    a[p] += b[c]
                for h, union in enumerate(sets+[sets[0] | sets[1]]):
                    if valid(union):
                        best[h] = max(best[h], i+1)
        ref[tag] = best
    return ref


def check(name):
    rows = {}
    if name == 'full':
        # The entire larger region fails already at 20 in the primary trie.
        with (tmp/'full.in').open() as source, (tmp/'length.in').open('w') as f:
            for _ in range(2):
                assert source.readline().split() == ['64','12','1']
                f.write(line([20,12,1]))
                for i in range(3): f.write(source.readline())
                for i in range(12):
                    f.write(source.readline())
                    for p in [0, 1]:
                        marks = source.readline().split()
                        f.write(line([5,10,20])+line(source.readline().split()[:20]))
            assert not source.read()
        name = 'length'
    for route in ['A', 'B']:
        def limit():
            resource.setrlimit(resource.RLIMIT_CPU, (180, 180))
        with (tmp/(name+'.in')).open('rb') as f:
            job = subprocess.Popen([tmp/'frontier', route], stdout=subprocess.PIPE,
                                   stdin=f, preexec_fn=limit, text=True)
            for s in job.stdout:
                if name != 'tiny': print(route, s.strip(), flush=True)
                tag, *stuff = s.split()
                row = [int(x) for x in stuff[:-1]]+[float(stuff[-1])]
                rec = rows.setdefault(tag, dict(best=row[:3]))
                assert rec['best'] == row[:3]
                rec[route] = row[3:]
            assert job.wait() == 0
    assert all(len(v) == 3 for v in rows.values())
    return rows


if __name__ == '__main__':
    expected = short_truth()
    tiny = check('tiny')
    assert expected == {k: v['best'] for k, v in tiny.items()}
    outrows = check('full')
    primary = json.loads((out/'full.json').read_text())
    assert outrows.keys() == primary.keys()
    for tag in primary:
        assert outrows[tag]['best'][:2] == [max(map(int, row['first'])) for row in primary[tag]['free']['sides']]
    save('frontier', dict(tiny=len(tiny), rows=outrows))
