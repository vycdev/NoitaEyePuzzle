"""Independent physical, ranking, timing, and commitment checks for W431."""
from collections import Counter
from itertools import pairwise, zip_longest
from random import Random
from time import process_time

from audit import apply_key, independent_replay, inverse_origins, shape_legal
from br2061_grade import literal
from cc2123_common import seed
from ft1578_runtime import ROOT, pin, read, verify, write
from jl1966_cases import pattern
from packets import frame_ok, runos
from run import WIDTHS, gauged_move, utc
from schedule import forward_wire
from sz1996_practice import digest
from verify_run import audit_order, native_audit, same_prefix
from worker import (CONTINUATION_CAP, CONTINUATION_LAUNCH, DELAY_LAUNCH, DELAY_SLICE,
                    MODES, MOVE_LIMIT, PROPOSAL_CAP, RESULTS, WORK, json_lines)

N = 83
SPACE = 26
CELLS = 1027
ALPHABET = 'abcdefghijklmnopqrstuvwxyz '


def max_bank(n, selected, forbidden):
    """Sum the exact independent-set capacity of the remaining disjoint paths."""
    blocked = {forbidden} | {site for x in selected for site in ((x-1) % n, x, (x+1) % n)}
    width = total = 0
    for site in range(1, n+1):
        if site % n in blocked:
            total += (width+1)//2
            width = 0
        else:
            width += 1
    return len(selected) + total


def finite_capacity():
    checks = 0
    for n in (3, 5, 7, 9):
        legal = []
        for mask in range(1, 1 << n, 2):
            members = {p for p in range(n) if mask & (1 << p)}
            if all((p+1) % n not in members for p in members):
                legal.append(members)
        for forbidden in range(1, n):
            for selected in legal:
                if forbidden in selected:
                    continue
                exact = max(len(bank) for bank in legal if selected <= bank and forbidden not in bank)
                assert max_bank(n, selected, forbidden) == exact
                checks += 1
    return checks


def prefix_depth(glyphs, deck, move):
    """Replay columns in physical order and count until a legal read bank cannot be extended."""
    forbidden = move.index(N - 1)
    if forbidden == 0:
        return 0
    seen = {0}
    boards = [deck[:] for _ in glyphs]
    depth = 0
    for column in zip_longest(*glyphs):
        for panel, glyph in enumerate(column):
            if glyph is None:
                continue
            board = boards[panel]
            site = board.index(glyph)
            if site == forbidden:
                return depth
            if site not in seen:
                if len(seen) == 27 or (site - 1) % N in seen or (site + 1) % N in seen:
                    return depth
                seen.add(site)
                if max_bank(N, seen, forbidden) < 27:
                    return depth
            board = board[1:] + board[:1]
            if site == 0:
                board = [board[before] for before in move]
            boards[panel] = board
            depth += 1
    return depth


def verify_full(key, text, packet):
    assert independent_replay(key, text, packet['glyphs'], WIDTHS) == CELLS
    assert forward_wire(key['physical'], key['row'], key['sites'], text) == packet['glyphs']
    return pattern([body[:30] for body in text], SPACE)[0] == packet['crib']


def check_arcs(packet, event):
    wanted = [body[:30] for body in packet['glyphs']]
    row, sites = event['move'], event['witness_sites']
    assert sites[-1] == 0 and len(sites) == 27 and shape_legal(N, row, sites, WIDTHS)
    assert sum(i != p for i, p in enumerate(row)) == event['width']
    for key in ('deck', 'witness_deck'):
        deck = event[key]
        assert sorted(deck) == list(range(N))
        assert forward_wire(deck, row, sites, packet['crib']) == wanted
        assert apply_key(deck, row, sites, packet['crib']) == wanted
    constraints = {}
    for head, wire in zip(packet['crib'], wanted, strict=True):
        origins = inverse_origins(N, head, sites, row)
        for origin, glyph in zip(origins, wire, strict=True):
            assert constraints.setdefault(origin, glyph) == glyph
    remainder = sorted(set(range(N)) - set(constraints.values()))
    Random(seed(packet['ticket'], 'fill', event['width'])).shuffle(remainder)
    unused = iter(remainder)
    filled = [constraints[i] if i in constraints else next(unused) for i in range(N)]
    assert filled == event['deck']
    return 2 * len(wanted) * 30


