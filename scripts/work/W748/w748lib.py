"""Job building, native runs, arms and synthetic instances for W748."""
import itertools as it
import random
import subprocess
from pathlib import Path

import w748data as d
from check import Phys, Checker, replay_witness

HERE = Path(__file__).resolve().parent
EXE = HERE / 'solve.exe'
GEN = HERE / 'generated'
GEN.mkdir(exist_ok=True)


def inverse(p):
    q = [0] * len(p)
    for i, v in enumerate(p):
        q[v] = i
    return q


def tables(rows, m, n):
    """rows = gather rows (inverse of raw for scatter). rank = inv[h][y]."""
    maps = [None, list(range(n))]
    for j in range(2, 2 << m):
        maps.append([maps[j // 2][i] for i in rows[j % 2]])
    return [None] + [inverse(x) for x in maps[1:]]


def slots(B, prev, wire):
    out = []
    for g in wire:
        L = [c for c in B if c != prev]
        out.append(L.index(g))
        prev = g
    return out


def job(inv, m, ys, copies, cap, nodelimit, cpu, cert='-'):
    n = len(inv[1])
    parts = [f'{m} {cap} {nodelimit} {cpu} {cert}']
    for h in range(1, 2 << m):
        row = list(inv[h]) + [0] * (82 - n)
        parts.append(' '.join(map(str, row)))
    parts.append(str(len(ys)))
    for y in ys:
        parts.append(f'{len(y)} ' + ' '.join(map(str, y)))
    parts.append(str(len(copies)))
    for a, b, t in copies:
        parts.append(f'{a} {b} {t}')
    return '\n'.join(parts) + '\n'


def native(text, timeout=None):
    out = subprocess.run([str(EXE)], input=text, capture_output=True, text=True, timeout=timeout)
    assert out.returncode == 0, (out.returncode, out.stderr)
    lines = out.stdout.split('\n')
    head = lines[0].split()
    res = dict(status=int(head[0]), nodes=int(head[1]), cap_leaves=int(head[2]),
               copy_leaves=int(head[3]), max_depth=int(head[4]), cpu=float(head[5]))
    if res['status'] == 1:
        res['bits'] = list(map(int, lines[1].split()))
    return res


class Instance:
    """A decision instance: deck B, raw rows, direction, previous, width, payload wires per panel,
    copies (pa, pb, t), capacity."""

    def __init__(self, B, raw_rows, direction, prev0, m, wires, copies, cap):
        self.B, self.raw, self.direction, self.prev0, self.m = list(B), raw_rows, direction, prev0, m
        self.wires, self.copies, self.cap = [list(w) for w in wires], list(copies), cap
        n = len(B) - 1
        rows = raw_rows if direction == 'g' else [inverse(r) for r in raw_rows]
        self.inv = tables(rows, m, n)
        self.ys = [slots(B, prev0, w) for w in self.wires]
        self.phys = Phys(B, raw_rows, direction, None, m, previous0=prev0)

    def run(self, nodelimit, cpu, cert='-'):
        return native(job(self.inv, self.m, self.ys, self.copies, self.cap, nodelimit, cpu, cert))

    def checker(self):
        return Checker(self.phys, self.wires, self.copies, self.cap)

    def brute(self):
        """Exhaustive over rank states {unused,0,1}; True iff some assignment decodes all panels."""
        n = len(self.B) - 1
        for states in it.product((None, 0, 1), repeat=n):
            if sum(s is not None for s in states) > self.cap:
                continue
            bits = {r: s for r, s in enumerate(states) if s is not None}
            try:
                replay_witness(self.phys, self.wires, self.copies, bits, self.cap)
                return True
            except AssertionError:
                continue
        return False


def eye_instance(cell, arm, cap=37):
    """arm: A both full; E E1 full + W1 through c49; W W1 full + E1 through c49; P both through c49; N all nine."""
    ws = d.wires()
    s = cell.start
    pay = [w[s:] for w in ws]
    cut = 50 - s
    if arm == 'A':
        panels = [pay[0], pay[1]]
    elif arm == 'E':
        panels = [pay[0], pay[1][:cut]]
    elif arm == 'W':
        panels = [pay[0][:cut], pay[1]]
    elif arm == 'P':
        panels = [pay[0][:cut], pay[1][:cut]]
    elif arm == 'N':
        panels = pay
    copies = [(0, 1, k - s) for k in d.COPY]
    raw = d.deal(d.STOPS[cell.stop])[1]
    return Instance(cell.B, raw, cell.direction, cell.previous(), cell.m, panels, copies, cap)


CEXE = HERE / 'certcheck.exe'


def certcheck(inst, cert, K=4):
    """Run the C++ independent checker (physical lists, glyph inputs). Returns its output line."""
    parts = [f'{inst.m} {inst.cap} {inst.prev0} {0 if inst.direction == "g" else 1} {K} {len(inst.B)}',
             ' '.join(map(str, inst.B))]
    for r in inst.raw:
        parts.append(' '.join(map(str, r)))
    parts.append(str(len(inst.wires)))
    for w in inst.wires:
        parts.append(f'{len(w)} ' + ' '.join(map(str, w)))
    parts.append(str(len(inst.copies)))
    for a, b, t in inst.copies:
        parts.append(f'{a} {b} {t}')
    out = subprocess.run([str(CEXE), cert], input='\n'.join(parts) + '\n', capture_output=True, text=True)
    return out.stdout.strip()
