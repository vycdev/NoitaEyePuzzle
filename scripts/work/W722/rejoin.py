"""(a) E1+W1 jointly through c49 under the relaxed search, every cell; (b) plant rejoin rates under word-chosen partners;
(c) exact physical checker accepts plant prefixes (positive control for phys.Exact at full size)."""
import sys, os, json, random, subprocess, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import messages, decks, datafile
from phys import encrypt, Exact
from plants import norm, EN, FI, random_bank, HERE
V = messages(); DK = decks()

def part_a(A_LIST=(37, 30, 27)):
    out = {}
    for deckname in ("D9", "D"):
        for frame, off in (("c1", 1), ("c3", 3)):
            ps = [V[0][off:], V[1][off:]]
            lim = 50 - off            # payload clocks covering c_off..c49
            with open("rj_p.txt", "w") as f:
                f.write("83 2\n" + "".join("%d %s\n" % (len(p), " ".join(map(str, p))) for p in ps))
            for A in A_LIST:
                ql = ["deck " + " ".join(map(str, DK[deckname]))]
                for d in range(1, 83):
                    for h in range(83):
                        ql.append("q %d %d %d 1 2 0 %d 1 %d" % (d, h, A, lim, lim))
                open("rj_q.txt", "w").write("\n".join(ql) + "\n")
                res = [json.loads(l) for l in subprocess.run(["./lazy.exe", "rj_p.txt", "rj_q.txt", "2000000"],
                                                             capture_output=True, text=True).stdout.splitlines()]
                assert len(res) == 6806
                vs = [r["res"][0]["v"] for r in res]
                out["%s_%s_A%d" % (deckname, frame, A)] = dict(cells=len(vs), PASS=vs.count("PASS"), FAIL=vs.count("FAIL"),
                                                              CAP=vs.count("CAP"),
                                                              deepest=max((r["res"][0]["dp"], r["res"][0]["dt"]) for r in res))
                print("a", deckname, frame, A, out["%s_%s_A%d" % (deckname, frame, A)], flush=True)
    return out

def word_partner(word):
    return zlib.crc32(word.encode("utf-8")) % 83

def enc_text(text, m, D, d, h):
    slots = [m[c] for c in text]
    parts = []
    words = text.split(" ")
    # partner at each space chosen by the word just finished
    wi = 0; cur = ""
    for ch in text:
        if ch == " ":
            parts.append(word_partner(cur)); cur = ""
        else:
            cur += ch
    return encrypt(83, D, d, h, slots, parts)

def part_b(trials=200):
    rng = random.Random(722)
    res = {}
    from load import datafile
    for lang, path, alpha in (("EN", "kal_en.txt", EN), ("FI", "kal_fi.txt", FI)):
        text = norm(datafile(path, "data/reference_texts/" + {"kal_en.txt": "kalevala_english_pg5186.txt", "kal_fi.txt": "kalevala_finnish_pg7000.txt"}[path]), alpha)
        words = [w for w in text.split(" ") if w]
        bylen = {}
        for w in set(words): bylen.setdefault(len(w), []).append(w)
        for kind in ("same_length", "different_length"):
            rej = 0; longest = []; n = 0
            while n < trials:
                D = DK[rng.choice(["D9", "D"])]
                d = rng.randrange(1, 83); h = rng.randrange(83)
                vb = random_bank(rng, 30 if lang == "FI" else 27)
                slots = [(h + v * d) % 83 for v in vb]
                ns = [s for s in slots if s != h]; rng.shuffle(ns)
                m = {" ": h}
                for ch, s in zip([c for c in alpha if c != " "], ns): m[ch] = s
                st = rng.randrange(0, len(text) - 400)
                st = text.index(" ", st) + 1
                seg = text[st:st + 110]
                ws = seg.split(" ")
                k = 4  # replace the 5th word
                if len(ws) < 8 or len(ws[k]) < 2: continue
                if kind == "same_length":
                    cand = [w for w in bylen.get(len(ws[k]), []) if w != ws[k]]
                else:
                    cand = [w for L, lst in bylen.items() if L != len(ws[k]) and abs(L - len(ws[k])) <= 3 for w in lst]
                if not cand: continue
                ws2 = list(ws); ws2[k] = rng.choice(cand)
                a = " ".join(ws); b = " ".join(ws2)
                ca = enc_text(a, m, D, d, h); cb = enc_text(b, m, D, d, h)
                # align after the replaced word (text alignment)
                ea = len(" ".join(ws[:k + 1])); eb = len(" ".join(ws2[:k + 1]))
                ta = ca[ea:]; tb = cb[eb:]
                run = best = 0
                for x, y in zip(ta, tb):
                    run = run + 1 if x == y else 0; best = max(best, run)
                longest.append(best); rej += best >= 13; n += 1
            res["%s_%s" % (lang, kind)] = dict(trials=n, rejoin13=rej, median_longest=sorted(longest)[n // 2])
            print("b", lang, kind, res["%s_%s" % (lang, kind)], flush=True)
    return res

def part_c(nplants=24):
    from plants import plant
    rng = random.Random(7220)
    texts = {"EN": (norm(datafile("kal_en.txt", "data/reference_texts/kalevala_english_pg5186.txt"), EN), EN), "FI": (norm(datafile("kal_fi.txt", "data/reference_texts/kalevala_finnish_pg7000.txt"), FI), FI)}
    out = dict(plants=0, panels=0, PASS=0, FAIL=0, CAP=0)
    for i in range(nplants):
        lang = ("EN", "FI")[i % 2]; A = (27, 30, 37)[i % 3] if lang == "EN" else (30, 37)[i % 2]
        deckname = ("D9", "D")[(i // 2) % 2]; frame = ("c1", "c3")[(i // 4) % 2]
        d = rng.randrange(1, 83); h = rng.randrange(83)
        p, hv = plant(rng, texts[lang][0], texts[lang][1], A, deckname, frame, d, h, ("random", "skip", "distinct", "double_space")[i % 4])
        out["plants"] += 1
        for panel in p[:3]:
            e = Exact(83, DK[deckname], d, h, A, [panel[:30]], cap=300000)
            v = e.run(); out["panels"] += 1; out[v] += 1
    print("c", out, flush=True)
    return out

if __name__ == "__main__":
    which = sys.argv[1]
    r = {"a": part_a, "b": part_b, "c": part_c}[which]()
    json.dump(r, open("rejoin_%s.json" % which, "w"), indent=1)
