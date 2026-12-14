"""W773F analysis. Usage:
  python -I analyze.py pre <gen> <out.json>                 # power check, plant bands; no eye statistic
  python -I analyze.py eye <gen> <eyes.json> <out.json>     # per-statistic rule, decisions, D vs R arms
"""
import bisect, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
VARS = ["NC50pre", "NC50post", "NC75pre", "NC75post", "NC100pre", "NC100post", "d0"]
MEMBERS = VARS[:-1]
LANGS = ("EN", "FI")
STATS = {"P": ["S1", "S2", "S3", "S4", "S5s", "S6", "M18"], "N": ["S1", "S2", "S3", "S4", "S6", "M18"]}


class Ref:
    def __init__(self, cols, names):
        self.names, self.n = names, len(cols["X"])
        self.Xs = [sorted(x[f] for x in cols["X"] if x[f] != -1) for f in range(4)]
        self.vecs = [self.vector({k: cols[k][j] for k in cols}) for j in range(self.n)]
        self.sorted = {s: sorted(v[i] for v in self.vecs) for i, s in enumerate(names)}
        self.loo = sorted(min(self.pvals(v, True)) for v in self.vecs)

    def S1(self, X):
        t = 1.0
        for f in range(4):
            if X[f] != -1:
                t *= bisect.bisect_right(self.Xs[f], X[f]) / self.n
        return t

    def vector(self, st):
        return [self.S1(st["X"]) if s == "S1" else st[s] for s in self.names]

    def pvals(self, vec, loo=False):
        ps, n = [], self.n
        for i, s in enumerate(self.names):
            arr = self.sorted[s]
            le = bisect.bisect_right(arr, vec[i])
            ge = n - bisect.bisect_left(arr, vec[i])
            plo, phi = (le / n, ge / n) if loo else ((le + 1) / (n + 1), (ge + 1) / (n + 1))
            ps.append(min(1.0, 2 * min(plo, phi)))
        return ps

    def cell_p(self, st):
        ps = self.pvals(self.vector(st))
        m = min(ps)
        P = (1 + bisect.bisect_right(self.loo, m + 1e-15)) / (self.n + 1)
        return P, m, dict(zip(self.names, ps))


def load(gen, arm):
    d = {}
    for v in ("P", "N"):
        for l in LANGS:
            c = json.load(open(os.path.join(gen, f"cells_{arm}_{v}_{l}.json")))
            for var in VARS:
                d[(v, var, l)] = c[var]
    return d


def plants(cols):
    n = len(cols["X"])
    return [{k: cols[k][j] for k in cols} for j in range(n)]


def verdict(Ps):
    if all(p < 0.001 for p in Ps):
        return "excluded"
    if any(p >= 0.05 for p in Ps):
        return "compatible"
    return "poorly supported"