def native_input(packet, move, receipt, deck):
    lines = (ROOT / verify(receipt['input'])['path']).read_text().splitlines()
    output = (ROOT / verify(receipt['output'])['path']).read_text().splitlines()
    verify(receipt['log'])
    mode, advance, native_seed, requested, _ = lines[0].split()
    assert advance == '1'
    kind = 'repair' if receipt['program'] == 'br2061-v1' else 'name'
    assert int(mode) == (2 if kind == 'repair' else 1)
    independent_seed = seed(f'{digest([packet["ticket"], move["move"]])}/{kind}')
    assert int(native_seed) == independent_seed
    assert float(requested) == receipt['cpu_requested']
    assert float(requested) > 0 and receipt['launch_cpu_left'] > 0
    assert list(map(int, lines[1].split())) == deck
    for body, wire in zip(packet['glyphs'], lines[2:11], strict=True):
        assert [len(body), *body] == list(map(int, wire.split()))
    assert list(map(int, lines[-2 if kind == 'repair' else -1].split())) == move['move']
    if kind == 'repair':
        assert lines[-1].split() == ['K', '24'] and lines[-3].split() == ['0', '0']
    else:
        assert float(requested) <= 60.
        _, bank, _ = literal(packet['glyphs'], deck, move['move'], 0)
        assert list(map(int, lines[-2].split())) == sorted(bank[:-1]) + [0]
    return output


def native_repair(output, receipt, packet, move, reported=None):
    final, score, depth, capped = output[1].split()
    label, *cards = output[2].split()
    assert final == 'final' and label == 'deck'
    deck = list(map(int, cards))
    assert sorted(deck) == list(range(N))
    score, depth = int(score), int(depth)
    computed, bank, paths = literal(packet['glyphs'], deck, move['move'], 0)
    assert score == computed and depth == prefix_depth(packet['glyphs'], deck, move['move'])
    assert (depth == CELLS) == all(site in bank for path in paths for site in path)
    native_clock = next([float(t) for t in line.split()[1:]] for line in output if line.startswith('cpu '))
    assert sum(native_clock) <= receipt['cpu_s'] + .025
    revised = dict(deck=deck, score=score, depth=depth, capped=bool(int(capped)), cpu_s=receipt['cpu_s'])
    if reported is not None:
        assert reported == revised
    return revised


def native_name(output, packet, move, deck, selected):
    witnesses = [i for i, line in enumerate(output) if line.startswith('exact ')]
    if not witnesses:
        assert selected is None
        return
    at = witnesses[-1]
    label, covered, score = output[at+1].split()
    reset, sites, pull = (list(map(int, line.split())) for line in output[at+2:at+5])
    assert label == 'witness' and int(covered) == CELLS
    assert reset == deck and pull == move['move']
    assert selected is not None and selected['score'] == float(score)
    assert selected['key'] == dict(physical=reset, row=pull, sites=sites, advance=1)
    assert verify_full(selected['key'], selected['plaintext'], packet) == selected['crib_matches']


