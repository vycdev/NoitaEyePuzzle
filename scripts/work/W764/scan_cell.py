"""Run the stage-1 orbit scan for one event set. kind: eye (cell D9c1|D9c3|Dc1|Dc3), null (0..3), plant (0..1)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json, random, time
import w764lib as L, scanrun as S

OUT = os.environ.get("W764_OUT", ".")

def event_set(kind, ident):
    ws = L.wires(); D = L.decks()
    if kind == "eye":
        deck, frame = ident[:-2], int(ident[-1])
        B = D[deck]
        for w in ws:   # arcs equal the physical replay
            assert L.arcs(B, frame, w[frame:]) == L.arcs_physical(B, frame, w[frame:])
        return L.cell_events(B, frame, ws), {"deck": deck, "frame": frame}
    if kind == "null":
        i = int(ident); rng = random.Random(76402 + i)
        B = list(range(83)); rng.shuffle(B); frame = 1 if i < 2 else 3
        return L.cell_events(tuple(B), frame, ws), {"deck": "random%d" % i, "frame": frame, "B": B}
    if kind == "plant":
        import plants as PL
        import w709lib as W
        i = int(ident); rng = random.Random(76410 + i)
        lang, deck, frame, samp = [(0, "D", 1, "R"), (1, "D9", 3, "F")][i]
        book = PL.weighted_book(lang, rng); k_true = rng.randrange(L.P - 1)
        wires, sig = PL.plant(lang, deck, frame, samp, book, rng, k_true)
        return L.cell_events(D[deck], frame, wires), {"deck": deck, "frame": frame, "lang": W.LANGS[lang],
                                                       "sampler": samp, "k_true": k_true, "sigma_true": sig, "book": book}
    raise ValueError(kind)

if __name__ == "__main__":
    kind, ident, d = sys.argv[1], sys.argv[2], int(sys.argv[3])
    ev, meta = event_set(kind, ident)
    cons = L.by_entry(ev); T = L.tmax(ev)
    t0 = time.time()
    r = S.run(cons, T, direction=d, thr=37)
    r.update(meta=meta, T=T, visited=len(cons), distinct=sum(len(v) for v in cons.values()),
             events=sum(len(e) for e in ev), wall=time.time() - t0)
    json.dump(r, open(os.path.join(OUT, f"scan_{kind}_{ident}_{d}.json"), "w"))
    h = r["hist"]
    print(kind, ident, d, "min Fq", next(i for i, c in enumerate(h) if c), "kept", len(r["kept"]), "secs", r["secs"])
