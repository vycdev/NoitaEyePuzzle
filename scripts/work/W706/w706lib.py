"""W706 driver helpers: run cert.exe on a packet and verify its answer independently."""
import os
import subprocess
import tempfile
import time
from verify import verify_proof, replay_key, legal_actions, VerifyFail, Timeout

HERE = os.path.dirname(os.path.abspath(__file__))
EXE = os.path.join(HERE, 'cert2.exe')


def run_cert(n, readers, menu, safe, panels, cap=10.0, probe=True, proof_dir=None, keep_proof=None, verify_cap=10.0, bj=True, proof=True):
    readers = list(readers)
    doms = [legal_actions(r, menu, readers, safe) for r in readers]
    buf = ['%d %d %d %d %.3f' % (n, len(readers), len(menu), len(panels), cap), ' '.join(map(str, readers))]
    for d in doms:
        buf.append(' '.join(map(str, [len(d)] + d)))
    for q in menu:
        buf.append(' '.join(map(str, q)))
    for w in panels:
        buf.append(' '.join(map(str, [len(w)] + list(w))))
    fd, ppath = tempfile.mkstemp(suffix='.proof', dir=proof_dir or HERE)
    os.close(fd)
    t = time.perf_counter()
    p = subprocess.run([EXE, ppath if proof else '-', '1' if probe else '0', '1' if bj else '0'], input='\n'.join(buf) + '\n', capture_output=True,
                       text=True, timeout=cap * 3 + 30)
    wall = time.perf_counter() - t
    lines = p.stdout.strip().splitlines()
    head = lines[0].split()
    out = {'status': head[0], 'wall': round(wall, 3)}
    for kv in head[1:]:
        k, v = kv.split('=')
        out[k] = float(v) if '.' in v else int(v)
    if out['status'] == 'open':
        fmap = {}
        for kv in lines[1].split()[1:]:
            r, a = map(int, kv.split(':'))
            if a >= 0:
                fmap[r] = a
        out['f'] = fmap
        out['replay'] = replay_key(panels, readers, menu, fmap, n)
        out['legal'] = all(a in legal_actions(r, menu, readers, safe) for r, a in fmap.items())
    elif out['status'] == 'closed':
        with open(ppath) as fh:
            plines = fh.read().splitlines()
        out['proof_lines'] = len(plines)
        try:
            v = verify_proof(plines, n, readers, menu, safe, panels, time_cap=verify_cap)
            out['verified'] = True
            out['verify'] = v
        except VerifyFail as e:
            out['verified'] = False
            out['verify_error'] = str(e)
        except Timeout:
            out['verified'] = None
            out['verify_error'] = 'timeout'
        if keep_proof:
            os.replace(ppath, keep_proof)
    if os.path.exists(ppath):
        os.remove(ppath)
    return out
