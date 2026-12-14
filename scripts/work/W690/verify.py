"""W690 independent replay of every reported setting: physical deck, separately written bank builder,
forward re-encryption with framing, and per-panel minimum widths.  python -I verify.py <workdir>"""
import json
import sys

import numpy as np

WD = sys.argv[1]
sys.path.insert(0, WD)
import w690lib as L  # noqa: E402

vals = L.load_messages(WD + "/messages.json", WD + "/trigrams.csv")
km = L.key_material()
top = json.load(open(WD + "/top_literal.json", encoding="utf-8"))
summ = json.load(open(WD + "/summary.json", encoding="utf-8"))


def land2(X, left, h, j, PU, PV, mode, a):
    """Landing slot of the card read at a, by physically moving a marked deck (independent of L.landing)."""
    deck = list(range(L.N))  # cards = original slots
    deck = deck[1:] + deck[:1] if left else deck[-1:] + deck[:-1]
    P = PU if a == h else (PV if (j is not None and a == j) else None)
    if P is not None:
        if mode == "gather":
            deck = [deck[P[i]] for i in range(L.N)]
        else:
            new = [None] * L.N
            for i in range(L.N):
                new[P[i]] = deck[i]
            deck = new
    return deck.index(a)


def bank2(alpha, h, j, U, gfun):
    lang_j = "E" if len(alpha) == 27 else "A"
    site = {" ": h}
    if j is not None:
        site[lang_j] = j

    def ok(sites):
        ss = list(sites)
        return all(gfun(a) != b for a in ss for b in ss)

    if not ok(site.values()):
        return None
    for ch in [c for c in alpha if c not in site]:
        placed = False
        for s in U:
            if s in site.values():
                continue
            if ok(list(site.values()) + [s]):
                site[ch] = s
                placed = True
                break
        if not placed:
            return None
    return {s: ch for ch, s in site.items()}, site


checked = mism = reenc = 0
for key, entries in top.items():
    mode, alang = key.split("/")
    alpha = L.EN if alang == "EN" else L.FI
    for e in entries:
        k = km[e["deck"]]
        form = e["form"]
        PU, PV = L.form_perm(k["U"], form), L.form_perm(k["V"], form)
        left = e["dir"] == "left"
        h, j = e["h"], e["j"]
        cache = {}

        def gfun(a):
            if a not in cache:
                cache[a] = land2(k["X"], left, h, j, PU, PV, mode, a)
            return cache[a]

        inv, site = bank2(alpha, h, j, k["U"], gfun)
        bodies = [v[e["start"]:] for v in vals]
        readers = L.physical_run(k["X"], left, h, L.NONE if j is None else j, PU, PV, mode, bodies=bodies)
        for b in range(9):
            text = ""
            for r in readers[b]:
                if r not in inv:
                    break
                text += inv[r]
            checked += 1
            if text != e["text"][b]:
                mism += 1
            # forward re-encryption of the decoded prefix, with framing
            enc = L.physical_run(k["X"], left, h, L.NONE if j is None else j, PU, PV, mode,
                                 plain_sites=[[site[ch] for ch in text]])[0]
            framed = vals[b][:e["start"]] + enc
            if framed == vals[b][:e["start"] + len(text)]:
                reenc += 1
print("top literal replay", checked, "mismatches", mism, "prefix re-encryptions exact", reenc)

# minimum-width settings: physical union width
wm = 0
for c in summ["combos"]:
    k = km[c["deck"]]
    PU, PV = L.form_perm(k["U"], c["form"]), L.form_perm(k["V"], c["form"])
    j = c["W_min_j"]
    rd = L.physical_run(k["X"], c["dir"] == "left", c["W_min_h"], L.NONE if j is None else j, PU, PV, c["mode"],
                        bodies=[v[c["start"]:] for v in vals])
    F = set(x for r in rd for x in r) | {c["W_min_h"]} | ({j} if j is not None else set())
    wm += len(F) == c["W_min"]
print("W_min replays agree", wm, "of", len(summ["combos"]))

# per-panel minimum distinct readers over the full menu (context)
h_all, jj_all, valid = L.all_rows()
n = len(h_all)
ar = np.arange(n)
panel_min = [99] * 9
for mode in ("gather", "scatter"):
    for xname in ("D9", "D"):
        k = km[xname]
        for d in (1, -1):
            for form in L.FORMS:
                PU, PV = L.form_perm(k["U"], form), L.form_perm(k["V"], form)
                MU, MV = L.slot_map(PU, mode), L.slot_map(PV, mode)
                for start in (1, 3):
                    tr = L.forced_traces([v[start:] for v in vals], k["X"], d, MU, MV, h_all, jj_all)
                    for b, R in enumerate(tr):
                        s = np.zeros((n, L.N), dtype=bool)
                        s[ar[:, None], R] = True
                        panel_min[b] = min(panel_min[b], int(s.sum(1)[valid].min()))
print("per-panel minimum distinct readers (bodies only)", dict(zip(L.NAMES, panel_min)))
json.dump(dict(top_literal_panels=checked, mismatches=mism, prefix_reencryptions_exact=reenc,
               W_min_replays_agree=wm, combos=len(summ["combos"]),
               per_panel_min_distinct=dict(zip(L.NAMES, panel_min))),
          open(WD + "/verify.json", "w"), indent=1)
