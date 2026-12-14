"""Small self-contained replay of the negative certificates from physical rows.
No imports from decision code. Only assumes that a rank has one tag and that the
same pool pair has one feature. It ignores even the all-different requirement.
"""
from pathlib import Path
from statistics import median
from collections import Counter
import json
import time

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'results/work/W786'


def physical():
    data = json.loads((ROOT/'data/derived/messages.json').read_text())['messages']
    out = []
    for name in ('east1','west1','east2','west2','east3','west3','east4','west4','east5'):
        raw = data[name]
        rows = raw['rows']
        glyphs = []
        for top, bot in zip(rows[::2], rows[1::2]):
            for x in range(0, len(top), 3):
                if x+1 < len(top) and x < len(bot):
                    glyphs.append(25*top[x]+5*top[x+1]+bot[x])
                if x+2 < min(len(top), len(bot)):
                    glyphs.append(25*bot[x+2]+5*bot[x+1]+top[x+2])
        assert glyphs == raw['values']
        out.append(glyphs)
    return out


def draw():
    s = 234899046
    while True:
        hi, lo = divmod(s, 127773)
        s = 16807*lo - 2836*hi
        if s < 0:
            s += 2147483647
        yield s


def shuffled(stream, size, draws):
    deck = list(range(size))
    for k in range(size-1, size-1-draws, -1):
        a, b = divmod(k*next(stream), 2147483647)
        a += 2*b > 2147483647
        deck[a], deck[k] = deck[k], deck[a]
    return deck


def trace(board, panel, reader):
    st = 3 if reader == 'c3' or reader.startswith('F2') else 1
    prev = panel[2] if st == 3 else board[0]
    tail = board[1:]
    if prev != board[0]:
        tail[tail.index(prev)] = board[0]
    y = []
    for card in panel[st:]:
        if reader[0] == 'c':
            y.append(sum(a != prev for a in board[:board.index(card)]))
        else:
            k = tail.index(card)
            y.append(k)
            tail[k] = prev
            if reader[-1] == '1':
                tail = tail[k+1:]+tail[:k+1]
        prev = card
    return y


def observations(key, ids, panels, raw=False):
    _, stop, reader, mix, stride, lag, direction = key.split('/')
    stream = draw()
    board = shuffled(stream, 83, (9,82,83)[int(stop)])
    assert board[74:] == [p[0] for p in panels]
    order = shuffled(stream, 81, int(mix)*80)
    clocks = []
    for t in range(max(ids)//9+1):
        perm = shuffled(stream, 3, 2)
        next(stream)
        clocks.append(perm if direction == 'W' else [perm.index(h) for h in range(3)])

    def pool(r):
        return order.index(r)%27 if stride=='1' else order.index(r)//3

    rows = []
    ranks = {}
    for i in ids:
        t, p = divmod(i, 9)
        if p not in ranks:
            ranks[p] = trace(board, panels[p], reader)
        j = int(lag)
        y = ranks[p]
        assert t >= j+1
        pair = y[t-j], y[t-j-1]
        if not raw:
            assert 81 not in (y[t], *pair)
            pair = tuple(map(pool, pair))
        rows.append((t, p, y[t], y[t-j], y[t-j-1], pair, clocks[t]))
    return rows


def consistent(rows):
    # A tag at one endpoint determines both sides along every reachable edge.
    # Split independently if the remaining incidence graph is disconnected.
    if not rows:
        return True
    for initial in (0, 1, 2):
        tags = {rows[0][2]: initial}
        H = {}
        todo = rows
        while True:
            rest = []
            for t, p, a, b, c, key, perm in todo:
                if a in tags:
                    h = perm.index(tags[a])
                    if H.setdefault(key, h) != h:
                        break
                elif key in H:
                    tags[a] = perm[H[key]]
                else:
                    rest.append((t,p,a,b,c,key,perm))
            else:
                if len(rest) == len(todo):
                    return consistent(rest)
                todo = rest
                continue
            break
    return False


def main():
    before = time.process_time()
    panels = physical()
    out = {}
    for filename in ['cells', 'late_cells']:
        data = json.loads((OUT/(filename+'.json')).read_text())
        stats = Counter()
        sample = None
        first, length = [], []
        for key, cell in data.items():
            if not key.startswith('group/'):
                continue
            ids = cell['proof']
            rows = observations(key, ids, panels)
            if filename.startswith('late'):
                r = key.split('/')[2]
                start = 3 if r == 'c3' or r.startswith('F2') else 1
                assert rows[0][0]+start-int(key.split('/')[5])-1 >= 25
            assert not consistent(rows)
            # Every printed core is irreducible for these two assumptions.
            assert all(consistent(rows[:i]+rows[i+1:]) for i in range(len(rows)))
            if sample is None or len(rows) < len(sample[1]):
                sample = key, rows
            first.append(max(ids)//9)
            length.append(len(ids))
            stats['proofs'] += 1
            stats['events'] += len(ids)
            stats['both_inputs_changed'] += any(a[5]==b[5] and a[3] != b[3] and a[4] != b[4]
                                                for a in rows for b in rows)
        assert len(length) == 864
        out[filename] = dict(stats=stats, first=[min(first),median(first),max(first)],
                             length=[min(length),median(length),max(length)], shortest=sample)
    out['cpu'] = time.process_time()-before
    print(out)
    (OUT/'replay.json').write_text(json.dumps(out, indent=1)+'\n')


if __name__ == '__main__':
    main()
