"""A. Indexed inverse for rank bounds, cross-checked against the original graph."""
from bisect import bisect_right
from collections import defaultdict
from itertools import product
from time import perf_counter

from paths import Graph, MAX_EVENT, MAX_NODES, LAWS
import scalar
from screen import Tape, Tiny, primary, save


class Index:
    """One-based occurrences. Store the length of the equal run ending there."""
    def __init__(self, values):
        self.hits = defaultdict(list)
        self.run = [0]
        last = None
        for i, card in enumerate(values, 1):
            self.hits[card].append(i)
            self.run.append(1+self.run[-1] if last == card else 1)
            last = card
        self.length = len(values)
        self.max_run = max(self.run)

    def cost(self, i, j, prev, law):
        p = self.hits[prev]
        if law == "eligible":
            return j-i - (bisect_right(p, j)-bisect_right(p, i))
        if law == "raw":
            k = bisect_right(p, j-1)
            r = self.run[j-1] if k and p[k-1] == j-1 else 0
            return max(1, j-i-r)
        raise ValueError(law)

    def possible(self, prev, body, law, k, finite=False):
        layer = {0}
        visited = 1
        for label in body:
            if label == prev:
                return False
            nxt = set()
            matches = self.hits[label]
            for i in layer:
                if not finite:
                    # Even at maximum run length, k eligible hits lie in this range.
                    assert k*(1+self.max_run) <= min(MAX_EVENT, self.length-i)
                j = bisect_right(matches, i)
                while j < len(matches):
                    end = matches[j]
                    if self.cost(i, end, prev, law) > k:
                        break
                    nxt.add(end)
                    j += 1
            if not nxt:
                return False
            visited += len(nxt)
            if visited > MAX_NODES:
                raise OverflowError("node cap")
            prev, layer = label, nxt
        return True

    def minimum(self, prev, body, law, high=256, finite=False):
        lo, hi = 0, high+1
        while hi-lo > 1:
            mid = (lo+hi)//2
            if self.possible(prev, body, law, mid, finite):
                hi = mid
            else:
                lo = mid
        return hi

    def forced(self, prev, body):
        result = []
        cursor = 0
        for label in body:
            assert prev != label
            first = {}
            for card, positions in self.hits.items():
                if card == prev:
                    continue
                i = bisect_right(positions, cursor)
                if i < len(positions):
                    first[card] = positions[i]
            assert len(first) == 82 and max(first.values())-cursor <= MAX_EVENT
            result.append(sorted(first, key=first.get).index(label))
            cursor, prev = first[label], label
        return result


def tiny_control():
    total = 0
    for v in product(range(3), repeat=5):
        h = Index(v)
        tape = Tiny(v)
        for prev, a, b in product(range(3), repeat=3):
            for law in ("eligible", "raw"):
                gold = next((k for k in range(1, 6)
                             if Graph(tape, prev, [a,b], k, law).count), 6)
                assert gold == h.minimum(prev, [a,b], law, 5, True)
                total += 1
    return total


def plants():
    total = 0
    for n, mode, mapped in product((9, 82), "RF", (False, True)):
        tape = Tape(n, mode, mapped)
        idx = Index([tape[i] for i in range(30000)])
        for k, law in product((1, 27, 30, 82, 200), LAWS):
            if k > 82 and law == "distinct":
                continue
            word = [(k-1-i*7) % k for i in range(90)]
            body, _ = scalar.encode(scalar.Stream(n, mode, mapped), 5, word, law)
            if law == "distinct":
                assert idx.forced(5, body) == word
            else:
                assert idx.minimum(5, body, law, k) <= k
            total += 1
    return total


def panels(tape, source, prev, body, idx, law):
    record = {}
    if law == "distinct":
        ranks = idx.forced(prev, body)
        assert scalar.encode(source, prev, ranks, law)[0] == tuple(body)
        record.update(support=sorted(set(x+1 for x in ranks)))
        k = max(ranks)+1
    else:
        k = idx.minimum(prev, body, law)
    record["min_width"] = k  # 257 is the >256 sentinel
    if k <= 256:
        yes = Graph(tape, prev, body, k, law)
        assert not yes.reason and yes.count
        a = "".join(map(chr, range(k)))
        word = list(map(ord, yes.select(0, a)))
        assert scalar.encode(source, prev, word, law)[0] == tuple(body)
        assert max(word) == k-1
        if law == "distinct":
            assert yes.count == 1 and word == ranks
        record.update(nodes=yes.size, multiplicity=yes.count)
    if k > 1:
        no = Graph(tape, prev, body, k-1, law)
        assert not no.reason and no.count == 0
        record.update(lower_prefix=len(no.edges)-1, lower_nodes=no.size)
    return record


def main():
    then = perf_counter()
    trials = tiny_control()
    num = plants()
    print("controls", trials, num, flush=True)
    data = primary()
    rows = scalar.rows()
    assert rows == data
    summary = []
    for n, mode, mapped in product((9, 82), "RF", (False, True)):
        s = scalar.Stream(n, mode, mapped)
        cells = [s[i] for i in range(60000)]
        idx = Index(cells)
        tape = Tape(n, mode, mapped)
        assert all(tape[i] == c for i, c in enumerate(cells))
        for start, law in product((1,3,16), LAWS):
            result = [panels(tape, cells, row[start-1], row[start:], idx, law)
                      for row in rows]
            stats = dict(key=[start, n, mode, mapped, law], panels=result,
                         packet_min=max(r["min_width"] for r in result))
            if law == "distinct":
                stats["union_size"] = len(set().union(*(r["support"] for r in result)))
            if start == 1:
                stats["opening_min"] = []
                for row in rows:
                    if law == "distinct":
                        k = idx.forced(row[0], row[1:2])[0]+1
                    else:
                        k = idx.minimum(row[0], row[1:2], law)
                    if k <= 256:
                        g = Graph(tape,row[0],row[1:2],k,law)
                        assert g.count
                    if k > 1:
                        assert not Graph(tape,row[0],row[1:2],k-1,law).count
                    stats["opening_min"].append(k)
            summary.append(stats)
        print(n, mode, mapped, [r["packet_min"] for r in summary[-9:]], flush=True)
    report = dict(tiny=trials, plants=num, cases=summary, seconds=perf_counter()-then)
    save("bounds.json", report)
    print("time", report["seconds"])


if __name__ == "__main__":
    main()
