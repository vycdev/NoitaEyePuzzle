import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / 'mirror/scripts/work/W725') if (HERE / 'mirror').exists() else str(HERE.parent / 'W725'))
sys.path.insert(0, str(HERE))
import model, w748data as d
ws = d.wires()
mine = {c.name: c for c in d.cells(3)}
n = 0
for c in model.cells([3]):
    me = mine[c.name]
    assert bytes(me.B) == c.B, c.name
    assert tuple(bytes(r) for r in me.rows) == c.rows, c.name
    t = model.tables(c)
    for h in range(1, 16):
        assert list(t[h]) == me.inv[h], (c.name, h)
    for w in ws:
        assert list(model.slots(c, bytes(w))) == me.ys(w)
    n += 1
print('cells agree', n)
