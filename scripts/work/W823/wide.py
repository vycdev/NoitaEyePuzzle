from common import *
from run import get_inputs


def trial(name, route):
    def limit():
        resource.setrlimit(resource.RLIMIT_CPU, (350, 350))
    log = tmp/(name+route+'.bin')
    with (tmp/(name+'.in')).open('rb') as f:
        p = subprocess.Popen([tmp/'wide', route, log], stdin=f, stdout=subprocess.PIPE,
                             preexec_fn=limit, text=True)
        stats = {}
        for r in p.stdout:
            label, *values = r.split()
            stats[label] = list(map(int, values[:-1]))+[float(values[-1])]
            if name == 'wide':
                print(route, r.strip(), flush=True)
        assert p.wait() == 0
    return stats, log.read_bytes()


def brute(w, y, k, s, o):
    q = tables(s)[1-o]
    for steps in itertools.product(range(k+1), repeat=len(w)-1):
        a = 0
        seen = {}
        for t, b in enumerate(steps+(0,)):
            c = w[t]
            x = q[81*t+a, y[t]]
            if seen.setdefault(c, x) != x:
                break
            a += b
        else:
            return 1
    return 0


def tests():
    ref = []
    with (tmp/'widecheck.in').open('w') as f:
        for i in range(240):
            (_, s), frame, o = settings[i % 12]
            r = rng('wide/tiny/'+str(i))
            k = [1, 2, 3, 5, 12][i % 5]
            length = {1: 10, 2: 8, 3: 7, 5: 6, 12: 5}[k]
            w = r.choices(range(3), k=length)
            cols = r.choices(range(9), k=3)
            steps = r.choices(range(k+1), k=length)
            y = bytearray(encode(range(length), s, o, [cols[c] for c in w], steps))
            if i % 2:
                t = r.randrange(length)
                y[t] = (y[t]+1) % 82
            ref.append(brute(w, y, k, s, o))
            f.write(line([length, 1, 1, length])+line(w)+'0\n'+line([i, s, o, k])+line(y))
        for lang, a, book, offsets, _ in books():
            for i, ((name, s), frame, o) in enumerate(settings*2):
                r = rng('wide/'+lang+'/'+str(i))
                j = r.choice(offsets)
                w = book[j:j+64]
                cols = r.choices(range(20), k=a)
                steps = [12]*64 if i % 3 == 0 else r.choices(range(13), k=64)
                y = encode(range(64), s, o, [cols[c] for c in w], steps)
                f.write(line([64, 1, 1, 64])+line(w)+'0\n'+line([lang+str(i), s, o, 12])+line(y))
                ref.append(1)
    times = {}
    for route in ['A', 'B']:
        data, raw = trial('widecheck', route)
        assert raw == bytes(ref)
        times[route] = data['FI23'][-1]
    return dict(times=times, tiny=240, true=sum(ref[:240]), plants=48)


def prepare():
    save('widecheck', tests())
    inputs, _ = get_inputs()
    with (tmp/'wide.in').open('w') as f:
        for lang, a, text, offsets, _ in books():
            f.write(line([len(text), len(offsets), 24, 64])+line(text)+line(offsets))
            for tag, (stop, o, pair) in inputs.items():
                if tag.startswith('eye.'):
                    for p, y in enumerate(pair):
                        f.write(line([lang+'.'+tag+'.'+str(p), stop, o, 12])+line(y))


def compare():
    results = {}
    for route in ['A', 'B']:
        log = (tmp/('wide'+route+'.bin')).read_bytes()
        rows = {}
        for line_text in (tmp/('wide'+route+'.log')).read_text().splitlines():
            r, label, *v = line_text.split()
            assert r == route
            rows[label] = list(map(int, v[:4]))+[float(v[4])]
        assert len(rows) == 48 and sum(r[0] for r in rows.values()) == len(log)
        assert sum(r[1] for r in rows.values()) == sum(log)
        results[route] = rows
    assert (tmp/'wideA.bin').read_bytes() == log
    assert {k: v[:2] for k, v in results['A'].items()} == {k: v[:2] for k, v in results['B'].items()}
    save('wide', dict(rows=results, count=len(log), hits=sum(log), sha=sha(log)))


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'prepare':
        prepare()
    elif mode == 'compare':
        compare()
    else:
        assert mode in ('A', 'B')
        trial('wide', mode)
