"""W715 controls (run before the eye run). Usage: python controls.py [tiny|plants|literal|misc|all]"""
import sys, json, random, time, itertools, unicodedata
sys.setrecursionlimit(50000)
import w715lib as L
import replay715 as R2

OUT = L.OUT; OUT.mkdir(parents=True, exist_ok=True)
rng = random.Random(715)
res = {}


def expand(doms, NL, W):
    """explicit key set from a domains tuple (masks or sets)"""
    vals = []
    for d in doms:
        if isinstance(d, int):
            vals.append([v for v in range(NL) if d >> v & 1])
        else:
            vals.append(sorted(d))
    return set(itertools.product(*vals))


def norm_doms(doms, NL):
    return tuple(d if isinstance(d, int) else sum(1 << v for v in d) for d in doms)


def compare(r1, r2, NL):
    a = {(sp, norm_doms(dm, NL)) for sp, dm in r1["solutions"]}
    b = {(sp, norm_doms(dm, NL)) for sp, dm in r2["solutions"]}
    return a == b and r1["count"] == r2["count"] == len(a)


# ---------------- (a) decks ----------------
def ctl_decks():
    dk = L.decks()
    D2, s2 = R2.deck(82); D92, s92 = R2.deck(9)
    w671 = json.loads((L.ROOT / "results/work/W671/deck.json").read_text())
    w671deck = w671["deck"] if isinstance(w671, dict) and "deck" in w671 else w671
    ok = dk["D"] == D2 and dk["D9"] == D92 and s2 == L.STOPS["D"] and s92 == L.STOPS["D9"]
    ok_w671 = list(w671deck) == dk["D"]
    res["decks"] = {"ok": ok, "D_equals_W671": ok_w671, "D_top": dk["D"][0], "D9_top": dk["D9"][0],
                    "slot66_D": dk["D"].index(66), "slot66_D9": dk["D9"].index(66)}
    assert ok and ok_w671, res["decks"]
    return dk


# ---------------- (b) tiny whole-key enumeration ----------------
def ctl_tiny(ncases=240):
    NL, A, W = 8, 3, 3
    sp = A - 1
    agree = 0; total_sol = 0; planted_found = 0; nplant = 0
    for case in range(ncases):
        B = list(range(9)); rng.shuffle(B)
        stop = rng.randrange(1, L.P)
        upd = rng.choice(["add", "mul"]); zm = rng.choice(["gl", "sl"])
        cell = L.Cell(B, stop, "c1", upd, zm)
        m = R2.Machine(B, stop, upd, zm)
        npan = rng.choice([1, 2, 3])
        planted = case % 2 == 0
        key = [rng.randrange(NL) for _ in range(W + 1)]
        seqs = []; spaces_true = []
        for _ in range(npan):
            n = rng.randrange(5, 13)
            if planted:
                xs = []
                wl = 0
                while len(xs) < n:
                    if wl >= 1 and (wl == W or rng.random() < 0.4):
                        xs.append(sp); wl = 0
                    else:
                        xs.append(rng.randrange(sp)); wl += 1
                seq = L.encode(cell, xs, B[0], lambda j: key[j], A)
                spaces_true.append(tuple(i for i, x in enumerate(xs) if x == sp))
            else:
                seq = []; prev = B[0]
                for _ in range(n):
                    c = rng.choice([c for c in B if c != prev]); seq.append(c); prev = c
            seqs.append(seq)
        # brute force over all keys
        brute = {}
        for k in itertools.product(range(NL), repeat=W + 1):
            segs = []
            for seq in seqs:
                sgm = R2.brute_panel(m, seq, B[0], k, A, W)
                if sgm is None:
                    break
                segs.append(sgm)
            else:
                brute.setdefault(tuple(segs), set()).add(k)
        tr = [L.traces(cell, s, B[0], W) for s in seqs]
        r1 = L.segment_join(tr, NL, A, W)
        r2 = R2.eventwise([m] * npan, seqs, [B[0]] * npan, A, W)
        s1 = {}
        for sgm, dm in r1["solutions"]:
            s1.setdefault(sgm, set()).update(expand(dm, NL, W))
        s2 = {}
        for sgm, dm in r2["solutions"]:
            s2.setdefault(sgm, set()).update(expand(dm, NL, W))
        if s1 == brute and s2 == brute and compare(r1, r2, NL):
            agree += 1
        else:
            print("TINY MISMATCH", case, len(brute), len(s1), len(s2))
        total_sol += len(brute)
        if planted:
            nplant += 1
            if tuple(key) in brute.get(tuple(spaces_true), set()):
                planted_found += 1
    res["tiny"] = {"cases": ncases, "agree": agree, "segmentations_total": total_sol,
                   "planted": nplant, "planted_key_found": planted_found}
    print(res["tiny"])
    assert agree == ncases and planted_found == nplant


