"""Audit the frozen W110 copy sensitivity and minimum isolated mask menus."""

from collections import Counter
from hashlib import sha256
from itertools import combinations, permutations, product
import json
import time

from audit import LimitReached, audit_mask, find_embedding, mask_menu, offset_rows
from calibrate import tiny_sheets
from graph import graph_profile
from primary import MODULUS, RESULTS, eye_families, layout_from_receipt, write_json
from replay import replay_proof, respects_offsets


class ReplayReceipt:
    def __init__(self):
        self.checked = 0
        self.certified = 0
        self.terms = 0
        self.min_forced = None
        self.max_forced = None
        self.proof_hash = sha256()
        self.example = None

    def add(self, families, independent, masks, modulus):
        record = audit_mask(families, masks, modulus)
        rank, collisions = graph_profile(independent, masks, modulus)
        assert rank == record['rank']
        assert bool(collisions) == (record['proof'] is not None)
        self.checked += 1
        self.min_forced = collisions if self.min_forced is None else min(self.min_forced, collisions)
        self.max_forced = collisions if self.max_forced is None else max(self.max_forced, collisions)
        if record['proof'] is not None:
            self.terms += replay_proof(independent, record, modulus)
            self.certified += 1
            self.proof_hash.update(json.dumps(record, sort_keys=True, separators=(',', ':')).encode() + b'\n')
            if self.example is None:
                self.example = record
        return collisions == 0

    def summary(self):
        return {'checked': self.checked, 'certified': self.certified,
                'linear_survivors': self.checked - self.certified, 'replayed_terms': self.terms,
                'forced_pairs_range': [self.min_forced, self.max_forced],
                'proof_stream_sha256': self.proof_hash.hexdigest(), 'example_proof': self.example}


def tiny_gap():
    families = (((0, 1), (2, 3)), ((0, 3), (3, 4)))
    masks = ((), ())
    modulus = 5
    sparse = audit_mask(families, masks, modulus)
    assert sparse['proof'] is None
    assert graph_profile(families, masks, modulus) == (2, 0)
    feasible = sum(respects_offsets(families, masks, wheel, modulus)
                   for wheel in permutations(range(modulus)))
    assert feasible == 0
    status, _, nodes = find_embedding(offset_rows(families, masks, modulus), modulus,
                                       time.monotonic() + 10, time.process_time() + 10)
    assert status == 'infeasible' and nodes > 0
    return {'wheel_orders': 120, 'injective': feasible, 'exact_status': status, 'search_nodes': nodes}


def drop_family(families, index):
    return tuple(value for i, value in enumerate(families) if i != index)


def drop_window(families, family, window):
    return tuple(windows if i != family else drop_family(windows, window)
                 for i, windows in enumerate(families))


def sensitivity(families, independent, deadline):
    menu = tuple(mask_menu([len(windows[0]) for windows in families]))
    results = []
    for mode in ('family', 'occurrence'):
        for family in range(len(families)):
            choices = range(len(families[family])) if mode == 'occurrence' else (None,)
            for removed in choices:
                if mode == 'family':
                    kept = drop_family(families, family)
                    replay = drop_family(independent, family)
                    masks_menu = [drop_family(masks, family) for masks in menu if not masks[family]]
                else:
                    kept = drop_window(families, family, removed)
                    replay = drop_window(independent, family, removed)
                    masks_menu = menu
                receipt = ReplayReceipt()
                surviving = []
                for masks in masks_menu:
                    if time.process_time() >= deadline:
                        break
                    if receipt.add(kept, replay, masks, MODULUS):
                        surviving.append(masks)
                results.append({'mode': mode, 'family': family, 'occurrence': removed,
                                'planned': len(masks_menu), 'passing_masks': surviving, **receipt.summary()})
                if receipt.checked < len(masks_menu):
                    return {'status': 'cap', 'scenarios': results}
    return {'status': 'complete', 'scenarios': results}


