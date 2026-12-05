"""Frozen W418 paths and settings, with the original W384 implementation on path."""

from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'scripts/work/W384'))

from settings384 import CHARTS, DEPTH, DIRECTIONS, FIT, FIT_ROWS, LAWS, PAIRS, P, RESERVE
from model import CpuCap, cpu_cap, pin, read_json, repair_cells, write_json

BULK = ROOT / 'generated/work_W418'
RESULTS = ROOT / 'results/work/W418'
NOTE = ROOT / 'notes/work/WORK_W418.md'
PREVIOUS = ROOT / 'results/work/W384'
SEED = 20261205418
CPU = 75
REFERENCES = ('mixed', 'distinct_rows')
CANDIDATES = ('reserve', 'reserve_hard')
KINDS = ('affine', 'hard', 'invisible', 'strict')
PHASES = {'development': 12, 'holdout': 24}