# ---------------- (c, d) bilingual plants ----------------
def excerpt(text, start, n, A):
    """n symbols starting at a word start at or after `start`; first symbol not a space."""
    sp = A - 1
    i = start
    while i < len(text) and not (text[i] != sp and (i == 0 or text[i - 1] == sp)):
        i += 1
    return text[i:i + n], i


def word_swap(xs, lo, hi, vocab, A):
    """replace one complete word lying inside [lo, hi) by a different word of the same length"""
    sp = A - 1
    words = []
    i = 0
    while i < len(xs):
        if xs[i] != sp and (i == 0 or xs[i - 1] == sp):
            j = i
            while j < len(xs) and xs[j] != sp:
                j += 1
            if lo <= i and j < hi and j < len(xs) and xs[j] == sp:
                words.append((i, j))
            i = j
        else:
            i += 1
    if not words:
        return None
    i, j = words[-1]
    cand = [w for w in vocab.get(j - i, []) if list(w) != xs[i:j]]
    if not cand:
        return None
    w = rng.choice(cand)
    return xs[:i] + list(w) + xs[j:], (i, j)


def make_vocab(text, A):
    sp = A - 1
    voc = {}
    cur = []
    for x in text[:200000]:
        if x == sp:
            if cur:
                voc.setdefault(len(cur), set()).add(tuple(cur)); cur = []
        else:
            cur.append(x)
    return {k: sorted(v) for k, v in voc.items()}


def plant_packet(text, vocab, A, lens):
    """nine plaintexts at the eye body lengths `lens` with eye-like sharing:
    E1/W1/E2 share 24, E4/W4/E5 share 20, E3 shares 9 with E4, all share 5; W1 = E1 with one same-length
    word swapped inside the fork region, then E1's continuation (word rejoin)."""
    base = {}
    off = rng.randrange(0, len(text) - 5000)
    root, off = excerpt(text, off, 5, A)
    def cont(prefix, n):
        o = rng.randrange(0, len(text) - 5000)
        e, _ = excerpt(text, o, n, A)
        x = list(prefix) + ([A - 1] if prefix and prefix[-1] != A - 1 else [])
        x = x + e
        return x[:n]
    E1 = cont(root, max(lens[0], lens[1], lens[2]) + 40)
    E4 = cont(root, max(lens[6], lens[7], lens[8], lens[4]) + 40)
    texts = [None] * 9
    texts[0] = E1[:lens[0]]
    sw = word_swap(E1[:60], 25, 37, vocab, A)
    if sw is None:
        return None
    W1full, swapped = sw
    W1full = W1full + E1[60:]
    texts[1] = W1full[:lens[1]]
    texts[2] = E1[:24] + cont([], lens[2])[: lens[2] - 24]
    texts[6] = E4[:lens[6]]
    texts[7] = E4[:20] + cont([], lens[7])[: lens[7] - 20]
    texts[8] = E4[:20] + cont([], lens[8])[: lens[8] - 20]
    texts[4] = E4[:9] + cont([], lens[4])[: lens[4] - 9]
    for i in (3, 5):
        texts[i] = root + cont([], lens[i])[: lens[i] - 5]
    # legality repairs: no space at panel start, no double spaces, words <= 32
    for t in texts:
        if len(t) == 0:
            return None
    fixed = []
    for t in texts:
        t = list(t)
        if t[0] == A - 1:
            return None
        ok = all(not (t[i] == A - 1 and t[i + 1] == A - 1) for i in range(len(t) - 1))
        run = 0
        for x in t:
            run = 0 if x == A - 1 else run + 1
            if run > L.WCAP:
                ok = False
        if not ok:
            return None
        fixed.append(t)
    return fixed, swapped


def frame_wire(cell, c0, body_xs, key, A):
    if cell.frame == "c1":
        prev = cell.B[0]
        return [c0] + L.encode(cell, body_xs, prev, key, A)
    return [c0, 66, 5] + L.encode(cell, body_xs, 5, key, A)


