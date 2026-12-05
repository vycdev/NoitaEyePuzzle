"""Grade the sealed W412 inputs and reconstruct both schedules independently."""
from collections import Counter
from itertools import pairwise
import json
from time import process_time

from audit import apply_key, check_twin, independent_replay, shape_legal
from br2061_grade import literal
from cohort import ARM_ORDER, RESULTS, WORK
from crib_control import certificate
from dr2012_model import LENGTHS, N, SPACE
from ft1578_runtime import ROOT, pin, read, verify, write
from jl1966_cases import pattern
from packets import frame_ok
from run import WIDTHS, gauged_move, utc
from schedule import forward_wire
from sz1996_practice import digest


def json_lines(path):
    if not path.exists():
        return []
    with path.open() as stream:
        return [json.loads(line) for line in stream if line.endswith('\n')]


def audit_order(box, packet, summary):
    tape = json_lines(box / 'events.jsonl')
    queries = json_lines(box / 'queries.jsonl')
    if not tape:
        assert not queries
        return dict(moves=[], queries=[], checks=0, status=summary['status'])
    assert tape[0]['kind'] == 'build'
    build = tape[0]
    moves = [row for row in tape if row['kind'] == 'move']
    assert [row['index'] for row in moves] == list(range(1, len(moves)+1))
    by_call = {row['call']: row for row in moves}
    assert len(by_call) == len(moves) == len({tuple(row['move']) for row in moves}) <= 32
    widths = build['widths']
    pending = [w for w in WIDTHS if widths[str(w)]['status'] != 'UNSAT']
    prior_cpu = build['cpu_s']
    complete = 0
    for i, query in enumerate(queries):
        assert query['call'] == i+1
        assert query['cpu_return'] >= query['cpu_before'] >= prior_cpu - .005
        prior_cpu = query['cpu_return']
        assert pending
        expected = None if i % 2 == 0 and len(pending) > 1 else pending[0]
        assert query['width'] == expected
        if query['status'] is False:
            pending = pending[1:] if expected is not None else []
        elif expected is not None:
            pending = pending[1:] + pending[:1]
        event = by_call.get(i+1)
        if event is not None:
            assert query['status'] is True
            assert event['cpu_s'] >= query['cpu_return'] and (expected is None or expected == event['width'])
            prior_cpu = event['cpu_s']
        elif query['status'] is True:
            # SIGPROF can cut the final returned witness before the independent replay.
            assert i == len(queries)-1 and summary['status'] == 'CPU_CAP'
            break
        complete += 1
    assert all(call <= complete for call in by_call)
    if summary['status'] == 'EXHAUSTED':
        assert not pending
    if summary['status'] == 'OFFER_STOP':
        assert tape[-1]['kind'] == 'end' and len(moves) >= 1
        assert moves[-1]['call'] == len(queries)
    if summary['status'] == 'COVERED_32':
        assert len(moves) == 32
    checked = 0
    for event in moves:
        witness, starter, move, sites = (event[k] for k in ('witness_deck', 'deck', 'move', 'witness_sites'))
        assert sites[-1] == 0 and len(sites) == 27 and shape_legal(N, move, sites, WIDTHS)
        wire = [body[:30] for body in packet['glyphs']]
        assert sorted(witness) == sorted(starter) == list(range(N))
        assert forward_wire(witness, move, sites, packet['crib']) == wire
        assert forward_wire(starter, move, sites, packet['crib']) == wire
        checked += 2 * len(wire) * 30
    wait4 = summary['wait4_proposal']
    assert abs(wait4['user_s'] + wait4['system_s'] - summary['proposal_cpu_s']) < 1e-8
    cpu_from_tape = max(prior_cpu, tape[-1].get('cpu_s', 0.))
    assert cpu_from_tape <= summary['proposal_cpu_s'] + .15
    return dict(moves=moves, queries=queries[:complete], checks=checked,
                tape_to_wait4_s=summary['proposal_cpu_s'] - cpu_from_tape, status=summary['status'])


