"""W699 controls before any eye decoding."""
import sys, random, re, json, itertools, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import w699lib as L
import replay2 as R2

T0 = time.time()
rng = random.Random(699)
EN = "ABCDEFGHIJKLMNOPQRSTUVWXYZ "
FI = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "


def prose(name, alpha):
    t = (L.ROOT / "data/reference_texts" / name).read_text(encoding="utf-8").upper()
    t = "".join(ch if ch in alpha and ch != " " else " " for ch in t)
    return re.sub(" +", " ", t).strip()


ENT = prose("kalevala_english_pg5186.txt", EN)
FIT = prose("kalevala_finnish_pg7000.txt", FI)
LENS = [98, 102, 117, 101, 136, 123, 118, 119, 113]  # body lengths c1..end

D, h = L.shuffle_states(82); D9, s9 = L.shuffle_states(9)
D2, h2 = R2.deck(82); D92, s92 = R2.deck(9)
W671 = json.loads((L.ROOT / "results/work/W671/deck.json").read_text())
assert D == D2 and D9 == D92 and h == h2 == L.H and s9 == s92
assert D[74:] == L.C0 == D9[74:]
dk = W671.get("final_deck") or W671.get("deck")
assert dk == D, "W671 deck mismatch"
DECKS = {"D": (D, h), "D9": (D9, s9)}
MENU = list(itertools.product(("D", "D9"), ("stop", "S"), ("lin", "cyc"), ("R", "mod"), (1, -1), ("x", "c"),
                              ("add", "addG", "mul"), ("c1", "c3")))
assert len(MENU) == 384


def setup(st):
    dname, start, lmode, dmode, sign, zmode, fb, frame = st
    B, stop = DECKS[dname]
    s0 = stop if start == "stop" else L.S
    return B, s0, lmode, dmode, sign, zmode, fb, frame


report = {}
# (a) bilingual plants + random ranks under all 384 settings
n = 0
for st in MENU:
    B, s0, lmode, dmode, sign, zmode, fb, frame = setup(st)
    lists = L.lists_for(B, lmode)
    for lang, (text, alpha) in enumerate(((ENT, EN), (FIT, FI))):
        for m in range(9):
            ln = LENS[m] - (2 if frame == "c3" else 0)
            off = rng.randrange(len(text) - ln)
            xs = [alpha.index(ch) for ch in text[off:off + ln]]
            prev = L.C0[m] if frame == "c1" else 5
            ct, _ = L.encode(xs, prev, B, s0, lmode, dmode, sign, zmode, fb, lists)
            ct2 = R2.forward(B, s0, prev, xs, lmode, dmode, sign, zmode, fb)
            assert ct == ct2
            assert all(a != b for a, b in zip([prev] + ct, ct))
            back, _, _ = L.decode(ct, prev, B, s0, lmode, dmode, sign, zmode, fb, lists)
            assert back == xs
            xs2, _, f = R2.replay_panel(B, s0, prev, ct, lmode, dmode, sign, zmode, fb)
            assert xs2 == xs and f is None
            n += 1
    xs = [rng.randrange(82) for _ in range(150)]
    ct, _ = L.encode(xs, 33, B, s0, lmode, dmode, sign, zmode, fb, lists)
    assert L.decode(ct, 33, B, s0, lmode, dmode, sign, zmode, fb, lists)[0] == xs
    assert R2.forward(B, s0, 33, xs, lmode, dmode, sign, zmode, fb) == ct
report["plants_exact"] = n
report["random_rank_runs"] = len(MENU)
print("plants ok", n, round(time.time() - T0, 1), flush=True)

# (b) modular wrap checks: states near p, indices wrapping, cyclic lists wrapping past slot 82
wraps = dict(add=0, addG=0, idx=0, cyc=0)
for trial in range(20000):
    z = rng.randrange(1, 84)
    u = L.P - (rng.randrange(1, 84) if trial % 2 else rng.randrange(1, 16807 * 84))
    if u <= 0:
        continue
    for fb in ("add", "addG", "mul"):
        a = L.nxt(u, z, fb); b = R2.advance(u, z, fb)
        assert a == b, (u, z, fb)
        if fb == "add" and u + z >= L.P: wraps["add"] += 1
        if fb == "addG" and u + 16807 * z >= L.P: wraps["addG"] += 1
    s = rng.randrange(1, L.P)
    assert R2.step(s) == L.G * s % L.P
    assert R2.rounded(82, s) == L.R(82, s)
    assert R2.mulmod_small(s, z) == s * z % L.P
