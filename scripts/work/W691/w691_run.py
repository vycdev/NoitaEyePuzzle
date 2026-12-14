"""W691 runner: controls first, then the 128-setting eye menu, re-encryption by implementation B, readings."""
import hashlib
import json
import os
import random
import re
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w691lib as A
import w691_encoder as B

OUT = os.path.join(A.HERE, "..", "results")
GEN = os.path.join(A.HERE, "..", "gen")
t0 = time.time()
report = {"controls": {}}


def sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


# ---------------------------------------------------------------- key material
wires = A.load_wires()
D, s82 = A.pm_deal(82)
D9, s9 = A.pm_deal(9)
assert D[74:] == A.C0 and D9[74:] == A.C0 and s82 == 278659395
deckjson = json.load(open(os.path.join(A.DATA, "deck.json")))
flat = json.dumps(deckjson)
# W671 deck.json: find the final deck list in it
cand = [v for v in deckjson.values() if isinstance(v, list) and len(v) == 83 and sorted(v) == list(range(83))]
assert D in cand, "D disagrees with results/work/W671/deck.json"
Db, sb = B.deal(82)
D9b, s9b = B.deal(9)
assert (Db, sb, D9b, s9b) == (D, s82, D9, s9)
decks = {"D": D, "D9": D9}
report["key"] = dict(D=D, D9=D9, pm_state_after_9=s9, pm_state_after_82=s82, D9_top=D9[0], D_top=D[0],
                     seeds={k: v for k, v in A.SEEDS.items()}, D_matches_W671=True)

# ---------------------------------------------------------------- control 1: fixed vectors and precedence
r1 = A.FastRand(1)
vec = [r1.next() for _ in range(10)]
assert vec == [41, 18467, 6334, 26500, 19169, 15724, 11478, 29358, 26962, 24464], vec
assert (234899046 ^ 13 - 1) == 234899046 ^ 12      # Python and C++ share this precedence (- before ^)
report["controls"]["fixed_vector_seed1"] = vec
report["controls"]["xor_precedence"] = "seed ^ 13 - 1 == seed ^ 12"
for name, seed in A.SEEDS.items():
    fr = A.FastRand(seed)
    report["key"]["first10_" + name] = [fr.next() for _ in range(10)]

# ---------------------------------------------------------------- control 2: affine jumps
for seed in list(A.SEEDS.values()) + [1, 0x7FFFFFFF, 0xFFFFFFFF]:
    fr = A.FastRand(seed)
    seq = [fr.next() for _ in range(200000)]
    for k in list(range(1, 2001)) + random.Random(691).sample(range(1, 200001), 3000):
        assert ((B.state_after(seed, k) >> 16) & 0x7FFF) == seq[k - 1]
report["controls"]["affine_jump"] = "5 seeds, 5,000 positions each up to draw 200,000: equal"

# shuffle implementations agree (A gen vs B swap_list/permuted) on all four generators
for kind in A.GENS:
    for seed in A.SEEDS.values():
        a = A.gen(range(1, 83), A.FastRand(seed), kind)
        b = B.permuted(list(range(1, 83)), B.swap_list(82, B.JumpStream(seed), kind))
        assert a == b
report["controls"]["shuffle_agree"] = "8 generator/seed pairs equal"


# ---------------------------------------------------------------- plants
def clean(path, letters):
    t = open(path, encoding="utf-8").read().upper()
    t = "".join(ch if ch in letters else " " for ch in t)
    return re.sub(" +", " ", t)


EN_TXT = clean(os.path.join(A.DATA, "kalevala_english_pg5186.txt"), A.ALPHABETS["EN_space_last"])
FI_TXT = clean(os.path.join(A.DATA, "kalevala_finnish_pg7000.txt"), A.ALPHABETS["FI_space_last"])


def common(a, b):
    n = 0
    while n < min(len(a), len(b)) and a[n] == b[n]:
        n += 1
    return n


bodies = [w[1:] for w in wires]
pref = [[common(bodies[i], bodies[j]) for j in range(9)] for i in range(9)]
report["opening_tree_c1"] = pref


