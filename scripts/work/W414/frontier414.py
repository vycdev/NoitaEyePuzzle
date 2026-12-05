"""Examine only the unresolved positive-polarity budget-seven face."""

import argparse
from collections import Counter
from time import monotonic, process_time

from run414 import (ProofTrace, erase, independent_inventory, load, physical_replay, reconstruct, save)
from column_transport import bitmap, bits
from commute_linear import checkpoint
from follow414 import union_mask
from hitting_cover import verify_cover
from robust414 import ErasureSpace, SupportAudit, open_cover, packed_reason, save_cover, signature_from_moves, unpacked_reason
from short414 import RunAudit, cover_query


SIGNATURE = 0
BUDGET = 7


def reinterpret(space, original, signature=SIGNATURE):
    coefficients = Counter()
    for tie, multiplier in original['terms']:
        for cell, value in space.original(tie, signature):
            coefficients[cell] += value * multiplier
    support = bitmap(c for c, value in coefficients.items() if c != space.reset and value % space.prime)
    if support & space.erased or coefficients[space.reset] % space.prime:
        return None
    named = Counter()
    for cell in bits(support):
        named[space.labels[cell]] += coefficients[cell]
    active = [(c, k % space.prime) for c, k in sorted(named.items()) if k % space.prime]
    if len(active) != 2 or (active[0][1] + active[1][1]) % space.prime:
        return None
    (a, coefficient), (b, _) = active
    divisor = pow(coefficient, -1, space.prime)
    return support, {'pair': (a, b), 'terms': [(tie, value * divisor % space.prime)
                                             for tie, value in original['terms']]}


def search():
    began, wall = process_time(), monotonic()
    deadline = began + 890
    recorded = load('short_audit')
    assert recorded['lower'] == load('short_search')['rounds'][-1]['budget'] == BUDGET
    assert recorded['coverage']['frontier']['UNSAT'] == 63
    pins = load('short_search')
    complete = open_cover(pins['complete_cover'])
    frontier = open_cover(pins['frontier'])
    assert {int(k) for k, f in frontier['faces'].items() if f['status'] != 'UNSAT'} == {SIGNATURE}
    primary, shape = reconstruct()
    base = union_mask(shape)
    space = ErasureSpace(primary.words, primary.rows, 83, base)
    assert complete['basis'] == frontier['basis'] == space.basis
    run_check = RunAudit(primary.words, primary.rows, 83, shape, space.basis, base)
    tie_check = SupportAudit(primary.words, primary.rows, 83, space.basis, base)
    learned, changed = {}, set()
    for prior in (complete, frontier):
        for face in prior['faces'].values():
            checkpoint(deadline)
            for proof in face.get('proofs', ()):
                if proof['kind'] == 'run':
                    if all(sign == 1 for _, sign in proof['polarity']):
                        learned.setdefault(run_check.check(proof, SIGNATURE), proof)
                    continue
                original = unpacked_reason(proof)
                tested = reinterpret(space, original)
                if tested is None:
                    continue
                support, updated = tested
                assert tie_check.check(SIGNATURE, updated, support) == support
                learned.setdefault(support, {'kind': 'tie', **packed_reason(updated)})
                if tuple(updated['pair']) != tuple(original['pair']) or updated['terms'] != original['terms']:
                    changed.add(support)
    initial = len(learned)
    outcome = cover_query(space, SIGNATURE, {SIGNATURE: learned}, (SIGNATURE,), BUDGET, deadline,
                          proposals=512, cover_seconds=45, chart_seconds=4)
    pin = save_cover('frontier_zero_proof', {'basis': space.basis, 'signature': SIGNATURE,
                                            'budget': BUDGET, 'outcome': outcome})
    save('frontier_zero_search', {'proof_pin': pin, 'status': outcome['status'], 'attempts': outcome['attempts'],
                                  'reason': outcome.get('reason'), 'initial_supports': initial,
                                  'rebased_supports': len(changed), 'final_supports': len(learned),
                                  'cpu_seconds': process_time() - began, 'wall_seconds': monotonic() - wall})
    print('positive-polarity face', outcome['status'], outcome.get('reason'), outcome['attempts'], flush=True)


