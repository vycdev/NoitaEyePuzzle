"""W709 controls on planted English/Finnish texts, before any eye decoding. Writes controls.json."""
import json
import sys
import time

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from w709lib import (WORK, dpath, NB, LANGS, ALPHA, all_settings, encode, decode, normalize_text, check_books, decks,
                     STOP9, STOP82, SINGLE)
from indep import forward_check

t0 = time.time()
nbooks = check_books()
decks()


def plants(lang, n=9, length=140):
    name = ("kalevala_english_pg5186.txt", "kalevala_finnish_pg7000.txt")[lang]
    txt = normalize_text(dpath(name).read_text(encoding="utf-8"), ALPHA[lang])
    out = []
    for m in range(n):
        off = 20000 + 37011 * m
        piece = txt[off:off + length]
        extra = " QUIZ JAZZ BOX" if lang == 0 else " ÅLAND QUIZ XÖÄ JAZZ"
        out.append(piece + extra)
    return out


PL = {0: plants(0), 1: plants(1)}
stats = dict(books_checked=nbooks, settings=0, plant_panels=0, events=0, wrap_events=0, singleton_events=0,
             wrong_copy_faults=0, wrong_copy_detected=0, indep_agree=0, langs_per_setting={})
for st in all_settings():
    stats["settings"] += 1
    langs = (0,) if st.lang == 0 else (1, 0)          # FI30 settings also carry English plants (bilingual)
    for pl in langs:
        for text in PL[pl]:
            g = encode(st, text)
            prev0 = st.initial_prev()
            assert g[0] != prev0 and all(a != b for a, b in zip(g, g[1:]))
            letters, ords, counts, first, vs = decode(st, g)
            assert letters == text and first is None, (st.label(), first)
            f2, l2 = forward_check(st.B, st.book, st.alpha, st.word, st.fb, st.sel, st.stop, prev0, g)
            assert f2 is None and l2 == text
            stats["indep_agree"] += 1
            stats["plant_panels"] += 1
            stats["events"] += len(text)
            # wrap and singleton coverage
            prev = prev0
            for t, c in enumerate(g):
                pos = [x for x in st.B if x != prev].index(c)
                shift = (st.k[t % len(st.k)] + vs[t]) % NB
                stats["wrap_events"] += (pos + shift >= NB)
                stats["singleton_events"] += (counts[t] == 1)
                prev = c
            # wrong-copy fault at first event with >= 2 copies after t=5
            ts = [t for t in range(5, len(text)) if counts[t] >= 2]
            if ts:
                t = ts[0]
                prev = g[t - 1]
                L = [x for x in st.B if x != prev]
                shift = (st.k[t % len(st.k)] + vs[t]) % NB
                rb = [st.book[(j + shift) % NB] for j in range(NB)]
                i = L.index(g[t])
                other = [j for j in range(NB) if rb[j] == rb[i] and j != i][0]
                bad = g[:t] + [L[other]] + g[t + 1:]
                if bad[t + 1:t + 2] == [bad[t]]:
                    continue
                stats["wrong_copy_faults"] += 1
                l3, _, _, f3, _ = decode(st, bad)
                f4, _ = forward_check(st.B, st.book, st.alpha, st.word, st.fb, st.sel, st.stop, prev0, bad)
                assert l3[t] == text[t] and f3 == t and f4 == t, (st.label(), t, f3, f4)
                stats["wrong_copy_detected"] += 1
# singleton draw consumption: a variant that skips the draw on singletons must desync somewhere for draw settings
skipped = 0
from w709lib import draw_round
for st in all_settings():
    if st.sel != "draw" or st.chart == "cycle":
        continue
    text = PL[st.lang][0]
    g = encode(st, text)
    # re-encode skipping draws on single-copy letters
    prev, v, s, out = st.initial_prev(), 0, st.stop, []
    for t, x in enumerate(text):
        L = [c for c in st.B if c != prev]
        shift = (st.k[t % len(st.k)] + v) % NB
        rb = [st.book[(i + shift) % NB] for i in range(NB)]
        copies = [i for i in range(NB) if rb[i] == x]
        q = 0
        if len(copies) > 1:
            s, q = draw_round(s, len(copies))
        i = copies[q]
        out.append(L[i])
        v = st.alpha.index(x) if st.fb == "rank" else (i + shift) % NB
        prev = L[i]
    skipped += (out != g)
stats["singleton_skip_variants_differ"] = skipped
assert stats["wrap_events"] > 0 and stats["singleton_events"] > 0
assert stats["wrong_copy_faults"] == stats["wrong_copy_detected"] > 0
stats["seconds"] = round(time.time() - t0, 1)
(WORK / "controls.json").write_text(json.dumps(stats, indent=1))
print(json.dumps(stats, indent=1))
