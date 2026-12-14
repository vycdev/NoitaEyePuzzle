"""W759 eye run: all 2,016 naming cells (recorded and independently replayed) and the 5,184 literal settings.
Usage: python -I eye.py OUTDIR"""
import json
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import w759lib as K  # noqa: E402
import verify759 as V  # noqa: E402
import cells  # noqa: E402


def naming_cells(wl, decks, record=True, verify=True):
    rows = []
    for st in K.structural_settings():
        deck, sn, frame, draw, mk, qor, num, crule = st
        B = decks[deck]
        Ys = [V.indep_ranks(B, w, frame) for w in wl] if verify else None
        for v in K.VARIANTS:
            A, totals = K.TOTALS[v]
            res = cells.run_cell(st, v, wl, B, record=record, keep=50)
            row = {"cell": K.label(st), "variant": v, "status": res.status, "splits": res.splits, "nodes": res.nodes,
                   "deepest": res.deepest, "nsurv": res.nsurv, "cpu": round(res.cpu, 3)}
            if res.dead_at:
                row["latest_death"] = max(t for p, t in res.dead_at)
            if verify and res.status != "CAPPED":
                fwd = V.Fwd(K.STOPS[sn], draw, mk, qor, crule, A)
                vs = V.verify_tree(res.events, Ys, fwd, num, totals)
                assert vs["surv"] == res.nsurv and vs["splits"] == res.splits
                row["verified"] = True
            if res.nsurv:
                row["survivors"] = ["".join(".SVC"[c] if c > 0 else "-" for c in s) for s in res.survivors]
            rows.append(row)
    return rows


def literal(wl, decks):
    out = {"settings": 0, "complete_panels": 0, "max_prefix": 0, "prefix_hist": {}, "read": [], "top": [],
           "reencrypt_checked": 0}
    top = []
    for st in K.structural_settings():
        deck, sn, frame, draw, mk, qor, num, crule = st
        B = decks[deck]
        Ys = [V.indep_ranks(B, w, frame) for w in wl]
        for lang in ("EN27", "FI30"):
            A = len(K.L.ALPHA[lang])
            Z, getrow, Cinv, A2, tt, nm = cells.cell_inputs(st, lang, wl, B)
            fwd = V.Fwd(K.STOPS[sn], draw, mk, qor, crule, A)
            for word in ("",) + K.L.KEYWORDS:
                order = K.L.keyed(word, lang)
                cls = [K.letter_class(ch, lang) for ch in order]
                dec = K.decode_full(Z, getrow, Cinv, cls, num)
                assign = dict(enumerate(cls))
                out["settings"] += 1
                for p, js in enumerate(dec):
                    rp = V.replay_panel(fwd, Ys[p], assign, num, len(Ys[p]))
                    if len(js) == len(Ys[p]):
                        assert rp[0] == "ok" and rp[2] == js
                        out["complete_panels"] += 1
                    else:
                        assert rp[0] == "illegal" and rp[1] == len(js) and rp[2] == js, (rp[:2], len(js))
                    out["reencrypt_checked"] += 1
                    n = len(js)
                    out["prefix_hist"][str(n)] = out["prefix_hist"].get(str(n), 0) + 1
                    out["max_prefix"] = max(out["max_prefix"], n)
                    txt = "".join(order[j] for j in js)
                    item = [n, K.label(st), lang, word or "(plain)", K.PANELS[p], txt]
                    if n >= 30 or n == len(Ys[p]):
                        out["read"].append(item)
                    top.append(item)
    top.sort(key=lambda x: -x[0])
    out["top"] = top[:25]
    return out


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    wl = K.wires()
    decks = K.L.decks()
    t0 = time.time()
    rows = naming_cells(wl, decks)
    t1 = time.time()
    lit = literal(wl, decks)
    t2 = time.time()
    summ = {"cells": len(rows), "by_status": {}, "verified": sum(1 for r in rows if r.get("verified")),
            "max_splits": max(r["splits"] for r in rows), "max_deepest": max(r["deepest"] for r in rows),
            "seconds_naming": round(t1 - t0, 1), "seconds_literal": round(t2 - t1, 1)}
    for r in rows:
        summ["by_status"][r["status"]] = summ["by_status"].get(r["status"], 0) + 1
    (out / "eye_cells.json").write_text(json.dumps(rows, separators=(",", ":")))
    (out / "eye_literal.json").write_text(json.dumps(lit, indent=0, ensure_ascii=False), encoding="utf-8")
    (out / "eye_summary.json").write_text(json.dumps(summ, indent=1))
    print(json.dumps(summ))
    print("literal", lit["settings"], lit["complete_panels"], lit["max_prefix"], len(lit["read"]))


if __name__ == "__main__":
    main()
