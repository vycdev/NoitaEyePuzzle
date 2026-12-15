from common import *
from run import get_inputs


def trial(name, route):
    def limit():
        resource.setrlimit(resource.RLIMIT_CPU, (330, 330))
    log = tmp/(name+route+'.bin')
    with (tmp/(name+'.in')).open('rb') as f:
        p = subprocess.Popen([tmp/'variants', route, log], stdin=f, stdout=subprocess.PIPE,
                             preexec_fn=limit, text=True)
        stats = {}
        for r in p.stdout:
            label, *values = r.split()
            stats[label] = list(map(int, values[:-1]))+[float(values[-1])]
            if name == 'variants':
                print(route, r.strip(), flush=True)
        assert p.wait() in (0, 2)
    return stats, log.read_bytes()


def tiny_truth(w, y, s, o, k):
    q = tables(s)[1-o]
    for steps in itertools.product((0, 1), repeat=len(w)-1):
        a = 0
        assignments = {}
        for i, inc in enumerate(steps+(0,)):
            v = q[81*i+a, y[i]]
            seen = assignments.setdefault(w[i], set())
            seen.add(v)
            if len(seen) > k:
                break
            a += inc
        else:
            return True
    return False


def tests():
    ref = []
    with (tmp/'varcheck.in').open('w') as f:
        for i in range(240):
            (_, s), frame, o = settings[i % 12]
            r = rng('variants/tiny/'+str(i))
            k = 2+(i//12) % 2
            w = r.choices(range(3), k=11)
            x = [r.sample(range(82), k) for _ in range(3)]
            y = bytearray(encode(range(11), s, o, [r.choice(x[c]) for c in w], r.choices(range(2), k=11)))
            if i % 2:
                t = r.randrange(11)
                y[t] = (y[t]+1) % 82
            ref.append(tiny_truth(w, y, s, o, k))
            f.write(line([11, 1, 1, 11])+line(w)+'0\n'+line([i, s, o, k])+line(y))
        for lang, a, book, offsets, _ in books():
            for i, ((name, s), frame, o) in enumerate(settings*4):
                r = rng('variants/'+lang+'/'+str(i))
                j = r.choice(offsets)
                w = book[j:j+64]
                k = 2+i//24
                cols = [r.sample(range(82), k) for _ in range(a)]
                steps = r.choices(range(2), k=64)
                values = [cols[c][steps[t]] if i < 12 else r.choice(cols[c]) for t, c in enumerate(w)]
                y = encode(range(64), s, o, values, steps)
                ref.append(True)
                f.write(line([64, 1, 1, 64])+line(w)+'0\n'+line([lang+str(i), s, o, k])+line(y))
    times = {}
    for route in ['A', 'B']:
        data, raw = trial('varcheck', route)
        assert raw == bytes(ref)
        times[route] = data['FI47'][-1]
    return dict(times=times, tiny=240, true=sum(ref[:240]), plants=96)


def prepare():
    save('varcheck', tests())
    inputs, _ = get_inputs()
    data = list(books())
    with (tmp/'variants.in').open('w') as f:
        for k in (2, 3):
            for lang, a, text, offsets, _ in data:
                f.write(line([len(text), len(offsets), 24, 64])+line(text)+line(offsets))
                for tag, (stop, o, pair) in inputs.items():
                    if tag.startswith('eye.'):
                        for p, y in enumerate(pair):
                            f.write(line([str(k)+'.'+lang+'.'+tag+'.'+str(p), stop, o, k])+line(y))


def compare():
    results = {}
    for route in ['A', 'B']:
        rows = {}
        for line_text in (tmp/('variants'+route+'.log')).read_text().splitlines():
            r, label, *v = line_text.split()
            assert r == route
            rows[label] = list(map(int, v[:4]))+[float(v[4])]
        results[route] = rows
    shared = [k for k in results['A'] if k in results['B']]
    n, hits = 0, 0
    for k in shared:
        assert results['A'][k][:2] == results['B'][k][:2]
        n += results['A'][k][0]
        hits += results['A'][k][1]
    assert all(list(rows)[:len(shared)] == shared for rows in results.values())
    log = (tmp/'variantsA.bin').read_bytes()[:n]
    assert (tmp/'variantsB.bin').read_bytes()[:n] == log and len(log) == n and sum(log) == hits
    save('variants', dict(rows=results, cells=len(shared), count=n, hits=hits, sha=sha(log)))


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'prepare':
        prepare()
    elif mode == 'compare':
        compare()
    else:
        assert mode in ('A', 'B')
        trial('variants', mode)
