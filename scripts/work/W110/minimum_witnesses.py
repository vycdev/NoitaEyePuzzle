"""Check full injectivity of the saved six-clock linear witnesses."""

from hashlib import sha256
import json
import time

from audit import audit_mask
from pack import find_packing
from primary import MODULUS, RESULTS, eye_families, layout_from_receipt, write_json
from replay import explicit_offset_profile, respects_offsets


def load(name):
    return json.loads((RESULTS / name).read_text(encoding='utf-8'))


def main():
    start = time.process_time()
    wall_start = time.monotonic()
    minimum = load('minimum_omissions.json')
    latest = minimum['joint_layers'][-1]
    assert latest['omissions'] == minimum['lower_bound'] == 6
    candidates = latest['passing_examples']
    assert len(candidates) == 3
    spent = (load('primary.json')['cpu_seconds'] + minimum['cpu_seconds_all_followups']
             + load('copy_embeddings.json')['cpu_seconds'] + load('cover_replay.json')['cpu_seconds']
             + load('literal_swaps.json')['cpu_seconds'] + 7 + 2)
    # The extra two seconds cover the standalone re-emission and receipt checks.
    remaining = 1200 - spent
    deadline = start + remaining
    receipt, layout = layout_from_receipt()
    families, independent = eye_families(receipt, layout)
    records = []
    for index, masks in enumerate(candidates):
        rank, collisions = explicit_offset_profile(independent, masks, MODULUS)
        sparse = audit_mask(families, masks, MODULUS)
        assert rank == sparse['rank'] and not collisions and sparse['proof'] is None
        now = time.process_time()
        case_deadline = now + (deadline - now) / (len(candidates) - index)
        outcome, wheel, counts = find_packing(families, masks, MODULUS, time.monotonic() + 90, case_deadline)
        record = {'masks': masks, 'rank': rank, 'status': outcome, **counts}
        if wheel is not None:
            assert respects_offsets(independent, masks, wheel, MODULUS)
            record['assignment_sha256'] = sha256(bytes(wheel)).hexdigest()
        records.append(record)
    result = {'cases': records, 'remaining_budget_at_start': remaining,
              'cpu_seconds': time.process_time() - start, 'wall_seconds': time.monotonic() - wall_start}
    write_json(RESULTS / 'minimum_witnesses.json', result)
    print(json.dumps(result))


if __name__ == '__main__':
    main()