for lmode in ("lin", "cyc"):
    for B in (D, D9):
        Ls = L.lists_for(B, lmode); where = {c: i for i, c in enumerate(B)}
        for g in range(83):
            for k in range(82):
                assert Ls[g][k] == R2.glyph(B, where, g, k, lmode)
                if lmode == "cyc" and where[g] + 1 + k > 82: wraps["cyc"] += 1
for x in range(82):
    for d in range(82):
        if x + d >= 82: wraps["idx"] += 1
report["wrap_checks"] = wraps
print("wrap ok", wraps, flush=True)

# (c) zero-state fault: construct s so that the next state is zero, both implementations must fault
inv = pow(L.G, L.P - 2, L.P)
faults = 0
for fb in ("add", "addG"):
    for zmode in ("x", "c"):
        B, s0 = D, L.H
        lists = L.lists_for(B, "lin")
        x = 4; prev = 33
        # find the glyph for zmode c: need u first, then z; iterate a few targets
        for target_z in range(1, 84):
            u = (L.P - target_z) % L.P if fb == "add" else (L.P - L.G * target_z) % L.P
            s = u * inv % L.P
            d = L.dval(u, "R")
            c = lists[prev][(x + d) % 82]
            z = x + 1 if zmode == "x" else c + 1
            if z != target_z:
                continue
            try:
                L.encode([x], prev, B, s, "lin", "R", 1, zmode, fb, lists); ok1 = False
            except L.ZeroState:
                ok1 = True
            try:
                R2.forward(B, s, prev, [x], "lin", "R", 1, zmode, fb); ok2 = False
            except ZeroDivisionError:
                ok2 = True
            xs2, _, f = R2.replay_panel(B, s, prev, [c], "lin", "R", 1, zmode, fb)
            assert ok1 and ok2 and f == 1
            faults += 1
            break
report["zero_state_faults_detected"] = faults
assert faults == 4
print("zero-state ok", faults, flush=True)

# (d) changed letter followed by a common suffix
div = []
for st in MENU[::7]:
    B, s0, lmode, dmode, sign, zmode, fb, frame = setup(st)
    lists = L.lists_for(B, lmode)
    off = rng.randrange(len(ENT) - 200)
    a = [EN.index(ch) for ch in ENT[off:off + 120]]
    b = list(a); b[30] = (b[30] + 1 + rng.randrange(26)) % 27
    ca, _ = L.encode(a, 5, B, s0, lmode, dmode, sign, zmode, fb, lists)
    cb, _ = L.encode(b, 5, B, s0, lmode, dmode, sign, zmode, fb, lists)
    assert ca[:30] == cb[:30] and ca[30] != cb[30]
    div.append(sum(p == q for p, q in zip(ca[31:], cb[31:])))
report["changed_letter_agreements_after_change"] = dict(cases=len(div), total=sum(div), positions=89 * len(div),
                                                        max=max(div))
print("changed letter", report["changed_letter_agreements_after_change"], flush=True)

# (e) no-feedback control against W672 suppress.py
sys.path.insert(0, str(L.ROOT / "scripts/work/W672"))
import os
cwd = os.getcwd(); os.chdir(L.ROOT)
import suppress as SUP
os.chdir(cwd)
wires = L.load()
cmp = 0
for stop, B in ((82, D), (9, D9)):
    Pm = [B.index(c) for c in range(83)]
    for rule, lmode in (("skip", "lin"), ("ahead", "cyc")):
        for mode, dmode in (("round", "R"), ("mod", "mod")):
            for sign in (1, -1):
                tp = SUP.tape(stop, 82, mode)
                op = (rule, sign, tp)
                for m, w in enumerate(wires):
                    for fr in (1, 3):
                        seq = [Pm[c] for c in w[fr - 1:]]
                        k = 0; xs = []
                        for prev, c in zip(seq, seq[1:]):
                            (k2, x), = list(SUP.invert(k, prev, c, *op, 82))
                            xs.append(x); k = k2
                        s0 = L.shuffle_states(stop)[1]
                        mine, _, _ = L.decode(w[fr:], w[fr - 1], B, s0, lmode, dmode, sign, "x", "none")
                        assert mine == xs, (stop, rule, mode, sign, m, fr)
                        cmp += len(xs)
report["no_feedback_vs_W672_suppress_transitions"] = cmp
print("no-feedback control ok", cmp, round(time.time() - T0, 1), flush=True)
json.dump(report, open(L.OUT / "controls.json", "w"), indent=1)