def plant(text, alphabet, rnd):
    lens = [len(w) - 1 for w in wires]
    out = []
    for m in range(9):
        off = rnd.randrange(len(text) - 200)
        out.append(list(text[off:off + lens[m]]))
    # copy prefixes along the observed tree from the earlier panel sharing the longest prefix;
    # the next letter must differ from every earlier panel that shares exactly that prefix
    for m in range(1, 9):
        best = max(range(m), key=lambda q: pref[q][m])
        L = pref[best][m]
        out[m][:L] = out[best][:L]
        taken = {out[k][L] for k in range(m) if pref[k][m] == L}
        while out[m][L] in taken:
            out[m][L] = alphabet[(alphabet.index(out[m][L]) + 1) % len(alphabet)]
    return [[alphabet.index(ch) + 1 for ch in row] for row in out]


rnd = random.Random(691)
plant_packets = {"EN": (plant(EN_TXT, A.ALPHABETS["EN_space_last"], rnd), 27),
                 "FI": (plant(FI_TXT, A.ALPHABETS["FI_space_first"], rnd), 30)}
for lang, (pk, Asz) in plant_packets.items():
    for m in range(9):
        for k in range(9):
            if k != m:
                assert common(pk[m], pk[k]) == pref[m][k], (lang, m, k)

ctl = dict(plants=0, plants_exact=0, wrong_stream=0, wrong_stream_legal_exact=0, top_repeat=0,
           top_repeat_flagged=0, corruption=0, corruption_changed=0, plant_opening_tree_kept=0)
banksB = {}
for (deckname, seedname, machine, kind, start) in A.settings():
    seed = A.SEEDS[seedname]
    key = (seedname, machine, kind)
    if key not in banksB:
        banksB[key] = B.bank(machine, kind, seed)
        bA = A.build_bank(machine, kind, A.FastRand(seed))
        assert bA == banksB[key], key
    bk = banksB[key]
    for lang, (pk, Asz) in plant_packets.items():
        pt = [row[start - 1:] for row in pk]
        ct = [[A.C0[m]] + ([66, 5] if start == 3 else []) +
              B.encrypt_panel(machine, kind, bk, decks[deckname], pt[m], seed) for m in range(9)]
        dec = A.decode_setting(deckname, seedname, machine, kind, start, ct, decks)
        ctl["plants"] += 1
        ok = dec == pt and all(1 <= x <= Asz for row in dec for x in row)
        ctl["plants_exact"] += ok
        assert ok, (deckname, seedname, machine, kind, start, lang)
        cb = [row[start:] for row in ct]
        if all(common(cb[i], cb[j]) >= pref[i][j] - (start - 1) for i in range(9) for j in range(9) if i != j):
            ctl["plant_opening_tree_kept"] += 1
        # wrong stream
        other = "Sx12" if seedname == "S" else "S"
        wd = A.decode_setting(deckname, other, machine, kind, start, ct, decks)
        ctl["wrong_stream"] += 1
        if wd == pt or all(1 <= x <= Asz for row in wd for x in row):
            ctl["wrong_stream_legal_exact"] += 1
        # illegal top repeat: duplicate symbol 10 of E1
        bad = [row[:] for row in ct]
        bad[0].insert(start + 10, bad[0][start + 9])
        bd = A.decode_panel(machine, kind, A.build_bank(machine, kind, A.FastRand(seed)),
                            decks[deckname], bad[0][start:], seed)
        ctl["top_repeat"] += 1
        ctl["top_repeat_flagged"] += (bd[10] == 0)
        # corruption
        cor = [row[:] for row in ct]
        cor[1][start + 7] = (cor[1][start + 7] + 1) % 83
        if cor[1][start + 7] == cor[1][start + 6] or cor[1][start + 7] == cor[1][start + 8]:
            cor[1][start + 7] = (cor[1][start + 7] + 1) % 83
        cd = A.decode_setting(deckname, seedname, machine, kind, start, cor, decks)
        ctl["corruption"] += 1
        ctl["corruption_changed"] += (cd[1][7] != pt[1][7])
assert ctl["plants_exact"] == ctl["plants"] == 256
assert ctl["top_repeat_flagged"] == ctl["top_repeat"]
assert ctl["corruption_changed"] == ctl["corruption"]
assert ctl["wrong_stream_legal_exact"] == 0
report["controls"]["plants"] = ctl
print("controls passed", ctl, round(time.time() - t0, 1), "s", flush=True)