def audit():
    began, wall = process_time(), monotonic()
    search = load('frontier_zero_search')
    record = open_cover(search['proof_pin'])
    csv, shape, _ = independent_inventory()
    base = union_mask(shape)
    trace = ProofTrace(csv.words, erase(csv.rows, base), 83)
    assert len(trace.signatures(record['basis'])) == len(trace.ties)
    assert record['budget'] == BUDGET and record['signature'] == SIGNATURE
    outcome = record['outcome']
    status = outcome['status']
    check = None
    lower, upper = BUDGET, None
    if status == 'UNSAT':
        run = RunAudit(csv.words, csv.rows, 83, shape, record['basis'], base)
        tie = SupportAudit(csv.words, csv.rows, 83, record['basis'], base)
        supports, counts = [], Counter()
        for proof in outcome['proofs']:
            checkpoint(began + 80)
            if proof['kind'] == 'run':
                s = run.check(proof, SIGNATURE)
            else:
                assert proof['kind'] == 'tie'
                s = tie.check(SIGNATURE, unpacked_reason(proof))
            counts[proof['kind']] += 1
            supports.append(list(bits(s)))
        check = {'supports': counts, 'cover_nodes': verify_cover(supports, outcome['nodes'], outcome['root'], BUDGET)}
        lower = BUDGET + 1
    elif status == 'SAT':
        cells = list(trace.current)
        more = {cells[i] for i in outcome['mask']}
        assert len(more) <= BUDGET and more.isdisjoint(base)
        witness = outcome['witness']
        moves = {int(a): move for a, move in witness['moves'].items()}
        assert signature_from_moves(trace, record['basis'], moves) == SIGNATURE
        check = physical_replay(csv.words, erase(csv.rows, base | more), 83, witness)
        upper = len(more)
    assert process_time() - began < 80
    save('frontier_zero_audit', {'status': status, 'lower': lower, 'upper': upper, 'check': check,
                                 'cpu_seconds': process_time() - began, 'wall_seconds': monotonic() - wall})
    print('positive-polarity replay', status, 'lower', lower, 'upper', upper, flush=True)


def budget_eight():
    began, wall = process_time(), monotonic()
    deadline = began + 830
    assert load('frontier_zero_audit')['lower'] == 8
    prior = open_cover(load('short_search')['frontier'])
    zero = open_cover(load('frontier_zero_search')['proof_pin'])
    previous = {int(sig): face for sig, face in prior['faces'].items()}
    previous[SIGNATURE] = zero['outcome']
    primary, shape = reconstruct()
    base = union_mask(shape)
    space = ErasureSpace(primary.words, primary.rows, 83, base)
    assert zero['basis'] == prior['basis'] == space.basis
    active = tuple(range(1 << len(space.basis)))
    assert set(previous) == set(active) and all(f['status'] == 'UNSAT' for f in previous.values())
    tie = SupportAudit(primary.words, primary.rows, 83, space.basis, base)
    run = RunAudit(primary.words, primary.rows, 83, shape, space.basis, base)
    known = {}
    for signature in active:
        known[signature] = {}
        for proof in previous[signature]['proofs']:
            if proof['kind'] == 'run':
                support = run.check(proof, signature)
            else:
                assert proof['kind'] == 'tie'
                support = tie.check(signature, unpacked_reason(proof))
            known[signature][support] = proof
    order = sorted(active, key=lambda sig: (sig != 0, previous[sig]['attempts'], sig))
    faces = {}
    for signature in order:
        if process_time() >= deadline:
            break
        result = cover_query(space, signature, known, active, 8, deadline,
                             proposals=128, cover_seconds=15, chart_seconds=4)
        faces[signature] = result
        if len(faces) % 8 == 0 or result['status'] == 'SAT':
            print('budget eight', len(faces), dict(Counter(f['status'] for f in faces.values())), flush=True)
        if result['status'] == 'SAT':
            break
    pin = save_cover('budget_eight_proof', {'basis': space.basis, 'budget': 8, 'faces': faces, 'order': order})
    save('budget_eight_search', {'proof_pin': pin, 'counts': Counter(f['status'] for f in faces.values()),
                                 'unresolved': {sig: f['reason'] for sig, f in faces.items() if f['status'] == 'UNKNOWN'},
                                 'total_proposals': sum(f['attempts'] for f in faces.values()),
                                 'cpu_seconds': process_time() - began, 'wall_seconds': monotonic() - wall})


