"""Reuse replayed collisions across the six-clock mask layer."""

from collections import Counter
from hashlib import sha256
from itertools import accumulate, combinations, product
import json
import time

from audit import audit_mask
from graph import graph_profile
from minimum_witnesses import load
from pack import find_packing
from primary import MODULUS, RESULTS, eye_families, layout_from_receipt, write_json
from project import cover
from replay import replay_proof, respects_offsets


def candidates_at_six(families, previous):
    widths = [len(windows[0]) for windows in families]
    local = {}
    prior_counts = {(r['family'], r['omissions']): r['linear_survivors'] for r in previous['local'] if r['complete']}
    minima = [next(k for k in range(width) if prior_counts.get((family, k), 0))
              for family, width in enumerate(widths)]
    for family, width in enumerate(widths):
        for count in range(minima[family], 7 - sum(minima) + minima[family]):
            options = []
            intact = graph_profile((families[family],), ((),), MODULUS)[1] == 0
            for masks in combinations(range(width), count):
                if intact or graph_profile((families[family],), (masks,), MODULUS)[1] == 0:
                    options.append(masks)
            if (family, count) in prior_counts:
                assert len(options) == prior_counts[family, count]
            local[(family, count)] = options
    allocations = [counts for counts in product(range(7), repeat=3)
                   if sum(counts) == 6 and all((i, k) in local for i, k in enumerate(counts))]
    return [masks for allocation in allocations for masks in product(
            *(local[(i, count)] for i, count in enumerate(allocation)))], widths


def coverage_masks(candidates, widths):
    starts = list(accumulate(widths, initial=0))
    tracks = [bytearray((len(candidates) + 7) // 8) for _ in range(starts[-1])]
    for index, masks in enumerate(candidates):
        bucket, position = divmod(index, 8)
        bit = 1 << position
        for family, clocks in enumerate(masks):
            for clock in clocks:
                tracks[starts[family] + clock][bucket] |= bit
    return starts, [int.from_bytes(track, 'little') for track in tracks]


def certify_all_six(families, independent, previous, prior_cases, deadline):
    candidates, widths = candidates_at_six(independent, previous)
    starts, removed_at = coverage_masks(candidates, widths)
    pending = (1 << len(candidates)) - 1
    certificate_stream = sha256()
    known = {tuple(tuple(clocks) for clocks in item['masks']): item for item in prior_cases}
    totals = Counter()
    survivors = []
    cases = []
    prefix_examples = []
    while pending and time.process_time() < deadline:
        bit = pending & -pending
        masks = candidates[bit.bit_length() - 1]
        sparse = audit_mask(families, masks, MODULUS)
        rank, collisions = graph_profile(independent, masks, MODULUS)
        assert sparse['rank'] == rank and bool(collisions) == (sparse['proof'] is not None)
        if sparse['proof'] is None:
            totals['linear_survivors'] += 1
            survivors.append(masks)
            original = known.get(masks)
            if original is not None:
                outcome = original['status']
                wheel = None
            else:
                outcome, wheel, _ = find_packing(families, masks, MODULUS, time.monotonic() + 1,
                                               min(deadline, time.process_time() + 1))
            record = {'masks': masks, 'rank': rank, 'placement': outcome}
            if outcome == 'infeasible':
                check = cover(independent, masks, MODULUS, min(deadline, time.process_time() + 1),
                              time.monotonic() + 1)
                record['independent_cover'] = check
                if check['all_checked'] and check['collision_free'] == 0:
                    totals['certified_no_injection'] += 1
            if wheel is not None:
                assert respects_offsets(independent, masks, wheel, MODULUS)
                record['assignment_sha256'] = sha256(bytes(wheel)).hexdigest()
                totals['verified_injective'] += 1
            cases.append(record)
            pending ^= bit
            continue
        replay_proof(independent, sparse, MODULUS)
        keep_required = 0
        for family, _, anchor, clock, _ in sparse['proof']['terms']:
            keep_required |= removed_at[starts[family] + anchor] | removed_at[starts[family] + clock]
        covered = pending & ~keep_required
        assert covered & bit
        pending ^= covered
        count = covered.bit_count() if hasattr(int, 'bit_count') else bin(covered).count('1')
        totals['signed_proofs'] += 1
        totals['covered_by_signed_proofs'] += count
        certificate_stream.update(json.dumps(sparse, sort_keys=True, separators=(',', ':')).encode() + b'\n')
        if len(prefix_examples) < 4:
            prefix_examples.append({'proof': sparse, 'newly_covered': count})
    unresolved = pending.bit_count() if hasattr(int, 'bit_count') else bin(pending).count('1')
    assert totals['covered_by_signed_proofs'] + len(survivors) + unresolved == len(candidates)
    return {'six_clock_locally_surviving_masks': len(candidates), 'uncounted_masks': unresolved,
            'proof_stream_sha256': certificate_stream.hexdigest(), 'counts': dict(totals),
            'example_cover_proofs': prefix_examples, 'linear_survivors': cases}


def main():
    started_cpu = time.process_time()
    started_wall = time.monotonic()
    previous = load('minimum_omissions.json')
    witness = load('minimum_witnesses.json')
    remainder = witness['remaining_budget_at_start'] - witness['cpu_seconds']
    deadline = started_cpu + remainder
    receipt, layout = layout_from_receipt()
    families, independent = eye_families(receipt, layout)
    saved = []
    for case in witness['cases']:
        if case['status'] == 'infeasible':
            result = cover(independent, case['masks'], MODULUS, min(deadline, time.process_time() + 1),
                           time.monotonic() + 1)
            saved.append({'masks': case['masks'], **result})
    print(json.dumps({'saved_candidate_cover': saved}), flush=True)
    report = certify_all_six(families, independent, previous, witness['cases'], deadline)
    report.update(saved_candidate_cover=saved, cpu_seconds=time.process_time() - started_cpu,
                  wall_seconds=time.monotonic() - started_wall)
    write_json(RESULTS / 'six_clock_cover.json', report)
    print(json.dumps({key: value for key, value in report.items()
                      if key not in ('example_cover_proofs', 'linear_survivors')}))


if __name__ == '__main__':
    main()
