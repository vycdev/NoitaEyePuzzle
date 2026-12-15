"""Find short equality contradictions that cover both complete books."""
from common import *
from run import get_inputs
import heapq


def bitset(v):
    return int.from_bytes(np.packbits(v, bitorder='little'), 'little')


def possible(X, clocks):
    reach = {(a, int(X[clocks[0], a])) for a in range(clocks[0]+1)}
    for t, u in zip(clocks, clocks[1:]):
        reach = {(b, x) for a, x in reach for b in range(a, a+u-t+1) if X[u, b] == x}
        if not reach:
            return False
    return True


def greedy(sets, live):
    heap = [(-(mask & live).bit_count(), pair) for pair, mask in sets.items()]
    heapq.heapify(heap)
    chosen = []
    while live:
        prev, edge = heapq.heappop(heap)
        n = (sets[edge] & live).bit_count()
        if n == -prev:
            assert n
            chosen.append(edge)
            live &= ~sets[edge]
        else:
            heapq.heappush(heap, (-n, edge))
    # A reverse pass discards any member whose witnesses are all covered.
    other, left = 0, []
    for edge in chosen:
        left.append(other)
        other |= sets[edge]
    right, keep = 0, []
    for edge, pre in zip(chosen[::-1], left[::-1], strict=True):
        if sets[edge] & ~(pre | right):
            right |= sets[edge]
            keep.append(edge)
    assert right == other
    return keep[::-1]


def main():
    start = time.process_time()
    resource.setrlimit(resource.RLIMIT_CPU, (200, 200))
    inputs, _ = get_inputs()
    observations = []
    for lang, size, text, offsets, _ in books():
        observations.append(np.lib.stride_tricks.sliding_window_view(
            np.frombuffer(text, 'u1'), 64)[offsets])
    W = np.concatenate(observations)
    separate = [len(v) for v in observations]
    full = (1 << len(W))-1
    eq = {(i, j): bitset(W[:, i] == W[:, j]) for j in range(1, 64) for i in range(j)}
    rows = {}
    for tag, (stop, o, pair) in inputs.items():
        if not tag.startswith('eye.'):
            continue
        for p, y in enumerate(pair):
            X = tables(stop)[1-o][81*np.arange(64)[:, None]+np.arange(64),
                                  np.frombuffer(y, 'u1')[:, None]]
            bad = {}
            covered = 0
            closed = [None, None]
            for (i, j), bits in eq.items():
                a = np.arange(i+1)[:, None]
                if not np.any(X[i, a] == X[j, a+np.arange(j-i+1)]):
                    bad[i, j] = bits
                    covered |= bits
                    if closed[0] is None and (covered+1) % (1 << separate[0]) == 0:
                        closed[0] = j+1
                    if closed[1] is None and covered >> separate[0] == (1 << separate[1])-1:
                        closed[1] = j+1
            keep = greedy(bad, covered)
            extras, remaining = [], full ^ covered
            pair_misses = remaining.bit_count()
            unproved = 0
            while remaining:
                j = (remaining & -remaining).bit_length()-1
                w = W[j]
                for c in set(w):
                    pos = np.flatnonzero(w == c).tolist()
                    if not possible(X, pos):
                        for t in pos[:]:
                            trial = [u for u in pos if u != t]
                            if not possible(X, trial):
                                pos = trial
                        extras.append(pos)
                        remaining &= ~bitset((W[:, pos] == W[:, pos[:1]]).all(1))
                        break
                else:
                    unproved += 1
                    remaining &= remaining-1
            rows[tag+'.'+str(p)] = dict(bad=len(bad), closed=closed, pairs=keep,
                                         pair_misses=pair_misses, longer=extras, unproved=unproved)
            print(tag, p, len(bad), closed, len(keep), pair_misses, len(extras), unproved,
                  round(time.process_time(), 3), flush=True)
    save('cover', dict(rows=rows, counts=separate, cpu=time.process_time()-start))


if __name__ == '__main__':
    main()
