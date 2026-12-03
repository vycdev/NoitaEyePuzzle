"""Test the actual exchanged actions under the two surviving relaxed masks."""

from hashlib import sha256
from itertools import product
import argparse
import json
import time

from audit import collision_certificate, find_embedding
from calibrate import generate_sheet, rotate_emit
from followups import drop_family
from primary import LENGTHS, MODULUS, RESULTS, eye_families, layout_from_receipt, write_json
from replay import respects_offsets


def literal_rows(families, nominated, modulus):
    rows = []
    for family, windows in enumerate(families):
        edited, swapped = nominated.get(family, (None, None))
        anchor_index = 1 if edited == 0 else 0
        reference = windows[anchor_index]
        for occurrence, window in enumerate(windows):
            if occurrence == anchor_index:
                continue
            for clock in range(1, len(reference)):
                swap = occurrence == edited and clock == swapped
                if swap:
                    positive = (window[clock], reference[clock])
                    negative = (window[clock - 1], reference[clock + 1])
                else:
                    positive = (window[clock], reference[0])
                    negative = (reference[clock], window[0])
                coefficients = {}
                for label in positive:
                    coefficients[label] = (coefficients.get(label, 0) + 1) % modulus
                for label in negative:
                    coefficients[label] = (coefficients.get(label, 0) - 1) % modulus
                rows.append({'coefficients': {label: value for label, value in coefficients.items() if value},
                             'origin': (family, anchor_index, occurrence, clock, swap)})
    return rows


def read_steps(window, wheel, modulus):
    return [(wheel[right] - wheel[left]) % modulus for left, right in zip(window, window[1:])]


def literal_matches(families, nominated, wheel, modulus, require_nontrivial):
    for family, windows in enumerate(families):
        edited, swapped = nominated.get(family, (None, None))
        reference = windows[1 if edited == 0 else 0]
        reference_steps = read_steps(reference, wheel, modulus)
        for occurrence, window in enumerate(windows):
            expected = reference_steps.copy()
            if occurrence == edited:
                first, second = swapped - 1, swapped
                if require_nontrivial and expected[first] == expected[second]:
                    return False
                expected[first], expected[second] = expected[second], expected[first]
            if read_steps(window, wheel, modulus) != expected:
                return False
    return True


def verify_proof(independent, nominated, proof, modulus):
    coefficients = [0] * modulus
    seen = set()
    for family, reference, occurrence, clock, swap, multiplier in proof['terms']:
        origin = (family, reference, occurrence, clock)
        assert origin not in seen and multiplier != 0
        seen.add(origin)
        edited, swapped = nominated.get(family, (None, None))
        assert reference != occurrence and reference != edited
        baseline = independent[family][reference]
        take = independent[family][occurrence]
        assert 0 < clock < len(baseline) and bool(swap) == (occurrence == edited and clock == swapped)
        coefficients[take[clock]] += multiplier
        if swap:
            coefficients[take[clock - 1]] -= multiplier
            coefficients[baseline[clock + 1]] -= multiplier
            coefficients[baseline[clock]] += multiplier
        else:
            coefficients[take[0]] -= multiplier
            coefficients[baseline[clock]] -= multiplier
            coefficients[baseline[0]] += multiplier
    left, right = proof['labels']
    assert left != right
    coefficients[left] -= 1
    coefficients[right] += 1
    assert not any(coefficient % modulus for coefficient in coefficients)


def replay_witnesses():
    stored = json.loads((RESULTS / 'literal_swaps.json').read_text(encoding='utf-8'))
    receipt, layout = layout_from_receipt()
    _, windows = eye_families(receipt, layout)
    families = drop_family(windows, 2)
    results = []
    for case in stored['cases']:
        if case['status'] != 'verified_literal':
            continue
        nominated = {i: (choice, case['masks'][i][0]) for i, choice in enumerate(case['edited'])}
        rows = literal_rows(families, nominated, MODULUS)
        status, wheel, _ = find_embedding(rows, MODULUS, time.monotonic() + 10, time.process_time() + 10)
        assert status == 'injective'
        digest = sha256(bytes(wheel)).hexdigest()
        assert digest == case['assignment_sha256']
        deck = sorted(range(MODULUS), key=lambda label: wheel[label])
        emitted = 0
        for i, occurrences in enumerate(families):
            edited, clock = nominated[i]
            reference = occurrences[1 if edited == 0 else 0]
            steps = read_steps(reference, wheel, MODULUS)
            for index, window in enumerate(occurrences):
                actions = steps.copy()
                if index == edited:
                    assert steps[clock] != steps[clock - 1]
                    actions[clock], actions[clock - 1] = actions[clock - 1], actions[clock]
                predicted = rotate_emit(deck, wheel[window[0]], actions)
                assert predicted == window[1:]
                emitted += len(predicted)
        results.append({'assignment_sha256': digest, 'body_emissions': emitted})
    print(json.dumps(results))


