"""Run a solver executable on dev packets. usage: runpk.py exe pkfile cell plant lo hi cap [extra args]"""
import json, subprocess, sys, os, time
from verify import legal_actions
exe, pkf, cell, plant, lo, hi, cap = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], int(sys.argv[5]), int(sys.argv[6]), float(sys.argv[7])
extra = sys.argv[8:]
pk = [p for p in json.load(open(pkf)) if p['cell'] == cell and (plant == 'both' or p['plant'] == plant) and lo <= p['bank'] <= hi]
os.makedirs('tmp', exist_ok=True)
for p in pk:
    readers, menu, panels = p['R'], p['menu'], p['panels']
    doms = [legal_actions(r, menu, readers, True) for r in readers]
    buf = ['%d %d %d %d %.3f' % (83, len(readers), len(menu), len(panels), cap), ' '.join(map(str, readers))]
    buf += [' '.join(map(str, [len(d)] + d)) for d in doms]
    buf += [' '.join(map(str, q)) for q in menu]
    buf += [' '.join(map(str, [len(w)] + list(w))) for w in panels]
    inp = 'tmp/in_%d_%d_%s.txt' % (cell, p['bank'], p['plant'])
    open(inp, 'w').write('\n'.join(buf) + '\n')
    t = time.perf_counter()
    r = subprocess.run([exe, 'tmp/sk.txt', '1'] + extra, stdin=open(inp), capture_output=True, text=True)
    print(p['bank'], p['plant'], r.stdout.strip().splitlines()[0], round(time.perf_counter() - t, 2), flush=True)