def audit_eight():
    began, wall = process_time(), monotonic()
    record = open_cover(load('budget_eight_search')['proof_pin'])
    assert record['budget'] == 8
    csv, shape, _ = independent_inventory()
    base = union_mask(shape)
    tie = SupportAudit(csv.words, csv.rows, 83, record['basis'], base)
    run = RunAudit(csv.words, csv.rows, 83, shape, record['basis'], base)
    correct = set(range(1 << len(record['basis'])))
    assert correct == set(record['order']) and len(correct) == len(record['order'])
    counts, visited = Counter(), set()
    nodes, upper, replay, capped = 0, None, None, False
    try:
        for key in record['order']:
            if str(key) not in record['faces']:
                break
            checkpoint(began + 80)
            face = record['faces'][str(key)]
            assert key not in visited
            visited.add(key)
            status = face['status']
            if status == 'SAT':
                cells = list(run.index)
                extra = {cells[x] for x in face['mask']}
                assert extra.isdisjoint(base) and len(extra) <= 8
                moves = {int(a): move for a, move in face['witness']['moves'].items()}
                assert signature_from_moves(run.trace, record['basis'], moves) == key
                replay = physical_replay(csv.words, erase(csv.rows, base | extra), 83, face['witness'])
                upper = len(extra)
            elif status == 'UNSAT':
                supports = []
                for proof in face['proofs']:
                    if proof['kind'] == 'run':
                        support = run.check(proof, key)
                    else:
                        assert proof['kind'] == 'tie'
                        support = tie.check(key, unpacked_reason(proof))
                    supports.append(list(bits(support)))
                nodes += verify_cover(supports, face['nodes'], face['root'], 8)
            else:
                assert status == 'UNKNOWN'
            counts[status] += 1
    except BudgetReached:
        capped = True
    lower = 9 if counts['UNSAT'] == len(correct) else 8
    save('budget_eight_audit', {'lower': lower, 'upper': upper, 'checked': counts, 'cover_nodes': nodes,
                                'replay': replay, 'replay_capped': capped, 'cpu_seconds': process_time() - began,
                                'wall_seconds': monotonic() - wall})
    print('budget eight replay', dict(counts), 'lower', lower, 'upper', upper, flush=True)


