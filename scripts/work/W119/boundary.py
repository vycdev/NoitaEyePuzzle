#!/usr/bin/env python3
"""W119 fixed-window edit screen, using the W074 catalogue and halo selection."""

import hashlib
import json
import os
import runpy
import subprocess
import sys
from collections import Counter
from dataclasses import dataclass
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LOCAL = ROOT / 'generated/work_W119'
REPLAY = os.environ.get('NOITA_W119_REPLAY')
if REPLAY:
    destination = (LOCAL / REPLAY).resolve()
    if destination.parent != LOCAL.resolve():
        raise ValueError('replay destination must be one subdirectory of generated/work_W119')
    RESULTS, GENERATED = destination / 'results', destination / 'inputs'
    RESULTS.mkdir(parents=True, exist_ok=True)
    GENERATED.mkdir(parents=True, exist_ok=True)
else:
    RESULTS, GENERATED = ROOT / 'results/work/W119', LOCAL
sys.path.insert(0, str(HERE.parent / 'W074'))

from catalogue import BRUTE, WRAPPER, selector
from flanks import free_runs
from replay import BODY_ORDER, MESSAGES, read_atlas_columns, read_json_sequences
from screen import read_ciphertext


HALO = 8
EXTENT = 16
TYPES = ('none', 'substitution', 'insertion', 'deletion')


@dataclass(frozen=True)
class Site:
    id: str
    source: tuple
    target: tuple
    side: str

    @property
    def names(self):
        return self.source[0], self.target[0]

    @property
    def key(self):
        return self.id, self.side

    def coords(self, size):
        if self.side == 'left':
            return [tuple(range(lo - 1, lo - 1 - size, -1)) for _, lo, _ in (self.source, self.target)]
        return [tuple(range(hi, hi + size)) for _, _, hi in (self.source, self.target)]

    def in_body(self, packet, size):
        return all(0 <= cells[0] < len(packet[name]) and 0 <= cells[-1] < len(packet[name])
                   for name, cells in zip(self.names, self.coords(size)))

    def core(self, packet):
        a, b = [packet[name][lo:hi] for name, lo, hi in (self.source, self.target)]
        return list(zip(a, b))

    def wholly_labeled_cells(self, size):
        return {(name, cell) for name, cells in zip(self.names, self.coords(size)) for cell in cells}


def compact_bytes(value):
    return json.dumps(value, separators=(',', ':'), sort_keys=True).encode()


def digest(value):
    return hashlib.sha256(compact_bytes(value)).hexdigest()


def file_record(path):
    blob = path.read_bytes()
    return {'path': str(path.relative_to(ROOT)), 'bytes': len(blob), 'sha256': hashlib.sha256(blob).hexdigest()}


def save(path, value, compact=False):
    content = compact_bytes(value).decode() if compact else json.dumps(value, indent=2, sort_keys=True)
    with path.open('x') as out:
        out.write(content + '\n')
    return file_record(path)


def load(path):
    return json.loads(path.read_text())


def read_bodies():
    json_framed = read_json_sequences()
    csv_framed, _ = read_ciphertext()
    assert json_framed == csv_framed
    return {name: seq[1:] for name, seq in json_framed.items()}


def open_detector():
    return subprocess.Popen(['node', str(WRAPPER)], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)


def open_brute():
    return runpy.run_path(str(BRUTE))['brute_detector']


def entries_from_rows(rows):
    return [(f'P{i:02}', (BODY_ORDER[a], lo, hi), (BODY_ORDER[b], start, end))
            for i, (a, b, lo, hi, start, end) in enumerate(rows, 1)]


def sites_from_entries(entries):
    return [Site(id_, left, right, side) for id_, left, right in entries for side in ('left', 'right')]


def protected_cells(packet, sites):
    protected = {name: set(range(min(24, len(body)))) for name, body in packet.items()}
    for site in sites:
        for name, lo, hi in (site.source, site.target):
            protected[name].update(range(lo, hi))
        if site.in_body(packet, 1):
            for name, cells in zip(site.names, site.coords(1)):
                protected[name].add(cells[0])
    return protected


def insert_arrows(arrows, forward=None, inverse=None):
    forward = {} if forward is None else forward.copy()
    inverse = {} if inverse is None else inverse.copy()
    for a, b in arrows:
        if forward.setdefault(a, b) != b or inverse.setdefault(b, a) != a:
            return None
    return forward, inverse


def sample_site(packet, site, size):
    return [tuple(packet[name][cell] for cell in cells) for name, cells in zip(site.names, site.coords(size))]


