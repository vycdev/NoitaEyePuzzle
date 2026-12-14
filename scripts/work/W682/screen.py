"""Run from repository root with python3 -B scripts/work/W682/screen.py."""
from collections import Counter, defaultdict
from itertools import product
import json
from math import prod
from pathlib import Path
import sys
from time import perf_counter

import scalar
from paths import Graph, packets, LAWS

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W682"
sys.path.insert(0, str(ROOT / "scripts/work/W672"))
from literal import PM, S, M, A, I, C0, NAMES, PANELS, EN, FI
from reserved import initial


def save(name, value):
    (OUT / name).write_text(json.dumps(value, ensure_ascii=False, separators=(",", ":"))+"\n")


def primary():
    msg = json.loads((ROOT / "data/derived/messages.json").read_bytes())["messages"]
    rows = [msg[name]["values"] for name in NAMES]
    assert [r[0] for r in rows] == C0 and all(r[1:3] == [66, 5] for r in rows)
    assert sum(map(len, rows)) == 1036
    return rows


def settings():
    return product((1, 3), (9, 82), "RF", (False, True), LAWS, (27, 30))


def alphabets(width):
    core = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ"[:width-1]
    return " "+core, core+" "


class Tape:
    def __init__(self, n, mode, mapped):
        d, self.state = initial(n)
        self.chart = d if mapped else I
        self.mode = mode
        self.tape = []

    def __getitem__(self, index):
        while len(self.tape) <= index:
            self.state = self.state*A % M
            v = ((82*self.state + M//2) if self.mode == "R" else 83*self.state)//M
            self.tape.append(self.chart[v])
        return self.tape[index]


class Tiny:
    def __init__(self, tape):
        self.tape = tape

    def __getitem__(self, i):
        if i < len(self.tape):
            return self.tape[i]
        return None


def tiny():
    counts = Counter()
    ambiguous = Counter()
    for length in range(7):
        for v in product(range(3), repeat=length):
            tape = Tiny(v)
            counts["tapes"] += 1
            for prev, law in product(range(3), LAWS):
                for size in range(1, 4):
                    wanted = defaultdict(list)
                    for w in product(range(2), repeat=size):
                        encoded = scalar.encode(tape, prev, w, law)
                        counts["words"] += 1
                        if encoded:
                            body, end = encoded
                            wanted[body].append((w, end))
                    for target in product(range(3), repeat=size):
                        g = Graph(tape, prev, target, 2, law)
                        expected = wanted[target]
                        assert not g.reason and g.count == len(expected)
                        assert Counter(end for w, end in expected) == g.front[-1]
                        for i, (w, _) in enumerate(expected):
                            assert g.contains(w)
                            assert g.select(i, "AB") == "".join("AB"[x] for x in w)
                        if g.count > 1:
                            ambiguous[law] += 1
                        counts["tested"] += 1
    assert ambiguous["distinct"] == 0 and min(ambiguous[k] for k in ("raw","eligible")) > 0
    for law in LAWS:
        blocked = Tiny([0]*4096 + [1])
        assert Graph(blocked, 0, [1], 1, law).reason == "event"
        assert Graph(Tiny([0]*4095 + [1]), 0, [1], 1, law).count == 1
        assert Graph(Tiny([1, 0]), 0, [1, 0], 1, law, nodes=2).reason == "nodes"
        assert Graph(Tiny([1, 0]), 0, [1, 0], 1, law, nodes=3).count == 1
    # Merge thirty letter edges into one cursor on each step. Test order across panels.
    tape = Tiny([0]*29 + [1] + [1]*29 + [0])
    g = Graph(tape, 0, [1, 0], 30, "raw")
    assert g.count == 900 and g.front[-1] == {60: 900}
    for alpha in alphabets(30):
        first = list(packets([g]*9, alpha))
        assert first == [["  "]*8 + ["".join(w)] for w in
                         list(product(sorted(alpha), repeat=2))[:32]]
    return dict(counts=counts, ambiguous=ambiguous, bounds_checks=12,
                merged_packet_paths=g.count**9)


def shuffles():
    info = {}
    for n in (9, 82):
        cards, state = initial(n)
        assert state == scalar.state(n)
        assert list(cards) == scalar.deck(n) and list(cards[74:]) == C0
        if n == 82:
            assert state == 278659395 and list(cards) == PM().shuffle()
        info[n] = dict(state=state, cards=list(cards))
    return info


def plants():
    controls = defaultdict(Counter)
    details = []
    for params in settings():
        start, n, mode, mapped, rule, width = params
        truth = scalar.Stream(n, mode, mapped)
        tape = Tape(n, mode, mapped)
        for alpha in alphabets(width):
            counts = controls[rule+str(width)]
            phrase = EN if width == 27 else FI
            line = phrase+" "+alpha
            graphs, words, full = [], [], []
            for m, card in enumerate(C0):
                # Nine cyclic starts. Each includes the sentence and an alphabet sweep.
                k = m * 7
                text = line[k:]+line[:k]
                w = tuple(alpha.index(c) for c in text)
                prefix = [card,66,5][:start]
                prev = prefix[-1]
                target, _ = scalar.encode(truth, prev, w, rule)
                assert all(a != b for a,b in zip((prev,)+target, target))
                g = Graph(tape, prev, target, width, rule)
                assert not g.reason and g.contains(w)
                # Compare all rank edges on the first panel and audit every known word.
                if m == 0:
                    counts["scalar_trials"] += scalar.audit(g, truth, prev, target, width, rule)
                bad = Graph(tape, prev, target[:2]+(target[1],)+target[3:], width, rule)
                assert not bad.reason and not bad.count
                counts["doubles"] += 1
                counts["panels"] += 1
                counts["characters"] += len(w)
                counts["unique"] += g.count == 1
                counts["max_nodes"] = max(counts["max_nodes"], g.size)
                full.append(prefix+list(target))
                graphs.append(g)
                words.append(text)
            counts["packets"] += 1
            paths = prod(g.count for g in graphs)
            counts["unique_packets"] += paths == 1
            scalar.replay(full, words, *params[:5], alpha)
            for i in {0, paths//2, paths-1}:
                chosen = []
                for g in graphs[::-1]:
                    i, j = divmod(i, g.count)
                    chosen.append(g.select(j, alpha))
                scalar.replay(full, chosen[::-1], *params[:5], alpha)
                counts["selected_replays"] += 1
            details.append([params, alpha[0]==" ", [g.count for g in graphs]])
    return dict(totals=controls, paths=details)


def screen():
    rows = primary()
    compare = scalar.rows()
    assert rows == compare
    cases, read = [], []
    tests = 0
    for params in settings():
        start, n, mode, mapped, rule, width = params
        tape = Tape(n, mode, mapped)
        oracle = scalar.Stream(n, mode, mapped)
        graphs = []
        for v, w in zip(rows, compare):
            g = Graph(tape, v[start-1], v[start:], width, rule)
            if not g.reason:
                tests += scalar.audit(g, oracle, w[start-1], w[start:], width, rule)
            graphs.append(g)
        row = dict(settings=params, panels=[g.summary() for g in graphs])
        if not any(g.reason for g in graphs):
            row["packet_paths"] = prod(g.count for g in graphs)
            if row["packet_paths"]:
                for alpha in alphabets(width):
                    for packet in packets(graphs, alpha):
                        scalar.replay(compare, packet, *params[:5], alpha)
                        read.append([params, alpha, packet])
        cases.append(row)
    return dict(scalar_trials=tests, panel_order=PANELS, cases=cases, read=read)


def main():
    timings = {}
    for label, fn in (("shuffle", shuffles), ("tiny", tiny), ("plants", plants),
                      ("screen", screen)):
        t = perf_counter()
        report = fn()
        timings[label] = perf_counter()-t
        save(label+".json", report)
        print(label, timings[label], str(report)[:800], flush=True)
    save("runtime.json", timings)
    print("readings", len(report["read"]))


if __name__ == "__main__":
    main()