def audit_first(root, packet, moves, result):
    charged = 0.
    checked = 0
    judged = []
    advanced = []
    last_left = CONTINUATION_LAUNCH
    previous_spent = 0.
    selected = None
    max_depth = 0
    for position, trial in enumerate(result['attempts']):
        move = moves[position]
        assert move['index'] == trial['index'] and selected is None
        box = root / trial['folder']
        record = read(box / 'audit.json')
        left = trial['allowance_cpu_s']
        assert 10. < left <= CONTINUATION_LAUNCH-charged+1e-8
        assert left <= last_left - previous_spent + 1e-8
        assert record['allowance_cpu_s'] == left
        assert record['reserve_cpu_s'] == min(300., max(0., left-10.))
        legacy_checks, _ = native_audit(record, box, packet, [move])
        deck = move['deck']
        used = 0.
        for native in record['native']:
            name = native['label']
            output = native_input(packet, move, native, deck)
            ask = native['cpu_requested']
            assert native['launch_cpu_left'] <= left - used + 1e-6
            assert ask <= native['launch_cpu_left'] + 1e-5
            if name.startswith('judge'):
                assert ask == 7. and left - record['reserve_cpu_s'] > 9.
            if name.startswith('repair'):
                assert 0 < ask <= left - used - 63. + 1e-5
            used += native['cpu_s']
            if native['returncode']:
                assert native['watchdog'] is not None or not output
                continue
            if name.startswith(('judge', 'repair')):
                incumbent = native_repair(output, native, packet, move)
                deck = incumbent['deck']
                checked += 1
                max_depth = max(max_depth, incumbent['depth'])
        assert used == trial['native_cpu_s']
        assert abs(used + record['host_cpu_s'] - record['measured_cpu_s']) < 1e-8
        assert legacy_checks == len(record['judges']) + len(record['repairs'])
        if record['judges']:
            judged.append(move['index'])
        if record['repairs'] or any(n['label'] == 'naming' for n in record['native']):
            advanced.append(move['index'])
        selected = record['legal_key']
        charged += used
        last_left, previous_spent = left, record['measured_cpu_s']
    assert selected == result['selected']
    assert abs(result['native_cpu_s'] - charged) < 1e-8
    assert abs(result['cpu_s']-result['host_cpu_s']-charged) < 1e-8
    return dict(checked=checked, judged=judged, advanced=advanced, max_depth=max_depth)


def audit_short(packet, moves, result, allowance, slice_cpu, finish):
    by_index = {move['index']: move for move in moves}
    judged = {}
    repaired = {}
    consumed = 0.
    checks = 0
    call = 0
    count = 0
    advancement = []
    selected = None
    for number, stage in enumerate(result['steps']):
        index, label = stage['index'], stage['stage']
        move = by_index[index]
        if label == 'short':
            assert number < len(moves) and index == moves[number]['index'] and not advancement
            assert stage['source'] == 'starter'
            deck = move['deck']
        else:
            assert finish and selected is None
            assert index in result['finalists']
            if not advancement or advancement[-1] != index:
                advancement.append(index)
            deck = (repaired if label == 'name-long' else judged)[index]['deck']
        assert stage['cpu_left'] <= allowance - consumed + 1e-7
        assert stage['cpu_left'] > 0.
        if stage['native_count'] == 0:
            assert stage['result'] is None
            continue
        assert stage['native_count'] == 1
        native = result['native'][call]
        call += 1
        assert native['launch_cpu_left'] <= stage['cpu_left'] + 1e-8
        assert native['cpu_requested'] <= native['launch_cpu_left'] + 1e-5
        output = native_input(packet, move, native, deck)
        consumed += native['cpu_s']
        if native['returncode']:
            assert stage['result'] is None
            continue
        if label == 'short':
            assert native['cpu_requested'] == slice_cpu
            count += 1
            judged[index] = native_repair(output, native, packet, move, stage['result'])
            checks += 1
        elif label == 'long':
            remaining = len(result['finalists']) - result['finalists'].index(index)
            # The scheduler marks the audit step just after computing the allocation.
            recovered_left = native['cpu_requested'] * remaining + 63.
            assert stage['cpu_left'] <= recovered_left + .00001
            assert recovered_left <= stage['cpu_left'] + .05 and recovered_left > 64.
            assert stage['source'] == 'short'
            repaired[index] = native_repair(output, native, packet, move, stage['result'])
            checks += 1
        else:
            assert label in ('name-short', 'name-long')
            assert (repaired if label == 'name-long' else judged)[index]['depth'] == CELLS
            selected, cost = stage['result']
            assert abs(cost - native['cpu_s']) < 1e-8
            native_name(output, packet, move, deck, selected)
    assert call == len(result['native']) and count == len(judged)
    assert abs(consumed - result['native_cpu_s']) < 1e-8
    assert abs(result['cpu_s']-result['host_cpu_s']-consumed) < 1e-8
    # Stable descending sort of the depths in tape order, independent of production ranking.
    ranked = [move['index'] for move in moves if move['index'] in judged]
    ranked.sort(key=lambda i: judged[i]['depth'], reverse=True)
    assert result['ranked'] == ranked and result['finalists'] == ranked[:3]
    assert advancement == ranked[:len(advancement)]
    assert result['selected'] == selected
    return dict(checked=checks, judged=list(judged), advanced=advancement,
                depths={i: r['depth'] for i, r in judged.items()}, ranked=ranked,
                max_depth=max((r['depth'] for r in [*judged.values(), *repaired.values()]), default=0))