def native_audit(row, folder, packet, offers):
    ranks = sorted(row['judges'], key=lambda trial: (trial['exact_S'], trial['width'], trial['move']))
    by_width = [[r['move'] for r in offers if r['width'] == width] for width in WIDTHS]
    round_robin = [moves[i] for i in range(max(map(len, by_width))) for moves in by_width if i < len(moves)]
    assert [r['move'] for r in row['judges']] == round_robin[:len(row['judges'])]
    active = {tuple(move['move']): move for move in offers}
    start = {m: candidate['deck'] for m, candidate in active.items()}
    ranked_decks = {}
    repair_sources = {}
    selected_from = None
    checked_scores = 0
    subclock_csv = []
    for trial in row['native']:
        source = (ROOT / verify(trial['input'])['path']).read_text().splitlines()
        output = (ROOT / verify(trial['output'])['path']).read_text().splitlines()
        head, deck = source[:2]
        assert float(head.split()[3]) == trial['cpu_requested']
        assert 0 < trial['cpu_requested'] <= trial['launch_cpu_left'] + 1e-4
        assert list(map(int, deck.split())) in (list(start.values()) + list(ranked_decks.values()) +
                                               list(repair_sources.values()))
        for body, record in zip(packet['glyphs'], source[2:11], strict=True):
            assert [len(body), *body] == [int(a) for a in record.split()]
        move = tuple(map(int, source[-2 if trial['program'] == 'br2061-v1' else -1].split()))
        assert move in active
        match trial['label'].split('-')[0]:
            case 'judge':
                assert list(map(int, deck.split())) == start[move]
                match_trial = next(a for a in row['judges'] if tuple(a['move']) == move) if not trial['returncode'] else None
            case 'repair':
                index = int(trial['label'].split('-')[-1])
                assert index < 3 and tuple(ranks[index]['move']) == move
                assert list(map(int, deck.split())) == ranked_decks[move]
                match_trial = row['repairs'][index] if not trial['returncode'] else None
            case 'naming':
                match_trial = None
                search = [line.split() for line in output if line.startswith('search ')]
                if search:
                    subclock_csv.append(trial['cpu_s']-float(search[-1][1]))
                names = [i for i, line in enumerate(output) if line.startswith('exact ')]
                if names:
                    at = names[-1]
                    mark, covered, score = output[at+1].split()
                    assert mark == 'witness' and int(covered) == 1027
                    final_deck, final_sites, final_move = [list(map(int, line.split()))
                                                          for line in output[at+2:at+5]]
                    assert final_deck == list(map(int, deck.split()))
                    assert tuple(final_move) == move
                    selected_from = (final_deck, final_sites, final_move, float(score))
            case _:
                raise AssertionError(trial['label'])
        if trial['program'] == 'br2061-v1':
            assert head.split()[:2] == ['2', '1']
            assert source[-1].split() == ['K', '24']
            if trial['label'].startswith('judge'):
                assert trial['cpu_requested'] == 7.
        else:
            assert head.split()[:2] == ['1', '1']
            assert trial['cpu_requested'] <= 60.
        if match_trial is not None:
            assert match_trial['move'] == list(move) and abs(match_trial['cpu_s'] - trial['cpu_s']) < 1e-8
            tag, native_score, native_depth, _ = output[1].split()
            kind, *cards = output[2].split()
            assert tag == 'final' and kind == 'deck'
            cards = list(map(int, cards))
            assert sorted(cards) == list(range(N))
            exact_score, bank, paths = literal(packet['glyphs'], cards, move, 0)
            assert int(native_score) == match_trial['exact_S'] == exact_score
            assert int(native_depth) == match_trial['depth']
            assert (int(native_depth) == 1027) == all(p in bank for path in paths for p in path)
            if trial['label'].startswith('judge'):
                ranked_decks[move] = cards
            else:
                repair_sources[move] = cards
            durations = next([float(t) for t in line.split()[1:]] for line in output if line.startswith('cpu '))
            subclock_csv.append(trial['cpu_s']-sum(durations))
            checked_scores += 1
    if row['legal_key']:
        assert selected_from is not None
        deck, sites, move, score = selected_from
        found = row['legal_key']
        assert found['key'] == dict(physical=deck, sites=sites, row=move, advance=1)
        assert found['score'] == score
        assert independent_replay(found['key'], found['plaintext'], packet['glyphs'], WIDTHS) == 1027
        assert forward_wire(deck, move, sites, found['plaintext']) == packet['glyphs']
    return checked_scores, subclock_csv


