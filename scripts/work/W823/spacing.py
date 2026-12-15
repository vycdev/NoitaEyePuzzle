from common import *
from run import get_inputs


def write_case(f, tag, stop, o, hi, y):
    f.write(line([tag, stop, o, hi, len(y)])+line(y))


def brute(w, y, space, s, o, hi):
    Q = tables(s)[1-o]
    n = len(y)
    true = relax = checks = 0
    def feasible(u):
        nonlocal checks
        for start in range(hi+1):
            for steps in itertools.product((0, 1), repeat=n-1):
                checks += 1
                seen = {}
                a = start
                for t, c in enumerate(u):
                    col = Q[81*t+a, y[t]]
                    if seen.setdefault(c, col) != col:
                        break
                    if t+1 < n:
                        a += steps[t]
                else:
                    return True
        return False

    def necessary(u):
        old = {}
        valid = []
        current = set(range(hi+1))
        for t, c in enumerate(u):
            if c in old:
                i = old[c]
                current = {b for b in current if any(a <= b <= a+t-i and Q[81*i+a, y[i]] == Q[81*t+b, y[t]]
                                                      for a in valid[i])}
            if not current:
                return False
            valid.append(current)
            old[c] = t
            current = current | {a+1 for a in current}
        return True

    def go(p, u):
        nonlocal true, relax
        if len(u) == n:
            hit = feasible(u)
            maybe = necessary(u)
            assert not hit or maybe
            true += hit
            relax += maybe
        elif p < len(w):
            go(p+1, u+[w[p]])
            if w[p] == space:
                go(p+1, u)
    go(0, [])
    return true, relax, checks


def controls():
    ref = []
    with (tmp/'spacecheck.in').open('w') as f:
        for i in range(144):
            (name, s), frame, o = settings[i % 12]
            r = rng('space/tiny/'+str(i))
            text = bytes([r.randrange(3), 3, r.randrange(3), r.randrange(3), 3, r.randrange(3), 3, 0, 1, 0])
            w = bytes(c for c in text if c != 3 or r.randrange(2))[:7]
            start = r.randrange(4)
            x = [r.randrange(2) for _ in range(4)]
            steps = r.choices([0, 1], k=7)
            y = encode(range(7), s*pow(G, start, P) % P, o, [x[c] for c in w], steps)
            if i % 2:
                y = y[:-1]+bytes([(y[-1]+1) % 82])
            ref.append(brute(text, y, 3, s, o, 3))
            f.write(line([len(text), 3, 1, 1])+line(text))
            write_case(f, 'tiny'+str(i), s, o, 3, y)
        for lang, a, book, offsets, _ in books():
            for i, ((name, s), frame, o) in enumerate(settings*2):
                r = rng('space/'+lang+'/'+str(i))
                j = r.randrange(len(book)-120)
                source = book[j:j+120]
                w = bytes(c for c in source if c != a-1 or r.randrange(2))[:64]
                assert len(w) == 64
                hi = 255+int(name != 'D9')
                start = [0, hi, hi-1, 32, 63, 64, 127, 128, 191, 192, 254, 255][i % 12]
                cols = r.choices(range(8), k=a)
                steps = r.choices([0, 1], k=64) if i < 12 else [1]*64
                y = encode(range(64), s*pow(G, start, P) % P, o, [cols[c] for c in w], steps)
                f.write(line([len(source), a-1, 1, 1])+line(source))
                write_case(f, lang+str(i), s, o, hi, y)
    rows, times = run('spacecheck')
    assert len(rows) == 192
    for i, (hit, maybe, checks) in enumerate(ref):
        assert rows['tiny'+str(i)][0] == maybe
    assert min(row[0] for tag, row in rows.items() if not tag.startswith('tiny')) >= 1
    return dict(times=times, tiny=list(map(sum, zip(*ref))), plants=48)


def run(name):
    result, times = {}, []
    for route in ['A', 'B']:
        def limit():
            resource.setrlimit(resource.RLIMIT_CPU, (500, 500))
        with (tmp/(name+'.in')).open('rb') as f:
            job = subprocess.Popen([tmp/'spacing', route], stdout=subprocess.PIPE,
                                   stdin=f, preexec_fn=limit, text=True)
            data = {}
            for s in job.stdout:
                tag, *stuff = s.split()
                row = [int(x) for x in stuff[:-1]]
                if name != 'spacecheck':
                    print(tag, route, row[0], max(t for t, v in enumerate(row[3::2]) if v),
                          stuff[-1], flush=True)
                data[tag] = row
                cpu = float(stuff[-1])
            assert job.wait() == 0
            times.append(cpu)
            if result:
                assert result == data
            result = data
    return result, times


if __name__ == '__main__':
    check = controls()
    print(check, flush=True)
    inputs, _ = get_inputs()
    with (tmp/'spacing.in').open('w') as f:
        for lang, a, book, offsets, _ in books():
            f.write(line([len(book), a-1, 16, 0])+line(book))
            for tag, (stop, o, pair) in inputs.items():
                if tag.startswith('eye.D.') or tag.startswith('eye.D9.'):
                    for p, y in enumerate(pair):
                        write_case(f, lang+'.'+tag+'.'+str(p), stop, o, 255+int(stop == 278659395), y)
    rows, times = run('spacing')
    assert len(rows) == 32
    save('spacing', dict(controls=check, times=times, rows=rows))
