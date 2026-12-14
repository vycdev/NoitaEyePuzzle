"""W699 Part B: post-split aligned re-agreement, eyes vs planted feedback encryptions (fixed before running)."""
import sys, json, itertools, random, re, time, math
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import w699lib as L

T0 = time.time()
OUT = L.OUT
rng = random.Random(699)
EN = "ABCDEFGHIJKLMNOPQRSTUVWXYZ "; FI = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "


def prose(name, alpha):
    t = (L.ROOT / "data/reference_texts" / name).read_text(encoding="utf-8").upper()
    t = "".join(ch if ch in alpha and ch != " " else " " for ch in t)
    return re.sub(" +", " ", t).strip()


TEXTS = [(prose("kalevala_english_pg5186.txt", EN), EN), (prose("kalevala_finnish_pg7000.txt", FI), FI)]
wires = L.load()
PAIRS = list(itertools.combinations(range(9), 2))


def stat(a, b):
    """first split k >= 1, aligned agreements after it, longest agreement run after it, positions counted"""
    k = 1
    while a[k] == b[k]:
        k += 1
    n = min(len(a), len(b))
    agree = 0; run = 0; best = 0
    for j in range(k + 1, n):
        if a[j] == b[j]:
            agree += 1; run += 1; best = max(best, run)
        else:
            run = 0
    return k, agree, best, n - k - 1


eye = [stat(wires[a], wires[b]) for a, b in PAIRS]
T_eye = sum(e[1] for e in eye); L_eye = max(e[2] for e in eye); N_eye = sum(e[3] for e in eye)
# shifted re-agreement (descriptive only): best run at offsets -3..3 after split
shift = {}
for (a, b), e in zip(PAIRS, eye):
    k = e[0]
    for off in range(-3, 4):
        run = best = 0
        for j in range(k + 1, len(wires[a])):
            jb = j + off
            if k < jb < len(wires[b]) and wires[a][j] == wires[b][jb]:
                run += 1; best = max(best, run)
            else:
                run = 0
        if best >= 3:
            shift.setdefault("%s/%s" % (L.PANELS[a], L.PANELS[b]), {})[off] = best

D, h = L.shuffle_states(82); D9, s9 = L.shuffle_states(9)
DECKS = {"D": (D, h), "D9": (D9, s9)}
MENU = list(itertools.product(("D", "D9"), ("stop", "S"), ("lin", "cyc"), ("R", "mod"), (1, -1), ("x", "c"),
                              ("add", "addG", "mul"), ("c1", "c3")))
nullT = []; nullL = []; per_setting = {}
for st in MENU:
    dname, start, lmode, dmode, sign, zmode, fb, frame = st
    B, stop = DECKS[dname]; s0 = stop if start == "stop" else L.S
    fs = 1 if frame == "c1" else 3
    lists = L.lists_for(B, lmode)
    for rep in range(10):
        text, alpha = TEXTS[rep % 2]
        Tn = 0; Ln = 0
        for (a, b), e in zip(PAIRS, eye):
            k = e[0]
            la, lb = len(wires[a]) - fs, len(wires[b]) - fs
            ks = k - fs  # events shared before the change
            off = rng.randrange(len(text) - 200)
            base = [alpha.index(ch) for ch in text[off:off + max(la, lb) + 1]]
            pa = base[:la]
            pb = list(base[:lb])
            pb[ks] = (pb[ks] + 1 + rng.randrange(len(alpha) - 1)) % len(alpha)
            ga = wires[a][:fs] + L.encode(pa, wires[a][fs - 1], B, s0, lmode, dmode, sign, zmode, fb, lists)[0]
            gb = wires[b][:fs] + L.encode(pb, wires[b][fs - 1], B, s0, lmode, dmode, sign, zmode, fb, lists)[0]
            _, ag, run, _ = stat(ga, gb)
            Tn += ag; Ln = max(Ln, run)
        nullT.append(Tn); nullL.append(Ln)
    per_setting["/".join(map(str, st))] = (max(nullT[-10:]), max(nullL[-10:]), nullT[-10:], nullL[-10:])


def binom_tail(n, k, p):
    from fractions import Fraction
    q = Fraction(1, 82)
    t = sum(math.comb(n, i) * q ** i * (1 - q) ** (n - i) for i in range(k, n + 1))
    return float(t) if t > Fraction(1, 10 ** 300) else "%.3e (via log10)" % 10 ** 0 if False else ("10^%.1f" % (math.log10(t.numerator) - math.log10(t.denominator)))


tail = binom_tail(N_eye, T_eye, 1 / 82)
nullT_sorted = sorted(nullT)
res = dict(eye_T=T_eye, eye_Lmax=L_eye, eye_positions=N_eye, eye_rate=T_eye / N_eye,
           eye_pairs={"%s/%s" % (L.PANELS[a], L.PANELS[b]): dict(split=e[0], agree=e[1], longest=e[2], positions=e[3])
                      for (a, b), e in zip(PAIRS, eye)},
           shifted_runs_ge3=shift,
           null_packets=len(nullT), null_T_max=max(nullT), null_T_mean=sum(nullT) / len(nullT),
           null_T_p999=nullT_sorted[int(0.999 * len(nullT))], null_Lmax_max=max(nullL),
           null_Lmax_hist={str(v): nullL.count(v) for v in sorted(set(nullL))},
           binomial_upper_tail=tail, binomial_expected=N_eye / 82,
           rule_excluded=(T_eye > max(nullT) and L_eye > max(nullL) and (isinstance(tail, str) or tail < 1e-6)),
           seconds=round(time.time() - T0, 1))
# POST HOC (added after seeing the fixed-rule result): split the null by W679 opening class
cls = {}
for key, (mt, ml, ts, ls) in per_setting.items():
    f = key.split("/")
    c = "cyc_c1_W679_fail" if (f[2] == "cyc" and f[7] == "c1") else "W679_pass"
    c2 = c + "_z" + f[5]
    for cc in (c, c2):
        d = cls.setdefault(cc, dict(packets=0, T=[], L=[]))
        d["packets"] += len(ts); d["T"] += ts; d["L"] += ls
res["post_hoc_null_by_class"] = {c: dict(packets=d["packets"], T_max=max(d["T"]), T_mean=sum(d["T"]) / len(d["T"]),
                                         T_p999=sorted(d["T"])[int(.999 * len(d["T"]))], L_max=max(d["L"]),
                                         L_hist={str(v): d["L"].count(v) for v in sorted(set(d["L"]))})
                                  for c, d in cls.items()}
json.dump(res, open(OUT / "resync.json", "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k not in ("eye_pairs",)}, indent=1))