def audit_arm(box, packet, mode, generating_move):
    summary = read(box / 'summary.json')
    if summary is None:
        return dict(status='NOT_RUN', selected=False, qualified=False, moves=[], queries=[]), None
    order = audit_order(box, packet, summary)
    scored = 0
    used = used_host = best_depth = 0.
    short_scores = []
    clock = []
    selected = None
    selected_at = None
    first_judge_at = None
    attempted = summary['attempts']
    if mode == 'early':
        assert [a['index'] for a in attempted] == list(range(1, len(order['moves'])+1))
    elif attempted:
        assert len(attempted) == 1 and summary['status'] in ('EXHAUSTED', 'COVERED_32')
    for attempt in attempted:
        index = attempt.get('index')
        assert selected is None
        if 'name' not in attempt:
            assert attempt['status'] == 'CONTINUATION_CAP_NO_LAUNCH'
            continue
        folder = box / attempt['name']
        row = read(folder / 'audit.json')
        offers = [order['moves'][index-1]] if index else order['moves']
        count, split = native_audit(row, folder, packet, offers)
        assert row['allowance_cpu_s'] > 10.
        scored += count
        clock.extend(split)
        if row['native'] and first_judge_at is None:
            launch_cost = row['allowance_cpu_s'] - row['native'][0]['launch_cpu_left']
            base = offers[0]['cpu_s'] + used if mode == 'early' else 175.-row['allowance_cpu_s']
            first_judge_at = base + launch_cost
        native = sum(trial['cpu_s'] for trial in row['native'])
        assert abs(row['measured_cpu_s'] - native - row['host_cpu_s']) < 1e-8
        assert abs(attempt['cpu_s'] - row['measured_cpu_s']) < 1e-8
        if mode == 'early':
            assert abs(535-used-row['allowance_cpu_s']) < 1e-8
        else:
            assert row['allowance_cpu_s'] <= 175-summary['proposal_cpu_s']
        used += row['measured_cpu_s']
        used_host += row['host_cpu_s']
        short_scores.extend(row['judges'])
        best_depth = max(best_depth, max((t['depth'] for t in row['judges']+row['repairs']), default=0))
        if row['legal_key']:
            selected = row['legal_key']
            selected_at = index
    assert bool(selected) == summary['selected']
    assert len(order['moves']) == summary['moves']
    assert abs(used-summary['continuation_cpu_s']) < 1e-8
    total = summary['proposal_cpu_s'] + used + max(0., summary['host_cpu_s']-used_host)
    assert abs(total-summary['aggregate_cpu_s']) < 1e-8
    moves = [row['move'] for row in order['moves']]
    rank = moves.index(generating_move)+1 if generating_move in moves else None
    scored_moves = [row['move'] for row in sorted(short_scores, key=lambda a: (a['exact_S'], a['width'], a['move']))]
    budget = (summary['proposal_cpu_s'] <= 360 and used <= 540 if mode == 'early' else total <= 180)
    grading = dict(status=summary['status'], selected=bool(selected), qualified=False,
                   within_budget=budget, proposed=len(moves), proposal_cpu_s=summary['proposal_cpu_s'],
                   continuation_cpu_s=used, aggregate_cpu_s=total, awake_s=summary['awake_s'],
                   order_checks=order['checks'], exact_score_checks=scored, best_depth=int(best_depth),
                   query_count=len(order['queries']), move_rank=rank, selected_at=selected_at,
                   short_score_rank=scored_moves.index(generating_move)+1 if generating_move in scored_moves else None,
                   judged=len(short_scores), attempts=attempted, error=summary['error'],
                   first_judge_clock_s=first_judge_at,
                   first_proposal_cpu_s=order['moves'][0]['cpu_s'] if moves else None,
                   true_proposal_cpu_s=order['moves'][rank-1]['cpu_s'] if rank else None,
                   tape_to_wait4_s=order.get('tape_to_wait4_s'),
                   min_native_unattributed_cpu_s=min(clock) if clock else None)
    if selected:
        grading['matches_crib'] = pattern([body[:30] for body in selected['plaintext']], SPACE)[0] == packet['crib']
        grading['replayed_cells'] = 1027
    return grading, (order, selected)


