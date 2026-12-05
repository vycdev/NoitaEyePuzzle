"""Certify whether disjoint width-32 evidence can ever isolate the plant."""

import argparse
from itertools import combinations
from pathlib import Path
import sys
import time

from method import (
    ALPHABET, BULK, FRAME, LENGTHS, NOTE, OFFSETS, RESULTS, ROOT, WIDTH, Cap, catalogue, check, cpu,
    hidden_names, historical, load, physical, pin, prose_splits, sha, training_text, undertake,
)
from design import plant
from packets import dump

sys.path.insert(0, str(ROOT / 'scripts/work'))
from W380.run import checked, manifest, write_manifest
from W380.dose import bit_indices, popcount
from W380.oracle import source_sampler
from method import GENRE, rng


def separated_combinations(length):
    for number in range(length // WIDTH + 1):
        for packed in combinations(range(length - (WIDTH - 1) * number), number):
            starts = tuple(a + i * (WIDTH - 1) for i, a in enumerate(packed))
            boundaries = (0, *(a + WIDTH for a in starts))
            if all(stop - end < WIDTH for end, stop in zip(boundaries, (*starts, length))):
                yield starts


def chronological_tilings(length, end=0, prefix=()):
    if length - end < WIDTH:
        yield prefix
    for start in range(end, min(end + WIDTH - 1, length - WIDTH) + 1):
        yield from chronological_tilings(length, start + WIDTH, (*prefix, start))


def difference_sets(vectors, truth):
    exact = {}
    for vector in vectors:
        difference = sum(1 << p for p, (a, b) in enumerate(zip(vector, truth)) if a != b)
        if difference:
            exact.setdefault(difference, vector)
    least = []
    for difference in sorted(exact, key=lambda x: (popcount(x), x)):
        if not any(difference & earlier == earlier for earlier in least):
            least.append(difference)
    assert all(any(diff & minimal == minimal for minimal in least) for diff in exact)
    assert all(a & b != b for i, a in enumerate(least) for b in least[:i])
    return least, exact


def local_choices(differences, length, origin, deadline):
    groups = sorted(separated_combinations(length))
    assert groups == sorted(chronological_tilings(length))
    assert len(set(groups)) == len(groups)
    target = (1 << len(differences)) - 1
    body = ((1 << length) - 1) << origin
    required = sum(1 << i for i, diff in enumerate(differences) if not diff & ~body)
    window = (1 << WIDTH) - 1
    crops = []
    for start in range(length - WIDTH + 1):
        field = window << (start + origin)
        crops.append(sum(1 << i for i, diff in enumerate(differences) if diff & field))
    options = {}
    raw_masks = set()
    for i, starts in enumerate(groups):
        if i % 256 == 0:
            check(deadline)
        mask = 0
        for start in starts:
            mask |= crops[start]
        if required:
            raw_masks.add(mask & required)
        if mask & required == required:
            candidate = tuple(origin + a for a in starts)
            if mask not in options or (len(candidate), candidate) < (len(options[mask]), options[mask]):
                options[mask] = candidate
    receipt = dict(maximal_tilings=len(groups), local_required=popcount(required), distinct_cover_masks=len(options))
    if not options:
        core = required
        for target in bit_indices(required):
            smaller = core & ~(1 << target)
            if not any(mask & smaller == smaller for mask in raw_masks):
                core = smaller
        assert core and not any(mask & core == core for mask in raw_masks)
        for target in bit_indices(core):
            items = core & ~(1 << target)
            assert any(mask & items == items for mask in raw_masks)
        # Independently check the actual deficit against physical cell intervals
        # over every maximal tiling, without the coverage-mask transpose.
        for i, starts in enumerate(chronological_tilings(length)):
            if i % 256 == 0:
                check(deadline)
            assert not all(any((window << (start + origin)) & differences[t] for start in starts)
                           for t in bit_indices(core))
        receipt['impossible_core'] = list(bit_indices(core))
        return options, receipt
    # A superset dominates a subset when the question is simple feasibility.
    filtered = {}
    for mask in sorted(options, key=lambda x: (-popcount(x), x)):
        if not any(mask & present == mask for present in filtered):
            filtered[mask] = options[mask]
        if mask == target:
            break
    receipt['undominated_cover_masks'] = len(filtered)
    return filtered, receipt


def join_bodies(choices, target, deadline, reverse=False):
    bodies = list(range(len(choices)))
    bodies.sort(key=lambda i: (len(choices[i]), i))
    if reverse:
        bodies.reverse()
    suffix = [0] * (len(bodies) + 1)
    for i in range(len(bodies) - 1, -1, -1):
        suffix[i] = suffix[i + 1]
        for combo in choices[bodies[i]]:
            suffix[i] |= combo
    attempts = 0
    absent = set()

    def find(i, remaining):
        nonlocal attempts
        attempts += 1
        if attempts % 64 == 0:
            check(deadline)
        if not remaining:
            return ()
        if remaining & ~suffix[i] or (i, remaining) in absent:
            return None
        here = choices[bodies[i]]
        order = sorted(here, key=lambda m: (popcount(remaining & m), m), reverse=True)
        for mask in order:
            tail = find(i + 1, remaining & ~mask)
            if tail is not None:
                return here[mask] + tail
        absent.add((i, remaining))
        return None

    witness = find(0, target)
    return (sorted(witness) if witness is not None else None), attempts


def certify(vectors, truth, answer, witnesses, deadline, lengths=LENGTHS):
    differences, actual = difference_sets(vectors, truth)
    goal = (1 << len(differences)) - 1
    summary = dict(legal_vectors=len(vectors), unique_difference_sets=len(actual), minimal_sets=len(differences),
                   bodies=[])
    options = []
    origins = tuple(sum(lengths[:i]) for i in range(len(lengths)))
    for body, (length, origin) in enumerate(zip(lengths, origins)):
        check(deadline)
        viable, record = local_choices(differences, length, origin, deadline)
        summary['bodies'].append(record)
        if not viable:
            core = [differences[i] for i in record['impossible_core']]
            cells = [list(bit_indices(diff)) for diff in core]
            summary.update(status='UNSAT', cause='local-body', body=body, blocking_cells=cells,
                           blocking_sha256=sha(repr(cells).encode()))
            if answer is not None:
                cipher = [[FRAME, *data] for data in answer['cipher']]
                for diff in core:
                    vector = actual[diff]
                    assert physical(answer['key'], answer['ring'], vector, witnesses[vector]) == cipher
                summary['witness_reencryptions'] = len(core)
            return summary
        options.append(viable)
    first, a = join_bodies(options, goal, deadline)
    second, b = join_bodies(options, goal, deadline, reverse=True)
    assert (first is None) == (second is None)
    summary['join_nodes'] = [a, b]
    if first is None:
        return dict(summary, status='UNSAT', cause='cross-body',
                    cover_choices_sha256=sha(repr([sorted(group) for group in options]).encode()))
    for found in (first, second):
        assert all(a + WIDTH <= b for a, b in zip(found, found[1:]))
        assert all(any(origin <= a <= origin + width - WIDTH for origin, width in zip(origins, lengths)) for a in found)
        target = tuple(truth[a:a + WIDTH] for a in found)
        assert sum(tuple(vector[a:a + WIDTH] for a in found) == target for vector in vectors) == 1
    return dict(summary, status='SAT', witness=first, independent_witness=second, crops=len(first))


def tiny_checks():
    expected = 0
    for dims, edits, satisfiable in [((39,), (0, 38), False), ((64,), (0, 63), True),
                                     ((39, 39), (0, 38, 40, 77), False), ((39, 39), (0, 40), True),
                                     ((32,), (), True), ((20, 20), (12,), False)]:
        truth = bytes(sum(dims))
        rows = [truth]
        for p in edits:
            vector = bytearray(truth)
            vector[p] = 1
            rows.append(bytes(vector))
        report = certify(sorted(rows), truth, None, None, cpu() + 2, dims)
        assert (report['status'] == 'SAT') == satisfiable
        expected += 1
    return expected


def run():
    begun = time.monotonic()
    proof = BULK / 'tiling_protocol.md'
    proof.write_bytes(NOTE.read_bytes())
    fresh_path, dose_path = RESULTS / 'oracle_fresh.json', RESULTS / 'dose.json'
    original_path = RESULTS / 'oracle_original.json'
    frozen = write_manifest('tiling_freeze', source=pin(Path(__file__)), protocol=pin(proof),
                            fresh=pin(fresh_path), original=pin(original_path), tiny_controls=tiny_checks())
    source = load(manifest('freeze'))
    executable = ROOT / source['tools']['absolute']['path']
    assert pin(executable) == source['tools']['absolute']
    primary = load(RESULTS / 'primary.json')
    samplers = [source_sampler(primary, independent) for independent in (False, True)]
    ctx = load(manifest('disclosures'))
    evaluator = checked(dict(pin(manifest('evaluator')), sha256=ctx['evaluator_commitment']))
    names = hidden_names(training_text(), ALPHABET)
    encoder = historical()
    rows = []
    for fresh, cohort in ((True, load(fresh_path)['rows']), (False, load(original_path)['rows'])):
        for earlier in cohort:
            packet = earlier['packet']
            row = dict(packet=packet, cohort='full' if fresh else 'carried', cpu=earlier['cpu'], status=earlier['status'])
            rows.append(row)
            body = None
            if fresh:
                a, b = [draw.draw(LENGTHS, rng('windows', GENRE, packet)) for draw in samplers]
                assert a == b and a[0] == earlier['positions']
                body = a[1]
            if row['status'] != 'verified':
                continue

            def work(deadline):
                local_deadline = min(deadline - .75, cpu() + 45)
                if fresh:
                    key, ring, truth, cipher, hidden = plant(encoder, body, names, GENRE, packet)
                    _, witnesses = catalogue(executable, key, ring, cipher, truth, hidden, names, encoder, local_deadline)
                    vectors = sorted(witnesses)
                    assert sha(b''.join(vectors)) == earlier['catalogue_sha256']
                    answer = dict(key=key, ring=ring, cipher=cipher)
                else:
                    answer = checked(evaluator['answers'][str(packet)])
                    item = checked(ctx['inputs'][str(packet)])
                    truth = bytes.fromhex(answer['truth'])
                    vectors = list(map(bytes.fromhex, item['vectors']))
                    witnesses = dict(zip(vectors, answer['retained_witnesses']))
                try:
                    return certify(vectors, truth, answer, witnesses, local_deadline)
                except Cap:
                    return dict(status='UNKNOWN', reason='tiling-subcap')

            result = undertake(row, 'tiling', work)
            if result is not None:
                row['tiling'] = result
            print('tiling', row['cohort'], packet, (result or {}).get('status', row['status']),
                  round(row['cpu']['tiling'], 3), flush=True)
    dump(RESULTS / 'tiling.json', dict(rows=rows, freeze=frozen, wall_seconds=time.monotonic()-begun))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preflight', action='store_true')
    if parser.parse_args().preflight:
        print(tiny_checks(), 'exhaustive toy geometry checks passed')
    else:
        run()
