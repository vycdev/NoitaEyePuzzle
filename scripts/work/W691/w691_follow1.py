"""W691 follow-up 1: companion FastRandom stream as additive key (F1), per-symbol reshuffle (F2), per-symbol swap (F3).
Decoder uses w691lib's sequential stream; the forward encoder below uses w691_encoder's jump stream and scatter maps."""
import json, os, random, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w691lib as A
import w691_encoder as B

t0 = time.time()
wires = A.load_wires()
decks = {"D": A.pm_deal(82)[0], "D9": A.pm_deal(9)[0]}


def menu():
    for deck in A.DECKS:
        for seed in ("S", "Sx12"):
            for st in A.STARTS:
                for coord in ("raw", "pos", "Dc"):
                    for sg in (1, -1):
                        yield ("F1", deck, seed, st, coord, sg)
                for g in A.GENS:
                    yield ("F2", deck, seed, st, g, 0)
                yield ("F3", deck, seed, st, "swap", 0)


def dec_panel(s, cipher):
    fam, deck, seedname, st, a, b = s
    d = list(decks[deck])
    rng = A.FastRand(A.SEEDS[seedname])
    xs = []
    for t, c in enumerate(cipher):
        if fam == "F1":
            u = rng.rand(0, 82)
            v = c if a == "raw" else d.index(c) if a == "pos" else d[c]
            xs.append((v - b * u) % 83)
        elif fam == "F2":
            d = A.gen(d, rng, a)
            xs.append(d.index(c))
        else:
            u = rng.rand(0, 82)
            k = t % 83
            d[k], d[u] = d[u], d[k]
            xs.append(d.index(c))
    return xs


def enc_panel(s, xs):
    fam, deck, seedname, st, a, b = s
    d = list(decks[deck])
    inv = [None] * 83
    for i, card in enumerate(d):
        inv[card] = i
    js = B.JumpStream(A.SEEDS[seedname])
    out = []
    for t, x in enumerate(xs):
        if fam == "F1":
            u = js.draw_mod(83)
            v = (x + b * u) % 83
            out.append(v if a == "raw" else d[v] if a == "pos" else inv[v])
        elif fam == "F2":
            d = B.permuted(d, B.swap_list(83, js, a))
            out.append(d[x])
        else:
            u = js.draw_mod(83)
            k = t % 83
            d[k], d[u] = d[u], d[k]
            out.append(d[x])
    return out


def dec(s, w):
    return [dec_panel(s, row[s[3]:]) for row in w]


# controls: bilingual plants with ranks 0..A-1
def clean(path, letters):
    t = open(path, encoding="utf-8").read().upper()
    return re.sub(" +", " ", "".join(ch if ch in letters else " " for ch in t))


rnd = random.Random(6911)
EN = clean(os.path.join(A.DATA, "kalevala_english_pg5186.txt"), A.ALPHABETS["EN_space_last"])
FI = clean(os.path.join(A.DATA, "kalevala_finnish_pg7000.txt"), A.ALPHABETS["FI_space_last"])
plants = []
for txt, al in ((EN, A.ALPHABETS["EN_space_first"]), (FI, A.ALPHABETS["FI_space_last"])):
    pk = []
    for w in wires:
        o = rnd.randrange(len(txt) - 200)
        pk.append([al.index(ch) for ch in txt[o:o + len(w) - 1]])
    plants.append((pk, len(al)))
ctl = dict(plants=0, exact=0, wrong=0, wrong_legal_exact=0, corrupt=0, corrupt_changed=0)
for s in menu():
    for pk, Asz in plants:
        pt = [row[s[3] - 1:] for row in pk]
        ct = [[A.C0[m]] + ([66, 5] if s[3] == 3 else []) + enc_panel(s, pt[m]) for m in range(9)]
        ctl["plants"] += 1
        ctl["exact"] += dec(s, ct) == pt
        o = (s[0], s[1], "Sx12" if s[2] == "S" else "S") + s[3:]
        wd = dec(o, ct)
        ctl["wrong"] += 1
        ctl["wrong_legal_exact"] += (wd == pt or all(x < Asz for r in wd for x in r))
        cor = [r[:] for r in ct]
        cor[2][s[3] + 5] = (cor[2][s[3] + 5] + 1) % 83
        ctl["corrupt"] += 1
        ctl["corrupt_changed"] += dec(o[:2] + (s[2],) + s[3:], cor)[2][5] != pt[2][5]
assert ctl["exact"] == ctl["plants"] == 176 and ctl["corrupt_changed"] == 176 and ctl["wrong_legal_exact"] == 0, ctl
print("controls", ctl, flush=True)

rows, renders, packets = [], [], {}
for s in menu():
    xs = dec(s, wires)
    re_ct = [[A.C0[m]] + wires[m][1:s[3]] + enc_panel(s, xs[m]) for m in range(9)]
    assert re_ct == wires
    name = " ".join(map(str, s))
    packets.setdefault(json.dumps(xs), []).append(name)
    row = dict(setting=name, distinct=[len(set(r)) for r in xs],
               doubles_predicted=None)
    for an, al in A.ALPHABETS.items():
        Asz = len(al)
        txt = ["".join(al[x] if x < Asz else "·" for x in r) for r in xs]
        runs = [max((len(q) for q in re.findall("[^·]+", t)), default=0) for t in txt]
        row[an] = dict(illegal=[sum(x >= Asz for x in r) for r in xs], longest_run=runs,
                       legal=all(x < Asz for r in xs for x in r))
        renders.append((name, an, txt))
    rows.append(row)
allruns = sorted(((len(q.group()), n, an, A.PANELS[m], q.group()) for n, an, txt in renders
                  for m, t in enumerate(txt) for q in re.finditer("[^·]+", t)), key=lambda z: -z[0])
res = dict(controls=ctl, settings=len(rows), distinct_packets=len(packets),
           aliases=[v for v in packets.values() if len(v) > 1],
           min_distinct=min(min(r["distinct"]) for r in rows),
           distinct_by_family={f: [min(min(r["distinct"]) for r in rows if r["setting"].startswith(f)),
                                   max(max(r["distinct"]) for r in rows if r["setting"].startswith(f))]
                               for f in ("F1", "F2", "F3")},
           support_feasible=[r["setting"] for r in rows if max(r["distinct"]) <= 37],
           legal={an: [r["setting"] for r in rows if r[an]["legal"]] for an in A.ALPHABETS},
           top_runs=[dict(length=a, setting=b, alphabet=c, panel=d, text=e) for a, b, c, d, e in allruns[:40]],
           rows=rows, seconds=round(time.time() - t0, 1))
json.dump(res, open(os.path.join(A.HERE, "..", "results", "w691_follow1.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1)
with open(os.path.join(A.HERE, "..", "gen", "follow1_renders.txt"), "w", encoding="utf-8") as f:
    for n, an, txt in renders:
        f.write("## %s | %s\n" % (n, an) + "".join("%s %s\n" % (A.PANELS[m], t) for m, t in enumerate(txt)))
print(res["settings"], res["distinct_packets"], res["min_distinct"], res["distinct_by_family"],
      len(res["support_feasible"]), {k: len(v) for k, v in res["legal"].items()}, res["seconds"])
for t in res["top_runs"][:16]:
    print(t)
