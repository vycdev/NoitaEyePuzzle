"""W759: four first-use plants searched with NO supplied classes (cap 2,000,000 splits / 300 CPU s each).
Usage: python -I plants_full.py OUTDIR"""
import json
import random
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import w759lib as K  # noqa: E402
import verify759 as V  # noqa: E402
import cells  # noqa: E402
import plants  # noqa: E402


def main():
    out = Path(sys.argv[1])
    wl = K.wires()
    decks = K.L.decks()
    rng = random.Random(7592)
    sts = [st for st in K.structural_settings() if st[6] == "first"]
    picks = rng.sample(sts, 4)
    rows = []
    for k, st in enumerate(picks):
        deck, sn, frame, draw, mk, qor, num, crule = st
        B = decks[deck]
        lang = ("EN27", "FI30")[k % 2]
        A, totals = K.TOTALS[lang]
        order = list(K.alphabet(lang, A))
        rng.shuffle(order)
        texts, edited = K.make_plant_text(rng, lang, [len(w) - frame for w in wl], frame)
        pw, jss, cls = plants.encode_all(st, lang, A, order, texts, B, wl)
        fwd = plants.indep_encode_check(st, A, jss, cls, pw, B)
        res = cells.run_cell(st, lang, pw, B, record=True, keep=10 ** 6, cap_cpu=300.0)
        row = {"cell": K.label(st), "variant": lang, "status": res.status, "splits": res.splits, "nsurv": res.nsurv,
               "cpu": round(res.cpu, 1), "truth_survives": any(plants.consistent(s, cls) for s in res.survivors)}
        if res.status != "CAPPED":
            Ys = [V.indep_ranks(B, w, frame) for w in pw]
            vs = V.verify_tree(res.events, Ys, fwd, num, totals)
            row["verified"] = vs["surv"] == res.nsurv
        rows.append(row)
        print(json.dumps(row), flush=True)
    (out / "plants_full.json").write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
