"""Independently verify and grade the sealed W438 tickets."""
from collections import Counter
from itertools import chain
from pathlib import Path
import sys

from audit import apply_key, check_twin, shape_legal
from br2061_grade import literal
from ft1578_runtime import ROOT, pin, read, verify, write
from run import WIDTHS, gauged_move, utc
from schedule import forward_wire
from solve import CONTINUATION, FULL_CAP, MOVE_CAP, PROPOSAL, json_lines
from source import RESULTS, WORK, check_frame, decode, replay_key
from preflight import independent_mask
from sz1996_practice import digest
from wrong_root_audit import prove

MINIMUM = 1007


def audit_proposal(folder, packet, status):
    events = json_lines(folder / 'queries.jsonl')
    moves = json_lines(folder / 'moves.jsonl')
    assert [row['order'] for row in moves] == list(range(1, len(moves)+1))
    assert len(moves) <= MOVE_CAP
    assert len({(row['template'], tuple(row['move'])) for row in moves}) == len(moves)
    move_by_call = {(item['template'], item['call']): item for item in moves}
    live = {}
    calls = Counter()
    seen = Counter()
    order = []
    cursor = 0
    prefix_wire = [row[:30] for row in packet['glyphs']]
    checked = 0
    for at, event in enumerate(events):
        index = event['template']
        if event['kind'] == 'build':
            assert at == index - 1
            live[index] = event['widths'].copy()
            continue
        assert len(live) == 4
        expected = next((i for i in [*range(cursor+1, 5), *range(1, cursor+1)] if live[i]), None)
        assert expected == index
        cursor = index
        widths = live[index]
        width = None if calls[index] % 2 == 0 and len(widths) > 1 else widths[0]
        calls[index] += 1
        assert event['width'] == width and event['call'] == calls[index]
        assert event['cpu_s'] >= event['cpu_before_s']
        if event['status'] is False:
            live[index] = [] if width is None else widths[1:]
        elif width is not None:
            live[index] = widths[1:] + widths[:1]
        item = move_by_call.get((index, event['call']))
        order.append((index, width, event['status']))
        if item is None:
            if event['status'] is True:
                assert at == len(events)-1 and status in {'CPU_CAP', 'DEADLINE', 'RESOURCE_CAP'}
            continue
        seen[index] += 1
        assert event['status'] is True and item['local'] == seen[index]
        assert width is None or item['width'] == width
        assert item['cpu_s'] >= event['cpu_s']
        mask = packet['masks'][index-1]
        sites, move = item['witness_sites'], item['move']
        assert sites[-1] == 0 and len(sites) == 27 and shape_legal(83, move, sites, WIDTHS)
        for deck in (item['witness_deck'], item['deck']):
            assert sorted(deck) == list(range(83))
            assert forward_wire(deck, move, sites, mask) == prefix_wire
            assert apply_key(deck, move, sites, mask) == prefix_wire
            checked += 270
    assert sum(seen.values()) == len(moves)
    if status == 'EXHAUSTED':
        assert len(live) == 4 and not any(live.values())
    if status == 'MOVE_CAP':
        assert len(moves) == MOVE_CAP
    return order, moves, checked


def capacity(must, forbidden):
    """Exact cardinality DP for a circular bank with known reader 0."""
    excluded = {forbidden, 1, 82}
    excluded.update((site + direction) % 83 for site in must for direction in (-1, 1))
    skip, take = 0, -100
    for site in range(1, 83):
        skip, take = max(skip, take), skip + 1 if site not in must and site not in excluded else -100
    return len(must) + max(skip, take)


def depth_of(paths, move):
    """Replay clock-major access against a forced-reader maximum-size certificate."""
    forbidden = move.index(82)
    seen = {0}
    depth = 0
    if forbidden == 0:
        return depth
    for clock in range(max(map(len, paths))):
        for row in paths:
            if clock >= len(row):
                continue
            site = row[clock]
            if site not in seen:
                if site == forbidden or {(site-1) % 83, (site+1) % 83} & seen or len(seen) == 27:
                    return depth
                seen.add(site)
                if capacity(seen, forbidden) < 27:
                    return depth
            depth += 1
    return depth


