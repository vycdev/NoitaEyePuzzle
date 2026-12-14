"""W759 planted controls (positive, wrong-cell, free-total, cross-panel conflict). Usage: python -I plants.py OUTDIR"""
import json
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import w759lib as K  # noqa: E402
import verify759 as V  # noqa: E402
import cells  # noqa: E402

E1, W1, E2, E3, E4, W4, E5 = 0, 1, 2, 4, 6, 7, 8
PAIRS = ((E1, W1, 49), (E4, E5, 31), (E1, E2, 24), (E4, W4, 20))


def consistent(partial, full):
    return all(p < 0 or p == f for p, f in zip(partial, full))


def encode_all(st, lang, A, order, texts, B, wl):
    deck, sn, frame, draw, mk, qor, num, crule = st
    stop = K.STOPS[sn]
    fwd = K.FwdBank(stop, draw, qor)
    idx = {ch: j for j, ch in enumerate(order)}
    cls = [K.letter_class(ch, lang) for ch in order]
    out, jss = [], []
    for p, txt in enumerate(texts):
        js = [idx[ch] for ch in txt]
        jss.append(js)
        out.append(K.encode_panel(js, cls, B, frame, wl[p][:frame], stop, draw, mk, qor, num, crule, A, fwd))
    return out, jss, cls


def indep_encode_check(st, A, jss, cls, wires_p, B):
    deck, sn, frame, draw, mk, qor, num, crule = st
    f = V.Fwd(K.STOPS[sn], draw, mk, qor, crule, A)
    assign = dict(enumerate(cls))
    for p, js in enumerate(jss):
        Y = V.indep_ranks(B, wires_p[p], frame)
        out = V.replay_panel(f, Y, assign, num, len(Y))
        assert out[0] == "ok" and out[2] == js, (p, out[:2])
        # forward encoding of each letter gives the observed rank
        pat, dct = (0,) * 12, {}
        for s, j in enumerate(js):
            r = V.row_number(pat, num, dct)
            assert f.encode(r, s, j) == Y[s]
            pat = pat[1:] + (cls[j],)
    return f


NFREE = 10  # first-use plants: true classes supplied for all but NFREE random columns (disclosed scope change)


