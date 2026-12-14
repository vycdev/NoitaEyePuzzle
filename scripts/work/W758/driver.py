"""Packet builder and runner for scan.exe (impl 1) and check.exe (impl 2)."""
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent


def exe(name):
    """Compiled helper: generated/work_W758 in the repository, else next to the scripts (agent folder)."""
    from w758lib import WORK
    for d in (WORK, HERE):
        for n in (name + '.exe', name):
            if (d / n).exists():
                return d / n
    raise FileNotFoundError(name + ': compile scan.cpp/check.cpp first (see WORK_W758.md)')


def packet(N, widths, maxb, pans, blocks):
    """pans: list of (bar, glyphs); blocks: list of (B, state, law 'R'/'F', d0, d1)."""
    out = [f'{N} {len(widths)} ' + ' '.join(map(str, widths)) + f' {maxb}', str(len(pans))]
    for bar, gl in pans:
        out.append(f'{bar} {len(gl)} ' + ' '.join(map(str, gl)))
    out.append(str(len(blocks)))
    for B, st, law, d0, d1 in blocks:
        out.append(' '.join(map(str, B)) + f' {st} {0 if law == "R" else 1} {d0} {d1}')
    return '\n'.join(out) + '\n'


def parse(line, nw):
    f = line.split()
    blk, d, ks = int(f[0]), int(f[1]), int(f[2])
    kq = (int(f[3], 16) << 64) | int(f[4], 16)
    res = f[5:5 + nw]
    os_ = int(f[5 + nw])
    oq = (int(f[6 + nw], 16) << 64) | int(f[7 + nw], 16)
    gf, of, br = int(f[8 + nw], 16), int(f[9 + nw], 16), int(f[10 + nw])
    return dict(blk=blk, d=d, clique=ks, kmask=kq, res=res, ov=os_, omask=oq, gfp=gf, ofp=of, branches=br)


def run(exe, text, nw, out_path=None):
    if out_path is None:
        r = subprocess.run([str(exe)], input=text, capture_output=True, text=True)
        if r.returncode != 0:
            raise RuntimeError(r.stderr)
        return [parse(l, nw) for l in r.stdout.splitlines()]
    with open(out_path, 'w') as f:
        r = subprocess.run([str(exe)], input=text, stdout=f, stderr=subprocess.PIPE, text=True)
    if r.returncode != 0:
        raise RuntimeError(r.stderr)
    return out_path
