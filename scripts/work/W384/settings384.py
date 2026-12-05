"""Frozen W384 menus and artifact paths."""

from itertools import combinations
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
W352 = ROOT / 'scripts/work/W352'
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(W352))

from model import DEPTH, DIRECTIONS, FIT, LAWS, P, RESERVE, pin, read_json
from w335 import charts

BULK = ROOT / 'generated/work_W384'
RESULTS = ROOT / 'results/work/W384'
NOTE = ROOT / 'notes/work/WORK_W384.md'
SEED = 20261205384
GROUPS = 24
PROPOSALS = 256
UNIFORM_PROPOSALS = 192
TICKET_CPU = 30
ARMS = ('mixed', 'distinct_rows')
KINDS = ('hard', 'strict', 'invisible')
CHARTS = charts(P)
PAIRS = tuple(combinations(range(P), 2))
FIT_ROWS = tuple(x for x, _ in FIT)


def sources():
    paths = [HERE / name for name in ('settings384.py', 'preflight.py', 'plant.py', 'solve384.py', 'replay384.py')]
    dependencies = {
        'W038': ('qualify', 'verify'),
        'W076': ('allocation', 'linear', 'orientation', 'qualify', 'replay', 'six_cell',
                 'six_cell_replay', 'sparse_dose'),
        'W130': ('algebra', 'family', 'fixed_queries', 'hyperbola', 'independent_replay',
                 'near_alternatives', 'partial', 'partial_replay', 'screen'),
        'W289': ('protocol',),
        'W317': ('common', 'fit', 'queries', 'w317_replay', 'w317_reveal'),
        'W335': ('audit335', 'follow335', 'plant335', 'probe335', 'tiny335', 'w335'),
        'W352': ('balanced', 'geometry', 'model', 'schedule', 'tiny', 'w352_replay'),
    }
    paths.extend(ROOT / f'scripts/work/{week}/{name}.py'
                 for week, names in dependencies.items() for name in names)
    return [pin(path) for path in paths]


def committed_inputs():
    commit = read_json(BULK / 'commitment.json')
    assert commit['sources'] == sources()
    return commit, read_json(BULK / 'input.json', commit['input_sha256'])
