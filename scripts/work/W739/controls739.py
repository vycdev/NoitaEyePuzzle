"""W739 controls (run before any eye decision): a deck checks, b tiny exhaustive oracle, c bilingual plants
(restricted + full-book scan of that cell, exact re-encryption), d cross-panel contradictions, e zero fault."""
import json
import random
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "W715"))  # repository layout
sys.path.insert(0, str(Path(__file__).resolve().parent))
import w715lib as L  # noqa: E402
import w739lib as K  # noqa: E402
import indep739 as I  # noqa: E402
import replay715 as R  # noqa: E402
import run739 as RUN  # noqa: E402

_P = Path(__file__).resolve().parents
OUT = _P[1] / "out" if (_P[1] / "mirror").exists() else _P[3] / "results/work/W739"
OUT.mkdir(exist_ok=True)


def i1_decide(xs, T, A, M, W, n=None):
    n = len(xs) if n is None else n
    eqs, ft, _ = K.equations(xs, 0, n, T, A, W)
    ff, _, _ = K.first_fail(xs, 0, n, T, A, M, W)
    if ft is not None:
        assert ff <= ft
        return False
    if ff < n:
        return False
    ok, _, _, _ = K.system_ok([eqs], A, M, W)
    return ok


def i2_decide(m, body, prev0, xs, A, W, n=None):
    n = len(xs) if n is None else n
    eqs, ft = I.excerpt_eqs(m, body, prev0, xs, 0, n, A, W)
    if ft is not None:
        return False
    return I.consistent(eqs, m.NL)[0]


def rand_text(rng, A, n, W):
    sp = A - 1; xs = []; j = 0
    while len(xs) < n:
        if j >= 1 and (j == W or rng.random() < 0.35):
            xs.append(sp); j = 0
        else:
            xs.append(rng.randrange(sp)); j += 1
    return xs


def tiny(rng, ncase=1200):
    combos = [(4, 3), (4, 4), (5, 3), (5, 4), (6, 3), (6, 4)]
    W = 3
    tally = {"cases": 0, "agree": 0, "true": 0, "false": 0, "by_kind": {}}
    for ci in range(ncase):
        Mm, A = combos[ci % len(combos)]
        B = list(range(Mm + 1)); rng.shuffle(B)
        stop = rng.randrange(1, L.P)
        upd = rng.choice(["add", "mul"]); zm = rng.choice(["gl", "sl"])
        cell = L.Cell(B, stop, "c1", upd, zm)
        m = R.Machine(B, stop, upd, zm)
        prev0 = B[0]
        n = rng.randrange(5, 9)
        xs = rand_text(rng, A, n, W)
        kind = ("plant", "perturb", "random")[ci % 3]
        X = rng.sample(range(Mm), A); k = [rng.randrange(Mm) for _ in range(W + 1)]
        try:
            wire = I.encode_scattered(m, xs, prev0, X, k, A)
        except ZeroDivisionError:
            continue
        if kind == "perturb":
            t = rng.randrange(n)
            prevc = prev0 if t == 0 else wire[t - 1]
            nxt = wire[t + 1] if t + 1 < n else None
            choices = [c for c in range(Mm + 1) if c not in (prevc, nxt, wire[t])]
            wire[t] = rng.choice(choices)
        elif kind == "random":
            wire = []; pc = prev0
            for _ in range(n):
                c = rng.choice([c for c in range(Mm + 1) if c != pc]); wire.append(c); pc = c
        T = L.traces(cell, wire, prev0, W)
        d1 = i1_decide(xs, T, A, Mm, W)
        d2 = i2_decide(m, wire, prev0, xs, A, W)
        d3 = I.brute(m, wire, prev0, xs, A, W)
        tally["cases"] += 1
        tally["agree"] += (d1 == d2 == d3)
        tally["true" if d3 else "false"] += 1
        bk = tally["by_kind"].setdefault(kind, [0, 0, 0])
        bk[0] += 1; bk[1] += (d1 == d2 == d3); bk[2] += d3
        if not (d1 == d2 == d3):
            print("TINY DISAGREE", Mm, A, kind, xs, wire, d1, d2, d3)
    return tally


def frame_wire(cell, c0, body_glyphs):
    return [c0] + body_glyphs if cell.frame == "c1" else [c0, 66, 5] + body_glyphs


def plant(rng, cell, m, book, A, s1, s4, X, k, X4=None, k4=None):
    txt = book["txt"]
    n1 = 98 if cell.frame == "c1" else 96
    n4 = 118 if cell.frame == "c1" else 116
    prev0 = cell.B[0] if cell.frame == "c1" else 5
    w1 = I.encode_scattered(m, txt[s1:s1 + n1], prev0, X, k, A)
    w4 = I.encode_scattered(m, txt[s4:s4 + n4], prev0, X4 or X, k4 or k, A)
    wires = [None] * 9
    wires[0] = frame_wire(cell, L.C0[0], w1); wires[6] = frame_wire(cell, L.C0[6], w4)
    return wires


