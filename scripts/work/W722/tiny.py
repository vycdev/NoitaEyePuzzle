"""Exhaustive tiny-deck controls: forward image of the exact family vs exact physical search vs C++ relaxed search."""
import itertools, random, subprocess, sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from phys import Exact, encrypt, bank_ok

def forward_image(n, deck, d, h, A, lens):
    imgs = []
    banks = []
    for B in itertools.combinations(range(n), A):
        if h not in B: continue
        Bs = frozenset(B)
        if not bank_ok(n, d, h, Bs, A): continue
        banks.append(Bs)
    total = set()
    for Bs in banks:
        per = []
        for L in lens:
            img = set()
            for slots in itertools.product(sorted(Bs), repeat=L):
                k = sum(1 for r in slots if r == h)
                for parts in itertools.product(range(n), repeat=k):
                    img.add(tuple(encrypt(n, deck, d, h, slots, parts)))
            per.append(img)
        for combo in itertools.product(*per):
            total.add(combo)
    return total

def main(n, lens, seed, sample=None):
    rng = random.Random(seed)
    deck = list(range(n)); rng.shuffle(deck)
    allc = list(itertools.product(*[list(itertools.product(range(n), repeat=L)) for L in lens]))
    if sample: allc = rng.sample(allc, sample)
    queries = []; exact_res = []; img_res = []
    for d in range(1, n):
        for h in range(n):
            for A in (1, 2, 3):
                img = forward_image(n, deck, d, h, A, lens)
                for cp in allc + [x for x in img if x not in set(allc)][:50]:
                    e = Exact(n, deck, d, h, A, [list(p) for p in cp]).run()
                    exact_res.append(e); img_res.append(cp in img)
                    queries.append((d, h, A, cp))
    # C++ relaxed: one panels block per query
    lines = ["deck " + " ".join(map(str, deck))]
    for d, h, A, cp in queries:
        lines.append("panels %d %d " % (n, len(cp)) + " ".join("%d %s" % (len(p), " ".join(map(str, p))) for p in cp))
        lines.append("q %d %d %d 1 %d %s" % (d, h, A, len(cp), " ".join("%d 999" % i for i in range(len(cp)))))
    open("tiny_q.txt", "w").write("\n".join(lines) + "\n")
    open("tiny_p.txt", "w").write("%d 0\n" % n)
    out = subprocess.run(["./lazy.exe", "tiny_p.txt", "tiny_q.txt", "1000000"], capture_output=True, text=True).stdout.splitlines()
    assert len(out) == len(queries), (len(out), len(queries))
    rel = [json.loads(l)["res"][0]["v"] for l in out]
    stats = dict(n=n, lens=lens, decisions=len(queries), in_image=sum(img_res),
                 exact_mismatch=sum(1 for e, i in zip(exact_res, img_res) if (e == "PASS") != i),
                 exact_caps=exact_res.count("CAP"),
                 relaxed_false_fail=sum(1 for r, i in zip(rel, img_res) if i and r != "PASS"),
                 relaxed_extra_pass=sum(1 for r, i in zip(rel, img_res) if (not i) and r == "PASS"),
                 relaxed_caps=rel.count("CAP"))
    print(json.dumps(stats)); return stats

if __name__ == "__main__":
    res = [main(5, (2, 2), 722), main(5, (3, 1), 7221), main(7, (3, 2), 7222, sample=60)]
    json.dump(res, open("tiny_controls.json", "w"), indent=1)
