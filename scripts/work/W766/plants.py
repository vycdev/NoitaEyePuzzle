"""W766 plants: positive controls (sigma must hold), negative controls N1/N2, fork lengths.

Usage: python -I plants.py <srcdir> <lang en|fi> <N per cell> <out.json>
srcdir holds w679.py, w721lib.py, kal_en.txt, kal_fi.txt and w766lib.py lives next to this script.
"""
import json
import os
import random
import statistics
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1]
sys.path.insert(0, HERE)
sys.path.insert(0, SRC)
import w766lib as L  # noqa: E402
import w679  # noqa: E402
import w721lib  # noqa: E402

LANG = sys.argv[2]
NPC = int(sys.argv[3])
OUT = sys.argv[4]

D = L.replay_deck()
assert D == w679.D == w721lib.decks()["D"]
TEXT, ALPHA = L.normalise(os.path.join(SRC, "kal_%s.txt" % LANG), LANG == "fi")
A = len(ALPHA)
assert A == (27 if LANG == "en" else 30)

LAWS = ["W679:" + u for u in w679.UPDATES] + ["M:U0", "M:U1", "RT"]


# ------------------------------------------------------------------ encoders (return glyphs and final deck)
def make_key(law, rng):
    if law.startswith("W679:") or law == "RT":
        slots = rng.sample(range(83), A)
        key = {"slots": slots}
        if law == "RT":
            key["tr"] = [tuple(rng.sample(range(83), 2)) for _ in range(A)]
        return key
    if law.startswith("M:"):
        return {"ys": rng.sample(range(82), A)}
    if law in ("SD0",):
        return {}
    raise ValueError(law)


def encode(law, key, text, rng_clock=None):
    if law.startswith("W679:"):
        u = law.split(":")[1]
        S = list(D)
        ctx = {"stream": w679.STREAM, "cur": 0}
        out = []
        for x in text:
            r = key["slots"][x]
            c, rr = w679.enc_step("Rcard", S, r)
            out.append(c)
            S = w679.upd(u, S, rr, ctx)
        return out, S
    if law == "RT":
        S = list(D)
        out = []
        for x in text:
            out.append(S[key["slots"][x]])
            a, b = key["tr"][x]
            S[a], S[b] = S[b], S[a]
        return out, S
    if law.startswith("M:"):
        rot = law.endswith("U1")
        ys = [key["ys"][x] for x in text]
        out = w721lib.enc_machine(D, ys, "F3" + ("U1" if rot else "U0"), [])
        # independent physical replay with explicit slot list, also returns the final deck
        slot = list(D)
        out2 = []
        for y in ys:
            r = y + 1
            card = slot[r]
            out2.append(card)
            slot[r] = slot[0]
            slot[0] = card
            if rot:
                k = r % 82
                slot = [slot[0]] + slot[1 + k:] + slot[1:1 + k]
        assert out2 == out
        return out, slot
    if law == "SD0":
        # memory-0: fresh per-clock injection of the letters into SD ranks, shared by both panels
        inj = key["inj"]
        ys = [inj[t][x] for t, x in enumerate(text)]
        msg = w721lib.enc_sd(D, ys, 1, [-1])
        return msg[1:], None
    raise ValueError(law)


def sigma_true(SA, SB):
    if SA is None:
        return None
    return sum(1 for s in range(83) if SA[s] != SB[s])


def edit(text, pos, k, rng):
    t = list(text)
    for i in range(pos, pos + k):
        choices = [a for a in range(A) if a != t[i]]
        t[i] = rng.choice(choices)
    return t