def reencrypt_check(cell, m, wires, book, A, a, b):
    """read an explicit (X, k) off I1's joint 64/64 system and re-encrypt both 64-symbol excerpts."""
    tabs = RUN.panel_tables(cell, wires)
    txt = book["txt"]
    e1, f1, _ = K.equations(txt, a, 64, tabs["E1"][0], A)
    e4, f4, _ = K.equations(txt, b, 64, tabs["E4"][0], A)
    ok, _, uf, tr = K.system_ok([e1, e4], A)
    assert ok
    roots, shifts, ms = tr
    X, k = K.assignment(uf, roots, shifts, ms, A, K.WCAP)
    good = True
    for p, st in (("E1", a), ("E4", b)):
        T, body, prev0 = tabs[p]
        g = I.encode_scattered(m, txt[st:st + 64], prev0, X, k, A)
        good &= (g == body[:64])
    return good


def main():
    t0 = time.time()
    rep = {}
    # (a)
    dk = L.decks()
    deckjson = json.loads((L.ROOT / "results/work/W671/deck.json").read_text())
    D_ref = deckjson.get("deck") or deckjson.get("D") or deckjson
    rep["a_deck_equals_W671"] = (dk["D"] == D_ref) if isinstance(D_ref, list) else str(type(D_ref))
    rep["a_stops"] = [L.build(82)[1], L.build(9)[1]]
    wires_eye = L.load()  # only to check framing invariants (66,5, deal); no decision is made here
    rep["a_deal"] = [w[0] for w in wires_eye] == L.C0
    # independent deck via replay715
    sl, s82 = R.deck(82); sl9, s9 = R.deck(9)
    rep["a_indep_deck"] = (sl == dk["D"] and sl9 == dk["D9"] and s82 == L.STOPS["D"] and s9 == L.STOPS["D9"])
    print("a", rep, time.time() - t0, flush=True)

    # (b)
    rng = random.Random(739)
    rep["b_tiny"] = tiny(rng)
    print("b", rep["b_tiny"], time.time() - t0, flush=True)

    # (c)+(d) plants
    books = RUN.load_books()
    cells = RUN.make_cells(dk)
    prng = random.Random(739)
    plants = []
    for cell in cells:
        m = R.Machine(cell.B, cell.stop, cell.upd, cell.zmode)
        for bname, book in books.items():
            A = book["A"]
            restr = book["restricted"]
            s1 = prng.choice(restr); s4 = prng.choice(restr)
            X = prng.sample(range(82), A); k = [prng.randrange(82) for _ in range(33)]
            wires = plant(prng, cell, m, book, A, s1, s4, X, k)
            rec = {"cell": cell.name, "book": bname, "s1": s1, "s4": s4}
            # restricted pipeline on this cell
            rr = RUN.run_cell(cell, wires, {bname: book}, "restricted", keep_hist=False)[bname]
            rr0 = RUN.run_cell(cell, wires, {bname: book}, "restricted", keep_hist=False, prefilter=False)[bname]
            rec["prefilter_same"] = (rr0["joint"]["pairs"] == rr["joint"]["pairs"])
            rec["restr_tier_counts"] = rr["joint"]["counts"]; rec["restr_trials"] = [rr0["joint"]["trials"], rr["joint"]["trials"]]
            rec["restr_best"] = rr["joint"]["best"]
            rec["restr_planted_t3"] = (s1, s4) in rr["joint"]["pairs"][3]
            rec["restr_t3_pairs"] = len(rr["joint"]["pairs"][3])
            rec["restr_local"] = [len(rr["local"]["E1"]["surv"]), len(rr["local"]["E4"]["surv"])]
            rec["reencrypt"] = reencrypt_check(cell, m, wires, book, A, s1, s4)
            # I2 agreement on every restricted local decision (base length) for this plant
            tabs = RUN.panel_tables(cell, wires)
            dis = 0
            for p in ("E1", "E4"):
                T, body, prev0 = tabs[p]
                n = RUN.BASE[p]
                surv = rr["local"][p]["surv"]
                for st in restr:
                    e2, ft = I.excerpt_eqs(m, body, prev0, book["txt"], st, n, A)
                    d2 = (ft is None) and I.consistent(e2, 82)[0]
                    dis += (d2 != (st in surv))
            rec["restr_I1_I2_disagree"] = dis
            # (d) contradictions: swap two symbols used in both base windows, or change one shared key digit
            txt = book["txt"]
            used1 = set(txt[s1:s1 + 24]); used4 = set(txt[s4:s4 + 20])
            both = sorted(used1 & used4)
            X4 = list(X)
            if len(both) >= 2:
                u, v = prng.sample(both, 2); X4[u], X4[v] = X4[v], X4[u]
            wires_d = plant(prng, cell, m, book, A, s1, s4, X, k, X4=X4)
            tabsd = RUN.panel_tables(cell, wires_d)
            e1, f1, _ = K.equations(txt, s1, 24, tabsd["E1"][0], A)
            e4, f4, _ = K.equations(txt, s4, 20, tabsd["E4"][0], A)
            alone = K.system_ok([e1], A)[0] and K.system_ok([e4], A)[0]
            jok = K.system_ok([e1, e4], A)[0]
            e1b, _ = I.excerpt_eqs(m, tabsd["E1"][1], tabsd["E1"][2], txt, s1, 24, A)
            e4b, _ = I.excerpt_eqs(m, tabsd["E4"][1], tabsd["E4"][2], txt, s4, 20, A)
            jok2 = I.consistent(e1b + e4b, 82)[0]
            rec["d_swapX"] = {"alone_ok": alone, "joint_I1": jok, "joint_I2": jok2}
            # key-digit change at a clock used in both windows
            def clocks(st, n):
                out = set(); q = 0
                for t in range(n):
                    out.add(t - q)
                    if txt[st + t] == A - 1:
                        q = t + 1
                return out
            cj = sorted(clocks(s1, 24) & clocks(s4, 20))
            k4 = list(k); jj = prng.choice(cj); k4[jj] = (k4[jj] + prng.randrange(1, 82)) % 82
            wires_k = plant(prng, cell, m, book, A, s1, s4, X, k, k4=k4)
            tabsk = RUN.panel_tables(cell, wires_k)
            e1, _, _ = K.equations(txt, s1, 24, tabsk["E1"][0], A)
            e4, _, _ = K.equations(txt, s4, 20, tabsk["E4"][0], A)
            alone = K.system_ok([e1], A)[0] and K.system_ok([e4], A)[0]
            jok = K.system_ok([e1, e4], A)[0]
            e1b, _ = I.excerpt_eqs(m, tabsk["E1"][1], tabsk["E1"][2], txt, s1, 24, A)
            e4b, _ = I.excerpt_eqs(m, tabsk["E4"][1], tabsk["E4"][2], txt, s4, 20, A)
            jok2 = I.consistent(e1b + e4b, 82)[0]
            rec["d_keydigit"] = {"alone_ok": alone, "joint_I1": jok, "joint_I2": jok2, "clock": jj}
            plants.append(rec)
            print("c", rec, round(time.time() - t0, 1), flush=True)
    rep["c_plants"] = plants
    # full-book scan of the plant cell for a subset: every cell, English and Finnish, first 4 plants per book
    full = []
    for rec in plants[:4] + [p for p in plants if p["cell"].startswith("D9/c3")][:4]:
        cell = [c for c in cells if c.name == rec["cell"]][0]
        m = R.Machine(cell.B, cell.stop, cell.upd, cell.zmode)
        book = books[rec["book"]]; A = book["A"]
        prng2 = random.Random(739000 + plants.index(rec))
        X = prng2.sample(range(82), A); k = [prng2.randrange(82) for _ in range(33)]
        wires = plant(prng2, cell, m, book, A, rec["s1"], rec["s4"], X, k)
        t1 = time.time()
        rr = RUN.run_cell(cell, wires, {rec["book"]: book}, "starts", keep_hist=False)[rec["book"]]
        fr = {"cell": rec["cell"], "book": rec["book"], "best": rr["joint"]["best"],
              "planted_t3": (rec["s1"], rec["s4"]) in rr["joint"]["pairs"][3],
              "t3": len(rr["joint"]["pairs"][3]), "t1": rr["joint"]["counts"][1], "t2": rr["joint"]["counts"][2],
              "local": [RUN.summarize_local(rr["local"][p]) for p in ("E1", "E4")],
              "trials": rr["joint"]["trials"], "probes": rr["joint"]["probes"], "capped": rr["joint"]["capped"], "sec": round(time.time() - t1, 1)}
        full.append(fr)
        print("cfull", fr, round(time.time() - t0, 1), flush=True)
    rep["c_fullbook"] = full

    # (e) zero fault: constructed add-update zero state is flagged by both implementations
    zf = []
    for trial in range(8):
        cell0 = cells[trial % 2 * 8]  # D/c1/add/gl and D9/c1/add/gl
        body = [rng.choice([c for c in range(83) if c != cell0.B[0]])]
        z = cell0.z(body[0])
        u0 = L.P - z
        inv = pow(16807, L.P - 2, L.P)
        stop = u0 * inv % L.P
        c2 = L.Cell(cell0.B, stop, "c1", "add", cell0.zmode)
        T = L.traces(c2, body, cell0.B[0], 32)
        m2 = R.Machine(cell0.B, stop, "add", cell0.zmode)
        e, ft = I.excerpt_eqs(m2, body, cell0.B[0], [0], 0, 1, 27)
        zf.append((T[0][0][1] is False) and ft == 0)
    rep["e_zero"] = zf
    rep["sec"] = round(time.time() - t0, 1)
    (OUT / "controls.json").write_text(json.dumps(rep, indent=1, default=str))
    print("DONE", rep["sec"])


if __name__ == "__main__":
    main()
