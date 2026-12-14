import json, random, sys, time
import w748data as d
from w748lib import Instance
import controls_full as cf
import satrun
from check import replay_witness

if __name__ == '__main__':
    rng = random.Random(748 + 1)
    arm = sys.argv[1]; secs = float(sys.argv[2]); n = int(sys.argv[3]); enc = sys.argv[4]; solver = sys.argv[5]
    for c in list(d.cells(3))[:n]:
        nw = None
        while nw is None:
            nw = cf.null_nine(rng, c)
        raw = d.deal(d.STOPS[c.stop])[1]
        copies = [(0, 1, k - c.start) for k in d.COPY] if 'nocopy' not in sys.argv else []
        p = nw if arm == 'N' else nw[:2]
        inst = Instance(c.B, raw, c.direction, c.previous(), 3, p, copies, 37)
        r = satrun.solve(inst, enc, solver, secs)
        if r.get('status') == 'SAT':
            replay_witness(inst.phys, inst.wires, inst.copies, r['bits'], 37)
            r['replayed'] = True
        r.pop('bits', None)
        print(c.name, arm, json.dumps(r), flush=True)
