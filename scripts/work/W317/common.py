"""Shared packet format and fixed W317 settings."""

import signal
import sys
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/work/W289'))
from protocol import HELD, P, charts, pin, read_json, relabel, stencil, write_json

BULK = ROOT / 'generated/work_W317'
RESULTS = ROOT / 'results/work/W317'
TRADE = ROOT / 'results/work/W130/trade_cover.json'
FIT = stencil(P, (1,), range(1, 13))
DIRECTIONS = ((1, 0), (-1, 0), (0, 1), (0, -1))
SEED = 20261204317
CPU_CAP = 90


class CpuCap(Exception):
    pass


def hit_cap(_signum, _frame):
    raise CpuCap


@contextmanager
def cpu_cap(seconds):
    previous = signal.signal(signal.SIGPROF, hit_cap)
    signal.setitimer(signal.ITIMER_PROF, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, previous)


def shifted(cell, delta, p):
    return tuple((a + b) % p for a, b in zip(cell, delta))


def repair_cells(cells, repair, p, directions=DIRECTIONS):
    if not repair:
        return cells
    i, direction = divmod(repair - 1, len(directions))
    return cells[:i] + (shifted(cells[i], directions[direction], p),) + cells[i + 1:]


def label_domains(words, width):
    domains = [set() for _ in range(width)]
    for word in words:
        for i, z in enumerate(word):
            domains[i].add(z)
    return [sorted(domain) for domain in domains]