def calibration(layout):
    total = {'plant': 0, 'control': 0}
    for arm in total:
        for case in range(12):
            families, wheel, _, record = generate_sheet(layout, LENGTHS, case, arm)
            nominated = {family: (occurrence, clock) for family, occurrence, clock, _ in record['edits']}
            rows = literal_rows(families, nominated, MODULUS)
            satisfies = all(sum(wheel[label] * value for label, value in row['coefficients'].items())
                            % MODULUS == 0 for row in rows)
            assert satisfies == literal_matches(families, nominated, wheel, MODULUS, False) == (arm == 'plant')
            if arm == 'plant':
                assert literal_matches(families, nominated, wheel, MODULUS, True)
            total[arm] += 1
    return total


def main():
    cpu_start = time.process_time()
    wall_start = time.monotonic()
    embedding = json.loads((RESULTS / 'copy_embeddings.json').read_text(encoding='utf-8'))
    replay = json.loads((RESULTS / 'cover_replay.json').read_text(encoding='utf-8'))
    remaining = embedding['remaining_budget_at_start'] - embedding['cpu_seconds'] - replay['cpu_seconds']
    deadline = cpu_start + remaining
    wall_deadline = wall_start + 90 - embedding['wall_seconds'] - replay['wall_seconds']
    receipt, layout = layout_from_receipt()
    controls = calibration(layout)
    all_families, all_independent = eye_families(receipt, layout)
    records = []
    for case in embedding['cases']:
        if case['status'] != 'injective':
            continue
        families = drop_family(all_families, case['family_removed'])
        independent = drop_family(all_independent, case['family_removed'])
        masks = case['masks']
        for choices in product(*(range(len(windows)) for windows in families)):
            nominated = {i: (choice, masks[i][0]) for i, choice in enumerate(choices)}
            if time.process_time() >= deadline or time.monotonic() >= wall_deadline:
                records.append({'masks': masks, 'edited': choices, 'status': 'unrun'})
                continue
            rows = literal_rows(families, nominated, MODULUS)
            result = collision_certificate(rows, MODULUS, MODULUS)
            record = {'masks': masks, 'edited': choices, 'rank': result['rank']}
            certificate = result['certificate']
            if certificate is not None:
                terms = []
                for index, value in certificate['row_combination_mod83']:
                    signed = value if value <= MODULUS // 2 else value - MODULUS
                    terms.append([*rows[index]['origin'], signed])
                proof = {'labels': certificate['forced_equal_labels'], 'terms': terms}
                verify_proof(independent, nominated, proof, MODULUS)
                record.update(status='certified_collision', proof=proof)
            else:
                status, wheel, nodes = find_embedding(rows, MODULUS, wall_deadline, deadline)
                record.update(status=status, nodes=nodes)
                if wheel is not None:
                    assert respects_offsets(independent, masks, wheel, MODULUS)
                    assert literal_matches(independent, nominated, wheel, MODULUS, False)
                    record['status'] = ('verified_literal' if literal_matches(independent, nominated, wheel,
                                                                             MODULUS, True) else 'degenerate')
                    record['assignment_sha256'] = sha256(bytes(wheel)).hexdigest()
            records.append(record)
    result = {'cases': records, 'controls': controls, 'cpu_seconds': time.process_time() - cpu_start,
              'wall_seconds': time.monotonic() - wall_start}
    write_json(RESULTS / 'literal_swaps.json', result)
    print(json.dumps({status: sum(row['status'] == status for row in records)
                      for status in sorted({row['status'] for row in records})}))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--replay-witnesses', action='store_true')
    if parser.parse_args().replay_witnesses:
        replay_witnesses()
    else:
        main()