def same_prefix(a, b, same_ticket=False):
    q = min(len(a['queries']), len(b['queries']))
    m = min(len(a['moves']), len(b['moves']))
    for lhs, rhs in zip(a['queries'][:q], b['queries'][:q], strict=True):
        assert [lhs[k] for k in ('width', 'status')] == [rhs[k] for k in ('width', 'status')]
    for lhs, rhs in zip(a['moves'][:m], b['moves'][:m], strict=True):
        witness_fields = ('call', 'width', 'move', 'witness_sites', 'witness_deck')
        fields = (*witness_fields, 'deck') if same_ticket else witness_fields
        assert [lhs[k] for k in fields] == [rhs[k] for k in fields]
    return dict(query_replies=q, moves=m)


def verify_windows(admissions):
    previous = read(RESULTS / 'reservations.json')['prior_windows']
    current = [window for item in admissions for arm in ('source', 'wrong_source') for window in item[arm]['windows']]
    assert len(previous) == len(current) == 112
    both = sorted(previous+current)
    assert all(end-start == 136 for _, start, end in both)
    assert all(a[0] != b[0] or a[2] <= b[1] for a, b in pairwise(both))
    return len(current)



def common_clock(grades):
    comparison = {}
    qualifying = []
    for row in grades.values():
        if row['arm'] != 'plant':
            continue
        early, batch = (row[mode] for mode in ARM_ORDER)
        batch_equivalent = bool(batch.get('within_budget') and batch.get('matches_crib')
                                and batch.get('move_rank') and batch['correct'] >= 1007)
        early_at_180 = early['qualified'] and early['aggregate_cpu_s'] <= 180
        if early['qualified']:
            qualifying.append(early)
        if batch['selected']:
            stopping_point = 'legal offer'
        elif batch['status'] == 'CPU_CAP':
            stopping_point = 'opening menu censored'
        elif batch.get('continuation_cpu_s'):
            stopping_point = 'continuation ended without legal offer'
        else:
            stopping_point = 'menu closed without launchable continuation'
        comparison[row['group']] = dict(
            early_qualifies_by_180=early_at_180, batch_qualifies_by_180=batch_equivalent,
            observed_early_advantage=bool(early_at_180 and not batch_equivalent and batch.get('within_budget')
                                          and not batch.get('error') and not batch['failure']),
            batch_stopping_point=stopping_point,
            batch_measurement_end_cpu_s=batch.get('aggregate_cpu_s'),
            early_upper_read_cpu_s=early['aggregate_cpu_s'] if early['selected'] else None,
            batch_upper_read_cpu_s=batch['aggregate_cpu_s'] if batch['selected'] else None,
            early_first_proposal_cpu_s=early.get('first_proposal_cpu_s'),
            batch_first_proposal_cpu_s=batch.get('first_proposal_cpu_s'),
            early_first_judge_clock_s=early.get('first_judge_clock_s'),
            batch_first_judge_clock_s=batch.get('first_judge_clock_s'))
    fastest = sorted(qualifying, key=lambda a: a['aggregate_cpu_s'])[:3]
    headroom = None
    if len(fastest) == 3:
        headroom = dict(third_aggregate_cpu_s=fastest[-1]['aggregate_cpu_s'],
                        proposal_cpu_s=360-max(row['proposal_cpu_s'] for row in fastest),
                        continuation_cpu_s=540-max(row['continuation_cpu_s'] for row in fastest))
    return dict(pairs=comparison, headroom=headroom)


