"""Fixed-core local edits, marker nomination, and physical-site counting."""

from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
import sys
from typing import NamedTuple


ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / 'scripts/work/W074'))
from screen import read_atlas


class Edge(NamedTuple):
    id: str
    side: str
    bodies: tuple
    core: tuple
    starts: tuple
    chart: dict
    width: int = 12


class Trial(NamedTuple):
    edge: Edge
    edited: int
    position: int
    marker: int
    scores: tuple  # Identity, deletion, deletion plus swap, swap with marker kept.


WIDTH = 12
KEEP = 11
PRIMARY_POSITIONS = range(8)
TRAIN_LAST = 'P05'


def atlas_entries():
    return [(id_, (src, lo, lo + width), (dst, hi, hi + width))
            for id_, src, lo, dst, hi, width in read_atlas()]


def build_edges(packet, entries):
    edges = []
    excluded = []
    for id_, source, target in entries:
        bodies = (source[0], target[0])
        core = (tuple(source[1:]), tuple(target[1:]))
        spans = [packet[body][lo:hi] for body, (lo, hi) in zip(bodies, core)]
        arrows = set(zip(*spans))
        chart = dict(arrows)
        assert len(arrows) == len(chart) == len(set(chart.values()))
        for side in ('left', 'right'):
            starts = tuple(lo - WIDTH if side == 'left' else hi for lo, hi in core)
            if all(0 <= start <= len(packet[body]) - WIDTH
                   for body, start in zip(bodies, starts)):
                edges.append(Edge(id_, side, bodies, core, starts, chart))
            else:
                excluded.append((id_, side, starts))
    return edges, excluded


def take_nearest(items, side, keep=KEEP):
    return items[-keep:] if side == 'left' else items[:keep]


def layouts(side, index, width=WIDTH):
    identity = list(range(width))
    swap = identity.copy()
    swap[index + 1], swap[index + 2] = swap[index + 2], swap[index + 1]
    delete = identity[:index] + identity[index + 1:]
    combined = swap[:index] + swap[index + 1:]
    return tuple(tuple(take_nearest(order, side, width - 1))
                 for order in (identity, delete, combined, swap))


def iter_trials(packet, edges, positions=PRIMARY_POSITIONS):
    for edge in edges:
        halos = [packet[body][lo:lo + WIDTH] for body, lo in zip(edge.bodies, edge.starts)]
        base_orders = take_nearest(list(range(WIDTH)), edge.side)
        base_left = [halos[0][i] for i in base_orders]
        base_right = [halos[1][i] for i in base_orders]
        forward = edge.chart.get
        baseline = sum(forward(x) == y for x, y in zip(base_left, base_right))
        visit = positions(edge.side) if callable(positions) else positions
        for edited in (0, 1):
            for index in visit:
                orders = layouts(edge.side, index)
                scores = [baseline]
                for order in orders[1:]:
                    if edited == 0:
                        pairs = zip((halos[0][i] for i in order), base_right)
                    else:
                        pairs = zip(base_left, (halos[1][i] for i in order))
                    scores.append(sum(forward(x) == y for x, y in pairs))
                yield Trial(edge, edited, index, halos[edited][index], tuple(scores))


def lift(trial):
    return trial.scores[2] - trial.scores[1]


def reversal_hit(trial):
    identity, deletion, combination, _ = trial.scores
    return combination >= identity + 2 and combination > deletion


def share_cells(a, b):
    return any(body_a == body_b and lo_a < lo_b + b.edge.width and lo_b < lo_a + a.edge.width
               for body_a, lo_a in zip(a.edge.bodies, a.edge.starts)
               for body_b, lo_b in zip(b.edge.bodies, b.edge.starts))


def physical_groups(trials):
    groups = []
    for trial in trials:
        joined = [group for group in groups if any(share_cells(trial, other) for other in group)]
        separate = [group for group in groups if group not in joined]
        groups = separate + [[trial] + [other for group in joined for other in group]]
    return groups


def disjoint_witnesses(groups):
    # The held-out catalogue contains four bodies, so no packing can exceed two.
    assert len({body for group in groups for hit in group for body in hit.edge.bodies}) <= 4
    for first, second in combinations(groups, 2):
        for a in first:
            for b in second:
                if set(a.edge.bodies).isdisjoint(b.edge.bodies):
                    return [a, b]
    return groups[0][:1] if groups else []


def evaluate_trials(trials, supplied_rank=None, is_hit=reversal_hit):
    training = defaultdict(list)
    heldout = defaultdict(list)
    rivals = {'training': Counter(), 'heldout': Counter()}
    for trial in trials:
        is_train = trial.edge.id <= TRAIN_LAST
        counts = rivals['training' if is_train else 'heldout']
        identity, deletion, combination, swap = trial.scores
        counts['candidates'] += 1
        counts['delete_gain_ge_2'] += deletion >= identity + 2
        counts['combine_gain_ge_2'] += combination >= identity + 2
        counts['swap_gain_ge_2'] += swap >= identity + 2
        hit = is_hit(trial)
        counts['reversal_specific'] += hit
        if hit:
            (training if is_train else heldout)[trial.marker].append(trial)

    train_scores = [sum(max(map(lift, group)) for group in physical_groups(training[rank]))
                    for rank in range(83)]
    selected = train_scores.index(max(train_scores)) if supplied_rank is None else supplied_rank
    groups = physical_groups(heldout[selected])
    witnesses = disjoint_witnesses(groups)
    return {
        'nominee': selected,
        'nomination_score': train_scores[selected],
        'training_scores': train_scores,
        'rivals': rivals,
        'training': dict(training),
        'heldout': dict(heldout),
        'heldout_groups': groups,
        'witnesses': witnesses,
        'statistic': len(witnesses),
    }


def trial_key(trial):
    return trial.edge.id, trial.edge.side, trial.edited, trial.position


def describe(packet, trial):
    edge = trial.edge
    alignments = []
    sequences = [packet[body] for body in edge.bodies]
    orders = layouts(edge.side, trial.position, edge.width)
    for order, score in zip(orders, trial.scores):
        sides = [orders[0]] * 2
        sides[trial.edited] = order
        matches = []
        for (i, j) in zip(*sides):
            a, b = edge.starts[0] + i, edge.starts[1] + j
            x, y = sequences[0][a], sequences[1][b]
            if edge.chart.get(x) == y:
                matches.append((a, b, x, y))
        assert len(matches) == score
        alignments.append(matches)
    return {'passage': edge.id, 'side': edge.side, 'bodies': edge.bodies,
            'halo_starts': edge.starts, 'halo_width': edge.width, 'edited_body': edge.bodies[trial.edited],
            'marker_position': edge.starts[trial.edited] + trial.position,
            'marker': trial.marker, 'scores': trial.scores, 'core_matches': alignments}
