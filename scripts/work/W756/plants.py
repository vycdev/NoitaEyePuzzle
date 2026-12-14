"""Full-size planted controls for W756 (no eye data): positives and two-key negatives, both arms, all 48 cells."""
import json
import random
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w756lib as L  # noqa: E402

HERE = Path(__file__).resolve().parent
GEN = L.GEN
LENGTHS = [96, 101, 107, 112, 136, 119, 124, 111, 121]   # W731 control lengths (payload symbols)


def texts(rng, book, cell):
    """nine letter lists with the eyes' shared-prefix structure in payload clocks."""
    first, last = (24, 20) if cell.frame == 1 else (22, 18)
    out = []
    for n in LENGTHS:
        o = rng.randrange(len(book) - n - 1)
        out.append(L.text_letters(cell, book[o:o + n]))
    for grp, m in (((0, 1, 2), first), ((6, 7, 8), last)):
        a = grp[0]
        for b in grp[1:]:
            out[b][:m] = out[a][:m]
            while out[b][m] == out[a][m] or (b == grp[2] and out[b][m] == out[grp[1]][m]):
                out[b][m] = rng.randrange(cell.A)
    if cell.frame == 1:
        for b in range(1, 9):
            out[b][:2] = out[0][:2]
    return out


def main():
    rng = random.Random(756)
    books = {lang: L.base.book(lang) for lang in L.base.LANGS}
    meta = []
    FREE = 8
    with (GEN / "plant.in").open("w") as f, (GEN / "pre.in").open("w") as g, (GEN / "negpre.in").open("w") as h:
        for cid in range(len(L.CELLS)):
            cell = L.Cell(cid)
            A = cell.A
            for arm in "SF":
                js = texts(rng, books[cell.lang], cell)
                pi = list(range(A)); rng.shuffle(pi)
                while pi == list(range(A)):
                    rng.shuffle(pi)
                r0 = rng.randrange(A + 1)
                k = cell.tape if arm == "S" else [rng.randrange(A) for _ in range(L.TAPE_LEN)]
                yss = [L.emit_y(cell, r0, pi, k, j) for j in js]
                # physical round trip on raw glyphs with a frame head
                head = [L.base.C0[0], 66, 5][:cell.frame]
                for j, ys in zip(js, yss):
                    wire = L.encode_wire(cell, head, r0, pi, k, j)
                    assert L.trace(cell, wire) == ys
                    dec, fail = L.decode_forward(cell, wire, r0, pi, k)
                    assert fail is None and dec == j
                L.write_case(f, f"plant{cid}{arm}", cell, yss, arm, k)
                free = rng.sample(range(A), FREE)
                preset = [(j, pi[j]) for j in range(A) if j not in free]
                L.write_case(g, f"pre{cid}{arm}", cell, yss, arm, k, preset)
                # negative: pi2 = pi with the labels of the free letters deranged; panels 5..8 under pi2
                labs = [pi[j] for j in free]
                while True:
                    perm = labs[:]; rng.shuffle(perm)
                    if all(a != b for a, b in zip(perm, labs)):
                        break
                pi2 = list(pi)
                for j, u in zip(free, perm):
                    pi2[j] = u
                js2 = texts(rng, books[cell.lang], cell)
                yss2 = [L.emit_y(cell, r0, pi if p < 5 else pi2, k, j) for p, j in enumerate(js2)]
                L.write_case(h, f"negjoint{cid}{arm}", cell, yss2, arm, k, preset)
                L.write_case(h, f"negfirst{cid}{arm}", cell, yss2[:5], arm, k, preset)
                L.write_case(h, f"neglast{cid}{arm}", cell, yss2[5:], arm, k, preset)
                meta.append(dict(cid=cid, arm=arm, r0=r0, pi=pi, free=free))
    json.dump(meta, (GEN / "plant_meta.json").open("w"))
    print("written", len(meta), "plants")


if __name__ == "__main__":
    main()
