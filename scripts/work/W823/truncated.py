"""Last four entries arbitrary, with 78..82 calls and both orientations."""
from common import *
from run import get_inputs


def trial(name, route):
    def limit():
        resource.setrlimit(resource.RLIMIT_CPU, (250, 250) if route=='B' else (180, 180))
    log = tmp/(name+route+'.bin')
    with (tmp/(name+'.in')).open('rb') as f:
        p = subprocess.Popen([tmp/'classes', route, log], stdin=f, stdout=subprocess.PIPE,
                             preexec_fn=limit, text=True)
        stats = {}
        for r in p.stdout:
            label, *values = r.split()
            stats[label] = list(map(int, values[:-1]))+[float(values[-1])]
            if name == 'truncated':
                print(route, r.strip(), flush=True)
        assert p.wait() == 0
    return stats, log.read_bytes()


def plant(word, stop, cols, r):
    s = stop
    emit = []
    for t, c in enumerate(word):
        q = list(range(82))
        for i in range(81, 3, -1):
            s = (s*G) % P
            j = round(i*s/P)
            q[i], q[j] = q[j], q[i]
        q[:4] = r.sample(q[:4], 4)
        emit.append(q[cols[c]] if t % 2 else q.index(cols[c]))
        for i in range(t % 5):
            s = s*G % P
    return emit


def tiny_truth(w, y, s):
    q, qi = tables(s)
    for steps in itertools.product(range(5), repeat=len(w)-1):
        a = 0
        seen = {}
        for i, inc in enumerate(steps+(0,)):
            if y[i] >= 4:
                names = {int(tab[78*i+a, y[i]]) for tab in (q, qi)}
                names = {0 if v < 4 else v for v in names}
                u = seen.get(w[i], names) & names
                if not u:
                    break
                seen[w[i]] = u
            a += inc
        else:
            return 1
    return 0


def tests():
    ref = []
    with (tmp/'truncheck.in').open('w') as f:
        for i in range(96):
            (_, s), frame, o = settings[i % 12]
            r = rng('stop/tiny/'+str(i))
            w = r.choices(range(3), k=6)
            y = plant(w, s, r.sample(range(82), 3), r)
            if i % 2:
                t = r.randrange(6)
                y[t] = (y[t]+1) % 82
            ref.append(tiny_truth(w, y, s))
            f.write(line([6, 1, 1, 6])+line(w)+'0\n'+line([i, s, 2, 4])+line(y))
        for lang, a, book, offsets, _ in books():
            for i, ((name, s), frame, o) in enumerate(settings*2):
                r = rng('stop/'+lang+'/'+str(i))
                j = r.choice(offsets)
                w = book[j:j+64]
                cols = r.sample(range(82), a)
                c = w[0]
                slot = int(tables(s)[0][0, r.randrange(4)])
                if slot in cols:
                    pos = cols.index(slot)
                    cols[pos], cols[c] = cols[c], slot
                else:
                    cols[c] = slot
                y = plant(w, s, cols, r)
                assert y[0] < 4
                f.write(line([64, 1, 1, 64])+line(w)+'0\n'+line([lang+str(i), s, 2, 4])+line(y))
                ref.append(1)
    times = {}
    for route in ['A', 'B']:
        data, raw = trial('truncheck', route)
        assert raw == bytes(ref)
        times[route] = data['FI23'][-1]
    return dict(times=times, tiny=96, true=sum(ref[:96]), plants=48)


def prepare():
    save('truncheck', tests())
    inputs, _ = get_inputs()
    with (tmp/'truncated.in').open('w') as f:
        for lang, a, text, offsets, _ in books():
            f.write(line([len(text), len(offsets), 12, 64])+line(text)+line(offsets))
            for tag, (stop, o, pair) in inputs.items():
                if tag.startswith('eye.') and not o:
                    for p, y in enumerate(pair):
                        f.write(line([lang+'.'+tag[:-1]+'mix.'+str(p), stop, 2, 4])+line(y))


def compare():
    results = {}
    for route in ['A', 'B']:
        log = (tmp/('truncated'+route+'.bin')).read_bytes()
        rows = {}
        for line_text in (tmp/('truncated'+route+'.log')).read_text().splitlines():
            r, label, *v = line_text.split()
            assert r == route
            rows[label] = list(map(int, v[:4]))+[float(v[4])]
        assert len(rows) == 24 and sum(r[0] for r in rows.values()) == len(log)
        assert sum(r[1] for r in rows.values()) == sum(log)
        results[route] = rows
    assert (tmp/'truncatedA.bin').read_bytes() == log
    assert {k: v[:2] for k, v in results['A'].items()} == {k: v[:2] for k, v in results['B'].items()}
    save('truncated', dict(rows=results, count=len(log), hits=sum(log), sha=sha(log)))


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'prepare':
        prepare()
    elif mode == 'compare':
        compare()
    else:
        assert mode in ('A', 'B')
        trial('truncated', mode)
