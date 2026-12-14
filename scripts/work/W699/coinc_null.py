"""POST HOC matched comparison: post-split aligned agreements at positions where the two states differ
(or the previous glyphs differ), eyes (from merge_check.json) vs plants under each of the 384 settings x 10."""
import sys, json, itertools, random, re
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import w699lib as L
rng = random.Random(6990)
EN = "ABCDEFGHIJKLMNOPQRSTUVWXYZ "; FI = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "


def prose(name, alpha):
    t = (L.ROOT / "data/reference_texts" / name).read_text(encoding="utf-8").upper()
    t = "".join(ch if ch in alpha and ch != " " else " " for ch in t)
    return re.sub(" +", " ", t).strip()


TEXTS = [(prose("kalevala_english_pg5186.txt", EN), EN), (prose("kalevala_finnish_pg7000.txt", FI), FI)]
wires = L.load()
PAIRS = list(itertools.combinations(range(9), 2))
splits = {}
for a, b in PAIRS:
    k = 1
    while wires[a][k] == wires[b][k]:
        k += 1
    splits[(a, b)] = k


def enc_states(xs, prev, B, s0, lmode, dmode, sign, zmode, fb, lists):
    s = s0; out = []; sts = []
    for x in xs:
        sts.append(s)
        u = L.G * s % L.P; d = L.dval(u, dmode)
        c = lists[prev][(x + sign * d) % 82]
        out.append(c)
        s = L.nxt(u, x + 1 if zmode == "x" else c + 1, fb)
        prev = c
    return out, sts


D, h = L.shuffle_states(82); D9, s9 = L.shuffle_states(9)
DECKS = {"D": (D, h), "D9": (D9, s9)}
MENU = list(itertools.product(("D", "D9"), ("stop", "S"), ("lin", "cyc"), ("R", "mod"), (1, -1), ("x", "c"),
                              ("add", "addG", "mul"), ("c1", "c3")))
eye = json.load(open(L.OUT / "merge_check.json"))["per_setting"]
allv = []; per = {}; above = 0; runs = []
for st in MENU:
    dname, start, lmode, dmode, sign, zmode, fb, frame = st
    B, stop = DECKS[dname]; s0 = stop if start == "stop" else L.S
    fs = 1 if frame == "c1" else 3
    lists = L.lists_for(B, lmode)
    vals = []
    for rep in range(10):
        text, alpha = TEXTS[rep % 2]
        tot = 0; lrun = 0
        for a, b in PAIRS:
            k = splits[(a, b)]
            la, lb = len(wires[a]) - fs, len(wires[b]) - fs
            off = rng.randrange(len(text) - 200)
            base = [alpha.index(ch) for ch in text[off:off + max(la, lb) + 1]]
            pa = base[:la]; pb = list(base[:lb])
            pb[k - fs] = (pb[k - fs] + 1 + rng.randrange(len(alpha) - 1)) % len(alpha)
            ca, sa = enc_states(pa, wires[a][fs - 1], B, s0, lmode, dmode, sign, zmode, fb, lists)
            cb, sb = enc_states(pb, wires[b][fs - 1], B, s0, lmode, dmode, sign, zmode, fb, lists)
            ga = wires[a][:fs] + ca; gb = wires[b][:fs] + cb
            kk = 1
            while ga[kk] == gb[kk]:
                kk += 1
            run = 0
            for j in range(kk + 1, min(len(ga), len(gb))):
                if j < fs:
                    continue
                if ga[j] == gb[j] and sa[j - fs] != sb[j - fs]:
                    tot += 1; run += 1; lrun = max(lrun, run)
                else:
                    run = 0
        vals.append(tot); runs.append(lrun)
    key = "/".join(map(str, st))
    per[key] = dict(eye=eye[key]["coincidental"], null=vals)
    above += eye[key]["coincidental"] > max(vals)
    allv += vals
res = dict(packets=len(allv), null_max=max(allv), null_mean=sum(allv) / len(allv),
           null_p999=sorted(allv)[int(.999 * len(allv))], eye_value=98,
           settings_where_eye_exceeds_all_10=above, null_diffstate_run_max=max(runs), null_diffstate_run_hist={str(v): runs.count(v) for v in sorted(set(runs))}, eye_longest_run=13, per_setting=per)
json.dump(res, open(L.OUT / "coinc_null.json", "w"), indent=0)
print({k: v for k, v in res.items() if k != "per_setting"})
