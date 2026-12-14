"""W773 POST HOC 2: regenerate the 32 seeded cells (identical packets) and add S5s, the stricter isomorph share.
Usage: python -I posthoc2.py <gen>"""
import json, os, random, sys
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def cell(arg):
    version, fam, lang, gen = arg
    import w773lib as L
    old = json.load(open(os.path.join(gen, f"cell_{version}_{fam}_{lang}.json")))["cols"]
    rng = random.Random(f"773/{version}/{fam}/{lang}")
    s5s, same = [], 0
    while len(s5s) < len(old["S5"]):
        texts, ks, fails = L.plaintext(rng, lang, version)
        try:
            rows, red = L.encode_packet(fam, rng, texts, lang)
        except L.Impossible:
            continue
        j = len(s5s)
        same += (L.s5(rows) == old["S5"][j] and L.s2(rows) == old["S2"][j])
        s5s.append(L.s5s(rows))
    return version, fam, lang, s5s, same


if __name__ == "__main__":
    gen = sys.argv[1]
    import w773lib as L
    assert [r for r in L.EYE_RC] == [json.load(open(os.path.join(L.SRC, "ATLAS.json")))["rows"][i]["repeat_constraints"] for i in range(18)]
    tasks = [(v, f, l, gen) for v in ("P", "N") for f in L.FAMILIES for l in ("EN", "FI")]
    res = {}
    with Pool(2) as pool:
        for v, f, l, s5s, same in pool.imap_unordered(cell, tasks):
            res[f"{v}/{f}/{l}"] = dict(s5s=s5s, replay_identical=same)
            print(v, f, l, "replayed identical", same, "S5s mean %.3f max %.3f share=1 %d" % (sum(s5s) / len(s5s), max(s5s), sum(x == 1 for x in s5s)), flush=True)
    json.dump(res, open(os.path.join(gen, "posthoc_s5s.json"), "w"))
    # joint p in version P with S5s in place of S5 (same rule, same code); eyes S5s = 1 by construction
    import analyze as A
    E = json.load(open(os.path.join(gen, "eyes.json")))["eyes"]
    assert L.s5s(L.EYES) == 1.0
    E = dict(E, S5=1.0)
    out = {}
    for f in L.FAMILIES:
        per = {}
        for l in ("EN", "FI"):
            cols = json.load(open(os.path.join(gen, f"cell_P_{f}_{l}.json")))["cols"]
            cols = dict(cols, S5=res[f"P/{f}/{l}"]["s5s"])
            R = A.Ref(cols, A.STATS["P"])
            vec = R.vector(E)
            jp, X2 = R.joint(vec)
            per[l] = dict(joint_p=jp, stat_p=dict(zip(R.names, R.pvals(vec))))
        out[f] = dict(p=max(per[l]["joint_p"] for l in per), per=per)
        print("P with S5s:", f, "p=%.3g" % out[f]["p"], {l: round(per[l]["stat_p"]["S5"], 3) for l in per})
    json.dump(out, open(os.path.join(gen, "posthoc_s5s_joint.json"), "w"), indent=1)