def audit_native(packet, moves, continuation):
    trials = continuation['trials']
    shorts = [t for t in trials if t['stage'] == 'short']
    full = [t for t in trials if t['stage'] == 'full']
    assert len(shorts) <= MOVE_CAP and len(full) <= FULL_CAP and trials == shorts + full
    assert [t['move_order'] for t in shorts] == list(range(1, len(shorts)+1))
    assert all(t['requested_cpu_s'] == 7 for t in shorts)
    ranked = sorted((t for t in shorts if t['depth'] is not None),
                    key=lambda t: (-t['depth'], t['template'], t['local']))[:FULL_CAP]
    assert [t['move_order'] for t in ranked] == continuation['shortlist']
    assert [t['move_order'] for t in full] == continuation['shortlist'][:len(full)]
    native = continuation['native']
    bounds = [trial[name] for trial in trials for name in ('native_start', 'native_stop')]
    if bounds:
        assert bounds[0] == 0 and bounds[-1] == len(native)
        assert bounds[1:-1:2] == bounds[2:-1:2]
    decks = {}
    depths = 0
    for t in trials:
        order = t['move_order']
        move = moves[order-1]
        assert t['template'] == move['template']
        subprocesses = native[t['native_start']:t['native_stop']]
        assert len(subprocesses) in (0, 1, 2)
        for child in subprocesses:
            raw = (ROOT / verify(child['input'])['path']).read_text().splitlines()
            result = (ROOT / verify(child['output'])['path']).read_text().splitlines()
            assert [list(map(int, row.split())) for row in raw[2:11]] == [
                [len(row), *row] for row in packet['glyphs']]
            assert 0 < child['cpu_requested'] <= child['launch_cpu_left'] + 0.0001
            if child['program'] == 'br2061-v1':
                order_deck = list(map(int, raw[1].split()))
                assert order_deck == (move['deck'] if t['stage'] == 'short' else decks[order])
                assert list(map(int, raw[-2].split())) == move['move']
                assert raw[-1].split() == ['K', '24']
                if not child['returncode']:
                    _, score, depth, _ = result[1].split()
                    repaired = list(map(int, result[2].split()[1:]))
                    independent_score, _, paths = literal(packet['glyphs'], repaired, move['move'], 0)
                    assert int(score) == t['exact_S'] == independent_score
                    assert int(depth) == t['depth'] == depth_of(paths, move['move'])
                    decks[order] = repaired
                    depths += 1
            else:
                assert child['program'] == 'cc2123-namer' and child['cpu_requested'] <= 60
                assert list(map(int, raw[1].split())) == decks[order]
                assert list(map(int, raw[-1].split())) == move['move']
                named = [i for i, line in enumerate(result) if line.startswith('exact ')]
                reported = [offer for offer in continuation['offers']
                            if offer['stage'] == t['stage'] and offer['position'] == t['position']]
                if named and not child['returncode']:
                    assert len(reported) == 1
                    at = named[-1]
                    key = reported[0]['key']
                    assert [list(map(int, result[j].split())) for j in range(at+2, at+5)] == [
                        key['physical'], key['sites'], key['row']]
                    assert float(result[at+1].split()[-1]) == reported[0]['score']
                else:
                    assert not reported
    assert sum(child['cpu_s'] for child in native) <= continuation['cpu_s']
    accepted = [item for item in continuation['offers'] if item['matches']]
    assert len(accepted) <= 1
    assert continuation['selected'] == (accepted[0] if accepted else None)
    if accepted:
        assert accepted[0]['stage'] == trials[-1]['stage']
        assert accepted[0]['position'] == trials[-1]['position']
    return depths