# ---------------------------------------------------------------- eye run
rows = []
renders = []
packets = {}
for (deckname, seedname, machine, kind, start) in A.settings():
    seed = A.SEEDS[seedname]
    dec = A.decode_setting(deckname, seedname, machine, kind, start, wires, decks)
    bk = banksB[(seedname, machine, kind)]
    re_ct = [[A.C0[m]] + wires[m][1:start] + B.encrypt_panel(machine, kind, bk, decks[deckname], dec[m], seed)
             for m in range(9)]
    assert re_ct == wires, "re-encryption failed"
    name = "%s %s %s %s c%d" % (deckname, seedname, machine, kind, start)
    sig = json.dumps(dec)
    packets.setdefault(sig, []).append(name)
    row = dict(setting=name, distinct=[len(set(r)) for r in dec], zeros=[r.count(0) for r in dec],
               max_rank=[max(r) for r in dec], reencrypt_exact=True)
    row["support_feasible"] = all(z == 0 for z in row["zeros"]) and max(row["distinct"]) <= 37
    for an, alpha in A.ALPHABETS.items():
        Asz = len(alpha)
        txt = ["".join(alpha[x - 1] if 1 <= x <= Asz else "·" for x in r) for r in dec]
        illegal = [sum(1 for x in r if not 1 <= x <= Asz) for r in dec]
        runs = [max((len(m.group()) for m in re.finditer("[^·]+", t)), default=0) for t in txt]
        row[an] = dict(illegal=illegal, legal=all(v == 0 for v in illegal), longest_run=runs)
        renders.append((name, an, txt))
    rows.append(row)

report["eye"] = dict(settings=len(rows), distinct_packets=len(packets),
                     aliases=[v for v in packets.values() if len(v) > 1],
                     reencrypt_exact=sum(r["reencrypt_exact"] for r in rows),
                     support_feasible=[r["setting"] for r in rows if r["support_feasible"]],
                     legal={an: [r["setting"] for r in rows if r[an]["legal"]] for an in A.ALPHABETS},
                     min_distinct=min(min(r["distinct"]) for r in rows),
                     min_of_max_distinct=min(max(r["distinct"]) for r in rows),
                     panels_with_zero_rank=sum(1 for r in rows for z in r["zeros"] if z))
dist_by_machine = {}
for r in rows:
    mch = r["setting"].split()[2]
    dist_by_machine.setdefault(mch, []).extend(r["distinct"])
report["eye"]["distinct_range_by_machine"] = {k: [min(v), max(v)] for k, v in dist_by_machine.items()}
report["eye"]["rows"] = rows

# longest legal runs across the menu (EN alphabets and FI alphabets separately since legality differs)
runs = []
for name, an, txt in renders:
    for m, t in enumerate(txt):
        for mm in re.finditer("[^·]+", t):
            runs.append((len(mm.group()), name, an, A.PANELS[m], mm.start(), mm.group()))
runs.sort(key=lambda x: -x[0])
report["eye"]["top_runs"] = [dict(length=a, setting=b, alphabet=c, panel=d, offset=e, text=f)
                             for a, b, c, d, e, f in runs[:80]]

with open(os.path.join(GEN, "eye_renders.txt"), "w", encoding="utf-8") as f:
    for name, an, txt in renders:
        f.write("## %s | %s\n" % (name, an))
        for m, t in enumerate(txt):
            f.write("%s %s\n" % (A.PANELS[m], t))
with open(os.path.join(GEN, "eye_ranks.json"), "w") as f:
    json.dump({n[0]: json.loads(s) for s, n in packets.items()}, f)
report["eye"]["renders_sha256"] = sha(os.path.join(GEN, "eye_renders.txt"))
report["seconds"] = round(time.time() - t0, 1)
json.dump(report, open(os.path.join(OUT, "w691_main.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("eye run done", report["eye"]["settings"], "settings;", report["eye"]["distinct_packets"], "distinct packets;",
      "min distinct", report["eye"]["min_distinct"], "min of per-setting max", report["eye"]["min_of_max_distinct"],
      "support-feasible", len(report["eye"]["support_feasible"]),
      "legal", {k: len(v) for k, v in report["eye"]["legal"].items()}, report["seconds"], "s")
