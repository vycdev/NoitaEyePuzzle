"""SD after each partially finished original deal, continuation cursor free."""
from common import *
from verify import wires

lo = 9
upper = 83+32767
refstop = 1465118639


def decks():
    rec = json.loads(Path('results/work/W671/deck.json').read_text())
    w = wires()
    b = list(range(83))
    state = i14.S
    out = {}
    for d in range(1, 84):
        i = 83-d
        state = state*G % P
        j = (i*state+P//2)//P
        if d <= 82:
            assert rec['raw_draws'][d-1] == state and rec['j'][d-1] == j
        b[i], b[j] = b[j], b[i]
        if d < 9:
            continue
        assert b[74:] == [v[0] for v in w]
        inv = list(range(83))
        for t in range(d, 0, -1):
            s = i14.S*pow(G, t, P) % P
            k = 83-t
            a = (2*s*k+P)//(2*P)
            inv[k], inv[a] = inv[a], inv[k]
        assert [inv[v] for v in b] == list(range(83))
        out[d] = (list(b), inv, i == j)
    for d, key in zip([9, 82, 83], ['D9', 'D', 'D1']):
        assert bytes(out[d][0]) == i14.decks()[key]
    return out


def execute(name, route):
    def limit():
        resource.setrlimit(resource.RLIMIT_CPU, (390, 390))
    with (tmp/(name+'.in')).open('rb') as f:
        p = subprocess.Popen([tmp/'phase', route], stdin=f, stdout=subprocess.PIPE,
                             preexec_fn=limit, text=True)
        stats = {}
        for r in p.stdout:
            label, *values = r.split()
            stats[label] = list(map(int, values[:-1]))+[float(values[-1])]
            if name == 'stops':
                print(route, r.strip(), flush=True)
        assert p.wait() in (0, -9, -24)
    return stats


def checks(data):
    with (tmp/'stopcheck.in').open('w') as f:
        for lang, a, book, offsets, _ in books():
            for i, d in enumerate([9, 10, 81, 82, 83]+rng('stops/'+lang).sample(range(11, 81), 19)):
                r = rng('stopcheck/'+lang+'/'+str(i))
                j = r.choice(offsets)
                w = book[j:j+64]
                marks = r.choices(range(2), k=a)
                steps = [marks[c] for c in w] if i % 2 else r.choices(range(2), k=64)
                cols = r.sample(range(82), a)
                shift = [lo, d, d+32767, upper][i % 4]
                state = i14.S*pow(G, shift, P) % P
                o = (i//2) % 2
                y = encode(range(64), state, o, [cols[c] for c in w], steps)
                b = data[d][0]
                frame = 1+2*((i//4) % 2)
                wire = w21.enc_sd(b, y, frame, [b[74], 66, 5][:frame])
                assert sd_check(b, wire, frame) == y
                f.write(line([64, 1, 1, 64])+line(w)+'0\n'+line([lang+str(i), refstop, o, upper-lo])+line(y))
    times = {}
    for r in ['A', 'B']:
        result = execute('stopcheck', r)
        assert len(result) == 48 and all(v[-2] for v in result.values())
        times[r] = result['FI23'][-1]
    return times


def prepare():
    data = decks()
    times = checks(data)
    msg = wires()
    groups, blocked = {}, []
    for d, (b, inv, same) in data.items():
        for frame, panel in itertools.product((1, 3), (0, 6)):
            tag = f'{d}/{frame}/{panel}'
            w = msg[panel]
            y = sd_check(b, w, frame)
            prev = b[0] if frame == 1 else w[2]
            if y is None:
                assert w[frame] == prev
                blocked.append(tag)
                continue
            assert y == bytes(inv[g]-(inv[h] < inv[g]) for g, h in zip(w[frame:frame+64], [prev]+w[frame:frame+63]))
            groups.setdefault(y, []).append(tag)
    sources = list(books())
    text = sources[0][2]+sources[1][2]
    off = sources[0][3]+[i+len(sources[0][2]) for i in sources[1][3]]
    with (tmp/'stops.in').open('w') as f:
        f.write(line([len(text), len(off), len(groups)*2, 64])+line(text)+line(off))
        for index, y in enumerate(groups):
            for o in (0, 1):
                f.write(line([f'{index}.{o}', refstop, o, upper-lo])+line(y))
    save('stop_inputs', dict(positive=48, times=times, unique=len(groups), barred=blocked,
                             aliases=[[sha(y), aliases] for y, aliases in groups.items()],
                             self_swaps=[i for i, v in data.items() if v[-1]]))
    print(len(groups), len(blocked), flush=True)


def collect():
    meta = json.loads((out/'stop_inputs.json').read_text())
    rows = {}
    for r in ['A', 'B']:
        values = {}
        for row in (tmp/('stops'+r+'.log')).read_text().splitlines():
            route, tag, *stuff = row.split()
            assert route == r
            values[tag] = list(map(int, stuff[:-1]))+[float(stuff[-1])]
        rows[r] = values
    shared = rows['A'].keys() & rows['B'].keys()
    assert all(bool(rows['A'][k][-2]) == bool(rows['B'][k][-2]) for k in shared)
    checked = sum(len(meta['aliases'][int(tag.split('.')[0])][1]) for tag in shared)
    save('stops', dict(rows=rows, completed=checked, unique=len(shared),
                       hits=sum(bool(rows['A'][tag][-2]) for tag in shared)))


if __name__ == '__main__':
    mode = sys.argv[1]
    if mode == 'prepare':
        prepare()
    elif mode == 'collect':
        collect()
    else:
        assert mode in ('A', 'B')
        execute('stops', mode)