def minimum_omissions(families, independent, deadline):
    widths = [len(windows[0]) for windows in families]
    local = {}
    local_summaries = []
    layers = []
    lower_bound = 0

    def local_options(family, count):
        if (family, count) not in local:
            receipt = ReplayReceipt()
            passing = []
            for omitted in combinations(range(widths[family]), count):
                if time.process_time() >= deadline:
                    local_summaries.append({'family': family, 'omissions': count, 'complete': False,
                                            **receipt.summary()})
                    raise LimitReached
                if receipt.add((families[family],), (independent[family],), (omitted,), MODULUS):
                    passing.append(omitted)
            local[(family, count)] = passing
            local_summaries.append({'family': family, 'omissions': count, 'complete': True,
                                    **receipt.summary()})
        return local[(family, count)]

    try:
        local_minima = [next(count for count in range(width) if local_options(i, count))
                        for i, width in enumerate(widths)]
        lower_bound = sum(local_minima)
        allowable_counts = [range(minimum, width) for minimum, width in zip(local_minima, widths)]
        allocations = sorted(product(*allowable_counts), key=lambda counts: (sum(counts), counts))
        for count in range(lower_bound, sum(widths) - len(widths) + 1):
            receipt = ReplayReceipt()
            examples = []
            try:
                for allocation in allocations:
                    if sum(allocation) != count:
                        continue
                    for masks in product(*(local_options(family, n) for family, n in enumerate(allocation))):
                        if time.process_time() >= deadline:
                            raise LimitReached
                        if receipt.add(families, independent, masks, MODULUS) and len(examples) < 8:
                            examples.append(masks)
            except LimitReached:
                layers.append({'omissions': count, 'complete': False, 'passing_examples': examples,
                               **receipt.summary()})
                raise
            layers.append({'omissions': count, 'complete': True, 'passing_examples': examples,
                           **receipt.summary()})
            if examples:
                return {'status': 'complete', 'local': local_summaries, 'joint_layers': layers,
                        'local_minima': local_minima, 'lower_bound': lower_bound, 'linear_minimum': count}
            lower_bound = count + 1
        raise AssertionError('Keeping exactly one clock per family must be linearly feasible')
    except LimitReached:
        return {'status': 'cap', 'local': local_summaries, 'joint_layers': layers, 'lower_bound': lower_bound}


def main():
    cpu_start = time.process_time()
    wall_start = time.monotonic()
    previous = json.loads((RESULTS / 'primary.json').read_text(encoding='utf-8'))
    calibration = json.loads((RESULTS / 'calibration.json').read_text(encoding='utf-8'))
    deadline = cpu_start + 1200 - previous['cpu_seconds'] - calibration['cpu_seconds']
    tiny = tiny_sheets(graph_profile)
    assert tiny == calibration['tiny_sheets']
    gap = tiny_gap()
    receipt, layout = layout_from_receipt()
    families, independent = eye_families(receipt, layout)
    for case in previous['records']:
        assert graph_profile(independent, case['masks'], MODULUS) == (case['rank'], case['forced_pairs'])
    print('Graph replay verified all primary and tiny cases, including the F5 linear-only witness', flush=True)
    copies = sensitivity(families, independent, deadline)
    write_json(RESULTS / 'copy_sensitivity.json', copies)
    print(f"Copy sensitivity {copies['status']}: {sum(r['checked'] for r in copies['scenarios'])} masks", flush=True)
    minimum = minimum_omissions(families, independent, deadline)
    result = {'graph_tiny_masks': sum(item['masks'] for item in tiny), 'gap_regression': gap,
              'replayed_primary_masks': len(previous['records']), **minimum,
              'cpu_seconds_all_followups': time.process_time() - cpu_start,
              'wall_seconds_all_followups': time.monotonic() - wall_start}
    write_json(RESULTS / 'minimum_omissions.json', result)
    print(json.dumps({key: value for key, value in result.items() if key not in ('local', 'joint_layers')},
                     sort_keys=True))


if __name__ == '__main__':
    main()
