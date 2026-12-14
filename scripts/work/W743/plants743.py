"""W743 full-size plants: bilingual Kalevala text, nine panels of the eye lengths, random scattered pools in B order
under each profile, pause law, c1/c3 frames. Checks (1) the planted partition re-encrypts, (2) a guided DFS that follows
only the planted decisions reaches a leaf that counts the planted partition (no wrongful pruning), (3) the free DFS
(capped) result. Usage: python plants743.py [which] [cap]"""
import json
import random
import sys
import time
import unicodedata
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w743lib import Search, Profile, decks, load_eyes, events, encode_pause, edge  # noqa: E402
import w711lib  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "W709"))
import w709lib as w9  # noqa: E402

import os
CONTIG = os.environ.get("W743_CONTIG") == "1"
EN = "ABCDEFGHIJKLMNOPQRSTUVWXYZ "
FI = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "


def text(lang):
    name = "kal_en.txt" if lang == "EN" else "kal_fi.txt"
    raw = open(w711lib.src(name), encoding="utf-8").read()
    raw = unicodedata.normalize("NFC", raw).upper()
    alpha = EN if lang == "EN" else FI
    out, sp = [], True
    for ch in raw:
        if ch in alpha and ch != " ":
            out.append(ch)
            sp = False
        elif not sp:
            out.append(" ")
            sp = True
    return "".join(out).strip()


def profile_sizes(name, rng):
    if name == "P23-30":
        return [3] * 23 + [2] * 7, FI, "FI"
    if name == "P23-37":
        return [3] * 9 + [2] * 28, EN + "0123456789", "EN"
    if name == "PG-EN27":
        book = w9.allocation(0, 83, "group")
        from collections import Counter
        return sorted(Counter(book).values(), reverse=True), EN, "EN"
    if name == "PG-FI30":
        book = w9.allocation(1, 83, "group")
        from collections import Counter
        return sorted(Counter(book).values(), reverse=True), FI, "FI"
    if name.startswith("PU-"):
        A = int(name[3:])
        alpha = {27: EN, 30: FI, 37: EN + "0123456789"}[A]
        lang = "FI" if A == 30 else "EN"
        while True:
            ns = rng.randint(3, min(12, A - 5))
            sizes = [1] * ns
            rest = 83 - ns
            k = A - ns
            # random composition of rest into k parts >= 2 with some pairs
            cuts = sorted(rng.sample(range(1, rest - k + 1), k - 1)) if k > 1 else []
            parts = [b - a for a, b in zip([0] + cuts, cuts + [rest - k])]
            parts = [p + 1 for p in parts]
            if all(p >= 2 for p in parts) and sum(1 for p in parts if p == 2) >= 2:
                return sorted(sizes + parts, reverse=True), alpha, lang
    raise ValueError(name)


def make_plant(name, deck, frame, rng, txt_cache):
    sizes, alpha, lang = profile_sizes(name, rng)
    B, s0 = decks()[deck]
    rows = load_eyes()
    lens = [len(r) - 1 - (2 if frame == "c3" else 0) for r in rows]
    T = txt_cache[lang]
    from collections import Counter
    for attempt in range(200):
        panels = []
        for L in lens:
            o = rng.randrange(len(T) - L - 1)
            panels.append(T[o:o + L])
        freq = Counter("".join(panels))
        doubled = {a for p in panels for a, b in zip(p, p[1:]) if a == b}
        letters = sorted(alpha, key=lambda c: (-freq.get(c, 0), rng.random()))
        sz = sorted(sizes, reverse=True)
        # singletons must go to letters never doubled; give them the rarest non-doubled letters
        assign = {}
        singles = [s for s in sz if s == 1]
        big = [s for s in sz if s > 1]
        cand_single = [c for c in reversed(letters) if c not in doubled]
        if len(cand_single) < len(singles):
            continue
        # make singletons visible (used non-doubled letters) and give doubled letters two-card pools (pausing pairs)
        used_nd = [c for c in cand_single if freq.get(c, 0) > 0 and c != " "]
        rng.shuffle(used_nd)
        single_letters = (used_nd + [c for c in cand_single if c not in used_nd])[:len(singles)]
        for c in single_letters:
            assign[c] = 1
        npairs = sum(1 for s in big if s == 2)
        dl = [c for c in letters if c in doubled and c not in assign]
        rng.shuffle(dl)
        for c in dl[:max(0, min(npairs, len(dl)) - 1)]:
            assign[c] = 2
        big2 = list(big)
        for c in assign:
            if assign[c] == 2:
                big2.remove(2)
        rest_letters = [c for c in letters if c not in assign]
        for c, s in zip(rest_letters, big2):
            assign[c] = s
        slots = list(range(83))
        if not CONTIG:
            rng.shuffle(slots)
        else:
            rng.shuffle(letters)  # W711-style interval plants: runs of neighbouring slots in random letter order
        pools, i = {}, 0
        for c in letters:
            pools[c] = sorted(slots[i:i + assign[c]])
            i += assign[c]
        assert i == 83
        c0 = [r[0] for r in rows]
        enc = encode_pause(B, pools, panels, s0, frame, c0)
        if enc is None:
            continue
        if any(a == b for r in enc for a, b in zip(r[1:], r[2:])):
            continue
        return {"rows": enc, "pools": pools, "panels": panels, "sizes": sizes, "alpha": alpha, "B": B, "s0": s0}
    raise RuntimeError("no plant")


