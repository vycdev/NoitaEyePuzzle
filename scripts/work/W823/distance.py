from common import *
from run import get_inputs


def tests():
    ref = []
    with (tmp/'dc.in').open('w') as f:
        for i in range(120):
            (name, s), frame, o = settings[i % 12]
            r = rng('distance/tiny/'+str(i))
            w = r.choices(range(3), k=10)
            y = bytearray(encode(range(10), s, o, [w[j] for j in range(10)], r.choices(range(2), k=10)))
            for t in r.sample(range(10), i % 8):
                y[t] = r.randrange(82)
            best = [0]*3
            Q = tables(s)[1-o]
            for bits in itertools.product((0, 1), repeat=9):
                seen = {}
                a = 0
                for t, step in enumerate(bits+(0,)):
                    c = w[t]
                    key = c, Q[t*81+a, y[t]]
                    seen[key] = seen.get(key, 0)+1
                    best[c] = max(best[c], seen[key])
                    a += step
            ref.append(10-sum(best))
            f.write(line([10, 1, 1, 10])+line(w)+'0\n'+line([i, s, o])+line(y))
        for lang, a, book, offsets, _ in books():
            for i, ((name, s), frame, o) in enumerate(settings*2):
                r = rng('distance/'+lang+'/'+str(i))
                j = r.choice(offsets)
                w = book[j:j+64]
                v = bytearray(w)
                for k in r.sample(range(64), i//2):
                    v[k] = (v[k]+1) % a
                y = encode(v, s, o, r.sample(range(82), a), r.choices(range(2), k=a))
                f.write(line([64, 1, 1, 64])+line(w)+'0\n'+line([lang+str(i), s, o])+line(y))
    rows, meta, costs = run('dc')
    assert costs[:120] == bytes(ref)
    assert len(costs) == 168 and all(n <= (i % 24)//2 for i, n in enumerate(costs[120:]))
    return dict(**meta, tiny=120, plants=48, plant_costs=list(costs[120:]))


def run(name):
    result, times, raw = {}, [], None
    for route in ['A', 'B']:
        def limit():
            resource.setrlimit(resource.RLIMIT_CPU, (300, 300))
        log = tmp/(name+route+'.bin')
        with (tmp/(name+'.in')).open('rb') as f:
            job = subprocess.Popen([tmp/'distance', route, log], stdout=subprocess.PIPE,
                                   stdin=f, preexec_fn=limit, text=True)
            data = {}
            for s in job.stdout:
                tag, *stuff = s.split()
                row = {i: int(k) for i, k in enumerate(stuff[:-2]) if int(k)}
                if name == 'distance':
                    print(tag, route, min(row), row[min(row)], stuff[-1], flush=True)
                data[tag] = row
                cpu = float(stuff[-1])
            assert job.wait() == 0
            times.append(cpu)
            if result:
                assert result == data and raw == log.read_bytes()
            result, raw = data, log.read_bytes()
    return result, dict(times=times, sha=sha(raw), count=len(raw)), raw


if __name__ == '__main__':
    check = tests()
    print(check, flush=True)
    inputs, _ = get_inputs()
    with (tmp/'distance.in').open('w') as f:
        for lang, a, text, offsets, _ in books():
            f.write(line([len(text), len(offsets), 24, 64])+line(text)+line(offsets))
            for tag, (stop, o, pair) in inputs.items():
                if tag.startswith('eye.'):
                    for p, y in enumerate(pair):
                        f.write(line([lang+'.'+tag+'.'+str(p), stop, o])+line(y))
    rows, meta, costs = run('distance')
    assert len(rows) == 48 and len(costs) == 24*sum(len(b[3]) for b in books())
    save('distance', dict(controls=check, **meta, rows=rows))
