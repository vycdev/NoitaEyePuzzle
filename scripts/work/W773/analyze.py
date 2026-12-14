"""W773 analysis. Usage:
  python -I analyze.py pre  <gen> <out.json>          # power check (confusion matrix), N3 shares; no eye statistic
  python -I analyze.py eye  <gen> <eyes.json> <out.json>   # eye joint p's and the fixed decision
"""
import bisect
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from w773lib import FAMILIES, CLASSES, chi2_sf  # noqa: E402

LANGS = ("EN", "FI")
STATS = {"P": ["S1", "S2", "S3", "S4", "S5", "S6"], "N": ["S1", "S2", "S3", "S4", "S6"]}


def load(gen):
    data = {}
    for v in ("P", "N"):
        for f in FAMILIES:
            for l in LANGS:
                d = json.load(open(os.path.join(gen, f"cell_{v}_{f}_{l}.json")))
                data[(v, f, l)] = d
    return data


class Ref:
    """family A's plant reference in one (version, language)."""

    def __init__(self, cols, names):
        self.names = names
        X = cols["X"]
        self.n = len(X)
        self.Xs = [sorted(x[f] for x in X if x[f] != -1) for f in range(4)]
        self.sorted = {}
        vecs = self.vectors(cols)
        for i, s in enumerate(names):
            self.sorted[s] = sorted(v[i] for v in vecs)
        self.vecs = vecs
        # Brown calibration on leave-one-out p's of own plants
        X2 = [self.x2(v, loo=True) for v in vecs]
        m = sum(X2) / len(X2)
        var = sum((x - m) ** 2 for x in X2) / (len(X2) - 1)
        self.m, self.var = m, var
        self.X2own = sorted(X2)
        if var > 0 and m > 0:
            self.c = var / (2 * m)
            self.df = 2 * m * m / var
        else:
            self.c = self.df = None

    def F(self, f, x):
        if x == -1:
            return 1.0
        return bisect.bisect_right(self.Xs[f], x) / self.n

    def S1(self, X):
        t = 1.0
        for f in range(4):
            t *= self.F(f, X[f])
        return t

    def vector(self, st):
        out = []
        for s in self.names:
            out.append(self.S1(st["X"]) if s == "S1" else st[s])
        return out

    def vectors(self, cols):
        n = len(cols["X"])
        return [self.vector({k: cols[k][j] for k in ("X", "S2", "S3", "S4", "S5", "S6")}) for j in range(n)]

    def pvals(self, vec, loo=False):
        ps = []
        n = self.n
        for i, s in enumerate(self.names):
            arr = self.sorted[s]
            le = bisect.bisect_right(arr, vec[i])
            ge = n - bisect.bisect_left(arr, vec[i])
            if loo:  # the value itself is one of the n plants
                plo, phi = le / n, ge / n
            else:
                plo, phi = (le + 1) / (n + 1), (ge + 1) / (n + 1)
            ps.append(min(1.0, 2 * min(plo, phi)))
        return ps

    def x2(self, vec, loo=False):
        return -2 * sum(math.log(p) for p in self.pvals(vec, loo))

    def joint(self, vec):
        X2 = self.x2(vec)
        if self.c is None:
            return (1.0 if X2 <= self.m + 1e-12 else 0.0), X2
        return chi2_sf(X2 / self.c, self.df), X2

    def emp(self, X2):
        return (1 + len(self.X2own) - bisect.bisect_left(self.X2own, X2)) / (len(self.X2own) + 1)


def build_refs(data):
    refs = {}
    for v in ("P", "N"):
        for f in FAMILIES:
            for l in LANGS:
                refs[(v, f, l)] = Ref(data[(v, f, l)]["cols"], STATS[v])
    return refs


