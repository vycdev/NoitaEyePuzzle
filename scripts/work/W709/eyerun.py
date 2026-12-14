"""W709 eye run: full deterministic menu, renderings, merge check. Writes eyerun.json and generated/*.txt."""
import json
import random
import statistics
import sys
import time
from collections import Counter

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
from w709lib import (WORK, LANGS, CHARTS, KEYWORDS, NOTEBOOK, PANELS, ALPHA, NB, load_wires, decks, Setting, decode,
                     encode, allocation)
from fastdec import render, first_fail, selectors, score, trigram_model
from indep import forward_check

t0 = time.time()
GEN = WORK / "generated"
GEN.mkdir(exist_ok=True)
wires = load_wires()
DK = decks()
assert all(w[1:3] == [66, 5] for w in wires)
e1, w1 = wires[0], wires[1]
split = next(i for i in range(1, 200) if e1[i] != w1[i])
run = [i for i in range(37, 50) if e1[i] == w1[i]]
assert split == 25 and run == list(range(37, 50)) and e1[36] != w1[36] and e1[50] != w1[50]

out = dict(split=split, rejoin=[37, 49], settings=[], complete=[], renderings=0)
hist = Counter()
best = (-1, None)
rend_rows = []
agree3 = 0
for deck in ("D9", "D"):
    B = DK[deck]
    for start in (1, 3):
        for lang in (0, 1):
            for chart in CHARTS:
                for word in KEYWORDS:
                    for fb in ("rank", "book"):
                        R = [render(B, start, lang, chart, word, fb, w[start:]) for w in wires]
                        out["renderings"] += 1
                        sc = [score(lang, r[0][16 - start:]) for r in R]
                        # E1/W1 merge: smallest wire position j in 38..50 with equal v from j through 49
                        v1, v2 = R[0][3], R[1][3]
                        merge = None
                        for j in range(38, 51):
                            if all(v1[x - start] == v2[x - start] for x in range(j, 50)):
                                merge = j
                                break
                        same = sum(R[0][0][x - start] == R[1][0][x - start] for x in range(38, 50))
                        rend_rows.append(dict(deck=deck, start=start, lang=LANGS[lang], chart=chart, word=word, fb=fb,
                                              mean_score=round(statistics.mean(sc), 4), best_panel=round(max(sc), 4),
                                              merge=merge, same_letters_38_49=same,
                                              texts=[r[0] for r in R], ords=[r[1] for r in R]))
                        for sel, stop in selectors(deck):
                            ff = [first_fail(sel, stop, word, r[1], r[2]) for r in R]
                            st = Setting(deck, stop, start, lang, chart, word, fb, sel)
                            # cross-check against the list decoder and the independent forward replay
                            for m, w in enumerate(wires):
                                l2, _, _, f2, _ = decode(st, w[start:])
                                f3, l3 = forward_check(st.B, st.book, st.alpha, word, fb, sel, stop,
                                                       st.initial_prev(), w[start:])
                                f2 = len(w) - start if f2 is None else f2
                                f3 = len(w) - start if f3 is None else f3
                                assert l2 == R[m][0] == l3 and f2 == ff[m] == f3, (st.label(), m, f2, ff[m], f3)
                                agree3 += 1
                            full = [f == len(w) - start for f, w in zip(ff, wires)]
                            longest = max(ff)
                            hist[longest] += 1
                            row = dict(label=st.label(), first_fail=ff, complete_panels=sum(full), longest=longest)
                            out["settings"].append(row)
                            if all(full):
                                out["complete"].append(row)
                            if longest > best[0]:
                                best = (longest, row)