def finish_eight():
    began, wall = process_time(), monotonic()
    checked = load('budget_eight_audit')
    assert checked['lower'] == 8 and checked['checked'] == {'UNSAT': 61, 'UNKNOWN': 3}
    before = open_cover(load('short_search')['frontier'])
    zero = open_cover(load('frontier_zero_search')['proof_pin'])
    latest = open_cover(load('budget_eight_search')['proof_pin'])
    active = tuple(sorted(int(k) for k, face in latest['faces'].items() if face['status'] == 'UNKNOWN'))
    assert active == (0, 3, 7)
    primary, shape = reconstruct()
    base = union_mask(shape)
    space = ErasureSpace(primary.words, primary.rows, 83, base)
    assert before['basis'] == zero['basis'] == latest['basis'] == space.basis
    run = RunAudit(primary.words, primary.rows, 83, shape, space.basis, base)
    tie = SupportAudit(primary.words, primary.rows, 83, space.basis, base)
    known = {sig: {} for sig in active}
    seen = set()
    for face in (*before['faces'].values(), zero['outcome'], *latest['faces'].values()):
        for proof in face.get('proofs', ()):
            key = repr(proof)
            if key in seen:
                continue
            seen.add(key)
            for sig in active:
                if proof['kind'] == 'run':
                    on = {bit for bit in range(sig.bit_length()) if sig >> bit & 1}
                    if all(sign == (-1) ** (len(on & run.run_masks[r]) % 2) for r, sign in proof['polarity']):
                        known[sig].setdefault(run.check(proof, sig), proof)
                else:
                    assert proof['kind'] == 'tie'
                    updated = reinterpret(space, unpacked_reason(proof), sig)
                    if updated is not None:
                        support, reason = updated
                        assert tie.check(sig, reason, support) == support
                        known[sig].setdefault(support, {'kind': 'tie', **packed_reason(reason)})
    started = {sig: len(row) for sig, row in known.items()}
    attempts = []
    for sig in active:
        cpu = process_time()
        outcome = cover_query(space, sig, known, active, 8, cpu + 240,
                              proposals=512, cover_seconds=30, chart_seconds=4)
        pin = save_cover(f'finish_eight_{sig}_proof', {'basis': space.basis, 'budget': 8, 'signature': sig,
                                                        'outcome': outcome})
        attempts.append({'signature': sig, 'status': outcome['status'], 'attempts': outcome['attempts'],
                         'reason': outcome.get('reason'), 'initial_supports': started[sig], 'new_total': len(known[sig]),
                         'proof_pin': pin, 'cpu_seconds': process_time() - cpu})
        save('finish_eight_search', {'faces': attempts, 'cpu_seconds': process_time() - began,
                                      'wall_seconds': monotonic() - wall})
        print({k: v for k, v in attempts[-1].items() if k != 'proof_pin'}, flush=True)
        if outcome['status'] == 'SAT':
            break


def audit_finish_eight():
    began, wall = process_time(), monotonic()
    csv, shape, _ = independent_inventory()
    base = union_mask(shape)
    visits, counts, nodes, upper, replay = set(), Counter(), 0, None, None
    for item in load('finish_eight_search')['faces']:
        checkpoint(began + 80)
        record = open_cover(item['proof_pin'])
        sig = record['signature']
        assert sig == item['signature'] and sig in (0, 3, 7) and sig not in visits and record['budget'] == 8
        visits.add(sig)
        outcome = record['outcome']
        status = outcome['status']
        assert status == item['status']
        run = RunAudit(csv.words, csv.rows, 83, shape, record['basis'], base)
        if status == 'UNSAT':
            tie = SupportAudit(csv.words, csv.rows, 83, record['basis'], base)
            supports = [(run.check(p, sig) if p['kind'] == 'run' else tie.check(sig, unpacked_reason(p)))
                        for p in outcome['proofs']]
            nodes += verify_cover([list(bits(s)) for s in supports], outcome['nodes'], outcome['root'], 8)
        elif status == 'SAT':
            cells = list(run.index)
            extra = {cells[x] for x in outcome['mask']}
            assert extra.isdisjoint(base) and len(extra) <= 8
            moves = {int(a): move for a, move in outcome['witness']['moves'].items()}
            assert signature_from_moves(run.trace, record['basis'], moves) == sig
            replay = physical_replay(csv.words, erase(csv.rows, base | extra), 83, outcome['witness'])
            upper = len(extra)
        else:
            assert status == 'UNKNOWN'
        counts[status] += 1
    lower = 9 if counts['UNSAT'] == 3 else 8
    save('finish_eight_audit', {'lower': lower, 'upper': upper, 'checked': counts, 'cover_nodes': nodes,
                                'replay': replay, 'cpu_seconds': process_time() - began,
                                'wall_seconds': monotonic() - wall})
    print('focused budget-eight replay', dict(counts), 'lower', lower, 'upper', upper, flush=True)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('search', 'audit', 'budget_eight', 'audit_eight',
                                          'finish_eight', 'audit_finish_eight'))
    globals()[parser.parse_args().stage]()
