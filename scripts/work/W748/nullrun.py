import random, sys, json
import w748data as d
from w748lib import Instance
import controls_full as cf
rng = random.Random(748 + 1)
cells = list(d.cells(3))
c = cells[int(sys.argv[2])]
nw = None
while nw is None:
    nw = cf.null_nine(rng, c)
raw = d.deal(d.STOPS[c.stop])[1]
copies = [(0, 1, k - c.start) for k in d.COPY]
p = {'N': nw, 'A': nw[:2]}[sys.argv[1]]
inst = Instance(c.B, raw, c.direction, c.previous(), 3, p, copies, 37)
print(c.name, sys.argv[1], inst.run(10**12, float(sys.argv[3])), flush=True)