class Guided(Search):
    """Follow only branches consistent with the planted partition."""

    def set_oracle(self, pools):
        self.owner = {}
        for c, p in pools.items():
            for z in p:
                self.owner[z] = p

    def dfs(self, st):
        self.nodes += 1
        bl = st["blocked"]
        if not bl:
            self.leaf(st)
            return
        D = self.trie.D
        node, k = min(bl, key=lambda nk: (D[nk[0]], nk[0]))
        x, y = self.trie.X[node], self.trie.Y[node]
        if st["sing"][x] == -1:
            br = ("S", x) if len(self.owner[x]) == 1 else ("N", x)
        else:
            br = ("P", x, y) if sorted(self.owner[x]) == sorted([x, y]) else ("F", x, y)
        s2 = self.copy(st)
        if not self.decide(s2, br):
            self.fail = ("decide", br)
            return
        work = s2["blocked"]
        s2["blocked"] = []
        if not self.process(s2, work):
            self.fail = ("process", br)
            return
        if not self.propagate(s2):
            self.fail = ("propagate", br)
            return
        self.dfs(s2)


    def leaf(self, st):
        """Check the planted partition directly at the guided leaf: planted S and pairs equal the decisions,
        every planted pool of the remaining cards survives W737's B-order card fixpoint and exact replay."""
        from w737lib import Setting
        sing, partner, hist = st["sing"], st["partner"], st["hist"]
        N = self.N
        S = {x for x in range(N) if sing[x] == 1}
        pS = {p[0] for p in self.owner.values() if len(p) == 1}
        pairs = {tuple(sorted((x, partner[x]))) for x in range(N) if partner[x] >= 0}
        U = [x for x in range(N) if sing[x] == 0 and partner[x] == -1]
        free = [x for x in range(N) if sing[x] == -1]
        res = {"S_ok": S <= pS and not (pS - S - set(free)), "pairs": len(pairs)}
        sett = Setting.__new__(Setting)
        sett.N, sett.mmax = N, self.pf.mmax
        vis = [[] for _ in range(N)]
        for x in U:
            vis[x] = sorted(set((k, y) for (y, k) in hist[x]))
        sett.vis, sett.T, sett.st = vis, len(self.st), self.st
        sett.Rt = {m: self.RT[m] for m in range(1, self.pf.mmax + 1)}
        domB = sett.card_level("B", sizes=list(self.pf.allowed), local_only=True)
        keep = set(U) | set(free)
        for m in domB:
            for x in list(domB[m]):
                if x not in keep:
                    del domB[m][x]
        sett._fixpoint(domB, "B")
        upools = {tuple(p) for p in self.owner.values() if p[0] in keep and len(p) >= 2}
        ok_dom = all(p[r] in domB.get(len(p), {}) and r in domB[len(p)][p[r]] for p in upools for r in range(len(p)))
        ok_replay = all(sett.pool_ok(list(p)) for p in upools)
        no_adj2 = all(not (len(p) == 2 and self.adj & edge(p[0], p[1])) for p in upools)
        res.update({"U": len(U), "upools": len(upools), "dom_ok": ok_dom, "replay_ok": ok_replay, "noadj2": no_adj2,
                    "count_ok": len(S) + len(pairs) + len(upools) + len([x for x in free if len(self.owner[x]) == 1])
                    == self.pf.A})
        self.leafres = res
        self.total = int(all(v for k, v in res.items() if k.endswith("_ok") or k == "noadj2"))


