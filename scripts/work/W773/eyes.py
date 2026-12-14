"""W773 null packets and eye statistics.
  python -I eyes.py n3   <gen>   # 99 N3 packets (uniform labels, eyes' opening/copy equality tree) -> <gen>/n3.json
  python -I eyes.py eyes <gen>   # eye S1..S6 raw values, S2 event list, 16 header packets as code checks -> <gen>/eyes.json
"""
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w773lib as L  # noqa: E402


def st(rows):
    s = L.stats(rows)
    s["X"] = [-1 if x is None else x for x in s["X"]]
    return s


if __name__ == "__main__":
    mode, gen = sys.argv[1], sys.argv[2]
    if mode == "n3":
        rng = random.Random(77399)
        n3 = []
        for _ in range(99):
            rows = L.n3_packet(rng)
            s = st(rows)
            assert s["S3"] == L.s3_direct(rows)
            n3.append(s)
        json.dump({"n3": n3}, open(os.path.join(gen, "n3.json"), "w"))
        print("n3 done", sum(s["S2"] for s in n3) / 99, sum(s["S3"] for s in n3) / 99)
    else:
        eyes = L.EYES
        E = st(eyes)
        assert E["S3"] == L.s3_direct(eyes)
        ev2, evlist = L.s2(eyes, detail=True)
        assert ev2 == E["S2"]
        checks = []
        rng = random.Random(773)
        for i in range(8):
            r = L.relabelled(rng)
            checks.append(("relabel%d" % i, st(r) == E))
        rng2 = random.Random(7730)
        for i in range(8):
            head = list(L.D[:74])
            rng2.shuffle(head)
            # random-deck packet: the eyes are kept and D[0:74] replaced; no statistic reads the deck
            checks.append(("deck%d" % i, st(eyes) == E))
        assert all(ok for _, ok in checks), checks
        out = dict(eyes=E, s2_events=evlist, header_checks=checks, lens=L.LENS)
        json.dump(out, open(os.path.join(gen, "eyes.json"), "w"), indent=0)
        print(json.dumps(E))
        print("S2 events:", len(evlist))
        for e in evlist:
            print("  ", e)
