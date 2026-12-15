"""Fixed W828 screen. Decisions only for arbitrary alphabets."""
from collections import Counter
import time
import model as m

F = m.F


def main():
    start = time.process_time()
    wires, packets = m.inputs()
    names = [entry[:4] for entry in m.menu()]
    hist, prefix, complete = Counter(), {}, []
    longest = []
    top = -1
    for name, (frame, rows) in packets.items():
        prefix[name] = []
        for j, (lang, key, mode, a, code, digits) in enumerate(m.menu()):
            lengths = []
            for i, z in enumerate(rows):
                text = m.read(z, code, digits, a)
                assert text == m.replay(z, lang, key, mode, a)
                valid = m.encode(text, code, digits, a)
                assert valid == z[:len(text)]
                wire = m.wire(frame, i, valid)
                assert wire == wires[i][:len(wire)]
                rec = [name, j, F.K.PANELS[i], text]
                if len(valid) == len(z):
                    complete.append(rec)
                if len(text) > top:
                    longest = []
                    top = len(text)
                if len(text) == top:
                    longest.append(rec)
                hist[len(text)] += 1
                lengths.append(len(text))
            prefix[name].append(lengths)
    print(hist, "longest", longest, "complete", complete, flush=True)
    literal_cpu = time.process_time()-start
    m.save("literal.json", dict(menu=names, hist=hist, prefix=prefix, longest=longest,
                                complete=complete, cpu=literal_cpu))
    if complete:
        raise SystemExit("Read complete panels before proceeding")
    controls = {}
    totals = [Counter() for _ in range(2)]
    cells = {}
    for name, (frame, rows) in packets.items():
        test = m.old.WordTest(rows)
        controls[name] = []
        for cap in (26, 29, 36):
            ref = test.decide(cap+1, deadline=start+1500)
            x, y = [m.check(route, rows, 0, cap, deadline=start+1500)
                    for route in (m.first, m.endpoints)]
            assert ref["ok"] == x["ok"] == y["ok"] is False
            assert x["branches"] == y["branches"] == ref["counts"]["moves"]
            assert x["proof"] == y["proof"]
            controls[name].append([x["ok"], x["branches"], x["depth"]])
        checks = []
        for a in range(1, 82):
            pair = []
            for i, route in enumerate((m.first, m.endpoints)):
                t = time.process_time()
                z = m.check(route, rows, a, 36, deadline=start+1500)
                c = totals[i]
                c["cpu"] += time.process_time()-t
                c[str(z["ok"])] += 1
                for field in ("nodes", "branches", "length", "capacity", "subset", "equal"):
                    c[field] += z.get(field, 0)
                c["max_depth"] = max(c["max_depth"], z["depth"])
                c["max_branches"] = max(c["max_branches"], z["branches"])
                pair.append(z)
            x, y = pair
            assert x["ok"] == y["ok"]
            if not (x.get("equal") or x.get("subset")):
                assert x == y
            checks.append(x)
        cells[name] = checks
    print(totals)
    print("depth", Counter(z["depth"] for zz in cells.values() for z in zz))
    elapsed = time.process_time()-start
    assert elapsed < 1500
    m.save("decision.json", dict(inputs={str(p): F.digest(p.read_bytes()) for p in F.FILES},
                                 lengths=list(map(len, wires)), cpu=elapsed,
                                 unmasked={k: F.digest(b"|".join(v)) for k, (f,v) in packets.items()},
                                 zero=controls, totals=totals, cases=cells))


if __name__ == "__main__":
    main()