def main():
    started = process_time()
    reveal = read(WORK / 'reveal.json')
    sealed = read(ROOT / verify(reveal['seal'])['path'])['tickets']
    commitments = {row['ticket']: row for row in read(RESULTS / 'inputs.json')['tickets']}
    assert len(reveal['truth']) == 12
    windows = verify_windows(reveal['admissions'])
    grades = {}
    pairs = {}
    grouped = {}
    chosen = {}
    certificates = {}
    for ticket, answer in sorted(reveal['truth'].items()):
        assert digest(answer) == commitments[ticket]['answer_commitment']
        packet = read(ROOT / verify(commitments[ticket]['packet'])['path'])
        assert frame_ok(packet['glyphs']) and list(map(len, packet['glyphs'])) == LENGTHS
        assert [len(body) for body in packet['crib']] == [30]*9
        arm, group = answer['arm'], answer['group']
        row = dict(arm=arm, group=group, opening_certificate=None)
        if arm == 'wrong':
            try:
                row['opening_certificate'] = certificate(packet)
            except AssertionError:
                pass
        generating_move = None
        if arm == 'plant':
            key, text = answer['key'], answer['plain']
            assert independent_replay(key, text, packet['glyphs'], WIDTHS) == 1027
            assert forward_wire(key['physical'], key['row'], key['sites'], text) == packet['glyphs']
            assert pattern([body[:30] for body in text], SPACE)[0] == packet['crib']
            generating_move = gauged_move(key)
        tapes = {}
        for mode in ARM_ORDER:
            for info in sealed[ticket][mode]['files']:
                verify(info)
            grade, proof = audit_arm(WORK / 'tickets' / ticket / mode, packet, mode, generating_move)
            grade['failure'] = sealed[ticket][mode]['failure']
            row[mode] = grade
            if proof is not None:
                tapes[mode], selected = proof
                if selected:
                    plaintext = selected['plaintext']
                    chosen.setdefault(ticket, {})[mode] = [''.join('abcdefghijklmnopqrstuvwxyz '[a] for a in b)
                                                            for b in plaintext]
                    if arm == 'plant':
                        diffs = [[i+1, j+1, a, b] for i, (gold, found) in enumerate(zip(text, plaintext, strict=True))
                                 for j, (a, b) in enumerate(zip(gold, found, strict=True)) if a != b]
                        grade.update(correct=1027-len(diffs), residual_differences=diffs,
                                     equivalence_certificate=bool(diffs))
                        if diffs:
                            certificates.setdefault(ticket, {})[mode] = dict(
                                wire_digest=digest(packet['glyphs']), crib=packet['crib'], differences=diffs,
                                planted={'key': key, 'plaintext': text},
                                selected={'key': selected['key'], 'plaintext': plaintext})
                        grade['qualified'] = (mode == 'early' and grade['status'] == 'OFFER_STOP'
                                              and grade['within_budget'] and not grade['failure']
                                              and not grade['error'] and grade['move_rank'] is not None
                                              and grade['matches_crib'] and grade['correct'] >= 1007)
            if arm == 'plant' and 'correct' not in grade:
                grade['correct'] = 0
        if len(tapes) == 2:
            pairs[ticket] = same_prefix(tapes['early'], tapes['batch'], same_ticket=True)
        grades[ticket] = row
        grouped.setdefault(group, {})[arm] = (packet, tapes)
    null_replay = {}
    for group, arms in sorted(grouped.items()):
        plant, p_tapes = arms['plant']
        wrong, _ = arms['wrong']
        euler, e_tapes = arms['euler']
        assert plant['glyphs'] == wrong['glyphs'] and plant['crib'] != wrong['crib']
        assert plant['crib'] == euler['crib']
        null_replay[group] = dict(euler_changed_cells=check_twin(plant['glyphs'], euler['glyphs']),
                                  opening_pairs={mode:same_prefix(p_tapes[mode], e_tapes[mode])
                                                 for mode in ARM_ORDER if mode in p_tapes and mode in e_tapes})
    write(RESULTS / 'grades.json', dict(utc=utc(), audit_cpu_s=process_time()-started,
                                      admissions=reveal['admissions'], windows=windows,
                                      grades=grades, pair_replays=pairs, null_replays=null_replay,
                                      common_clock=common_clock(grades),
                                      followups=pin(RESULTS/'followups.md')))
    if certificates:
        write(RESULTS/'equivalence.json', dict(utc=utc(), witnesses=certificates))
    write(WORK / 'readings.json', chosen)
    print(f'{utc()} audit written, {len(chosen)} tickets have selected readings', flush=True)


if __name__ == '__main__':
    main()
