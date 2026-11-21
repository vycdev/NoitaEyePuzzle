"""Guard archived Noita practice copy classes and retract failed clues in E+P."""
from itertools import combinations
from pathlib import Path
import sys
from unittest.mock import patch

from pysat.solvers import Cadical300

from cl1466_engine import load_case
from ct1544_worker import ARM
import kn25_1493_eager as eager
from sc1409_replay_io import read, write
from sc1409_replay_sat import FALSE, TRUE, awake

WORK = Path('generated/sc1556')
OUT = Path('results/softclass360_1556_20261121')


def local_case(packet):
    case = load_case(packet)
    case.lm, case.source_model = (str(WORK / 'assets' / Path(p).name)
                                  for p in (case.lm, case.source_model))
    return case


def star(groups):
    return {(tuple(group[0]), tuple(cell)) for group in groups for cell in group[1:]}


def class_pairs(group):
    return set(combinations(map(tuple, group), 2))


def partition_spec(groups, background, windows):
    assert groups == sorted(groups) and all(g == sorted(g) and len(g) > 1 for g in groups)
    cells = [tuple(c) for g in groups for c in g]
    assert len(cells) == len(set(cells))
    hard = star(background)
    assert hard <= star(groups), 'Hard background must be a subset of the archived star edges'
    near = set()
    for w in windows:
        for offset in range(w['n']):
            if min(offset, w['n'] - 1 - offset) < 4:
                a = (w['i'], w['s'] + offset)
                b = (w['j'], w['t'] + offset)
                near.add(tuple(sorted((a, b))))
    rows = []
    for index, group in enumerate(groups):
        hard_members = [cell for cell in group[1:] if (tuple(group[0]), tuple(cell)) in hard]
        rows.append(dict(index=index, cells=group, hard_members=hard_members,
                         near_edge_pairs=len(near & class_pairs(group))))
    return rows


def add_classes(model, rows):
    """Emit the archived stars in order, allocating a guard only for soft edges."""
    if model.names is None:
        return {}
    selectors = {}
    formula = model.formula
    with formula.section('copy_ties'):
        for row in rows:
            (body, time), *partners = row['cells']
            hard = row['hard_members']
            guard = formula.fresh() if len(hard) < len(partners) else TRUE
            if guard != TRUE:
                selectors[row['index']] = guard
            anchor = model.letters[model.paths[body][time + 1]]
            for b, t in partners:
                other = model.letters[model.paths[b][t + 1]]
                enabled = TRUE if [b, t] in hard else guard
                for letter in sorted(anchor.keys() | other.keys()):
                    formula.equality(enabled, anchor.get(letter, FALSE), other.get(letter, FALSE))
    return selectors


def mask(selectors, dropped):
    return [-lit if idx in dropped else lit for idx, lit in selectors.items()]


class RetractionSolver(Cadical300):
    """Supply assumptions to the frozen loop and consume its pre-certificate UNSATs."""

    def __init__(self, classes, journal, invoked, pilot):
        super().__init__()
        self.classes = classes
        self.journal = journal
        self.invoked = invoked
        self.pilot = pilot
        self.selectors = {}
        self.dropped = set()
        self.events = []
        self.feasible_at = None
        self.hard_unsat_at = None
        self.projection_seconds = None

    def save(self):
        write(self.journal, dict(selectors=self.selectors, events=self.events,
                                 first_feasible_seconds=self.feasible_at,
                                 hard_unsat_seconds=self.hard_unsat_at,
                                 projection_seconds=self.projection_seconds))

    def solve_limited(self):
        chosen = mask(self.selectors, self.dropped)
        result = super().solve_limited(assumptions=chosen)
        if result is None or self.feasible_at is not None:
            return result
        elapsed = awake() - self.invoked
        if result is True:
            self.feasible_at = elapsed
            self.save()
            return True
        core = set(self.get_core() or ())
        if not core:
            self.hard_unsat_at = elapsed
            self.save()
            return False
        active = {lit: idx for idx, lit in self.selectors.items() if idx not in self.dropped}
        assert core <= active.keys()
        candidates = [self.classes[active[lit]] for lit in core]
        row = min(candidates, key=lambda c: (-c['near_edge_pairs'], -len(c['cells']), c['index']))
        idx = row['index']
        self.dropped.add(idx)
        self.events.append(dict(index=idx, seconds=elapsed, failed_classes=sorted(active[lit] for lit in core),
                                near_edge_pairs=row['near_edge_pairs'], size=len(row['cells'])))
        if self.pilot and len(self.events) == 101:
            # Use the full selectable-class count as a conservative projection.
            self.projection_seconds = elapsed * len(self.selectors) / len(self.events)
        self.save()
        if self.pilot and self.projection_seconds is not None and self.projection_seconds > 600:
            raise PilotRateLimit
        return None


class PilotRateLimit(Exception):
    pass


def search(packet, root, classes, output, journal, deadline, invoked, pilot):
    started = awake()
    rows = read(classes)
    base = eager.build
    solver = RetractionSolver(rows, Path(journal), invoked, pilot)

    def build(active, case, root, arm):
        encoding = base(active, case, root, arm)
        active.selectors = add_classes(encoding, rows)
        active.save()
        return encoding

    try:
        with patch.object(eager, 'Cadical300', lambda: solver), patch.object(eager, 'build', build):
            eager.solve(local_case(packet), read(root), Path(output), deadline,
                        1 if pilot else 400, started, invoked, ARM)
    except PilotRateLimit:
        return


if __name__ == '__main__':
    packet, root, classes, output, journal, deadline, invoked, mode = sys.argv[1:]
    search(packet, root, classes, output, journal, float(deadline), float(invoked), mode == 'pilot')
