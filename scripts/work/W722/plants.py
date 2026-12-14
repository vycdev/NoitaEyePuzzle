"""Full-size bilingual plants under the exact W722 family (physical encryption), checked by the C++ relaxed search."""
import sys, os, random, unicodedata, re, json, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import decks, datafile
from phys import encrypt
HERE = os.path.dirname(os.path.abspath(__file__))
EN = "ABCDEFGHIJKLMNOPQRSTUVWXYZ "
FI = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
LENS = {"c1": [98, 102, 117, 101, 136, 123, 118, 119, 113], "c3": [96, 100, 115, 99, 134, 121, 116, 117, 111]}

def norm(path, alpha):
    s = unicodedata.normalize("NFC", open(path, encoding="utf-8", errors="replace").read()).upper()
    letters = alpha[:-1]
    s = re.sub("[^" + re.escape(letters) + "]+", " ", s)
    return s

def random_bank(rng, A):
    # random independent set of the path 0..82 containing 0, size A (v coordinates)
    while True:
        B = {0}
        cand = list(range(2, 83)); rng.shuffle(cand)
        for v in cand:
            if len(B) == A: break
            if (v - 1) in B or (v + 1 <= 82 and (v + 1) in B): continue
            B.add(v)
        if len(B) == A: return sorted(B)

def plant(rng, text, alpha, A, deckname, frame, d, h, mode):
    D = decks()[deckname]
    vb = random_bank(rng, A)
    slots = [(h + v * d) % 83 for v in vb]          # v -> slot
    letters = list(alpha)
    nonspace = [s for s in slots if s != h]
    rng.shuffle(nonspace)
    # alphabet size may be smaller than A: extra bank slots stay unused
    m = {" ": h}
    for ch, s in zip([c for c in letters if c != " "], nonspace): m[ch] = s
    panels = []; hints = []
    for L in LENS[frame]:
        start = rng.randrange(0, len(text) - 5 * L)
        seg = text[start:start + L]
        if mode == "double_space":
            seg = seg.replace(" ", "  ", 3)[:L]
        ss = [m[c] for c in seg]
        k = sum(1 for s in ss if s == h)
        if mode == "skip":
            parts = [(h - d) % 83] * k
        elif mode == "distinct":
            parts = rng.sample(range(83), k) if k <= 83 else [rng.randrange(83) for _ in range(k)]
        else:
            parts = [rng.randrange(83) for _ in range(k)]
        panels.append(encrypt(83, D, d, h, ss, parts))
        hints.append([((x - h) * pow(d, -1, 83)) % 83 for x in ss])
    return panels, hints

def run_queries(blocks, cap=20000000):
    open("pl_p.txt", "w").write("83 0\n")
    open("pl_q.txt", "w").write("\n".join(blocks) + "\n")
    out = subprocess.run(["./lazy.exe", "pl_p.txt", "pl_q.txt", str(cap)], capture_output=True, text=True).stdout.splitlines()
    return [json.loads(l) for l in out]

def block(D, panels, d, h, A, mode=1, hints=None):
    lines = ["deck " + " ".join(map(str, D)),
             "panels 83 %d " % len(panels) + " ".join("%d %s" % (len(p), " ".join(map(str, p))) for p in panels)]
    if hints is not None:
        lines.append("hint " + " ".join("%d %s" % (len(x), " ".join(map(str, x))) for x in hints))
    lines += [
             "q %d %d %d %d %d %s" % (d, h, A, mode, len(panels), " ".join("%d 999" % i for i in range(len(panels))))]
    return "\n".join(lines)

if __name__ == "__main__":
    rng = random.Random(722)
    texts = {"EN": (norm(datafile("kal_en.txt", "data/reference_texts/kalevala_english_pg5186.txt"), EN), EN), "FI": (norm(datafile("kal_fi.txt", "data/reference_texts/kalevala_finnish_pg7000.txt"), FI), FI)}
    cases = []
    blocks = []
    for lang in ("EN", "FI"):
        for deckname in ("D9", "D"):
            for frame in ("c1", "c3"):
                for mode in ("random", "skip", "distinct", "double_space"):
                    for A in (27, 30, 37):
                        if lang == "FI" and A == 27: continue
                        d = rng.randrange(1, 83); h = rng.randrange(83)
                        txt, alpha = texts[lang]
                        p, hv = plant(rng, txt, alpha, A, deckname, frame, d, h, mode)
                        cases.append(dict(lang=lang, deck=deckname, frame=frame, mode=mode, A=A, d=d, h=h,
                                          spaces=sum(x.count(0) for x in hv)))
                        blocks.append(block(decks()[deckname], p, d, h, A, 1, hv))
                        blocks.append(block(decks()[deckname], p, d, h, A, 0))
                        # negative: uniform random no-double ciphertexts of the same lengths
                        neg = []
                        for L in LENS[frame]:
                            x = [rng.randrange(83)]
                            while len(x) < L:
                                y = rng.randrange(83)
                                if y != x[-1]: x.append(y)
                            neg.append(x)
                        blocks.append(block(decks()[deckname], neg, d, h, A, 1))
    res = run_queries(blocks, cap=2000000)
    pos = [r["res"][0] for r in res[0::3]]; neg = [r["res"][0] for r in res[2::3]]
    single = [r["res"] for r in res[1::3]]
    summ = dict(plants=len(pos), plant_pass=sum(r["v"] == "PASS" for r in pos), plant_cap=sum(r["v"] == "CAP" for r in pos),
                max_plant_nodes=max(r["nodes"] for r in pos),
                unhinted_single_panels=sum(len(x) for x in single),
                unhinted_single_pass=sum(1 for x in single for y in x if y["v"] == "PASS"),
                unhinted_single_cap=sum(1 for x in single for y in x if y["v"] == "CAP"),
                unhinted_single_fail=sum(1 for x in single for y in x if y["v"] == "FAIL"),
                random_cipher=len(neg), random_pass=sum(r["v"] == "PASS" for r in neg), random_cap=sum(r["v"] == "CAP" for r in neg),
                random_fail_panel_clock=[(r["dp"], r["dt"]) for r in neg][:12])
    print(json.dumps(summ))
    json.dump(dict(summary=summ, cases=[dict(c, verdict=p["v"], nodes=p["nodes"]) for c, p in zip(cases, pos)]), open("plants.json", "w"), indent=0)
