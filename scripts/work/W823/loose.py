from common import *
from short import possible
from verify import bad_pairs
from run import get_inputs


def exhaustive(w, y, s, o, b, frame):
    n = len(w)
    assert n == 20
    # Bit j is the extra draw after event j. No final flag is needed.
    bits = np.arange(1 << (n-1))
    first, live = {}, np.ones(len(bits), dtype=bool)
    ordered = []
    counts = np.zeros_like(bits)
    table = tables(s)[1-o]
    for j, c in enumerate(w):
        x = table[81*j+counts, y[j]]
        if c in first:
            live &= x == first[c]
        else:
            first[c] = x
        ordered.append(int(live.sum()))
        counts += (bits >> j) & 1
    dist = {}
    for key in bits[live]:
        marks = [int(key >> j) & 1 for j in range(n)]
        columns = [int(first[c][key]) for c in w]
        x = encode(range(n), s, o, columns, marks)
        assert x == y[:n]
        wire = w21.load_trigrams()[6]
        assert w21.enc_sd(list(b), x, frame, wire[:frame]) == wire[:frame+n]
        damage = 0
        for c in first:
            use = [m for m, k in zip(marks[:-1], w[:-1]) if k == c]
            damage += min(use.count(1), use.count(0))
        ranks = len(first)-len(set(columns))
        assert damage and ranks
        label = f'{damage}/{ranks}'
        dist[label] = dist.get(label, 0)+1
    assert dist
    return dict(words=int(live.sum()), damage=dist, after=ordered)


def main():
    start = time.process_time()
    resource.setrlimit(resource.RLIMIT_CPU, (150, 150))
    inputs, _ = get_inputs()
    earlier = json.loads((out/'short.json').read_text())['rows']
    detail = None
    sources = {}
    for lang, a, text, offsets, _ in books():
        mat = np.lib.stride_tricks.sliding_window_view(np.frombuffer(text, 'u1'), 64)[offsets]
        sources[lang] = mat
    results = {}
    for packet in ['full', 'subset', 'comparisons']:
        with (tmp/(packet+'.in')).open('rb') as f:
            p = subprocess.run([tmp/'loose'], stdin=f, check=True, capture_output=True)
        checks = {}
        for record in p.stdout.decode().splitlines():
            label, *stuff = record.split()
            lang, tag = label.split('.', 1)
            s, o, pair = inputs[tag]
            W = sources[lang]
            if packet != 'full':
                W = W[:1000]
            vals = list(map(int, stuff[:-1]))
            for panel, y in enumerate(pair):
                n = tiers[panel][0]
                q = tables(s)[1-o]
                x = [list(q[81*t:82*t+1, y[t]]) for t in range(64)]
                live = np.arange(len(W))
                for i, j in bad_pairs(x[:n]):
                    live = live[W[live, i] != W[live, j]]
                hits, length = 0, 0
                for offset in live:
                    w = bytes(W[offset])
                    if possible(x, w[:n], False, False):
                        hits += 1
                        m = n
                        while m < 64 and possible(x, w[:m+1], False, False):
                            m += 1
                        length = max(length, m)
                        if packet == 'full':
                            assert panel == 1 and tag == 'eye.D.1.W' and detail is None
                            detail = exhaustive(w[:n], y, s, o, i14.decks()['D'], 1)
                record = vals[4*panel:4*panel+4]
                assert record[:3] == [len(live), hits, length], (label, panel,record,len(live),hits,length)
                key = label+'.'+str(panel)
                if packet == 'full':
                    assert earlier[key][:2] == record[:2]
                checks[key] = record
            cpu = float(stuff[-1])
        results[packet] = dict(rows=checks, cpu=cpu)
    assert detail
    save('loose', dict(**results, audit=detail, cpu_python=time.process_time()-start))


if __name__ == '__main__':
    main()