def pre(gen, out):
    data = load(gen, "D")
    res = {"bands": {}, "power": {}}
    refs = {k: Ref(c, STATS[k[0]]) for k, c in data.items()}
    for (v, var, l), c in data.items():
        b = {}
        for s in ("S2", "S3", "S4", "S5s", "S6", "M18"):
            a = sorted(c[s]); n = len(a)
            b[s] = [a[int(.025 * n)], a[n // 2], a[int(.975 * n) - 1]]
        b["X_le_L"] = [sum(1 for x in c["X"] if x[f] != -1 and x[f] <= L) / len(c["X"]) for f, L in enumerate((4, 4, 4, 1))]
        res["bands"][f"{v}/{var}/{l}"] = b
    ok, why = True, []
    for v in ("P", "N"):
        for l in LANGS:
            d0 = plants(data[(v, "d0", l)])
            row = {}
            for m in MEMBERS:
                R = refs[(v, m, l)]
                a = sum(R.cell_p(st)[0] < 0.001 for st in d0) / len(d0)
                Rd = refs[(v, "d0", l)]
                pm = plants(data[(v, m, l)])
                b = sum(Rd.cell_p(st)[0] < 0.001 for st in pm) / len(pm)
                row[m] = dict(member_rule_excludes_d0=a, d0_rule_excludes_member=b)
                if a < 0.5:
                    ok = False; why.append(f"{v}/{l} {m} rule excludes only {a:.3f} of d0")
            if max(r["d0_rule_excludes_member"] for r in row.values()) < 0.5:
                ok = False; why.append(f"{v}/{l} d0 rule excludes < 50% of every member")
            res["power"][f"{v}/{l}"] = row
    res["power_passes"], res["power_failures"] = ok, why
    json.dump(res, open(out, "w"), indent=1)
    print(json.dumps(res["power"], indent=0)[:3000]); print("power passes", ok, why)
    for k, b in res["bands"].items():
        print(k, b)


def ks(a, b):
    a, b = sorted(a), sorted(b)
    na, nb = len(a), len(b)
    vals = sorted(set(a) | set(b))
    D = max(abs(bisect.bisect_right(a, x) / na - bisect.bisect_right(b, x) / nb) for x in vals)
    ne = na * nb / (na + nb)
    lam = (math.sqrt(ne) + 0.12 + 0.11 / math.sqrt(ne)) * D
    if lam < 1e-9:      # D = 0: identical empirical distributions (bug fix: the series gives 0 at lam = 0)
        return D, 1.0
    p = 0.0
    for j in range(1, 101):
        p += 2 * (-1) ** (j - 1) * math.exp(-2 * j * j * lam * lam)
    return D, min(1.0, max(0.0, p))


def eye(gen, eyesf, out):
    E = json.load(open(eyesf))["eyes"]
    res = {"cells": {}, "members": {}, "ks": {}}
    arms = {a: load(gen, a) for a in ("D", "R")}
    for arm, data in arms.items():
        for (v, var, l), c in data.items():
            R = Ref(c, STATS[v])
            P, m, ps = R.cell_p(E)
            res["cells"][f"{arm}/{v}/{var}/{l}"] = dict(P=P, min_p=m, bonferroni=min(1.0, len(ps) * m), stat_p=ps,
                                                       decisive=min(ps, key=ps.get))
        for v in ("P", "N"):
            for var in VARS:
                Ps = [res["cells"][f"{arm}/{v}/{var}/{l}"]["P"] for l in LANGS]
                res["members"][f"{arm}/{v}/{var}"] = dict(P=dict(zip(LANGS, Ps)), verdict=verdict(Ps))
    # KS between arms (S1 with the D arm's F-hat for both)
    tests = []
    for (v, var, l), cD in arms["D"].items():
        cR = arms["R"][(v, var, l)]
        RD = Ref(cD, STATS[v])
        bv = [RD.vector({k: cR[k][j] for k in cR}) for j in range(len(cR["X"]))]
        for i, s in enumerate(STATS[v]):
            a = [x[i] for x in RD.vecs]
            b = [x[i] for x in bv]
            Dks, p = ks(a, b)
            tests.append((p, f"{v}/{var}/{l}/{s}", Dks))
    tests.sort()
    k = len(tests)
    holm_reject = []
    for i, (p, name, Dks) in enumerate(tests):
        if p * (k - i) < 0.01:
            holm_reject.append(name)
        else:
            break
    res["ks"] = dict(n_tests=k, holm_rejections=holm_reject, smallest=[(n, round(p, 5), round(d, 4)) for p, n, d in tests[:8]])
    same = all(res["members"][f"D/{v}/{var}"]["verdict"] == res["members"][f"R/{v}/{var}"]["verdict"]
               for v in ("P", "N") for var in VARS)
    res["arms_same_verdicts"] = same
    dec = {}
    for v in ("P", "N"):
        ctrl = res["members"][f"D/{v}/d0"]["verdict"] == "excluded"
        allx = all(res["members"][f"D/{v}/{m}"]["verdict"] == "excluded" for m in MEMBERS)
        surv = [m for m in MEMBERS if res["members"][f"D/{v}/{m}"]["verdict"] != "excluded"]
        dec[v] = dict(control_excluded=ctrl, verdict=("NOTHING" if (ctrl and allx) else "UNCLEAR"), survivors=surv)
    res["decision"] = dec
    json.dump(res, open(out, "w"), indent=1)
    for kk, r in res["members"].items():
        print(kk, r["verdict"], {l: "%.2g" % p for l, p in r["P"].items()})
    for kk, r in res["cells"].items():
        if kk.startswith("D/"):
            print(kk, "P=%.2g m=%.2g" % (r["P"], r["min_p"]), r["decisive"], {s: round(p, 4) for s, p in r["stat_p"].items()})
    print("KS", res["ks"]); print("arms same verdicts", same); print("decision", dec)


if __name__ == "__main__":
    if sys.argv[1] == "pre":
        pre(sys.argv[2], sys.argv[3])
    else:
        eye(sys.argv[2], sys.argv[3], sys.argv[4])
