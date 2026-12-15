from common import *
from run import get_inputs


def costs(w, y, s, o):
    q = tables(s)[1-o]
    hist = {}
    top = 0
    for steps in itertools.product((0, 1), repeat=len(w)-1):
        a = 0
        counts, score = {}, {}
        for i, b in enumerate(steps+(0,)):
            c = w[i]
            key = c, q[81*i+a, y[i]]
            counts[key] = counts.get(key, 0)+1
            score[c] = max(score.get(c, 0), counts[key])
            hist[c] = max(hist.get(c, 0), score[c])
            a += b
        top = max(top, sum(score.values()))
    return len(w)-sum(hist.values()), len(w)-top


def trial(name, route):
    def limit():
        resource.setrlimit(resource.RLIMIT_CPU, (645, 645))
    with (tmp/(name+'.in')).open('rb') as f, (tmp/(name+route+'.txt')).open('w') as log:
        proc = subprocess.Popen([tmp/'minimum', route], stdin=f, stdout=log, preexec_fn=limit)
        assert proc.wait() in (0, 2)
    return (tmp/(name+route+'.txt')).read_text().splitlines()


def prepare():
    truth, gaps = [], 0
    with (tmp/'mincheck.in').open('w') as f:
        for i in range(96):
            r = rng('minimum/'+str(i))
            (_, s), frame, o = settings[i % 12]
            data = []
            text = b''
            for j in range(3):
                w = bytes(r.choices(range(3), k=10))
                x = r.sample(range(82), 3)
                # Each letter has an independent legal schedule. Some
                # combinations have no common schedule at the same cost.
                schedules = [r.choices([0, 1], k=10) for _ in range(3)]
                y = bytes(tables(s)[o][81*t+sum(schedules[c][:t]), x[c]] for t, c in enumerate(w))
                private, joint = costs(w, y, s, o)
                gaps += int(private < joint)
                data.append((len(text), private, joint, y))
                text += w
            truth.append(min(row[2] for row in data))
            f.write(line([10, 1, 3, 0, 9])+line([len(text)])+line(text))
            for j, lower, _, y in data:
                f.write(line([0, s, o])+line(y)+line([1, j, lower]))
    assert gaps
    for route in ['A', 'B']:
        lines = trial('mincheck', route)
        assert [int(r.split()[1]) for r in lines if r.startswith('end ')] == truth
    save('mincheck', dict(sets=len(truth), gap_cases=gaps, positive_minima=sum(t>0 for t in truth)))
    data = list(books())
    raw = (tmp/'distanceA.bin').read_bytes()
    assert raw == (tmp/'distanceB.bin').read_bytes()
    assert sha(raw) == json.loads((out/'distance.json').read_text())['sha']
    assert json.loads((out/'shared.json').read_text())['hits'] == 0
    inputs, _ = get_inputs()
    cur = 0
    with (tmp/'minimum.in').open('w') as f:
        f.write(line([64, 2, 48, 21, 26]))
        for lang, a, text, offsets, _ in data:
            f.write(line([len(text)])+line(text))
        for j, (lang, a, text, offsets, _) in enumerate(data):
            for tag, (stop, o, pair) in inputs.items():
                if tag.startswith('eye.'):
                    for p, y in enumerate(pair):
                        row = raw[cur:cur+len(offsets)]
                        cur += len(offsets)
                        f.write(line([j, stop, o])+line(y)+line([len(row)]))
                        f.write(' '.join(f'{a} {b}' for a, b in zip(offsets, row, strict=True))+'\n')
    assert cur == len(raw)


def collect():
    results = {}
    for mode in ('A', 'B'):
        lines = (tmp/('minimum'+mode+'.txt')).read_text().splitlines()
        results[mode] = [[int(v) for v in r.split()[:-1]]+[float(r.split()[-1])]
                         for r in lines if not r.startswith('end ')]
        results[mode+'done'] = lines[-1].startswith('end ')
    for a, b in zip(results['A'], results['B']):
        assert a[:6] == b[:6]
    save('minimum', results)


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'prepare':
        prepare()
    elif mode == 'collect':
        collect()
    else:
        assert mode in ('A', 'B')
        print(trial('minimum', mode)[-1])
