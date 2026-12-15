"""W792 main comparison. All events are constructed and checked by two routes."""
from common import CELLS, W, frames, label, event_list, pair, write, cpu, EXES


def direct(cell, messages):
    deck, frame, j, name, stop, fn = cell
    n = {'S9':9,'S82':82,'S83':83}[name]
    p = 2**31-1
    def state(i):
        return 234899046*pow(16807,i,p)%p
    def digit(t):
        v = state(n+t+1)
        if fn == 'R':
            return (4*v > p) + (4*v > 3*p)
        return (3*v >= p) + (3*v >= 2*p)
    assert state(n) == stop
    base = list(range(83))
    for k in range(1, min(n,82)+1):
        a = 83-k
        b = (2*a*state(k)+p)//(2*p)
        base[a], base[b] = base[b], base[a]
    assert deck == ('D9' if n == 9 else 'D')
    offset = 1
    if frame == 'F2':
        idx = base.index(5)
        base[idx],base[0] = base[0],base[idx]
        offset = 3
    rows = []
    for line in messages:
        cards = base[:]
        u = v = None
        for pos in range(offset,len(line)):
            r = cards.index(line[pos])
            assert r > 0
            t = pos-offset
            if t >= 2:
                s,o = (v,u) if j==1 else (u,v)
                rows.append((t,r-1,s,o,line[pos-1]))
            u,v = v,r-1
            cards = [cards[r]]+cards[r+1:]+cards[1:r]+[cards[0]]
    return rows, [digit(t) for t in range(max(map(len,messages))-offset)]


def problem(cell, messages, bases):
    deck, frame, j, _, state, fn = cell
    y, bad = frames.packet(bases[deck], frame, 1, messages)
    assert not bad
    cards = [row[3 if frame=='F2' else 1:] for row in messages]
    packet = frames.initial(bases[deck], frame), y, cards, j
    ev = event_list(y, cards, j)
    d = W.stream(state, fn, max(map(len, y)))
    assert (ev, d) == direct(cell, messages)
    return packet, ev, d


def main():
    start = cpu()
    messages, bases = frames.inputs(), frames.decks()
    used = {name:0 for name in EXES}
    cases = []
    for i, cell in enumerate(CELLS):
        packet, ev, d = problem(cell, messages, bases)
        allocation = (1480-max(used.values()))/(len(CELLS)-i)
        res = pair(ev, d, 82, allocation, packet=packet)
        for key in EXES:
            used[key] += res[key]['total_cpu']
        a, b = [res[key] for key in EXES]
        print(label(cell), res['status'], a['closed'], a['depth'], a['min_terms'],
              b['min_terms'], used, flush=True)
        cases.append(dict(cell=label(cell),clock=len(d),**res))
    write('eyes.json', dict(cases=cases, per_walk=used, cpu=cpu()-start))


if __name__ == '__main__':
    main()
