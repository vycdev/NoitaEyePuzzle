"""Parallel (2 processes) run of a solver on dev packets: runpar.py exe pkfile cell lo hi cap heur"""
import json, subprocess, sys, os, time
from multiprocessing import Pool
from verify import legal_actions

def one(a):
    exe, p, cap, heur = a
    readers, menu, panels = p['R'], p['menu'], p['panels']
    doms = [legal_actions(r, menu, readers, True) for r in readers]
    buf = ['%d %d %d %d %.3f' % (83, len(readers), len(menu), len(panels), cap), ' '.join(map(str, readers))]
    buf += [' '.join(map(str, [len(d)] + d)) for d in doms]
    buf += [' '.join(map(str, q)) for q in menu]
    buf += [' '.join(map(str, [len(w)] + list(w))) for w in panels]
    inp = 'tmp/in_%d_%d_%s.txt' % (p['cell'], p['bank'], p['plant'])
    open(inp, 'w').write('\n'.join(buf) + '\n')
    r = subprocess.run([exe, '-', '1', str(heur)], stdin=open(inp), capture_output=True, text=True)
    return p['bank'], p['plant'], r.stdout.strip().splitlines()[0]

if __name__ == '__main__':
    exe, pkf, cell, lo, hi, cap, heur = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), float(sys.argv[6]), sys.argv[7]
    os.makedirs('tmp', exist_ok=True)
    pk = [p for p in json.load(open(pkf)) if p['cell'] == cell and lo <= p['bank'] <= hi]
    with Pool(2) as pool:
        for b, pl, line in pool.imap(one, [(exe, p, cap, heur) for p in pk]):
            print(b, pl, line, flush=True)