def make_preset(rng, num, cls):
    if num != "first":
        return None
    free = set(rng.sample(range(len(cls)), NFREE))
    return {j: c for j, c in enumerate(cls) if j not in free}


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    wl = K.wires()
    decks = K.L.decks()
    rng = random.Random(759)
    sts = K.structural_settings()
    rep = {"positive": 0, "positive_pass": 0, "wrong_cell_empty": 0, "wrong_cell_nonempty": [], "free_pass": 0,
           "free_run": 0, "conflict_run": 0, "conflict_pass": 0, "fork_checks": 0, "class_change_spread": {},
           "trees_verified": 0, "max_splits": 0, "max_cpu": 0.0, "survivor_counts": {}}
    t0 = time.time()
    for i, st in enumerate(sts):
        deck, sn, frame, draw, mk, qor, num, crule = st
        B = decks[deck]
        lengths = [len(w) - frame for w in wl]
        for lang in ("EN27", "FI30"):
            variant = lang if i % 2 == 0 else ("A37e" if lang == "EN27" else "A37f")
            A, totals = K.TOTALS[variant]
            alpha = K.alphabet(lang, A)
            order = list(alpha)
            rng.shuffle(order)
            texts, edited = K.make_plant_text(rng, lang, lengths, frame)
            pw, jss, cls = encode_all(st, lang, A, order, texts, B, wl)
            fwd = indep_encode_check(st, A, jss, cls, pw, B)
            # fork property: copy partners equal ranks except at edited clocks
            Y = K.sd_ranks(B, pw, frame)
            eds = set(edited)
            for src, dst, last in PAIRS:
                for t in range(last - frame + 1):
                    eq = Y[src][t] == Y[dst][t]
                    assert eq == ((dst, t) not in eds), (src, dst, t)
                    rep["fork_checks"] += 1
            # positive: generating cell
            pre = make_preset(rng, num, cls)
            res = cells.run_cell(st, variant, pw, B, record=True, keep=10 ** 6, preset=pre)
            rep["positive"] += 1
            ok = res.status == "SURVIVORS" and any(consistent(s, cls) for s in res.survivors)
            rep["survivor_counts"][str(res.nsurv)] = rep["survivor_counts"].get(str(res.nsurv), 0) + 1
            Ys = [V.indep_ranks(B, w, frame) for w in pw]
            vs = V.verify_tree(res.events, Ys, fwd, num, totals, preset=pre)
            assert vs["surv"] == res.nsurv
            rep["trees_verified"] += 1
            rep["max_splits"] = max(rep["max_splits"], res.splits)
            rep["max_cpu"] = max(rep["max_cpu"], res.cpu)
            # literal decode with the true order recovers the text
            Z, getrow, Cinv, A2, tt, nm = cells.cell_inputs(st, variant, pw, B)
            dec = K.decode_full(Z, getrow, Cinv, cls, num)
            ok = ok and all("".join(order[j] for j in d) == txt for d, txt in zip(dec, texts))
            rep["positive_pass"] += ok
            if not ok:
                print("POSITIVE FAIL", K.label(st), variant, res.status, res.nsurv, flush=True)
            # wrong cell: Q orientation flipped
            st2 = st[:5] + ("inv" if qor == "row" else "row",) + st[6:]
            r2 = cells.run_cell(st2, variant, pw, B, preset=pre)
            if r2.status == "EMPTY":
                rep["wrong_cell_empty"] += 1
            else:
                rep["wrong_cell_nonempty"].append([K.label(st2), variant, r2.status, r2.nsurv])
            # free-total cell
            if i % 6 == 0:
                fv = {27: "free27", 30: "free30", 37: "free37"}[A]
                r3 = cells.run_cell(st, fv, pw, B, keep=10 ** 6, preset=pre)
                rep["free_run"] += 1
                rep["free_pass"] += any(consistent(s, cls) for s in r3.survivors)
            # class-changing edit at W1 c25 (descriptive spread of unequal ranks c26..c37)
            if num == "code" and lang == "EN27":
                t25 = 25 - frame
                tx = list(texts[W1])
                ch = tx[t25]
                if ch != " ":
                    other = [c for c in K.L.ALPHA[lang][:-1] if K.letter_class(c, lang) != K.letter_class(ch, lang)]
                    tx[t25] = rng.choice(other)
                    pw2, _, _ = encode_all(st, lang, A, order, [texts[0], "".join(tx)] + texts[2:], B, wl)
                    Y2 = K.sd_ranks(B, pw2, frame)
                    ne = sum(Y2[0][t] != Y2[1][t] for t in range(t25 + 1, 37 - frame + 1) if (1, t) not in eds)
                    rep["class_change_spread"][str(ne)] = rep["class_change_spread"].get(str(ne), 0) + 1
            # cross-panel conflict plants
            if i % 12 == 0:
                rep["conflict_run"] += 1
                vow = [c for c in set(texts[E3]) if K.letter_class(c, lang) == 2]
                con = [c for c in set(texts[E3]) if K.letter_class(c, lang) == 3]
                a, b = rng.choice(sorted(vow)), rng.choice(sorted(con))
                order2 = list(order)
                ia, ib = order2.index(a), order2.index(b)
                order2[ia], order2[ib] = order2[ib], order2[ia]
                pw3, _, _ = encode_all(st, lang, A, order, texts, B, wl)
                pwe3, _, _ = encode_all(st, lang, A, order2, texts, B, wl)
                pw3[E3] = pwe3[E3]
                alone = []
                cls2 = [K.letter_class(ch, lang) for ch in order2]
                for p in range(9):
                    Zs, getrow, Cinv, A3, tt, nm = cells.cell_inputs(st, variant, [pw3[p]], B)
                    pp = None if pre is None else {j: (cls2 if p == E3 else cls)[j] for j in pre}
                    alone.append(K.search(Zs, getrow, Cinv, A3, tt, nm, preset=pp).status == "SURVIVORS")
                rj = cells.run_cell(st, variant, pw3, B, keep=10 ** 6, preset=pre)
                excl = not any(consistent(s, cls) for s in rj.survivors) and rj.status != "CAPPED"
                rep["conflict_pass"] += all(alone) and excl
                if not (all(alone) and excl):
                    print("CONFLICT FAIL", K.label(st), variant, alone, rj.status, rj.nsurv, flush=True)
        if i % 24 == 23:
            print(i + 1, round(time.time() - t0, 1), rep["positive_pass"], rep["positive"], flush=True)
    rep["seconds"] = round(time.time() - t0, 1)
    (out / "plants.json").write_text(json.dumps(rep, indent=1))
    print(json.dumps({k: v for k, v in rep.items()}))


if __name__ == "__main__":
    main()
