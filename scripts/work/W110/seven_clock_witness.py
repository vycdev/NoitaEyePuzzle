"""Seek an injective upper bound among the frozen one-clock extensions."""

from hashlib import sha256
import argparse
import json
import time

from audit import audit_mask, offset_rows
from minimum_witnesses import load
from pack import find_packing
from primary import MODULUS, RESULTS, eye_families, layout_from_receipt, write_json
from replay import explicit_offset_profile, respects_offsets


def one_more_clock(cases, families):
    unique = set()
    for case in cases:
        masks = case['masks']
        for family, windows in enumerate(families):
            for clock in range(len(windows[0])):
                if clock not in masks[family]:
                    added = [tuple(clocks) for clocks in masks]
                    added[family] = tuple(sorted((*masks[family], clock)))
                    unique.add(tuple(added))
    return sorted(unique)


def main(eight_from_caps):
    start = time.process_time()
    wall_start = time.monotonic()
    witness = load('minimum_witnesses.json')
    coverage = load('six_clock_cover.json')
    assert coverage['uncounted_masks'] == 0
    assert coverage['counts']['covered_by_signed_proofs'] + coverage['counts']['certified_no_injection'] == (
        coverage['six_clock_locally_surviving_masks'])
    remaining = witness['remaining_budget_at_start'] - witness['cpu_seconds'] - coverage['cpu_seconds']
    deadline = start + remaining
    receipt, layout = layout_from_receipt()
    families, independent = eye_families(receipt, layout)
    target = 7
    cases = witness['cases']
    receipt_name = 'seven_clock_witness.json'
    if eight_from_caps:
        prior = load(receipt_name)
        assert prior['injective_upper_bound'] is None
        latest = {tuple(tuple(clocks) for clocks in item['masks']): item for item in prior['records']}
        cases = [item for item in latest.values() if item['status'] == 'cap']
        assert cases
        deadline -= prior['cpu_seconds']
        receipt_name = 'eight_clock_witness.json'
        target = 8
    menu = one_more_clock(cases, families)
    assert 0 < len(menu) <= 85
    unresolved = menu
    records = []
    found = False
    for slice_cpu in (0.25, 1):
        if found:
            break
        next_round = []
        for masks in unresolved:
            if time.process_time() >= deadline:
                break
            cap = min(deadline, time.process_time() + slice_cpu)
            status, wheel, counts = find_packing(families, masks, MODULUS, time.monotonic() + 5, cap)
            record = {'masks': masks, 'status': status, 'cpu_slice': slice_cpu, **counts}
            if wheel is not None:
                assert respects_offsets(independent, masks, wheel, MODULUS)
                rank, collisions = explicit_offset_profile(independent, masks, MODULUS)
                sparse = audit_mask(families, masks, MODULUS)
                assert rank == sparse['rank'] and collisions == 0 and sparse['proof'] is None
                for row in offset_rows(families, masks, MODULUS):
                    assert sum(wheel[label] * value for label, value in row['coefficients'].items()) % MODULUS == 0
                record['assignment_sha256'] = sha256(bytes(wheel)).hexdigest()
                found = True
            records.append(record)
            if found:
                break
            if status == 'cap':
                next_round.append(masks)
        unresolved = next_round
    result = {'planned': len(menu), 'lower_bound': 7, 'injective_upper_bound': target if found else None,
              'records': records, 'cpu_seconds': time.process_time() - start,
              'wall_seconds': time.monotonic() - wall_start}
    write_json(RESULTS / receipt_name, result)
    print(json.dumps({key: value for key, value in result.items() if key != 'records'}))
    if found:
        print(json.dumps(records[-1]))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--eight-from-caps', action='store_true')
    main(parser.parse_args().eight_from_caps)
