"""W729 driver: cert5 (search, skeleton certificate) + vcert (independent verifier) + Python physical replay."""
import os, subprocess, tempfile, time
from verify import replay_key, legal_actions

HERE = os.path.dirname(os.path.abspath(__file__))
CERT = os.path.join(HERE, 'cert5.exe')
VER = os.path.join(HERE, 'vcert.exe')


def write_input(path, n, readers, menu, safe, panels, cap):
    doms = [legal_actions(r, menu, readers, safe) for r in readers]
    buf = ['%d %d %d %d %.3f' % (n, len(readers), len(menu), len(panels), cap), ' '.join(map(str, readers))]
    buf += [' '.join(map(str, [len(d)] + d)) for d in doms]
    buf += [' '.join(map(str, q)) for q in menu]
    buf += [' '.join(map(str, [len(w)] + list(w))) for w in panels]
    with open(path, 'w') as fh:
        fh.write('\n'.join(buf) + '\n')


def run(n, readers, menu, safe, panels, cap=10.0, vcap=10.0, workdir=None, keep=None):
    readers = list(readers)
    wd = workdir or tempfile.mkdtemp(dir=os.path.join(HERE, 'tmp'))
    inp = os.path.join(wd, 'in.txt'); skp = os.path.join(wd, 'sk.txt')
    write_input(inp, n, readers, menu, safe, panels, cap)
    t = time.perf_counter()
    with open(inp) as fh:
        p = subprocess.run([CERT, skp, '1', os.environ.get('W729_HEUR', '2')], stdin=fh, capture_output=True, text=True, timeout=cap * 3 + 60)
    out = {'solve_wall': round(time.perf_counter() - t, 3)}
    lines = p.stdout.strip().splitlines()
    head = lines[0].split()
    out['status'] = head[0]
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
        t = time.perf_counter()
        v = subprocess.run([VER, inp, skp, '1' if safe else '0', str(vcap)], capture_output=True, text=True,
                           timeout=vcap * 3 + 60)
        vh = v.stdout.strip().split()
        out['verify'] = vh[0]
        out['verify_detail'] = v.stdout.strip()
        out['verify_wall'] = round(time.perf_counter() - t, 3)
        if keep:
            os.replace(skp, keep)
    for f in (inp, skp):
        if os.path.exists(f):
            os.remove(f)
    if workdir is None:
        os.rmdir(wd)
    return out
