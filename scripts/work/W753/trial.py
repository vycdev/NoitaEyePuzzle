"""Fixed W753 primary trial. Run from repository root with assertions on."""
from collections import Counter
import time

from decision import WordTest, characters
import frames as F


def literal(wires, frame, packet, hist, complete):
    name, bank, rule, f, inv = frame
    start = F.T.start_of(*rule)
    out = []
    for lang, key, mode, codes, shifts in F.literal_menu():
        lengths = []
        for i, row in enumerate(packet):
            text = F.decode(row, codes, shifts)
            alt, zs = F.replay(row, lang, key, mode)
            assert text == alt
            m = len(text)
            y = [f[t][v] for t, v in enumerate(zs)]
            assert F.forward(bank, rule, wires[i][:start], y) == wires[i][:start+m]
            if m == len(row):
                complete.append([name, lang, key, mode, F.K.PANELS[i], text])
            hist[m] += 1
            lengths.append(m)
        out.append(lengths)
    return out


def root_certificate(rows, test):
    # Every candidate shift at the first word. Columns give min and max
    # letter lengths and number of distinct mandatory nonspace ranks.
    cert = []
    for b in range(82):
        ends = [tab[0][b] for tab in test.next]
        raw = set().union(*(row[:j] for row, j in zip(rows, ends)))
        assert b not in raw
        offsets = [row.partition(bytes([b]))[0] for row in rows]
        assert list(map(len, offsets)) == ends and set(b"".join(offsets)) == raw
        cert.append([min(ends), max(ends), len(raw)])
    return cert


def main():
    start = time.process_time()
    wires = F.eyes()
    hist, complete = Counter(), []
    menu, canon = [], set()
    for lang, key, mode, codes, shifts in F.literal_menu():
        a = F.K.ALPHA[lang]
        v = codes[" "]
        # Shift relative to space, keeping the infinite period.
        d = next(k for k in range(1, len(shifts)+1) if shifts == shifts[k:] + shifts[:k])
        canon.add((tuple((codes[x]-v) % 82 for x in a), tuple((u+v) % 82 for u in shifts[:d])))
        menu.append([lang, key, mode])
    packets, rank_traces, translated = {}, set(), set()
    answers, lengths, cert = {}, {}, {}
    total = Counter()
    for frame in F.frames(max(map(len, wires))-1):
        name, _, rule, f, _ = frame
        rows = F.unmask(frame, wires)
        rank_traces.add(tuple(bytes(f[t][x] for t, x in enumerate(row)) for row in rows))
        translated.add(tuple(bytes((x-rows[0][0]) % 82 for x in row) for row in rows))
        packets[name] = F.digest(b"|".join(rows))
        lengths[name] = literal(wires, frame, rows, hist, complete)
        F.guard(start)
    print("complete", complete, "prefix lengths", hist, flush=True)
    F.save("literal.json", dict(menu=menu, canonical=len(canon), complete=complete,
                                hist=hist, prefix=lengths))
    if complete:
        raise SystemExit("Read all complete panels before proceeding")
    literal_end = time.process_time()
    for frame in F.frames(max(map(len, wires))-1):
        name = frame[0]
        rows = F.unmask(frame, wires)
        test = WordTest(rows)
        cert[name] = root_certificate(rows, test)
        answers[name] = {}
        for a in (27, 30, 37):
            ra = test.decide(a, deadline=start+1500)
            rb = characters(rows, a, space=79, deadline=start+1500)
            assert ra["ok"] == rb["ok"]
            answers[name][a] = dict(A=ra, B=rb)
            total[str(ra["ok"])] += 1
            total["A_states"] += ra["counts"]["states"]
            total["B_states"] += rb["states"]
            total["A_moves"] += ra["counts"]["moves"]
        F.guard(start)
    d = dict(inputs={str(p): F.digest(p.read_bytes()) for p in F.FILES},
             lengths=list(map(len, wires)), traces=len(rank_traces), packets=packets,
             unique=len(set(packets.values())), translation_classes=len(translated),
             totals=total, answers=answers, literal_cpu=literal_end-start,
             decision_cpu=time.process_time()-literal_end)
    F.save("decision.json", d)
    F.save("root.json", cert)
    print({k:v for k,v in d.items() if k not in ("inputs","answers","packets")})
    print("different charts/digits", len(canon))
    print("root shifts with legal lengths",
          Counter(sum(0 < lo and hi <= 32 for lo,hi,c in table) for table in cert.values()))


if __name__ == "__main__":
    main()