def one_cell(law, k, n, seed, two_edit=False):
    rng = random.Random(seed)
    rec = dict(law=law, lang=LANG, k=k, n=n, two_edit=two_edit)
    X = {3: [], 4: [], 13: []}
    cens4 = 0
    true_ok = 0
    eye_ok = 0
    eye_na = 0
    run13 = 0
    moved = []
    doubles = 0
    firsts = []
    conflict_by_second = 0
    conflict_any = 0
    iso_mismatch = 0
    for _ in range(n):
        if two_edit:
            ln = 20 + 4 + 4 + 4 + 40
        else:
            ln = 20 + k + 60
        st = rng.randrange(0, len(TEXT) - ln)
        T = TEXT[st:st + ln]
        if two_edit:
            T2 = edit(edit(T, 20, 4, rng), 28, 4, rng)
        else:
            T2 = edit(T, 20, k, rng)
        key = make_key(law if law != "SD0" else "SD0", rng)
        if law == "SD0":
            key["inj"] = [rng.sample(range(82), A) for _ in range(ln)]
        gA, SA = encode(law, key, T)
        gB, SB = encode(law, key, T2)
        doubles += sum(1 for i in range(1, ln) if gA[i] == gA[i - 1])
        first = next((i for i in range(ln) if gA[i] != gB[i]), None)
        if first is None:
            continue
        firsts.append(first)
        for Q in (3, 4, 13):
            x, c = L.fork_length(gA, gB, first, Q)
            X[Q].append(x)
            if Q == 4 and c:
                cens4 += 1
        if L.longest_equal_run(gA, gB, first) >= 13:
            run13 += 1
        ret = (20 + k) if not two_edit else 32
        r1 = L.sigma_extent(gA, gB, ret)
        if r1["conflict"] is None:
            true_ok += 1
        # eye-style start
        s0 = next((c for c in range(first + 1, ln) if gA[c] == gB[c] and gA[c - 1] != gB[c - 1]), None)
        if s0 is None:
            eye_na += 1
        else:
            r2 = L.sigma_extent(gA, gB, s0)
            li, _ = L.iso_extent(gA, gB, s0)
            if li != r2["L"]:
                iso_mismatch += 1
            if r2["conflict"] is None:
                eye_ok += 1
            else:
                conflict_any += 1
                if two_edit and r2["conflict"] <= 31:
                    conflict_by_second += 1
        m = sigma_true(SA, SB)
        if m is not None:
            moved.append(m)
    nn = len(X[4])

    def share(v, f):
        return sum(1 for x in v if f(x)) / len(v) if v else None
    rec.update(
        pairs=nn,
        median_X4=statistics.median(X[4]) if nn else None,
        share_X4_le4=share(X[4], lambda x: x <= 4),
        share_X4_censored=cens4 / nn if nn else None,
        median_X3=statistics.median(X[3]) if nn else None,
        share_X3_le4=share(X[3], lambda x: x <= 4),
        share_X3_le1=share(X[3], lambda x: x <= 1),
        median_X13=statistics.median(X[13]) if nn else None,
        share_X13_le4=share(X[13], lambda x: x <= 4),
        share_run13_after_fork=run13 / nn if nn else None,
        sigma_true_return_consistent=true_ok / nn if nn else None,
        sigma_true_return_fail=nn - true_ok,
        eye_style_consistent=eye_ok / nn if nn else None,
        eye_style_no_start=eye_na,
        eye_style_conflict_any=conflict_any,
        conflict_by_second_block=conflict_by_second if two_edit else None,
        iso_route_mismatch=iso_mismatch,
        mean_sigma_moved=statistics.mean(moved) if moved else None,
        doubles_per_pair=doubles / n,
        first_diff_median=statistics.median(firsts) if firsts else None,
    )
    return rec


def main():
    t0 = time.time()
    rows = []
    cell = 0
    laws = LAWS + ["SD0"]
    for law in laws:
        for k in (1, 2, 3, 4):
            cell += 1
            seed = 766 * 1000 + (0 if LANG == "en" else 500) + cell
            rows.append(one_cell(law, k, NPC, seed))
        cell += 1
        seed = 766 * 1000 + (0 if LANG == "en" else 500) + cell
        rows.append(one_cell(law, 4, NPC, seed, two_edit=True))
        print(law, round(time.time() - t0, 1), flush=True)
    json.dump(dict(lang=LANG, alphabet=ALPHA, text_len=len(TEXT), npc=NPC, rows=rows,
                   seconds=round(time.time() - t0, 1)), open(OUT, "w"), indent=1)


if __name__ == "__main__":
    main()