def run_search(cell, wires, A, cap1=2_000_000, cap2=20_000_000, panels=None, cut=None):
    panels = panels if panels is not None else list(range(9))
    seqs = []; prevs = []
    for i in panels:
        _, seq, prev = cell.frame_split(wires[i])
        if cut is not None:
            seq = seq[: max(0, cut - (len(wires[i]) - len(seq)) + 1)]
        seqs.append(seq); prevs.append(prev)
    tr = [L.traces(cell, s, p) for s, p in zip(seqs, prevs)]
    t0 = time.time()
    r1 = L.segment_join(tr, 82, A)
    t1 = time.time()
    m = R2.Machine(cell.B, cell.stop, cell.upd, cell.zmode)
    r2 = R2.eventwise([m] * len(seqs), seqs, prevs, A, L.WCAP, cap=cap2)
    t2 = time.time()
    return r1, r2, seqs, prevs, (t1 - t0, t2 - t1)


def ctl_plants(reps=1):
    dk = L.decks()
    wires_eye = L.load()
    texts = {27: L.norm_text(L.ROOT / "data/reference_texts/kalevala_english_pg5186.txt", 27),
             30: L.norm_text(L.ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt", 30)}
    vocabs = {A: make_vocab(t, A) for A, t in texts.items()}
    rows = []
    for cell in L.cells(dk):
        for A in (27, 30):
            for rep in range(reps):
                pk = None
                while pk is None:
                    hdr = 1 if cell.frame == "c1" else 3
                    lens = [len(w) - hdr for w in wires_eye]
                    pk = plant_packet(texts[A], vocabs[A], A, lens)
                pts, swapped = pk
                key = [rng.randrange(82) for _ in range(L.WCAP + 1)]
                wires = [frame_wire(cell, L.C0[i], pts[i], lambda j: key[j], A) for i in range(9)]
                true_sp = tuple(tuple(i for i, x in enumerate(t) if x == A - 1) for t in pts)
                r1, r2, seqs, prevs, (ta, tb) = run_search(cell, wires, A)
                agree = (not r1["capped"]) and (not r2["capped"]) and compare(r1, r2, 82)
                found = False
                for sgm, dm in r1["solutions"]:
                    if sgm == true_sp:
                        used = set()
                        found = all((dm[j] >> key[j]) & 1 for j in range(L.WCAP + 1))
                # merge at the swapped pair (E1=0, W1=1): states after the space following the swap
                hdr = 1 if cell.frame == "c1" else 3
                i0, j0 = swapped  # body positions of the swapped word [i0, j0); space at j0
                st0 = L.states_along(cell, seqs[0], prevs[0], true_sp[0])
                st1 = L.states_along(cell, seqs[1], prevs[1], true_sp[1])
                merged_after = st0[j0 + 1] == st1[j0 + 1] if j0 + 1 < min(len(st0), len(st1)) else None
                # glyph agreement right after the common space up to end of common text
                agree_run = 0
                t = j0 + 1
                while t < min(len(seqs[0]), len(seqs[1])) and seqs[0][t] == seqs[1][t]:
                    agree_run += 1; t += 1
                # contradictory forced space: re-encrypt E3 with a wrong key digit at one terminal space
                bad_ok = None
                spl = [i for i, x in enumerate(pts[4]) if x == A - 1]
                if spl:
                    ti = spl[len(spl) // 2]
                    # word clock at that space
                    j = 0
                    for x in pts[4][:ti]:
                        j = 0 if x == A - 1 else j + 1
                    delta = rng.randrange(1, 82)
                    cnt = {"n": 0}
                    xs = pts[4]
                    # encode with key altered only at event ti
                    def enc_bad():
                        prev = cell.B[0] if cell.frame == "c1" else 5
                        s = cell.stop; jj = 0; out = []
                        for t2, x in enumerate(xs):
                            u = L.G * s % L.P; d = L.R(82, u)
                            kk = key[jj] + (delta if t2 == ti else 0)
                            c = cell.lists[prev][(x + kk + d) % 82]; out.append(c)
                            if x == A - 1:
                                s = cell.stop; jj = 0
                            else:
                                s = cell.nxt(u, c); jj += 1
                            prev = c
                        return out
                    hdrw = wires[4][:hdr]
                    bw = list(wires); bw[4] = hdrw + enc_bad()
                    b1, b2, _, _, _ = run_search(cell, bw, A)
                    bad_found = False
                    for sgm, dm in b1["solutions"]:
                        if all((dm[jx] >> key[jx]) & 1 for jx in range(L.WCAP + 1)):
                            bad_found = True
                    bad_ok = (not b1["capped"]) and (not b2["capped"]) and compare(b1, b2, 82) and not bad_found
                row = {"cell": cell.name, "A": A, "count1": r1["count"], "count2": r2["count"],
                       "agree": agree, "planted_found": found, "branches": r1["branches"],
                       "events": r2["events"], "t1": round(ta, 2), "t2": round(tb, 2),
                       "merged_after_swap": merged_after, "glyph_agree_after_space": agree_run,
                       "contradiction_rejected": bad_ok}
                rows.append(row)
                print(row, flush=True)
    res["plants"] = rows
    assert all(r["agree"] and r["planted_found"] and r["merged_after_swap"] and r["contradiction_rejected"]
               for r in rows)


# ---------------- (e) literal round trips ----------------
LIT = ["NOITA", "SAMPO", "KIRJOKANSI", "KORTITRIIMUJA", "EIVÄLTTÄMÄTTÄTIEDÄMITÄTULEE"]


def litkey(word):
    w = unicodedata.normalize("NFC", word).upper()
    ks = [ord(ch) % 82 for ch in w]
    return lambda j: ks[j % len(ks)]


def ctl_literal():
    dk = L.decks()
    wires_eye = L.load()
    texts = {27: L.norm_text(L.ROOT / "data/reference_texts/kalevala_english_pg5186.txt", 27),
             30: L.norm_text(L.ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt", 30)}
    n = 0; ok = 0
    for cell in L.cells(dk):
        m = R2.Machine(cell.B, cell.stop, cell.upd, cell.zmode)
        for A in (27, 30):
            for w in LIT:
                kf = litkey(w)
                for i in range(9):
                    hdr = 1 if cell.frame == "c1" else 3
                    xs, _ = excerpt(texts[A], rng.randrange(len(texts[A]) - 2000), len(wires_eye[i]) - hdr, A)
                    prev = cell.B[0] if cell.frame == "c1" else 5
                    seq = L.encode(cell, xs, prev, kf, A)
                    seq2 = R2.forward(m, xs, prev, kf, A)
                    dx, fl = L.decode_literal(cell, seq, prev, kf, A)
                    n += 1
                    if seq == seq2 and dx == xs and all(f == "ok" for f in fl):
                        ok += 1
    res["literal_roundtrip"] = {"panels": n, "exact": ok}
    print(res["literal_roundtrip"])
    assert ok == n


# ---------------- (f) wrap and zero state ----------------
def ctl_misc():
    dk = L.decks()
    cnt_wrap = 0; agree = 0
    for cell in L.cells(dk):
        m = R2.Machine(cell.B, cell.stop, cell.upd, cell.zmode)
        for _ in range(500):
            c = rng.choice(cell.B)
            z = m.zval(c)
            # pick u near p so add wraps
            u = rng.choice([L.P - rng.randrange(1, 84), rng.randrange(1, L.P)])
            a = cell.nxt(u, c); b = m.advance(u, c)
            if cell.upd == "add" and u + z >= L.P:
                cnt_wrap += 1
            agree += a == b
    zero = 0
    for cell in L.cells(dk):
        if cell.upd != "add":
            continue
        m = R2.Machine(cell.B, cell.stop, cell.upd, cell.zmode)
        c = cell.B[5]; z = m.zval(c); u = L.P - z
        zero += (cell.nxt(u, c) == 0) and (m.advance(u, c) == 0)
    res["misc"] = {"checks": 16 * 500, "agree": agree, "add_wraps": cnt_wrap, "zero_constructed": zero}
    print(res["misc"])
    assert agree == 16 * 500 and zero == 8


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "all"
    t0 = time.time()
    ctl_decks()
    if what in ("tiny", "all"):
        ctl_tiny()
    if what in ("misc", "all"):
        ctl_misc()
    if what in ("literal", "all"):
        ctl_literal()
    if what in ("plants", "all"):
        ctl_plants(reps=2)
    res["seconds"] = round(time.time() - t0, 1)
    (OUT / f"controls_{what}.json").write_text(json.dumps(res, indent=1, default=str))
    print("done", res["seconds"])
