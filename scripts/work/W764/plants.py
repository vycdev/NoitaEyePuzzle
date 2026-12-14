"""Planted bilingual controls at the true phase (+ wrong-phase power) and resync lengths after one-letter changes."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, random, statistics, time
from collections import Counter
import w764lib as L, w709lib as W

OUT = os.environ.get("W764_OUT", ".")
D = L.decks(); ws = L.wires(); LENS = [len(w) for w in ws]
CELLS = [(d, f) for d in ("D9", "D") for f in (1, 3)]
_txt = {}
def kal(lang):
    if lang not in _txt:
        name = ("kalevala_english_pg5186.txt", "kalevala_finnish_pg7000.txt")[lang]
        _txt[lang] = W.normalize_text(W.dpath(name).read_text(encoding="utf-8"), W.ALPHA[lang])
    return _txt[lang]

def weighted_book(lang, rng):
    a = W.ALPHA[lang]; f = Counter(kal(lang)); n = 82; total = sum(f[c] for c in a)
    units = {c: divmod(f[c] * (n - len(a)), total) for c in a}
    left = n - len(a) - sum(q for q, r in units.values())
    extra = sorted(a, key=lambda c: -units[c][1])[:left]
    book = [c for c in a for _ in range(1 + units[c][0] + int(c in extra))]
    rng.shuffle(book); return book

def singles_book(lang, rng):
    a = list(W.ALPHA[lang]); A = len(a); k = rng.randint(4, 9)
    sizes = [1] * k + [2] * (A - k)
    for _ in range(82 - sum(sizes)):
        sizes[rng.randrange(k, A)] += 1
    rng.shuffle(a)
    book = [c for c, s in zip(a, sizes) for _ in range(s)]
    rng.shuffle(book); return book

def plant(lang, deck, frame, samp, book, rng, k_true):
    B = D[deck]; txt = kal(lang); sig = pow(L.G, k_true, L.P)
    pools = L.make_pools(book); wires = []
    base = {}
    for i, l in enumerate(LENS):
        pl = l - frame
        st = rng.randrange(len(txt) - 400); letters = txt[st:st + pl]
        share = {0: 24, 1: 24, 2: 24, 6: 20, 7: 20, 8: 20}.get(i)
        if share is not None:
            grp = i // 3
            if grp not in base: base[grp] = letters
            sh = share - (frame - 1)
            letters = base[grp][:sh] + letters[sh:]
        gl = L.encode(book, B, frame, sig, samp, letters, pools)
        dec, first = L.decode(book, B, frame, sig, samp, gl, pools)
        assert "".join(dec) == letters and first is None
        wires.append(([0, 66, 5][:frame]) + gl)
    return wires, sig

def resync_len(book, B, frame, sig, samp, letters, k, newL, pools):
    g1 = L.encode(book, B, frame, sig, samp, letters, pools)
    l2 = letters[:k] + newL + letters[k + 1:]
    g2 = L.encode(book, B, frame, sig, samp, l2, pools)
    assert g1[:k] == g2[:k] and g1[k] != g2[k]
    for t in range(k + 1, len(letters)):
        if g1[t] == g2[t]:
            assert g1[t:] == g2[t:]
            return t - k
    return None   # censored

def main():
    rng = random.Random(764)
    rows, res = [], []
    t0 = time.time()
    for lang in (0, 1):
        A = len(W.ALPHA[lang])
        for deck, frame in CELLS:
            for samp in ("R", "F"):
                for bi in range(5):
                    book = singles_book(lang, rng) if bi >= 3 else weighted_book(lang, rng)
                    pools = L.make_pools(book); trueA = len(pools)
                    k_true = rng.randrange(L.P - 1)
                    wires, sig = plant(lang, deck, frame, samp, book, rng, k_true)
                    ev = L.cell_events(D[deck], frame, wires); cons = L.by_entry(ev); T = L.tmax(ev)
                    wraps = sum(1 for e in ev for t, a, y, b in e if a + y >= 82)
                    sing = sum(1 for e in ev for t, a, y, b in e if len(pools[book[b]]) == 1)
                    dr = L.draws(sig, T)
                    tsing = {e for e in range(82) if len(pools[book[e]]) == 1}
                    q = set(L.quick_forced(cons, dr))
                    s2 = L.stage2(cons, dr, samp, trueA, verify=True)
                    ok = q <= tsing and set(s2["forced"]) <= tsing and s2["frac"] <= trueA
                    ok &= all(len(pools[book[e]]) in s2["sizes"][e] for e in cons)
                    row = {"lang": W.LANGS[lang], "deck": deck, "frame": frame, "sampler": samp, "book": bi,
                           "true_letters": trueA, "true_one_copy": len(tsing), "quick_forced": len(q),
                           "exact_forced": len(s2["forced"]), "frac_bound": float(s2["frac"]),
                           "wrapping_arcs": wraps, "one_copy_events": sing}
                    if bi == 0:   # stage 3 at the true phase, fully verified
                        s3, compat, adj = L.stage3(cons, dr, samp, trueA, s2, verify=True)
                        cut = sum(1 for e1 in cons for e2 in cons if e1 < e2 and book[e1] == book[e2] and e2 in adj[e1])
                        ok &= cut == 0 and s3["status"] in ("survives_pairwise",)
                        row.update({"stage3": s3["status"], "true_pairs_cut": cut, "clique_lb": s3["lb"]})
                    wq = [len(L.quick_forced(cons, L.draws(rng.randrange(1, L.P), T))) for _ in range(100)]
                    row.update({"wrong_phase_Fq_min": min(wq), "wrong_phase_Fq_median": statistics.median(wq),
                                "pass": bool(ok)})
                    rows.append(row)
                    assert ok, row
                    # resync: 20 one-letter substitutions on 150-letter excerpts
                    txt = kal(lang); B = D[deck]
                    for _ in range(20):
                        st = rng.randrange(len(txt) - 400); letters = txt[st:st + 150]
                        k = rng.randrange(20, 100)
                        newL = rng.choice([c for c in W.ALPHA[lang] if c != letters[k]])
                        r = resync_len(book, B, frame, sig, samp, letters, k, newL, pools)
                        res.append({"lang": W.LANGS[lang], "deck": deck, "frame": frame, "sampler": samp, "len": r,
                                    "space_involved": letters[k] == " " or newL == " "})
                    print(lang, deck, frame, samp, bi, row["quick_forced"], row["exact_forced"], round(row["frac_bound"], 2),
                          row.get("stage3"), row["wrong_phase_Fq_min"], "%.0fs" % (time.time() - t0), flush=True)
    lens = [r["len"] for r in res]
    fin = [x for x in lens if x is not None]
    summ = {"n": len(lens), "censored_after_50_plus": lens.count(None), "median": statistics.median(fin),
            "mean_finite": sum(fin) / len(fin), "frac_le_4": sum(1 for x in fin if x <= 4) / len(lens),
            "frac_le_1": sum(1 for x in fin if x <= 1) / len(lens), "frac_gt_15": sum(1 for x in lens if x is None or x > 15) / len(lens)}
    byc = {}
    for r in res:
        key = f'{r["deck"]}/c{r["frame"]}/{r["sampler"]}'
        byc.setdefault(key, []).append(r["len"])
    summ["by_cell_median"] = {k: statistics.median([x if x is not None else 999 for x in v]) for k, v in byc.items()}
    summ["by_cell_frac_le_4"] = {k: sum(1 for x in v if x is not None and x <= 4) / len(v) for k, v in byc.items()}
    json.dump({"plants": rows, "resync_summary": summ, "resync_hist": dict(Counter(str(x) for x in lens))},
              open(os.path.join(OUT, "controls_plants.json"), "w"), indent=1)
    print(json.dumps(summ, indent=1))
if __name__ == "__main__":
    main()
