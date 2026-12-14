"""Driver for scan764.exe (stage 1, quarter-test forced one-copy entries over a phase range) plus a scalar twin."""
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXE = os.environ.get("W764_SCAN", str(HERE / ("scan764.exe" if os.name == "nt" else "scan764")))
P = 2147483647
G = 16807


def make_input(cons, T, p, g, direction, k0, k1, thr, chunk):
    lines = [f"{p} {g} {direction} {k0} {k1} {thr} {chunk} {T} {len(cons)}"]
    for e in sorted(cons):
        v = cons[e]
        lines.append(f"{e} {len(v)} " + " ".join(f"{y} {t}" for y, t in v))
    return "\n".join(lines) + "\n"


def run(cons, T, direction=0, k0=0, k1=P - 1, thr=37, chunk=1 << 22, p=P, g=G):
    txt = make_input(cons, T, p, g, direction, k0, k1, thr, chunk)
    r = subprocess.run([EXE], input=txt, capture_output=True, text=True, check=True)
    lines = r.stdout.splitlines()
    assert lines[0].startswith("HIST")
    hist = [int(x) for x in lines[0].split()[1:]]
    h2 = lines[1].split()
    kept_n, overflow, secs = int(h2[1]), int(h2[3]), float(h2[5])
    kept = [tuple(int(x) for x in ln.split()) for ln in lines[2:]]
    assert len(kept) == kept_n
    return {"hist": hist, "kept": kept, "overflow": overflow, "secs": secs}


def scalar_fq(cons, sigma, p=P, g=G, T=None):
    """Independent scalar count (direct definition over all visit pairs)."""
    T = T or (1 + max(t for v in cons.values() for _, t in v))
    dr, s = [], sigma
    for _ in range(T):
        s = g * s % p
        dr.append(s)
    n = 0
    for e, vis in cons.items():
        hit = False
        for i, (yi, ti) in enumerate(vis):
            if not 4 * dr[ti] > 3 * p:
                continue
            for j, (yj, tj) in enumerate(vis):
                if j != i and yi <= yj and 4 * dr[tj] < p:
                    hit = True
                    break
            if hit:
                break
        n += hit
    return n


def primitive_root(p):
    q, f, x = p - 1, [], 2
    while x * x <= q:
        if q % x == 0:
            f.append(x)
            while q % x == 0:
                q //= x
        x += 1
    if q > 1:
        f.append(q)
    for g in range(2, p):
        if all(pow(g, (p - 1) // r, p) != 1 for r in f):
            return g
    raise ValueError
