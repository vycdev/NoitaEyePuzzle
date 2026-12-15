from common import *
from run import get_inputs


def trial(name, route):
    def limit():
        resource.setrlimit(resource.RLIMIT_CPU, (500, 500))
    with (tmp/(name+'.in')).open('rb') as f:
        p = subprocess.Popen([tmp/'phase', route], stdin=f, stdout=subprocess.PIPE,
                             preexec_fn=limit, text=True)
        stats = {}
        for r in p.stdout:
            label, *values = r.split()
            stats[label] = list(map(int, values[:-1]))+[float(values[-1])]
            if name == 'phase':
                print(route, r.strip(), flush=True)
        assert p.wait() == 0
    return stats


def tiny_truth(w, y, s, o, hi):
    Q = tables(s)[1-o]
    for extra in range(hi+1):
        for steps in itertools.product((0, 1), repeat=len(w)-1):
            a = extra
            assigned = {}
            for i, inc in enumerate(steps+(0,)):
                v = Q[81*i+a, y[i]]
                if assigned.setdefault(w[i], v) != v:
                    break
                a += inc
            else:
                return True
    return False


def tests():
    ref = []
    with (tmp/'pcheck.in').open('w') as f:
        for i in range(96):
            (_, s), frame, o = settings[i % 12]
            r = rng('phase/tiny/'+str(i))
            hi = [7, 61, 63, 64, 65, 126, 128, 130][i % 8]
            w = r.choices(range(3), k=7)
            x = r.choices(range(82), k=3)
            y = bytearray(encode(range(7), s*pow(G, hi, P) % P, o,
                                 [x[c] for c in w], r.choices(range(2), k=7)))
            if i % 2:
                t = r.randrange(7)
                y[t] = (y[t]+1) % 82
            ref.append(tiny_truth(w, y, s, o, hi))
            f.write(line([7, 1, 1, 7])+line(w)+'0\n'+line([i, s, o, hi])+line(y))
        for lang, a, book, offsets, _ in books():
            for i, ((name, s), frame, o) in enumerate(settings*2):
                r = rng('phase/'+lang+'/'+str(i))
                j = r.choice(offsets)
                w = book[j:j+64]
                cols = r.choices(range(32), k=a)
                hi = 131071+int(name != 'D9')
                d = [hi, hi-1, 65535, 65536, 65537, 127, 0, 62, 63, 64, 65, hi-63][i % 12]
                steps = [1]*64 if i % 2 else r.choices(range(2), k=64)
                y = encode(range(64), s*pow(G, d, P) % P, o, [cols[c] for c in w], steps)
                ref.append(True)
                f.write(line([64, 1, 1, 64])+line(w)+'0\n'+line([lang+str(i), s, o, hi])+line(y))
    times = {}
    for route in ['A', 'B']:
        data = trial('pcheck', route)
        assert [bool(v[-2]) for v in data.values()] == ref
        times[route] = data['FI23'][-1]
    return dict(times=times, tiny=96, true=sum(ref[:96]), plants=48)


def prepare():
    save('phasecheck', tests())
    inputs, _ = get_inputs()
    # Share a prefix index across the two languages. Store all offsets
    # separately and never follow a word across the language boundary.
    data = list(books())
    text = data[0][2]+data[1][2]
    off = data[0][3]+[i+len(data[0][2]) for i in data[1][3]]
    with (tmp/'phase.in').open('w') as f:
        f.write(line([len(text), len(off), 16, 64])+line(text)+line(off))
        for tag, (stop, o, pair) in inputs.items():
            if tag.startswith('eye.D.') or tag.startswith('eye.D9.'):
                for p, y in enumerate(pair):
                    f.write(line([tag+'.'+str(p), stop, o, 131071+int(stop == 278659395)])+line(y))


def compare():
    results = {}
    for route in ['A', 'B']:
        rows = {}
        for line_text in (tmp/('phase'+route+'.log')).read_text().splitlines():
            r, label, *v = line_text.split()
            assert r == route
            rows[label] = list(map(int, v[:-1]))+[float(v[-1])]
        assert len(rows) == 16
        results[route] = rows
    assert {k: bool(v[-2]) for k, v in results['A'].items()} == {k: bool(v[-2]) for k, v in results['B'].items()}
    save('phase', dict(rows=results))


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'prepare':
        prepare()
    elif mode == 'compare':
        compare()
    else:
        assert mode in ('A', 'B')
        trial('phase', mode)