def validate_seal(reveal, key):
    reference = reveal[f'{key}_seal']
    sealed = read(ROOT / verify(reference)['path'])
    manifest = read(ROOT / verify(sealed['manifest'])['path'])
    assert manifest.keys() == sealed['tickets'].keys()
    for ticket, row in manifest.items():
        receipt = sealed['tickets'][ticket]
        assert len(row['files']) == receipt['file_count'] and digest(row['files']) == receipt['sha256']
        assert row['failure'] == receipt['failure']
        for entry in row['files']:
            verify(entry)
    return sealed


def grade_selected(result, packet, answer, proposal):
    selected = result['selected']
    qualified = False
    grade = dict(cpu_s=result['cpu_s'], cpu_with_tape_s=result['cpu_s'] + proposal['total_cpu_s'],
                 selected=selected is not None, correct=None, crib=None, structural_qualification=False)
    if selected is None:
        return grade
    text = selected['plaintext']
    crib = verify_full(selected['key'], text, packet)
    grade.update(crib=crib, display=[''.join(ALPHABET[i] for i in body) for body in text],
                 score=selected['score'], replayed=CELLS)
    if answer['role'] == 'plant':
        differences = [[b+1, t+1, ALPHABET[p], ALPHABET[q]]
                       for b, (expected, observed) in enumerate(zip(answer['plain'], text, strict=True))
                       for t, (p, q) in enumerate(zip(expected, observed, strict=True)) if p != q]
        correct = CELLS - len(differences)
        qualified = (correct >= 1007 and crib and result['cpu_s'] <= CONTINUATION_CAP
                     and proposal['total_cpu_s'] <= PROPOSAL_CAP)
        grade.update(correct=correct, differences=differences,
                     witness=dict(plant=answer['key'], selected=selected['key'], wire_sha256=digest(packet['glyphs'])),
                     structural_qualification=qualified)
    return grade


def rank_truth(order, depths, generating):
    if generating is None or generating not in depths:
        return None
    return dict(rank=order.index(generating)+1, depth=depths[generating],
                tied=sum(value == depths[generating] for value in depths.values()))


def replay_sources():
    reservation = read(RESULTS / 'reservations.json')
    texts = dict(runos())
    intervals = sorted(reservation['fresh'] + [w for stage in reservation['prior'].values() for w in stage])
    fragments = []
    for name, lo, hi in intervals:
        assert 0 <= lo < hi <= len(texts[name]) and hi-lo == 136
        fragments.append(texts[name][lo:hi])
    assert len(set(fragments)) == len(fragments) == 280
    assert all(a[0] != b[0] or a[2] <= b[1] for a, b in pairwise(intervals))
    return len(intervals)


