"""W737 full-size planted controls (Random(737)): scattered pools in B order, Kalevala EN/FI text, eye lengths."""
import json
import random
import re
import sys
import time
import unicodedata
from collections import Counter
import w737lib  # noqa: F401  (puts scripts/work/W711 on the path in the repository layout)
from w711lib import decks, load_eyes, events, src, EYE_TAIL
from w737lib import Setting, event_states, encode, count_covers

EN = "ABCDEFGHIJKLMNOPQRSTUVWXYZ "
FI = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
_cache = {}


def corpus(lang):
    if lang not in _cache:
        raw = open(src("kal_en.txt" if lang == "EN" else "kal_fi.txt"), encoding="utf-8").read()
        raw = unicodedata.normalize("NFC", raw).upper()
        letters = (EN if lang == "EN" else FI)[:-1]
        t = re.sub("[^" + letters + "]+", " ", raw).strip()
        _cache[lang] = t
    return _cache[lang]


def plant_pools(rng, letters, freq, doubled, nslots=83):
    sizes = {c: (2 if c in doubled else 1) for c in letters}
    left = nslots - sum(sizes.values())
    used = [c for c in letters if freq.get(c, 0) > 0]
    w = [freq[c] for c in used]
    for _ in range(left):
        sizes[rng.choices(used, w)[0]] += 1
    slots = list(range(nslots))
    rng.shuffle(slots)
    pools, a = {}, 0
    for c in letters:
        pools[c] = sorted(slots[a:a + sizes[c]])
        a += sizes[c]
    return pools


def make(rng, lang, A, deckname, frame, h, lengths, dk):
    B, s0 = dk[deckname]
    text = corpus("EN" if lang != "FI" else "FI")
    letters = list(EN if lang != "FI" else FI)
    if A > len(letters):
        letters += [chr(0x3B1 + i) for i in range(A - len(letters))]
    off = 3 if frame == "c3" else 1
    rows = []
    for L in lengths:
        st = rng.randrange(len(text) - 3000)
        rows.append(text[st:st + L - off])
    freq = Counter("".join(rows))
    doubled = {r[i] for r in rows for i in range(1, len(r)) if r[i] == r[i - 1]}
    pools = plant_pools(rng, letters, freq, doubled)
    ct = encode(B, pools, rows, s0, h, frame, None)
    assert ct is not None
    full = [[EYE_TAIL[i]] + r for i, r in enumerate(ct)]
    return pools, rows, full, sum(len(doubled) for _ in [0]), sum(1 for r in rows for i in range(1, len(r)) if r[i] == r[i - 1])


def run_one(rng, lang, A, deckname, frame, h, dk, lengths, cap=2_000_000):
    B, s0 = dk[deckname]
    pools, rows, full, ndl, ndbl = make(rng, lang, A, deckname, frame, h, lengths, dk)
    evp = events(full, B, frame)
    st = event_states(s0, h, max(len(e) for e in evp) + 1)
    S = Setting(evp, st)
    planted = [p for p in pools.values() if len(p) >= 2]
    ok_replay = all(S.pool_ok(p) for p in planted)
    t = time.time()
    domR = S.card_level("rel")
    domB = S.card_level("B")
    tc = time.time() - t
    live_ok = True
    for p in planted:
        m = len(p)
        if m > S.mmax:
            continue
        for r, x in enumerate(p):
            if r not in domR.get(m, {}).get(x, {}) or r not in domB.get(m, {}).get(x, {}):
                live_ok = False
    pls, nodes, capped = S.enumerate_pools(domB, cap=cap)
    pset = set(pls)
    found = all(tuple(p) in pset for p in planted if len(p) <= S.mmax)
    cov, ccap = (None, None)
    if not capped:
        cov, ccap = count_covers(pls, A, cap=300_000)
    sbR, ncR = S.savings_bound(domR)
    sbB, ncB = S.savings_bound(domB)
    unvisited = sum(1 for v in S.vis if not v)
    deletions_below = sum(1 for e in evp for (x, y) in e if y >= 0 and any(x in p and y in p and y < x for p in planted))
    deletions_above = sum(1 for e in evp for (x, y) in e if y >= 0 and any(x in p and y in p and y > x for p in planted))
    return {"lang": lang, "A": A, "deck": deckname, "frame": frame, "h": h,
            "planted_pools": len(planted), "max_pool": max(len(p) for p in planted), "doubled_events": ndbl,
            "del_below": deletions_below, "del_above": deletions_above, "unvisited_cards": unvisited,
            "replay_ok": ok_replay, "planted_live": live_ok, "pools_found": len(pls), "planted_found": found,
            "nodes": nodes, "capped": capped, "covers": cov, "cover_capped": ccap,
            "planted_counted": (found and not capped),
            "min_distinct_visits": min(len(v) for v in S.vis), "cards_le3_visits": sum(1 for v in S.vis if len(v) <= 3),
            "savings_rel": round(sbR, 2), "cards_rel": ncR, "savings_B": round(sbB, 2), "cards_B": ncB,
            "need": 83 - A, "card_s": round(tc, 1), "s": round(time.time() - t, 1)}


def main(which):
    dk = decks()
    eyes = load_eyes()
    lengths = [len(r) for r in eyes]  # lengths only
    rng = random.Random(737)
    out = []
    langs = [("EN", 27), ("FI", 30), ("EN37", 37)]
    for lang, A in langs:
        for deckname in ("D9", "D82", "D83"):
            for frame in ("c1", "c3"):
                for hk in ("h1", "hx"):
                    h = 1 if hk == "h1" else rng.randint(2, 83)
                    if which and which not in (lang,):
                        rng.random()
                        continue
                    rec = run_one(rng, lang, A, deckname, frame, h, dk, lengths)
                    out.append(rec)
                    print(json.dumps(rec), flush=True)
    json.dump(out, open("plants_%s.json" % (which or "all"), "w"), indent=0)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "")
