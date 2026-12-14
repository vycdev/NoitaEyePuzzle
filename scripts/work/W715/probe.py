import sys, random
sys.setrecursionlimit(50000)
import w715lib as L
wires = L.load(); dk = L.decks(); CELLS = L.cells(dk)
rng = random.Random(7150)
print("c3 per panel:", [w[3] for w in wires])
for cell in CELLS[:4]:
    for A in (27, 37):
        row = []
        for i in range(9):
            pre, seq, prev = cell.frame_split(wires[i])
            for cut in (10, 20, 40, len(seq)):
                tr = [L.traces(cell, seq[:cut], prev)]
                r = L.segment_join(tr, 82, A, cap=2_000_000, sol_limit=10)
                row.append((L.PANELS[i], cut, r['count'], r['capped']))
        print(cell.name, A, [x for x in row if x[1] in (10, 20, 40)][:12])
        print('   full:', [(x[0], x[2]) for x in row if x[1] not in (10, 20, 40)])
# random wires
for cell in CELLS[:2]:
    for A in (27,):
        cnts = []
        for t in range(30):
            seq = []; prev = cell.B[0]
            for _ in range(40):
                c = rng.choice([c for c in range(83) if c != prev]); seq.append(c); prev = c
            out = []
            for cut in (10, 20, 40):
                r = L.segment_join([L.traces(cell, seq[:cut], cell.B[0])], 82, A, cap=2_000_000, sol_limit=10)
                out.append(r['count'])
            cnts.append(tuple(out))
        print('random', cell.name, A, cnts)
