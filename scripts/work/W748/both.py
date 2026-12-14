"""W748: W725's paired automaton extended so that BOTH tails after c49 are kept (E1 and W1 queries interleaved
position by position), instead of retaining only one panel. Run with python -B from this folder.
Engines: W725's copy.cpp (modular-sum residues) and copy_audit.cpp (XOR residues), compiled unchanged.
Machines: forward pack (pack_both) and independent backward construction (alternate_both), which must be
equivalent; the forward machine goes to copy.cpp and the backward one to copy_audit.cpp."""
import itertools as it
import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
W725 = HERE / 'mirror/scripts/work/W725'   # local mirror of origin/main files
if not W725.exists():
    W725 = HERE.parent / 'W725'            # inside the repository
sys.path.insert(0, str(W725))
from model import COPY, Cell, cells, physical, slots, tables, wires as eye_wires  # noqa: E402
from independent import Reference, digits  # noqa: E402
from automata import reduce_layers, equivalent, job  # noqa: E402

GEN = HERE / 'generated'
ENG = {False: GEN / 'copy.exe', True: GEN / 'copy_audit.exe'}


def fork_at(k, split=25, gap=4, length=4):
    return split <= k < split + gap or split + gap + length <= k < split + gap * 2 + length


def pack_both(c, wires, split=25, gap=4, length=4, end=50):
    x, y = [slots(c, w) for w in wires]
    inv = tables(c)
    n = 1 << c.width

    def push(h, b):
        return 2 * h + b if h < n else n + (2 * h + b) % n
    states = {(1, 1)}
    layers = []
    for j in range(max(len(x), len(y))):
        k = j + c.start
        hx, hy = j < len(x), j < len(y)
        two = fork_at(k, split, gap, length) or k >= end or not (hx and hy)
        if not two:
            part = {}
            for a, b in sorted(states):
                r = inv[a][x[j]]
                if inv[b][y[j]] == r:     # shared prefix / copied window: one letter
                    part[a, b] = (r, (push(a, 0), push(b, 0)), (push(a, 1), push(b, 1)))
            layers.append(part)
            states = {s for v in part.values() for s in v[1:]}
            continue
        if hx:
            part = {(a, b): (inv[a][x[j]], (push(a, 0), b), (push(a, 1), b)) for a, b in sorted(states)}
            layers.append(part)
            states = {s for v in part.values() for s in v[1:]}
        if hy:
            part = {(a, b): (inv[b][y[j]], (a, push(b, 0)), (a, push(b, 1))) for a, b in sorted(states)}
            layers.append(part)
            states = {s for v in part.values() for s in v[1:]}
    return reduce_layers(layers, (1, 1))


def alternate_both(c, wires, split=25, gap=4, length=4, end=50, toy=False):
    """Independent construction: literal history tuples, ranks by W725's Reference (jump-ahead positions),
    built backwards from every pair of suffixes, then renumbered forwards (as W725's alternate)."""
    ref = Reference(c, toy or len(c.B) != 83)
    a, b = [list(ref.y(w)) for w in wires]
    schedule = []
    for j in range(max(len(a), len(b))):
        k = j + c.start
        ha, hb = j < len(a), j < len(b)
        if ha and hb and not fork_at(k, split, gap, length) and k < end:
            schedule.append((a[j], b[j]))
        else:
            if ha:
                schedule.append((a[j], None))
            if hb:
                schedule.append((None, b[j]))
    clocks = [(0, 0)]
    for u, v in schedule:
        i, j = clocks[-1]
        clocks.append((min(c.width, i + (u is not None)), min(c.width, j + (v is not None))))
    levels = []
    valid = None
    for (u, v), (nu, nv) in zip(reversed(schedule), reversed(clocks[:-1])):
        layer = {}
        for h, g in it.product(it.product((0, 1), repeat=nu), it.product((0, 1), repeat=nv)):
            rs = set()
            if u is not None:
                rs.add(ref.rank(u, h))
            if v is not None:
                rs.add(ref.rank(v, g))
            if len(rs) != 1:
                continue
            children = []
            for b0 in (0, 1):
                a1 = (h + (b0,))[-c.width:] if u is not None else h
                b1 = (g + (b0,))[-c.width:] if v is not None else g
                child = (a1, b1)
                children.append(child if valid is None or child in valid else None)
            if any(children):
                layer[h, g] = (rs.pop(), *children)
        valid = layer
        levels.append(layer)
    if ((), ()) not in valid:
        return []
    current = [((), ())]
    forward = []
    for layer in reversed(levels):
        arriving = {}
        rows = []
        for h in current:
            r, s, t = layer[h]

            def child(x):
                return -1 if x is None else arriving.setdefault(x, len(arriving))
            rows.append((r, child(s), child(t)))
        forward.append(rows)
        current = list(arriving)
    remap = {i: 0 for i in range(len(current))}
    remap[-1] = -1
    for k in range(len(forward) - 1, -1, -1):
        next_rows = [(r, remap[i], remap[j]) for r, i, j in forward[k]]
        unique = list(dict.fromkeys(next_rows))
        forward[k] = unique
        remap = {j: unique.index(t) for j, t in enumerate(next_rows)}
        remap[-1] = -1
    return forward


def compile_both(c, ws, toy=False, **kw):
    a = pack_both(c, ws, **kw)
    b = alternate_both(c, ws, toy=toy, **kw)
    assert equivalent(a, b), 'machines differ'
    return a, b


def native(jobs, audit=False, timeout=None):
    raw = subprocess.run([str(ENG[audit])], input=''.join(jobs), capture_output=True, text=True, timeout=timeout)
    out = [list(map(int, s.split())) for s in raw.stdout.splitlines()]
    assert len(out) == len(jobs), raw.stderr
    return out
