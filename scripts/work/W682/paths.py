"""Finite layered inverse. A cursor counts draws already consumed."""
from collections import defaultdict
from itertools import product
from math import prod

LAWS = ("eligible", "distinct", "raw")
MAX_EVENT = 4096
MAX_NODES = 100000


def choices(tape, offset, prev, width, rule, limit):
    """Emit the whole rank table in a single pass. None ends a finite test tape."""
    seen = {prev}
    ranked = []
    for pos in range(offset, offset+limit):
        card = tape[pos]
        if card is None:
            return ranked, False
        if card in seen:
            continue
        if rule == "distinct":
            seen.add(card)
        stop = min(width, pos-offset+1) if rule == "raw" else len(ranked)+1
        ranked.extend([(card, pos+1)] * (stop-len(ranked)))
        if stop == width:
            return ranked, False
    return ranked, True


class Graph:
    def __init__(self, tape, prev, body, width, rule, event=MAX_EVENT,
                 nodes=MAX_NODES):
        self.body = body
        self.front = [{0: 1}]
        self.edges = []
        self.reason = ""
        self.size = 1
        for expected in body:
            next_layer = defaultdict(int)
            level = {}
            for cur, ways in self.front[-1].items():
                table, cut = choices(tape, cur, prev, width, rule, event)
                if cut:
                    self.reason = "event"
                    return
                level[cur] = []
                for x, (label, end) in enumerate(table):
                    if expected != label:
                        continue
                    if end not in next_layer and self.size + len(next_layer) >= nodes:
                        self.reason = "nodes"
                        return
                    level[cur].append((x, end))
                    next_layer[end] += ways
            self.edges.append(level)
            self.front.append(dict(next_layer))
            self.size += len(next_layer)
            if not next_layer:
                break
            prev = expected
        self.back = [None] * len(self.front)
        self.back[-1] = dict.fromkeys(self.front[-1], 1)
        for t in reversed(range(len(self.edges))):
            self.back[t] = {
                q: sum(self.back[t+1][end] for _, end in moves)
                for q, moves in self.edges[t].items()
            }
        self.count = self.back[0][0]
        for f, b in zip(self.front, self.back):
            assert sum(f[i]*b[i] for i in f) == self.count

    def summary(self):
        if self.reason:
            return dict(unknown=self.reason, nodes=self.size)
        return dict(nodes=self.size, matched=len(self.edges)-int(not self.count),
                    counts=[sum(row.values()) for row in self.front],
                    cursors=[len(row) for row in self.front],
                    branches=sum(len(m) > 1 for row in self.edges for m in row.values()),
                    merges=sum(sum(map(len, row.values())) - len(f)
                               for row, f in zip(self.edges, self.front[1:])),
                    paths=self.count)

    def select(self, index, alpha):
        assert not self.reason and 0 <= index < self.count
        cur = 0
        word = []
        for t, row in enumerate(self.edges):
            for x, end in sorted(row[cur], key=lambda pair: alpha[pair[0]]):
                n = self.back[t+1][end]
                if index < n:
                    word.append(alpha[x])
                    cur = end
                    break
                index -= n
            else:
                raise AssertionError("bad suffix count")
        return "".join(word)

    def contains(self, ranks):
        assert not self.reason
        cur = 0
        if len(ranks) != len(self.body) or not self.count:
            return False
        for x, row in zip(ranks, self.edges):
            cur = dict(row[cur]).get(x)
            if cur is None:
                return False
        return True


def packets(graphs, alpha, limit=32):
    sizes = [g.count for g in graphs]
    for index in range(min(limit, prod(sizes))):
        packet = []
        for g, count in zip(graphs, sizes):
            index, i = divmod(index, count)
            packet.append(g.select(i, alpha))
        yield packet[::-1]