def pre(gen, out):
    data = load(gen)
    refs = build_refs(data)
    res = {"cells": {}, "confusion": {}, "power": {}}
    for (v, f, l), d in data.items():
        cols = d["cols"]
        R = refs[(v, f, l)]
        summ = {}
        for i, s in enumerate(R.names):
            arr = R.sorted[s]
            n = len(arr)
            summ[s] = dict(q025=arr[int(0.025 * n)], median=arr[n // 2], q975=arr[int(0.975 * n) - 1],
                           mean=sum(arr) / n)
        Xc = [[x[fk] for x in cols["X"]] for fk in range(4)]
        summ["X_share_censored"] = [sum(1 for x in xs if x == -1) / len(xs) for xs in Xc]
        summ["X_share_le_eyeL"] = [sum(1 for x in xs if x != -1 and x <= L) / len(xs) for xs, L in zip(Xc, (4, 4, 4, 1))]
        summ["literal_copies_mean"] = sum(cols["lit"]) / len(cols["lit"])
        summ["brown"] = dict(mean=R.m, var=R.var, c=R.c, df=R.df)
        summ["impossible"], summ["key_redraws"], summ["seconds"] = d["impossible"], d["key_redraws"], d["seconds"]
        res["cells"][f"{v}/{f}/{l}"] = summ
    # confusion: share of B's plants with joint p < .001 under A's rule
    for v in ("P", "N"):
        for l in LANGS:
            M = {}
            for A in FAMILIES:
                RA = refs[(v, A, l)]
                row = {}
                for B in FAMILIES:
                    cols = data[(v, B, l)]["cols"]
                    n = len(cols["X"])
                    k = 0
                    for j in range(n):
                        st = {kk: cols[kk][j] for kk in ("X", "S2", "S3", "S4", "S5", "S6")}
                        vec = RA.vector(st)
                        if A == B:
                            X2 = RA.x2(vec, loo=True)
                            p = chi2_sf(X2 / RA.c, RA.df) if RA.c else 1.0
                        else:
                            p, _ = RA.joint(vec)
                        k += p < 0.001
                    row[B] = k / n
                M[A] = row
            res["confusion"][f"{v}/{l}"] = M
        ok = True
        why = []
        for l in LANGS:
            M = res["confusion"][f"{v}/{l}"]
            for A in FAMILIES:
                if M[A][A] > 0.01:
                    ok = False
                    why.append(f"{A} {l} own exclusion {M[A][A]:.3f}")
                if max(M[A][B] for B in FAMILIES if B != A) < 0.5:
                    ok = False
                    why.append(f"{A} {l} excludes no other family at >= 50%")
        res["power"][v] = dict(passes=ok, failures=why)
    # N3 shares (null packets built from the eyes' equality tree; no eye statistic is compared here)
    n3 = json.load(open(os.path.join(gen, "n3.json")))["n3"]
    res["n3"] = {}
    for v in ("P", "N"):
        for f in FAMILIES:
            ps = []
            for st in n3:
                ps.append(max(refs[(v, f, l)].joint(refs[(v, f, l)].vector(st))[0] for l in LANGS))
            res["n3"][f"{v}/{f}"] = dict(admit=sum(p >= 0.001 for p in ps) / len(ps),
                                         compatible=sum(p >= 0.05 for p in ps) / len(ps))
    json.dump(res, open(out, "w"), indent=1)
    for v in ("P", "N"):
        print("version", v, "power", res["power"][v])
        for l in LANGS:
            print(" confusion", l)
            M = res["confusion"][f"{v}/{l}"]
            print("   A\\B " + " ".join(f"{B:>6}" for B in FAMILIES))
            for A in FAMILIES:
                print(f"  {A:>5} " + " ".join(f"{M[A][B]:6.3f}" for B in FAMILIES))
        print(" N3", {f: res["n3"][f"{v}/{f}"] for f in FAMILIES})


def eye(gen, eyes_path, out):
    data = load(gen)
    refs = build_refs(data)
    E = json.load(open(eyes_path))["eyes"]
    res = {"eye_raw": E, "versions": {}}
    for v in ("P", "N"):
        fam = {}
        for f in FAMILIES:
            per = {}
            for l in LANGS:
                R = refs[(v, f, l)]
                vec = R.vector(E)
                p, X2 = R.joint(vec)
                per[l] = dict(vector=vec, stat_p=dict(zip(R.names, R.pvals(vec))), X2=X2, joint_p=p,
                              empirical_p=R.emp(X2))
            pf = max(per[l]["joint_p"] for l in LANGS)
            status = "excluded" if pf < 0.001 else "compatible" if pf >= 0.05 else "poorly supported"
            fam[f] = dict(per_lang=per, p=pf, status=status)
        classes = {}
        for cname, members in CLASSES.items():
            classes[cname] = dict(compatible=any(fam[m]["status"] == "compatible" for m in members),
                                  excluded=all(fam[m]["status"] == "excluded" for m in members))
        comp = [c for c in classes if classes[c]["compatible"]]
        if len(comp) == 1 and all(classes[c]["excluded"] for c in classes if c != comp[0]):
            verdict = "LEAD:" + comp[0]
        elif all(fam[m]["status"] == "excluded" for ms in CLASSES.values() for m in ms):
            verdict = "NOTHING"
        else:
            verdict = "UNCLEAR"
        res["versions"][v] = dict(families=fam, classes=classes, verdict_raw=verdict,
                                  d0_excluded=fam["d0"]["status"] == "excluded")
        print("version", v, "raw verdict", verdict, "d0 excluded", fam["d0"]["status"] == "excluded")
        for f in FAMILIES:
            pl = fam[f]["per_lang"]
            print(f"  {f:>5} p={fam[f]['p']:.3g} {fam[f]['status']:>16}  " +
                  "  ".join(f"{l}: X2={pl[l]['X2']:.1f} emp={pl[l]['empirical_p']:.4f} " +
                            " ".join(f"{s}={pl[l]['stat_p'][s]:.3f}" for s in STATS[v]) for l in LANGS))
    json.dump(res, open(out, "w"), indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "pre":
        pre(sys.argv[2], sys.argv[3])
    else:
        eye(sys.argv[2], sys.argv[3], sys.argv[4])
