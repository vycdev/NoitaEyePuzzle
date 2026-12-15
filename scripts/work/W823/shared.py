from common import *
from run import get_inputs


def trial(name, route):
    def limit():
        resource.setrlimit(resource.RLIMIT_CPU, (500, 500))
    log = tmp/(name+route+'.bin')
    with (tmp/(name+'.in')).open('rb') as f:
        job = subprocess.Popen([tmp/'shared', route, log], stdout=subprocess.PIPE,
                               stdin=f, preexec_fn=limit, text=True)
        data = {}
        for s in job.stdout:
            tag, *stuff = s.split()
            if name != 'jointcheck':
                print(route, s.strip(), flush=True)
            data[tag] = list(map(int, stuff[:-1]))
            cpu = float(stuff[-1])
        assert job.wait() == 0
    return data, cpu, log.read_bytes()


def brute(w, s, o, y):
    Q = tables(s)[1-o]
    best = len(w)
    for bits in itertools.product((0, 1), repeat=len(w)-1):
        a = 0
        per_letter, pairs = {}, {}
        for t, step in enumerate(bits+(0,)):
            c = w[t]
            key = c, Q[81*t+a, y[t]]
            pairs[key] = pairs.get(key, 0)+1
            per_letter[c] = max(pairs[key], per_letter.get(c, 0))
            a += step
        best = min(best, len(w)-sum(per_letter.values()))
    return best


def tests():
    ref = []
    with (tmp/'jointcheck.in').open('w') as f:
        for i in range(240):
            (name, s), frame, o = settings[i % 12]
            r = rng('shared/tiny/'+str(i))
            w = r.choices(range(3), k=10)
            cols = r.choices(range(4), k=3)
            y = bytearray(encode(range(10), s, o, [cols[c] for c in w], r.choices(range(2), k=10)))
            for t in r.sample(range(10), i % 8):
                y[t] = r.randrange(82)
            best = brute(w, s, o, y)
            f.write(line([10, 1, 2, 10])+line(w))
            for j in [0, 1]:
                ref.append(int(best <= best-j))
                f.write(line([str(i)+'_'+str(j), s, o, best-j])+line(y)+'1 0\n')
        for lang, a, book, offsets, _ in books():
            for i, ((name, s), frame, o) in enumerate(settings*2):
                r = rng('shared/'+lang+'/'+str(i))
                j = r.choice(offsets)
                w = book[j:j+64]
                v = bytearray(w)
                for k in r.sample(range(64), 20):
                    v[k] = (v[k]+1) % a
                y = encode(v, s, o, r.sample(range(82), a), r.choices(range(2), k=a))
                f.write(line([64, 1, 1, 64])+line(w)+line([lang+str(i), s, o, 20])+line(y)+'1 0\n')
                ref.append(1)
    times = {}
    for route in ['A', 'B']:
        data, times[route], raw = trial('jointcheck', route)
        assert raw == bytes(ref)
    return dict(times=times, boundaries=240, plants=48)


def prepare(bound=20):
    check = json.loads((out/'distance.json').read_text())
    raw = (tmp/'distanceA.bin').read_bytes()
    assert raw == (tmp/'distanceB.bin').read_bytes() and sha(raw) == check['sha']
    inputs, _ = get_inputs()
    cur = 0
    with (tmp/'shared.in').open('w') as f:
        for lang, a, text, offsets, _ in books():
            f.write(line([len(text), len(offsets), 24, 64])+line(text))
            for tag, (stop, o, pair) in inputs.items():
                if tag.startswith('eye.'):
                    for p, y in enumerate(pair):
                        row = raw[cur:cur+len(offsets)]
                        cur += len(offsets)
                        label = lang+'.'+tag+'.'+str(p)
                        assert {str(i):row.count(i) for i in set(row)} == check['rows'][label]
                        off = [i for i, k in zip(offsets, row, strict=True) if k <= bound]
                        f.write(line([label, stop, o, bound])+line(y)+line([len(off)])+line(off))
    assert cur == len(raw)


def compare():
    results = {}
    for route in ['A', 'B']:
        log = (tmp/('shared'+route+'.bin')).read_bytes()
        rows = {}
        for line_text in (tmp/('clock'+route+'.log')).read_text().splitlines():
            r, label, *v = line_text.split()
            assert r == route
            rows[label] = list(map(int, v[:4]))+[float(v[4])]
        assert len(rows) == 48 and sum(r[0] for r in rows.values()) == len(log)
        assert sum(r[1] for r in rows.values()) == sum(log)
        results[route] = rows
    assert (tmp/'sharedA.bin').read_bytes() == log
    assert {k: v[:2] for k, v in results['A'].items()} == {k: v[:2] for k, v in results['B'].items()}
    save('shared', dict(rows=results, count=len(log), hits=sum(log), sha=sha(log)))


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'prepare':
        save('sharedcheck', tests())
        prepare()
    elif mode == 'compare':
        compare()
    else:
        assert mode in ('A', 'B')
        trial('shared', mode)
