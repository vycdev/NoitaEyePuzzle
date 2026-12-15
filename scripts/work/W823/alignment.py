from common import *
from run import get_inputs


def trial(name, route):
    def limit():
        resource.setrlimit(resource.RLIMIT_CPU, (540, 540))
    log = tmp/(name+route+'.bin')
    with (tmp/(name+'.in')).open('rb') as f:
        p = subprocess.Popen([tmp/'alignment', route, log], stdin=f, stdout=subprocess.PIPE,
                             preexec_fn=limit, text=True)
        stats = {}
        for r in p.stdout:
            label, *values = r.split()
            stats[label] = list(map(int, values[:-1]))+[float(values[-1])]
            if name == 'alignment':
                print(route, r.strip(), flush=True)
        assert p.wait() == 0
    return stats, log.read_bytes()


def tiny_truth(w, y, s, o, e):
    q = tables(s)[1-o]
    n = len(y)
    # Exhaust binary paths. Standard edit recursion, with equality
    # to the first kept occurrence on the remaining diagonal edges.
    for steps in itertools.product((0, 1), repeat=n-1):
        a = 0
        xs = []
        for i, inc in enumerate(steps+(0,)):
            xs.append(q[81*i+a, y[i]])
            a += inc

        def possible(t, i, budget, seen):
            if budget < 0:
                return False
            if t == n:
                return True
            if i == len(w):
                return n-t <= budget
            c = w[i]
            if seen.get(c, xs[t]) == xs[t] and possible(t+1, i+1, budget, {**seen, c: xs[t]}):
                return True
            return (possible(t+1, i, budget-1, seen) or possible(t, i+1, budget-1, seen)
                    or possible(t+1, i+1, budget-1, seen))
        if possible(0, 0, e, {}):
            return True
    return False


def tests():
    ref = []
    with (tmp/'aligncheck.in').open('w') as f:
        for i in range(240):
            (_, s), frame, o = settings[i % 12]
            r = rng('alignment/tiny/'+str(i))
            e = i % 4
            w = r.choices(range(3), k=7+r.randrange(-e, e+1))
            x = r.choices(range(82), k=3)
            v = (w+[0]*7)[:7]
            y = bytearray(encode(range(7), s, o, [x[c] for c in v], r.choices(range(2), k=7)))
            for t in r.sample(range(7), (i//4) % 5):
                y[t] = r.randrange(82)
            ref.append(tiny_truth(w, y, s, o, e))
            f.write(line([len(w), 1, 1, 7])+line(w)+'0\n'+line([i, s, o, e])+line(y))
        for lang, a, book, offsets, _ in books():
            for i, ((name, s), frame, o) in enumerate(settings*2):
                r = rng('alignment/'+lang+'/'+str(i))
                j = r.randrange(len(book)-68)
                ops = ['IIII', 'DDDD', 'SSSS', 'IDDI', 'SIDI', 'DSDS'][i % 6]
                w = book[j:j+64+ops.count('D')-ops.count('I')]
                v = list(w)
                for pos, k in zip([0, 1, 30, len(w)-1][::-1], ops):
                    if k == 'D':
                        v.pop(pos)
                    elif k == 'I':
                        v.insert(pos, r.randrange(a))
                    else:
                        v[pos] = (v[pos]+1) % a
                assert len(v) == 64
                y = encode(v, s, o, r.sample(range(82), a), r.choices(range(2), k=a))
                ref.append(True)
                f.write(line([len(w), 1, 1, 64])+line(w)+'0\n'+line([lang+str(i), s, o, 4])+line(y))
    times = {}
    seen = []
    for route in ['A', 'B']:
        data, raw = trial('aligncheck', route)
        assert len(raw) == len(ref)
        assert all(not hit or row for hit, row in zip(ref, raw, strict=True))
        times[route] = data['FI23'][-1]
        seen.append(raw)
    return dict(times=times, tiny=240, true=sum(ref[:240]), plants=48,
                relaxed=[sum(raw[:240]) for raw in seen],
                differences=sum(i != j for i, j in zip(*seen)))


def prepare():
    save('aligncheck', tests())
    inputs, _ = get_inputs()
    with (tmp/'alignment.in').open('w') as f:
        for lang, a, text, offsets, _ in books():
            f.write(line([len(text), len(offsets), 24, 64])+line(text)+line(offsets))
            for tag, (stop, o, pair) in inputs.items():
                if tag.startswith('eye.'):
                    for p, y in enumerate(pair):
                        f.write(line([lang+'.'+tag+'.'+str(p), stop, o, 4])+line(y))


def compare():
    results = {}
    for route in ['A', 'B']:
        log = (tmp/('alignment'+route+'.bin')).read_bytes()
        rows = {}
        for line_text in (tmp/('alignment'+route+'.log')).read_text().splitlines():
            r, label, *v = line_text.split()
            assert r == route
            rows[label] = list(map(int, v[:5]))+[float(v[5])]
        assert len(rows) == 48 and sum(r[0] for r in rows.values()) == len(log)
        assert sum(r[1] for r in rows.values()) == sum(log)
        results[route] = rows
    assert (tmp/'alignmentA.bin').read_bytes() == log
    assert {k: v[:2] for k, v in results['A'].items()} == {k: v[:2] for k, v in results['B'].items()}
    save('alignment', dict(rows=results, count=len(log), hits=sum(log), sha=sha(log)))


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'prepare':
        prepare()
    elif mode == 'compare':
        compare()
    else:
        assert mode in ('A', 'B')
        trial('alignment', mode)