def find_original(packet, sites, movable):
    status = {}
    accepted = []
    for site in sites:
        if not site.in_body(packet, HALO):
            status[site.key] = 'short_inner'
            continue
        if not any(cell in movable[name] for name, cell in site.wholly_labeled_cells(HALO)):
            status[site.key] = 'invariant_inner'
            continue
        core = insert_arrows(site.core(packet))
        assert core is not None
        nearest, *other = zip(*sample_site(packet, site, HALO))
        if insert_arrows([nearest], *core):
            status[site.key] = 'no_first_cell_defect'
        elif insert_arrows(other, *core):
            status[site.key] = 'selected'
            accepted.append(site)
        else:
            status[site.key] = 'multiple_defects'
    return status, accepted


def edit_pairings(kind, position, size=EXTENT):
    first = range(size)
    second = range(size)
    if kind == 'insertion':
        second = (i for i in second if i != position)
    if kind == 'deletion':
        first = (i for i in first if i != position)
    return tuple((i, j) for i, j in zip(first, second)
                 if not (kind == 'substitution' and i == position))


def menu():
    yield 'none', None
    for kind in TYPES[1:]:
        for pos in range(HALO):
            yield kind, pos


def evaluate_site(packet, site, original_positive, other_tested, core_cells, protected):
    if not site.in_body(packet, EXTENT):
        return {'status': 'short_outer', 'supported_types': [], 'candidates': []}
    left, right = sample_site(packet, site, EXTENT)
    src_coords, dst_coords = site.coords(EXTENT)
    src_name, dst_name = site.names
    core = insert_arrows(site.core(packet))
    assert core is not None
    candidates = []
    for kind, at in menu():
        pairs = edit_pairings(kind, at)
        inner = [(i, j) for i, j in pairs if i < HALO and j < HALO]
        held = [(i, j) for i, j in pairs if i >= HALO and j >= HALO]
        seam = [pair for pair in pairs if pair not in inner and pair not in held]
        inner_chart = insert_arrows(((left[i], right[j]) for i, j in inner), *core)
        row = {'type': kind, 'at': at, 'status': 'inner_conflict'}
        if inner_chart:
            full = insert_arrows(((left[i], right[j]) for i, j in seam + held), *inner_chart)
            row['status'] = 'outer_conflict'
            if full:
                predictions = []
                raw_predictions = 0
                for i, j in held:
                    if core[0].get(left[i]) != right[j]:
                        continue
                    raw_predictions += 1
                    phys = [(src_name, src_coords[i]), (dst_name, dst_coords[j])]
                    if not original_positive.isdisjoint(phys):
                        continue
                    predictions.append({'cells': [src_coords[i], dst_coords[j]], 'arrow': [left[i], right[j]],
                                        'other_tested_halo': [p in other_tested for p in phys],
                                        'in_catalogue_core': [p in core_cells for p in phys],
                                        'protected': [p[1] in protected[p[0]] for p in phys]})
                row.update(status='supported' if len(predictions) >= 2 else 'too_few_predictions',
                           predictions=predictions, raw_prediction_occurrences=raw_predictions,
                           distinct_arrows=len({tuple(p['arrow']) for p in predictions}),
                           paired_indices=pairs, seam=seam,
                           terminal_orphan=0 if kind == 'insertion' else 1 if kind == 'deletion' else None)
        candidates.append(row)
    supported = sorted({row['type'] for row in candidates if row['status'] == 'supported'})
    status = 'unique_type' if len(supported) == 1 else 'ambiguous_type' if supported else 'no_supported_type'
    return {'status': status, 'supported_types': supported, 'candidates': candidates}


def score_packet(packet, entries, runs_and_moves=None, baseline=None):
    sites = sites_from_entries(entries)
    protected = protected_cells(packet, sites)
    _, movable = runs_and_moves if runs_and_moves is not None else free_runs(packet, protected)
    status, original = baseline if baseline is not None else find_original(packet, sites, movable)
    positive = set().union(*(site.wholly_labeled_cells(HALO) for site in original))
    all_inner = set().union(*(site.wholly_labeled_cells(HALO) for site in sites
                             if status[site.key] in ('multiple_defects', 'selected', 'no_first_cell_defect')))
    all_core = {(name, n) for site in sites for name, lo, hi in (site.source, site.target)
                for n in range(lo, hi)}
    results = []
    for site in original:
        scored = evaluate_site(packet, site, positive, all_inner - site.wholly_labeled_cells(HALO),
                               all_core, protected)
        results.append({'id': site.id, 'side': site.side, 'source': site.source,
                        'target': site.target, **scored})
    statistic = len({(row['source'][0], row['target'][0]) for row in results if row['status'] == 'unique_type'})
    return {'statistic': statistic, 'selected': results, 'status': status,
            'eligible': sum(v in ('selected', 'multiple_defects', 'no_first_cell_defect') for v in status.values())}


def simple_report(scored):
    return {'statistic': scored['statistic'], 'eligible': scored['eligible'],
            'dispositions': Counter(scored['status'].values()),
            'selected': [{k: row[k] for k in ('id', 'side', 'source', 'target', 'status', 'supported_types')}
                         for row in scored['selected']]}
