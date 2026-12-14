"""W699 Part A: decode the nine panels under all 384 settings; replay independently; screen; render."""
import sys, json, itertools, time
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import w699lib as L
import replay2 as R2

T0 = time.time()
OUT = L.OUT
CANON82 = "".join(sorted(" ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789ÅÄÖåäö.,:;!?'-\"()/="))
assert len(CANON82) == 82 == len(set(CANON82))
EN_S = [" ABCDEFGHIJKLMNOPQRSTUVWXYZ", "ABCDEFGHIJKLMNOPQRSTUVWXYZ "]
FI_S = [" ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ", "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "]
wires = L.load()
D, h = L.shuffle_states(82); D9, s9 = L.shuffle_states(9)
DECKS = {"D": (D, h), "D9": (D9, s9)}
MENU = list(itertools.product(("D", "D9"), ("stop", "S"), ("lin", "cyc"), ("R", "mod"), (1, -1), ("x", "c"),
                              ("add", "addG", "mul"), ("c1", "c3")))


def ioc(xs):
    n = len(xs); c = Counter(xs)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1))


def shared(a, b, start):
    k = 0
    while start + k < min(len(a), len(b)) and a[start + k] == b[start + k]:
        k += 1
    return k


rows = []; flagged = []; canon_lines = []; legal = []; faults = 0; replayed = 0
for st in MENU:
    dname, start, lmode, dmode, sign, zmode, fb, frame = st
    B, stop = DECKS[dname]
    s0 = stop if start == "stop" else L.S
    fs = 1 if frame == "c1" else 3
    lists = L.lists_for(B, lmode)
    tag = "%s/%s/%s/%s/%s/z%s/%s/%s" % (dname, start, lmode, dmode, "+" if sign > 0 else "-", zmode, fb, frame)
    dec = []; fault = None
    for m, w in enumerate(wires):
        seq, prev = w[fs:], w[fs - 1]
        try:
            xs, sts, _ = L.decode(seq, prev, B, s0, lmode, dmode, sign, zmode, fb, lists)
        except L.ZeroState as e:
            fault = (m, int(str(e))); break
        xs2, sts2, f2 = R2.replay_panel(B, s0, prev, seq, lmode, dmode, sign, zmode, fb)
        assert xs2 == xs and sts2 == sts and f2 is None
        re = w[:fs] + R2.forward(B, s0, prev, xs, lmode, dmode, sign, zmode, fb)
        assert re == w
        replayed += 1
        dec.append(xs)
    if fault:
        faults += 1
        rows.append(dict(setting=tag, fault=fault)); continue
    # opening check (W679): identical decoded ranks over shared ciphertext prefixes from the frame start
    open_ok = True
    for a, b in itertools.combinations(range(9), 2):
        k = shared(wires[a], wires[b], fs)
        if dec[a][:k] != dec[b][:k]:
            open_ok = False
    sup = [len(set(x)) for x in dec]
    sup16 = [len(set(x[16 - fs:])) for x in dec]
    union = len(set(itertools.chain.from_iterable(dec)))
    io = [round(ioc(x), 4) for x in dec]
    mx = [max(x) for x in dec]
    row = dict(setting=tag, opening_check=open_ok, support=sup, support_c16=sup16, packet_support=union,
               ioc=io, max_rank=mx, en27_legal=[v < 27 for v in mx], fi30_legal=[v < 30 for v in mx])
    rows.append(row)
    for m, xs in enumerate(dec):
        text = "".join(CANON82[x] for x in xs)
        canon_lines.append("%s\t%s\t%s" % (tag, L.PANELS[m], text))
        if sup[m] <= 37 or io[m] >= 0.045:
            flagged.append((tag, L.PANELS[m], sup[m], io[m], text))
        if mx[m] < 30:
            for al in (EN_S + FI_S):
                if mx[m] < len(al):
                    legal.append((tag, L.PANELS[m], al[1] if al[0] == " " else "last", "".join(al[x] for x in xs)))

L.GEN.mkdir(exist_ok=True, parents=True)
(L.GEN / "canon82_all.tsv").write_text("\n".join(canon_lines) + "\n", encoding="utf-8")
sub = [l for l in canon_lines if "/cyc/R/+/zx/" in l and "/stop/" in l]
(OUT / "canon82_queue_subset.txt").write_text("\n".join(sub) + "\n", encoding="utf-8")
ok = [r for r in rows if "fault" not in r]
summ = dict(
    settings=len(MENU), faults=faults, decoded_settings=len(ok), panels_replayed=replayed,
    opening_pass=sum(r["opening_check"] for r in ok),
    opening_fail_settings=sorted({r["setting"].split("/")[2] + "/" + r["setting"].split("/")[-1] for r in ok if not r["opening_check"]}),
    min_panel_support=min(min(r["support"]) for r in ok), max_panel_support=max(max(r["support"]) for r in ok),
    min_panel_support_c16=min(min(r["support_c16"]) for r in ok),
    min_packet_support=min(r["packet_support"] for r in ok),
    max_panel_ioc=max(max(r["ioc"]) for r in ok),
    panels_le37=sum(v <= 37 for r in ok for v in r["support"]),
    panels_en27_legal=sum(sum(r["en27_legal"]) for r in ok), panels_fi30_legal=sum(sum(r["fi30_legal"]) for r in ok),
    settings_all_panels_le37=sum(all(v <= 37 for v in r["support"]) for r in ok),
    flagged=len(flagged), legal_renderings=len(legal), canon_subset_lines=len(sub), seconds=round(time.time() - T0, 1))
json.dump(dict(summary=summ, rows=rows), open(OUT / "eyerun.json", "w"), separators=(",", ":"))
json.dump(flagged, open(OUT / "flagged.json", "w"), ensure_ascii=False, indent=0)
json.dump(legal, open(OUT / "legal.json", "w"), ensure_ascii=False, indent=0)
print(json.dumps(summ, indent=1))
