"""W773 POST HOC 3: S5s for the post-hoc near-class activity cells (version P), same seeds as posthoc.py."""
import json, os, random, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from posthoc import nc_key, PACTS


def cell(arg):
    pact, lang, gen = arg
    import w773lib as L
    name = "NC%d" % round(pact * 100)
    old = json.load(open(os.path.join(gen, f"post_P_{name}_{lang}.json")))["cols"]
    rng = random.Random(f"773post/P/{pact}/{lang}")
    K = len(L.TEXT[lang][1])
    s5s, same = [], 0
    while len(s5s) < len(old["S5"]):
        texts, ks, _ = L.plaintext(rng, lang, "P")
        key = nc_key(K, rng, pact)
        rows = [[-1] + L.W7.encode("NC50", key, tx, list(L.D), L.D, None)[0] for tx in texts]
        j = len(s5s)
        same += L.s2(rows) == old["S2"][j]
        s5s.append(L.s5s(rows))
    return name, lang, s5s, same


if __name__ == "__main__":
    gen = sys.argv[1]
    import analyze as A
    E = dict(json.load(open(os.path.join(gen, "eyes.json")))["eyes"], S5=1.0)
    out = {}
    with Pool(2) as pool:
        res = pool.map(cell, [(p, l, gen) for p in PACTS for l in ("EN", "FI")])
    for name, lang, s5s, same in res:
        cols = json.load(open(os.path.join(gen, f"post_P_{name}_{lang}.json")))["cols"]
        R = A.Ref(dict(cols, S5=s5s), A.STATS["P"])
        jp, X2 = R.joint(R.vector(E))
        out[f"{name}/{lang}"] = dict(joint_p=jp, replay_identical=same, s5s_mean=sum(s5s) / len(s5s),
                                     s5s_share1=sum(x == 1 for x in s5s) / len(s5s),
                                     stat_p=dict(zip(R.names, R.pvals(R.vector(E)))))
        print(name, lang, "replayed", same, "joint p %.3g" % jp, "S5s=1 share %.3f" % out[f"{name}/{lang}"]["s5s_share1"],
              {k: round(v, 3) for k, v in out[f"{name}/{lang}"]["stat_p"].items()})
    json.dump(out, open(os.path.join(gen, "posthoc_nc_s5s.json"), "w"), indent=1)
