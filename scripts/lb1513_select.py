"""Known-prefix and pool-median calibration for the frozen puzzle score table."""
from dataclasses import dataclass
from statistics import median

import numpy as np

from lb1510_select import unanimous
from lb1510_sources import pooled_model
from lb1513_run import OUT, checkpoint, headroom, pin
from lo1505_common import agreement, summary

GRID = tuple(step / 20 for step in range(161))
MINIMUM = 1007
EXACT = 1027
RADIUS = 20


def distance(left, right):
    return sum(x != y for x, y in zip(left['flat'], right['flat'], strict=True))


def prefix_mean(case, model):
    total, count = 0.0, 0
    for line in case.crib:
        length = next((i for i, x in enumerate(line) if x is None), len(line))
        assert all(x is None for x in line[length:])
        for term in model.terms(line[:length], 5):
            total += term
            count += 1
    assert count
    return total / count


@dataclass
class Comparison:
    suite: str
    label: str
    kind: str
    pilot_qualifying: bool
    best_pool_correct: int | None
    certificates: int
    prefix: float
    median: float | None
    top: dict | None
    far_gap: float | None
    off: dict
    on: dict

    def pick(self, delta, mu, mode):
        if self.top is None:
            return self.off
        relative = self.top['S'] - getattr(self, mode)
        eligible = relative >= -delta and (self.far_gap is None or mu < self.far_gap)
        return self.on if eligible else self.off


def compare(view, table):
    model = pooled_model(view.case, table)
    baseline = {lang: item[0] for lang, item in view.c1.items()}
    top = view.top
    gap = min((top['S'] - row['S'] for row in view.pool if distance(top, row) > RADIUS), default=None)
    best = max((agreement(row, view.truth) for row in view.pool), default=None) if view.truth else None
    return Comparison(view.suite, view.label, view.kind, view.pilot_qualifying, best, len(view.pool),
                      prefix_mean(view.case, model), median(row['S'] for row in view.pool) if top else None,
                      summary(top, 'M', view.truth) if top else None, gap,
                      summary(*unanimous(baseline), view.truth),
                      summary(*unanimous(baseline | {'M': top}), view.truth))


def wrong(row, pick):
    return 'text_sha256' in pick and (row.kind != 'full' or pick['correct'] < MINIMUM)


def pilot_exact(row, pick):
    return row.suite == 'opened' and row.kind == 'full' and row.pilot_qualifying and pick['correct'] == EXACT


def profile(comparisons, mode):
    grid = np.array(GRID)
    shape = (len(grid), len(grid))
    errors = np.zeros(shape, dtype=np.int16)
    exact = np.zeros(shape, dtype=np.int16)
    for row in comparisons:
        errors += int(wrong(row, row.off))
        exact += int(pilot_exact(row, row.off))
        if row.top is None:
            continue
        take = (row.top['S'] - getattr(row, mode) >= -grid[:, None]) & (
            np.ones(shape, dtype=bool) if row.far_gap is None else grid[None, :] < row.far_gap)
        errors += take * (int(wrong(row, row.on)) - int(wrong(row, row.off)))
        exact += take * (int(pilot_exact(row, row.on)) - int(pilot_exact(row, row.off)))

    def winning_pair(condition):
        ds, ms = np.nonzero(condition)
        if not len(ds):
            return None
        di = int(ds[-1])
        mi = int(ms[ds == di][0])
        delta, mu = GRID[di], GRID[mi]
        picks = [(row, row.pick(delta, mu, mode)) for row in comparisons]
        wrongs = [dict(suite=row.suite, label=row.label, kind=row.kind, **pick)
                  for row, pick in picks if wrong(row, pick)]
        opened = {row.label: dict(certificates=row.certificates, best_pool_correct=row.best_pool_correct,
                                  u2=pick) for row, pick in picks if row.suite == 'opened'
                  and row.kind in {'full', 'shuffle'}}
        assert len(wrongs) == errors[di, mi]
        assert sum(pilot_exact(row, pick) for row, pick in picks) == exact[di, mi]
        return dict(delta=delta, mu=mu, exact=int(exact[di, mi]), wrong=len(wrongs), wrongs=wrongs,
                    opened=opened,
                    archive_qualifying=sum(row.suite == 'archive' and row.kind == 'full'
                                           and (pick['correct'] or 0) >= MINIMUM for row, pick in picks),
                    archive_truth_removed_picks=sum(row.suite == 'archive' and row.kind == 'truth_removed'
                                                    and 'text_sha256' in pick for row, pick in picks),
                    opened_truth_removed_picks=sum(row.suite == 'opened' and row.kind == 'truth_removed'
                                                   and 'text_sha256' in pick for row, pick in picks),
                    shuffle_picks=sum(row.kind == 'shuffle' and 'text_sha256' in pick for row, pick in picks))

    frontier = []
    for count in map(int, np.unique(exact)):
        level = exact == count
        minimum = int(errors[level].min())
        frontier.append(winning_pair(level & (errors == minimum)))
    return dict(safe_pairs=int(np.count_nonzero(errors == 0)),
                selected=winning_pair(errors == 0), frontier=frontier)


def stage1(replayed):
    headroom(240)
    views, table = replayed
    protocol = pin(OUT / 'CALIBRATION_PROTOCOL.md')
    checkpoint('STAGE1_START', status='RUNNING', protocol=protocol, pairs=len(GRID) ** 2)
    comparisons = [compare(view, table) for view in views]
    exact_opportunities = sum(row.suite == 'opened' and row.kind == 'full' and row.pilot_qualifying
                              for row in comparisons)
    assert exact_opportunities == 3
    primary = profile(comparisons, 'prefix')
    companion = profile(comparisons, 'median')
    selected = primary['selected']
    qualified = bool(selected and selected['exact'] >= 2)
    inevitable = [vars(row) for row in comparisons if wrong(row, row.off) and wrong(row, row.on)]
    opened = [vars(row) for row in comparisons if row.suite == 'opened']
    checkpoint('STAGE1', status='QUALIFIED' if qualified else 'FAIL',
               protocol=protocol, stage0=pin(OUT / 'STAGE0.json'), views=len(views),
               exact_opportunities=exact_opportunities, primary=primary, prefix_free=companion,
               inevitable_wrong_views=inevitable, opened_views=opened)
    if not qualified:
        checkpoint('STAGE2', status='UNOPENED', reason='The calibration pilot did not qualify a zero-wrong U2 rule.')
