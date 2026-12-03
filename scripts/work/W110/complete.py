"""Complete the four two-family embeddings and replay exact integer proofs."""

from hashlib import sha256
from itertools import permutations
import argparse
import json
import time

from audit import audit_mask, offset_rows
from calibrate import generate_sheet, tiny_sheets
from followups import drop_family, tiny_gap
from graph import graph_profile
from integer_proof import (integer_basis, integer_certificate, integer_expression,
                           integer_rows, verify_integer_proof)
from pack import find_packing
from primary import LENGTHS, MODULUS, RESULTS, eye_families, layout_from_receipt, write_json
from replay import respects_offsets


def packing_calibration(previous_tiny):
    tiny = tiny_sheets(graph_profile, find_packing)
    assert tiny == previous_tiny
    gap = tiny_gap()
    bad = (((0, 1), (2, 3)), ((0, 3), (3, 4)))
    status, _, counts = find_packing(bad, ((), ()), 5, time.monotonic() + 10, time.process_time() + 10)
    assert status == 'infeasible'
    return {'exhaustive_tiny_cases': sum(item['masks'] for item in tiny), 'gap': gap, 'packing_gap': counts}


def complete_packing(families, independent, sensitivity, deadline):
    cases = []
    unresolved = [scenario for scenario in sensitivity['scenarios']
                  if scenario['mode'] == 'family' and scenario['passing_masks']]
    for pair_index, scenario in enumerate(unresolved):
        family = scenario['family']
        reduced = drop_family(families, family)
        replay = drop_family(independent, family)
        pair_deadline = time.monotonic() + 90
        pair_cpu = deadline - time.process_time()
        pair_cpu_deadline = time.process_time() + pair_cpu / (len(unresolved) - pair_index)
        for masks in scenario['passing_masks']:
            assert audit_mask(reduced, masks, MODULUS)['proof'] is None
            status, wheel, counts = find_packing(reduced, masks, MODULUS, pair_deadline, pair_cpu_deadline)
            record = {'family_removed': family, 'masks': masks, 'status': status, **counts}
            if wheel is not None:
                assert respects_offsets(replay, masks, wheel, MODULUS)
                rows = offset_rows(reduced, masks, MODULUS)
                assert all(sum(wheel[label] * value for label, value in row['coefficients'].items())
                           % MODULUS == 0 for row in rows)
                record['assignment_sha256'] = sha256(bytes(wheel)).hexdigest()
            cases.append(record)
    return cases


def calibrate_integer(layout):
    trivially_equal = (((0, 1), (0, 2)),)
    proof = integer_certificate(trivially_equal, ((),), range(3))
    assert proof['labels'] == [1, 2]
    verify_integer_proof(trivially_equal, ((),), proof, 3)
    torsion = (((0, 1), (1, 0)),)
    rows = list(integer_rows(torsion, ((),)))
    assert integer_expression(integer_basis(rows), {0: 2, 1: -2}) is not None
    assert integer_certificate(torsion, ((),), range(2)) is None
    # Mod 4 and 6 have pairs separated by half a turn, so doubling can vanish.
    even = {}
    for modulus in (2, 4, 6):
        even[modulus] = sum(respects_offsets(torsion, ((),), wheel, modulus)
                            for wheel in permutations(range(modulus)))
        assert even[modulus] > 0
    for case in range(12):
        families, wheel, masks, _ = generate_sheet(layout, LENGTHS, case, 'plant')
        assert respects_offsets(families, masks, wheel, MODULUS)
        assert integer_certificate(families, masks, range(MODULUS)) is None
    return {'unit_formula': proof, 'even_modulus_injective_counts': even, 'two_swap_plants': 12}


def exact_integer_audit(families, independent, primary, deadline):
    cache = {}
    records = []
    labels = range(MODULUS)
    for earlier in primary['records']:
        if time.process_time() >= deadline:
            break
        masks = earlier['masks']
        local_proofs = []
        for family, omitted in enumerate(masks):
            key = family, tuple(omitted)
            if key not in cache:
                proof = integer_certificate((families[family],), (omitted,), labels)
                if proof is not None:
                    proof['terms'] = [[family, *term[1:]] for term in proof['terms']]
                cache[key] = proof
            if cache[key] is not None:
                local_proofs.append(cache[key])
        if local_proofs:
            proof = min(local_proofs, key=lambda one: len(one['terms']))
        else:
            proof = integer_certificate(families, masks, labels)
        if proof is not None:
            verify_integer_proof(independent, masks, proof, MODULUS)
        records.append({'masks': masks, 'proof': proof, 'single_family': bool(local_proofs)})
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--additional-cpu-seconds', default=0.0, type=float,
                        help='CPU seconds previously spent on follow-up control preflights')
    args = parser.parse_args()
    if args.additional_cpu_seconds < 0:
        parser.error('the recorded preflight CPU time must be nonnegative')
    start = time.process_time()
    wall_start = time.monotonic()
    primary = json.loads((RESULTS / 'primary.json').read_text(encoding='utf-8'))
    controls = json.loads((RESULTS / 'calibration.json').read_text(encoding='utf-8'))
    sensitivity = json.loads((RESULTS / 'copy_sensitivity.json').read_text(encoding='utf-8'))
    minimum_receipt = RESULTS / 'minimum_omissions.json'
    if minimum_receipt.exists():
        previous = json.loads(minimum_receipt.read_text(encoding='utf-8'))
        minimum_cpu = previous['cpu_seconds_all_followups']
    else:
        # Reserve the full amount the concurrent minimum search can consume.
        minimum_cpu = 1200 - primary['cpu_seconds'] - controls['cpu_seconds']
    # Primary planted-case calibration is separate from the Eye and continuation envelope.
    remaining = 1200 - primary['cpu_seconds'] - minimum_cpu - args.additional_cpu_seconds
    if remaining < 10:
        raise SystemExit('Less than 10 CPU seconds remain for the controls and completion checks')
    deadline = start + remaining
    previous_controls = packing_calibration(controls['tiny_sheets'])
    receipt, layout = layout_from_receipt()
    integer_controls = calibrate_integer(layout)
    families, independent = eye_families(receipt, layout)
    proofs = exact_integer_audit(families, independent, primary, deadline)
    total = len(primary['records'])
    write_json(RESULTS / 'integer_proofs.json', {'records': proofs, 'control': integer_controls,
                                                'planned': total, 'unfinished': total - len(proofs),
                                                'cpu_seconds_so_far': time.process_time() - start})
    print(json.dumps({'integer_proofs': sum(row['proof'] is not None for row in proofs),
                      'unfinished': total - len(proofs), 'single_family': sum(row['single_family'] for row in proofs)}),
          flush=True)
    embeddings = complete_packing(families, independent, sensitivity, deadline)
    write_json(RESULTS / 'copy_embeddings.json', {'cases': embeddings, 'control': previous_controls,
                                                 'remaining_budget_at_start': remaining,
                                                 'minimum_search_cpu_reserved': minimum_cpu,
                                                 'cpu_seconds': time.process_time() - start,
                                                 'wall_seconds': time.monotonic() - wall_start})
    print(json.dumps(embeddings), flush=True)


if __name__ == '__main__':
    main()