def main():
    started = process_time()
    reveal = read(WORK / 'reveal.json')
    main_seal = validate_seal(reveal, 'main')
    delay_seal = validate_seal(reveal, 'delay')
    committed = read(RESULTS / 'inputs.json')['tickets']
    records = {}
    orders = {}
    packets = {}
    pairing = {}
    opening_checks = 0
    for item in committed:
        ticket = item['ticket']
        answer = reveal['truth'][ticket]
        assert digest(answer) == item['answer_commitment']
        box = WORK / 'tickets' / ticket
        packet = read(ROOT / verify(item['packet'])['path'])
        assert frame_ok(packet['glyphs'])
        packets[ticket] = packet
        summary = read(box / 'proposal.json')
        row = dict(group=answer['group'], role=answer['role'], proposal=summary,
                   details=answer['details'], failure=main_seal['tickets'][ticket]['failure'])
        records[ticket] = row
        pairing.setdefault(answer['group'], {})[answer['role']] = ticket
        if answer['role'] == 'plant':
            assert verify_full(answer['key'], answer['plain'], packet)
        if not summary or row['failure']:
            continue
        assert summary['total_cpu_s'] == summary['proposal_cpu_s'] + summary['host_cpu_s']
        order = audit_order(box, packet, summary)
        orders[ticket] = order
        moves = order['moves']
        assert len(moves) == summary['moves'] <= MOVE_LIMIT
        if summary['status'] == 'COVERED_16':
            assert len(moves) == MOVE_LIMIT
        opening_checks += sum(check_arcs(packet, move) for move in moves)
        generating = None
        if answer['role'] == 'plant':
            actual_move = gauged_move(answer['key'])
            generating = next((move['index'] for move in moves if move['move'] == actual_move), None)
        row.update(generating=generating, query_replies=len(order['queries']))
        for mode in MODES:
            root = box / mode
            result = read(root / 'summary.json')
            audit = (audit_first(root, packet, moves, result) if mode == 'first_offer' else
                     audit_short(packet, moves, result, CONTINUATION_LAUNCH, 7., True))
            verdict = grade_selected(result, packet, answer, summary)
            verdict['structural_qualification'] &= generating is not None and summary['status'] != 'PROPOSAL_ERROR'
            row[mode] = verdict | audit | dict(generating_judged=generating in audit['judged'],
                                              generating_advanced=generating in audit['advanced'])
        if ticket not in delay_seal['tickets'] or delay_seal['tickets'][ticket]['failure']:
            continue
        folder = WORK / 'delay' / ticket
        menu = read(folder / 'moves.json')
        actual_indices = [m['index'] for m in moves if m['index'] != generating][:9] + [generating]
        assert [m['index'] for m in menu] == actual_indices
        assert [next(m for m in moves if m['index'] == i) for i in actual_indices] == menu
        opening_checks += sum(check_arcs(packet, m) for m in menu)
        result = read(folder / 'summary.json')
        audit = audit_short(packet, menu, result, DELAY_LAUNCH, DELAY_SLICE, False)
        cached = row['short_first']['depths']
        reordered = sorted((i for i in actual_indices if i in cached), key=lambda i: -cached[i])
        row['delay'] = audit | dict(cpu_s=result['cpu_s'], tape=actual_indices,
                                    within_budget=result['cpu_s'] <= 60.,
                                    full_main_rerank=len(reordered) == len(menu),
                                    generating=rank_truth(audit['ranked'], audit['depths'], generating),
                                    generating_cached=rank_truth(reordered, {i: cached[i] for i in reordered}, generating))

    twin_checks = {}
    for group, pair in pairing.items():
        plant, twin = (packets[pair[role]] for role in ('plant', 'euler'))
        assert plant['crib'] == twin['crib']
        changed = 0
        for original, shuffled in zip(plant['glyphs'], twin['glyphs'], strict=True):
            assert original[:30] == shuffled[:30] and original[-1] == shuffled[-1]
            assert Counter(pairwise(original)) == Counter(pairwise(shuffled)) and original != shuffled
            changed += sum(a != b for a, b in zip(original, shuffled, strict=True))
        equal = same_prefix(orders[pair['plant']], orders[pair['euler']]) if set(pair.values()) <= orders.keys() else None
        twin_checks[group] = dict(changed=changed, order_comparison=equal)
    write(RESULTS / 'grades.json', dict(utc=utc(), cases=records, twin_checks=twin_checks,
                                        opening_cells_per_route=opening_checks,
                                        independently_checked_bank_limits=finite_capacity(),
                                        disjoint_intervals=replay_sources(),
                                        audit_cpu_s=process_time()-started))


if __name__ == '__main__':
    main()