out["n_settings"] = len(out["settings"])
out["panel_decodes_cross_checked"] = agree3
out["longest_hist"] = dict(sorted(hist.items()))
out["best"] = best[1]
# header check at c1: all panels share c1=66, c2=5; report how many c1 settings pass c1 and c2
c1rows = [r for r in out["settings"] if "/c1/" in r["label"]]
out["c1_pass_66"] = sum(r["first_fail"][0] >= 1 for r in c1rows)
out["c1_pass_66_5"] = sum(r["first_fail"][0] >= 2 for r in c1rows)
out["c1_settings"] = len(c1rows)
# renderings: write all, the required 72, and the top by mean score
with (GEN / "renderings_all.txt").open("w", encoding="utf-8") as f:
    for r in rend_rows:
        f.write(f"# {r['deck']}/c{r['start']}/{r['lang']}/{r['chart']}/{r['word']}/{r['fb']} mean={r['mean_score']}"
                f" best={r['best_panel']} merge={r['merge']}\n")
        for p, t in zip(PANELS, r["texts"]):
            f.write(f"{p} {t}\n")
req = [r for r in rend_rows if r["deck"] == "D" and r["start"] == 1 and r["chart"] == "layers"
       and r["word"] in NOTEBOOK]
assert len(req) == 8
with (WORK / "required72.txt").open("w", encoding="utf-8") as f:
    for r in req:
        f.write(f"# D/c1/{r['lang']}/layers/{r['word']}/{r['fb']} mean={r['mean_score']} best={r['best_panel']}\n")
        for p, t, o in zip(PANELS, r["texts"], r["ords"]):
            f.write(f"{p} {t[:15]}|{t[15:]}\n")
            f.write(f"   ord {''.join(str(min(x, 9)) for x in o)}\n")
top = sorted(rend_rows, key=lambda r: -r["mean_score"])[:12]
topb = sorted(rend_rows, key=lambda r: -r["best_panel"])[:12]
with (WORK / "top_renderings.txt").open("w", encoding="utf-8") as f:
    for title, rows in (("by mean over nine panels", top), ("by best single panel", topb)):
        f.write(f"## {title}\n")
        for r in rows:
            f.write(f"# {r['deck']}/c{r['start']}/{r['lang']}/{r['chart']}/{r['word']}/{r['fb']} "
                    f"mean={r['mean_score']} best={r['best_panel']}\n")
            for p, t in zip(PANELS, r["texts"]):
                f.write(f"{p} {t[:15]}|{t[15:]}\n")
# reference scores: true text (plants), iid slot-uniform letters from each book (same lengths as bodies)
rng = random.Random(709)
ref = {}
for lang in (0, 1):
    _, txt = trigram_model(lang)
    ref[f"text_{LANGS[lang]}"] = round(statistics.mean(score(lang, txt[o:o + 110]) for o in range(5000, 905000, 10000)
                                                      if o + 110 < len(txt)), 4)
    for chart in CHARTS:
        book = allocation(lang, NB, chart)
        ref[f"iid_{LANGS[lang]}_{chart}"] = round(statistics.mean(
            score(lang, "".join(rng.choice(book) for _ in range(110))) for _ in range(300)), 4)
out["reference_scores"] = ref
out["rendering_score_max_mean"] = max(r["mean_score"] for r in rend_rows)
out["rendering_score_max_panel"] = max(r["best_panel"] for r in rend_rows)
out["merge_hist"] = dict(Counter(str(r["merge"]) for r in rend_rows))
out["merge_by_fb"] = {fb: dict(Counter(str(r["merge"]) for r in rend_rows if r["fb"] == fb)) for fb in ("rank", "book")}
out["same_letters_hist"] = dict(sorted(Counter(r["same_letters_38_49"] for r in rend_rows).items()))
out["rendering_summary"] = [{k: v for k, v in r.items() if k not in ("texts", "ords")} for r in rend_rows]
out["seconds"] = round(time.time() - t0, 1)
(WORK / "eyerun.json").write_text(json.dumps(out, ensure_ascii=False, indent=0), encoding="utf-8")
print({k: out[k] for k in ("n_settings", "panel_decodes_cross_checked", "longest_hist", "best", "c1_settings",
                           "c1_pass_66", "c1_pass_66_5", "reference_scores", "rendering_score_max_mean",
                           "rendering_score_max_panel", "merge_hist", "merge_by_fb", "same_letters_hist", "seconds")})
print("complete settings:", len(out["complete"]))
