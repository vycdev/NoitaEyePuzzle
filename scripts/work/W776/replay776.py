"""W776 driver: runs decide776, keeps its non-witness output as the log, and replays every
WIT line (one survivor per block) in Python from the deal alone: card lists, direct swaps,
pack.index lookups, bank check, equal readers for the copied pair, and equal advances for
equal hold-only coordinate prefixes (the free-count-per-trie-node rule). Witness lines stay
in memory only.
python -I replay776.py <log> <payload> <seed> <turns> <A> <B> -- <decide776 args...>"""
import subprocess, sys, time
sys.path.insert(0, __file__.rsplit('\\', 1)[0] if '\\' in __file__ else __file__.rsplit('/', 1)[0])
import payload776 as pl

def lines_of(path):
    out = []
    for row in open(path).read().split('\n'):
        if row.strip():
            v = list(map(int, row.split())); assert v[0] == len(v) - 1; out.append(v[1:])
    return out

def verify(wires, seed, turns, A, B, dr, step, lo, i, s, adv):
    f = 1 + 2 * (i // 2); h = i % 2
    d, moves = pl.deal(seed); moves = moves[::dr]
    bank = {1 + ((lo - 1 + n * step) % 82) for n in range(37)}
    # one full turn as a slot map, then powers
    deck = list(range(83))
    for a, b in moves:
        if b: deck[a], deck[b] = deck[b], deck[a]
    turn = [0] * 83
    for slot, card in enumerate(deck): turn[card] = slot
    def warm(pack, t):
        q, r = divmod(t, 82); m = turn[:]
        while q:
            if q & 1:
                new = [0] * 83
                for x in range(83): new[m[x]] = pack[x]
                pack = new
            m = [m[m[x]] for x in range(83)]; q >>= 1
        for k in range(r):
            a, b = moves[k]
            if b: pack[a], pack[b] = pack[b], pack[a]
        return pack
    readers = []; shared = {}
    for m_, line in enumerate(wires):
        pack = d[:]
        if h:
            j = pack.index(line[f - 1]); pack[0], pack[j] = pack[j], pack[0]
        hold = pack[:]  # tape-free deck for hold-only coordinates
        pack = warm(pack, s); t = s; rr = []; coords = []
        assert len(adv[m_]) == len(line) - f - 1
        for j in range(f, len(line)):
            c = line[j]
            x = hold.index(c); coords.append(x); hold[0], hold[x] = hold[x], hold[0]
            r = pack.index(c)
            if r not in bank: return 'reader outside bank'
            rr.append(r); pack[0], pack[r] = pack[r], pack[0]
            if j + 1 < len(line):
                n = adv[m_][j - f]
                if not 0 <= n <= 82: return 'count out of range'
                key = tuple(coords)
                if shared.setdefault(key, n) != n: return 'unequal counts at one trie node'
                for k in range(t, t + n):
                    a, b = moves[k % 82]
                    if b: pack[a], pack[b] = pack[b], pack[a]
                t += n
        readers.append(rr)
    for raw in (38, 39, 40):
        if readers[A][raw - f] != readers[B][raw - f]: return 'copied readers differ'
    return 'ok'

if __name__ == '__main__':
    log, payload, seed, turns, A, B = sys.argv[1:7]
    seed, turns, A, B = int(seed), int(turns), int(A), int(B)
    cmd = sys.argv[sys.argv.index('--') + 1:]
    wires = lines_of(payload)
    t0 = time.time(); res = {}
    with open(log, 'w') as out, open(payload) as inp:
        p = subprocess.Popen(cmd, stdin=inp, stdout=subprocess.PIPE, text=True)
        for row in p.stdout:
            if row.startswith('WIT '):
                head, *parts = row[4:].split('|')
                dr, step, lo, i, s = map(int, head.split())
                adv = [list(map(int, x.split())) for x in parts]
                v = verify(wires, seed, turns, A, B, dr, step, lo, i, s, adv)
                res[v] = res.get(v, 0) + 1
                continue
            out.write(row); out.flush()
        p.wait()
        out.write('python_replay %s rc %d wall %.1f\n' % (sorted(res.items()), p.returncode, time.time() - t0))
    print('python_replay', sorted(res.items()), 'rc', p.returncode)
