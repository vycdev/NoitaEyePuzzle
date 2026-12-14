import random, sys, subprocess
import w748data as d
from w748lib import Instance, job, EXE
import controls_full as cf
rng = random.Random(748 + 1)
cells = list(d.cells(3))
c = cells[int(sys.argv[2]) if len(sys.argv) > 2 else 0]
nw = None
while nw is None:
    nw = cf.null_nine(rng, c)
raw = d.deal(d.STOPS[c.stop])[1]
copies = [(0, 1, k - c.start) for k in d.COPY]
cut = 50 - c.start
for arm in sys.argv[1].split(','):
    p = {'N': nw, 'A': nw[:2], 'P': [nw[0][:cut], nw[1][:cut]], 'E1': [nw[0]], 'E3': [nw[4]]}[arm]
    cp = copies if arm in 'NAP' else []
    inst = Instance(c.B, raw, c.direction, c.previous(), 3, p, cp, 37)
    out = subprocess.run([str(EXE)], input=job(inst.inv, 3, inst.ys, cp, 37, -2000, 60), capture_output=True, text=True).stdout
    print(c.name, arm, out.strip(), flush=True)