def profile_obj(name, sizes):
    from collections import Counter
    if name.startswith("PU-"):
        return Profile(int(name[3:]))
    return Profile(len(sizes), dict(Counter(sizes)))


def main():
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    cap = int(sys.argv[2]) if len(sys.argv) > 2 else 200_000
    seed = int(sys.argv[3]) if len(sys.argv) > 3 else 743
    rng = random.Random(seed)
    txt = {"EN": text("EN"), "FI": text("FI")}
    names = ["P23-30", "P23-37", "PG-EN27", "PG-FI30", "PU-27", "PU-30", "PU-37"]
    starts = [("D9", "c1"), ("D82", "c3"), ("D83", "c1"), ("D82", "c1"), ("D9", "c3"), ("D83", "c3"), ("D9", "c1")]
    out = []
    jobs = [(name, starts[i]) for i, name in enumerate(names)]
    if which == "sweep":
        jobs = [(name, (d, f)) for name in names for d in ("D9", "D82", "D83") for f in ("c1", "c3")]
    for name, (deck, frame) in jobs:
        if which not in ("all", "sweep") and which != name:
            continue
        pl = make_plant(name, deck, frame, rng, txt)
        B, s0 = pl["B"], pl["s0"]
        evp = events(pl["rows"], B, frame)
        pf = profile_obj(name, pl["sizes"])
        npause = sum(1 for p in pl["panels"] for j, ch in enumerate(p)
                     if len(pl["pools"][ch]) == 1 or (j > 0 and p[j - 1] == ch and len(pl["pools"][ch]) == 2))
        g = Guided(evp, s0, pf, cap=10**9, cpu_cap=1e9, leafcap=300_000)
        g.set_oracle(pl["pools"])
        g.fail = None
        g.leafres = None
        t0 = time.time()
        g.run()
        tg = time.time() - t0
        t0 = time.time()
        f = Search(evp, s0, pf, cap=max(cap, 1), cpu_cap=600, leafcap=300_000)
        f.leaf_mode = "sig"
        if cap > 0:
            f.run()
        pS = tuple(sorted(p[0] for p in pl["pools"].values() if len(p) == 1 and any(e[0] == p[0] for ev in evp for e in ev)))
        tf = time.time() - t0
        pP = tuple(sorted(tuple(p) for p in pl["pools"].values() if len(p) == 2 and any(
            (e[0], e[1]) in ((p[0], p[1]), (p[1], p[0])) for ev in evp for e in ev)))
        planted_found = (pS, pP) in set(f.leaf_sigs)
        row = {"profile": name, "deck": deck, "frame": frame, "sizes": pl["sizes"],
               "n_singletons": sum(1 for s in pl["sizes"] if s == 1), "n_pairs": sum(1 for s in pl["sizes"] if s == 2),
               "pause_events": npause, "guided_ok": g.total, "guided_leaf": g.leafres, "guided_fail": g.fail, "guided_s": round(tg, 2),
               "free_nodes": f.nodes, "free_capped": f.capped, "free_leaves": f.leaves, "planted_leaf_reached": planted_found,
               "free_leafcapped": f.leafcapped, "free_s": round(tf, 2), "free_maxdepth": f.maxdepth_reached}
        print(json.dumps(row), flush=True)
        out.append(row)
    tag = "contig_" if CONTIG else ""
    json.dump(out, open(f"plants_{tag}{which}_{seed}.json" if which == "sweep" else f"plants_{which}.json", "w"), indent=1)


if __name__ == "__main__":
    main()