def grade():
    reveal = read(WORK / 'reveal.json')
    seal = read(ROOT / verify(reveal['seal'])['path'])
    inputs = read(ROOT / verify(seal['inputs'])['path'])
    truth = reveal['answers']
    all_rows = {}
    pair_data = {}
    readable_candidates = {}
    equivalence = {}
    masks = [entry['mask'] for entry in read(RESULTS / 'menu.json')['entries']]
    for registered in inputs['cases']:
        ticket = registered['ticket']
        answer = truth[ticket]
        assert digest(answer) == registered['answer_commitment']
        packet_path = ROOT / verify(registered['packet'])['path']
        packet = read(packet_path)
        assert packet['masks'] == masks
        for spec in seal['tickets'][ticket]['files']:
            verify(spec)
        folder = packet_path.parent
        summary = read(folder / 'summary.json')
        detail = answer['details']
        wire = packet['glyphs']
        true_index = detail['template']
        check_frame(wire)
        row = dict(arm=answer['arm'], group=detail['group'], true_template=true_index)
        all_rows[ticket] = row
        if summary is None:
            row.update(status=seal['tickets'][ticket]['failure'], eligible=False)
            continue
        prop, cont = summary['proposal'], summary['continuation']
        query_order, moves, prefix_checks = audit_proposal(folder, packet, prop['status'])
        pair_data[detail['group'], answer['arm']] = (wire, query_order, moves)
        depths = audit_native(packet, moves, cont)
        if answer['arm'] == 'plant':
            true_move = gauged_move(answer['key'])
            assert replay_key(answer['key'], answer['plain'], wire) == 1027
            true_ranks = [m['order'] for m in moves if m['move'] == true_move]
        else:
            true_ranks = []
        certificates = {index: prove(dict(glyphs=wire, crib=mask))['kind']
                        for index, mask in enumerate(masks, 1) if index != true_index}
        row.update(proposal=prop, continuation_status=cont['status'], awake_s=summary['awake_s'],
                   continuation_cpu_s=cont['cpu_s'], queries=len(query_order),
                   moves_by_mask=dict(Counter(m['template'] for m in moves)),
                   prefix_checks=prefix_checks, depth_checks=depths, true_move_ranks=true_ranks,
                   wrong_mask_certificates=certificates,
                   short_trials=sum(t['stage'] == 'short' for t in cont['trials']),
                   full_trials=sum(t['stage'] == 'full' for t in cont['trials']),
                   best_depth=max((t['depth'] or 0 for t in cont['trials']), default=0),
                   within_budget=prop['cpu_s'] <= PROPOSAL and cont['cpu_s'] <= CONTINUATION,
                   selected=None, eligible=False)
        for number, item in enumerate(cont['offers'], 1):
            decoded = decode(item['plaintext'])
            actual_mask = independent_mask([body[:30] for body in decoded])
            assert (actual_mask == masks[item['template']-1]) == item['matches']
            assert replay_key(item['key'], item['plaintext'], wire) == 1027
            offer_id = f'{ticket}/{number}'
            readable_candidates[offer_id] = dict(group=detail['group'], arm=answer['arm'],
                                                 template=item['template'], selected=item['matches'],
                                                 body_order=['E1','W1','E2','W2','E3','W3','E4','W4','E5'],
                                                 bodies=decoded)
            if not item['matches']:
                continue
            row.update(selected=offer_id, offered_template=item['template'],
                       selected_move_rank=item['move_order'], selected_stage=item['stage'],
                       full_replay_cells=1027)
            if answer['arm'] != 'plant':
                continue
            differences = [(body, clock, x, y)
                           for body, (actual, expected) in enumerate(zip(item['plaintext'], answer['plain'], strict=True))
                           for clock, (x, y) in enumerate(zip(actual, expected, strict=True)) if x != y]
            exact = 1027 - len(differences)
            substitutions = Counter((x, y) for _, _, x, y in differences)
            equivalence[ticket] = dict(planted_key=answer['key'], alternative_key=item['key'],
                                       wire=registered['packet'], alternative=offer_id,
                                       planted_plain_digest=digest(answer['plain']),
                                       full_cells_in_both_replays=1027, differences=differences)
            row.update(correct=exact, suffix_correct=757 - sum(t >= 30 for _, t, _, _ in differences),
                       substitutions=[[decode([[x]])[0], decode([[y]])[0], n]
                                      for (x, y), n in sorted(substitutions.items())],
                       eligible=bool(row['within_budget'] and exact >= MINIMUM))

    pairs = []
    for group in range(1, 5):
        if not all((group, arm) in pair_data for arm in ('plant', 'euler')):
            continue
        a, b = [pair_data[group, arm] for arm in ('plant', 'euler')]
        changed = check_twin(a[0], b[0])
        assert all(left == right for left, right in zip(a[1], b[1]))
        witness_fields = ('template', 'call', 'move', 'witness_deck', 'witness_sites')
        assert all(all(x[k] == y[k] for k in witness_fields) for x, y in zip(a[2], b[2]))
        pairs.append(dict(group=group, euler_changed=changed, common_queries=min(len(a[1]), len(b[1])),
                          common_witnesses=min(len(a[2]), len(b[2]))))
    write(RESULTS / 'texts.json', readable_candidates)
    write(RESULTS / 'equivalence.json', equivalence)
    write(RESULTS / 'grades.json', dict(utc=utc(), seal=reveal['seal'], grades=all_rows,
                                       admissions=reveal['admissions'], pair_audit=pairs))


def disposition():
    grades = read(RESULTS / 'grades.json')['grades']
    judgments = read(RESULTS / 'readability.json')
    assert set(judgments['offers']) == set(read(RESULTS / 'texts.json'))
    plants = sum(row['arm'] == 'plant' and row['eligible'] and
                 judgments['offers'][row['selected']]['readable'] for row in grades.values())
    readable_euler = sum(judgments['offers'][offer]['readable']
                         for offer, result in read(RESULTS / 'texts.json').items() if result['arm'] == 'euler')
    complete = all('proposal' in row for row in grades.values())
    gate = 'passed' if complete and plants >= 3 and not readable_euler else 'failed'
    write(RESULTS / 'disposition.json',
          dict(utc=utc(), gate=gate, qualifying_plants=plants, readable_euler=readable_euler,
               all_tickets_completed=complete, grading=pin(RESULTS / 'grades.json'),
               readability=pin(RESULTS / 'readability.json')))


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'disposition':
        disposition()
    else:
        grade()
