#!/usr/bin/env python3
"""Synthetic paired LF4/K0 known-text solve and projected key-class census."""
import os
for variable in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
                 'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS'):
    os.environ[variable] = '1'
import datetime
import hashlib
import itertools
import json
import math
import multiprocessing
import random
import statistics
import sys
import time
from pathlib import Path

import encoding308 as inherited
from cnf import build
from physical import replay
from pysat.solvers import Cadical195

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
G = HERE / 'generated'
G.mkdir(exist_ok=True)
START = datetime.datetime.fromisoformat('2026-10-29T21:18:00+00:00')
HARD_SECONDS = 4 * 3600
DELIVERY_RESERVE = 900
MODES = ('K0', 'LF4')
FRACTIONS = ('half', 'full')


def dump(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + '\n')


def digest(path):
    raw = path.read_bytes()
    return {'bytes': len(raw), 'sha256': hashlib.sha256(raw).hexdigest()}


def clock(stage):
    now = datetime.datetime.now(datetime.timezone.utc)
    elapsed = (now - START).total_seconds()
    row = {'stage': stage, 'utc': now.isoformat(), 'elapsed_s': elapsed,
           'remaining_s': HARD_SECONDS - elapsed, 'awake_clock': 'UTC; owner says Mac never sleeps'}
    with (HERE / 'CLOCK.jsonl').open('a') as stream:
        stream.write(json.dumps(row, sort_keys=True) + '\n')
    if elapsed >= HARD_SECONDS:
        raise RuntimeError('four-hour hard limit')
    return row


def cut(base, fraction):
    return {**base, 'words': [w[:len(w) // 2] if fraction == 'half' else w[:]
                             for w in base['words']]}


def make_packet(n, a, seed, mode, fraction):
    base, key = inherited.plant(n, a, seed)
    return inherited.packet(cut(base, fraction), key, mode), key


def signature(packet, key, raw=False):
    """Observed labels fixed; unobserved card names may be freely permuted."""
    observed = list(range(packet['n'])) if raw else sorted(set(itertools.chain.from_iterable(packet['cipher'])))
    positions = inherited.inv(key['deck'])
    return (tuple(positions[c] for c in observed),
            tuple(tuple(t) for t in key['actions']))


def extract(context, model):
    positive = set(lit for lit in model if lit > 0)
    n = context['n']
    pos = [next(x for x in range(n) if context['initial'][c][x] in positive) for c in range(n)]
    action_indices = [next(j for j in range(len(rows))
                           if context['pool'].id(('a', a, j)) in positive)
                      for a, rows in enumerate(context['actions'])]
    key = {'deck': inherited.inv(pos),
           'actions': [rows[j] for rows, j in zip(context['actions'], action_indices)]}
    return key, pos, action_indices


def worker(packet, connection, class_cap, fixed, raw):
    try:
        started = time.monotonic()
        context = build(packet, fixed)
        build_s = time.monotonic() - started
        connection.send(('build', {'build_s': build_s, 'variables': context['pool'].top,
                                   'clauses': len(context['clauses'])}))
        started = time.monotonic()
        solver = Cadical195(bootstrap_with=context['clauses'])
        connection.send(('load', {'load_s': time.monotonic() - started}))
        observed = list(range(packet['n'])) if raw else sorted(set(itertools.chain.from_iterable(packet['cipher'])))
        with solver:
            for query in range(class_cap + 1):
                # Query class_cap is used only when fewer than cap witnesses exist;
                # once cap witnesses have been seen the caller has a lower bound.
                connection.send(('query', {'index': query}))
                started = time.monotonic()
                sat = solver.solve()
                elapsed = time.monotonic() - started
                if not sat:
                    connection.send(('exhausted', {'query_s': elapsed,
                                                   'stats': solver.accum_stats()}))
                    return
                key, positions, indices = extract(context, solver.get_model())
                connection.send(('witness', {'query_s': elapsed, 'key': key,
                                              'stats': solver.accum_stats()}))
                if query + 1 >= class_cap:
                    connection.send(('count_cap', {}))
                    return
                # Project out trajectory/map auxiliaries and absent-card names.
                blocking = [-context['initial'][c][positions[c]] for c in observed]
                blocking += [-context['pool'].id(('a', a, j)) for a, j in enumerate(indices)]
                solver.add_clause(blocking)
    except BaseException as exc:
        connection.send(('error', {'error': repr(exc)}))
    finally:
        connection.close()


def solve(packet, first_cap=300, query_cap=30, class_cap=16, whole_cap=420,
          fixed=None, raw=False):
    ctx = multiprocessing.get_context('fork')
    parent, child = ctx.Pipe(False)
    proc = ctx.Process(target=worker, args=(packet, child, class_cap, fixed, raw))
    started = time.monotonic()
    result = {'witnesses': [], 'query_times_s': [], 'build_s': None, 'load_s': None,
              'first_search_s': None, 'class_cap': class_cap, 'raw_projection': raw}
    deadline = started + whole_cap
    phase = 'build_load'
    index = 0
    proc.start()
    child.close()
    try:
        while True:
            remaining = min(deadline, started + whole_cap) - time.monotonic()
            if remaining <= 0:
                result.update(status='UNKNOWN' if not result['witnesses'] else 'SAT_COUNT_UNKNOWN',
                              count_exact=False, timeout_phase=phase, timed_query=index)
                if not result['witnesses']:
                    result['first_search_s'] = first_cap if phase == 'query' else None
                break
            if parent.poll(min(remaining, 0.5)):
                try:
                    kind, value = parent.recv()
                except EOFError:
                    result.update(status='ERROR', error='worker EOF')
                    break
                if kind in ('build', 'load'):
                    result.update(value)
                elif kind == 'query':
                    index = value['index']
                    phase = 'query'
                    deadline = time.monotonic() + (first_cap if index == 0 else query_cap)
                elif kind == 'witness':
                    result['witnesses'].append(value['key'])
                    result['query_times_s'].append(value['query_s'])
                    result['stats'] = value['stats']
                    if len(result['witnesses']) == 1:
                        result['first_search_s'] = value['query_s']
                elif kind == 'exhausted':
                    result['query_times_s'].append(value['query_s'])
                    result.update(status='SAT_EXHAUSTED' if result['witnesses'] else 'UNSAT_UNCERTIFIED',
                                  count_exact=True, stats=value['stats'])
                    break
                elif kind == 'count_cap':
                    result.update(status='SAT_COUNT_CAPPED', count_exact=False)
                    break
                else:
                    result.update(status='ERROR', **value)
                    break
            elif not proc.is_alive():
                result.update(status='ERROR', error='worker exited without final result')
                break
    finally:
        if proc.is_alive():
            proc.terminate()
        proc.join()
        parent.close()
    result['whole_s'] = time.monotonic() - started
    result['classes_found'] = len(result['witnesses'])
    result['bits_left'] = math.log2(result['classes_found']) if result['classes_found'] else None
    result['bits_relation'] = '=' if result.get('count_exact') else '>='
    return result


def seal_rows(label, rows):
    seal = {'label': label, 'utc': datetime.datetime.now(datetime.timezone.utc).isoformat(), 'rows': rows}
    dump(G / f'{label}_seal.json', seal)
    return G / f'{label}_seal.json'


def run_pairs(label, seeds, shapes, settings, fractions=FRACTIONS):
    rows = []
    pilot_deadline = time.monotonic() + 1800 if label == 'pilot' else None
    for pair, (seed, (n, a)) in enumerate(zip(seeds, shapes, strict=True)):
        # No grading occurs here; generation is an explicitly trusted component,
        # and its keys are not exported to the solver or stored in packet files.
        base, planted = inherited.plant(n, a, seed)
        for fraction in fractions:
            order = MODES if pair % 2 == 0 else MODES[::-1]
            for mode in order:
                now = clock(f'{label} before pair{pair} {fraction} {mode}')
                if label == 'main' and now['remaining_s'] < DELIVERY_RESERVE + 30:
                    raise RuntimeError('main remaining budget below delivery reserve')
                packet = inherited.packet(cut(base, fraction), planted, mode)
                stem = f'{label}_{seed}_{fraction}_{mode}'
                packet_path = G / (stem + '_packet.json')
                output_path = G / (stem + '_output.json')
                dump(packet_path, packet)
                serialized_packet = json.loads(packet_path.read_text())
                local_settings = dict(settings)
                if pilot_deadline is not None:
                    available = pilot_deadline - time.monotonic()
                    if available <= 0:
                        raise TimeoutError('30-minute pilot budget exhausted')
                    local_settings['whole_cap'] = min(local_settings['whole_cap'], available)
                if label == 'main':
                    local_settings['whole_cap'] = min(local_settings['whole_cap'],
                                                     now['remaining_s'] - DELIVERY_RESERVE)
                output = solve(serialized_packet, **local_settings)
                dump(output_path, output)
                rows.append({'pair': pair, 'seed': seed, 'n': n, 'a': a,
                             'mode': mode, 'fraction': fraction,
                             'lengths': list(map(len, packet['words'])),
                             'packet': packet_path.name, 'packet_hash': digest(packet_path),
                             'output': output_path.name, 'output_hash': digest(output_path)})
                clock(f'{label} checkpoint pair{pair} {fraction} {mode}')
    return seal_rows(label, rows)


def grade(seal_path, expected_count):
    seal = json.loads(seal_path.read_text())
    rows = seal['rows']
    identities = {(r['seed'], r['fraction'], r['mode']) for r in rows}
    assert len(rows) == len(identities) == expected_count
    graded = []
    for entry in rows:
        pp, op = G / entry['packet'], G / entry['output']
        assert digest(pp) == entry['packet_hash'] and digest(op) == entry['output_hash']
        packet = json.loads(pp.read_text())
        output = json.loads(op.read_text())
        # Recreate the whole generation/serialization route, then compare keys.
        regenerated, planted = make_packet(entry['n'], entry['a'], entry['seed'],
                                           entry['mode'], entry['fraction'])
        assert json.loads(json.dumps(regenerated)) == packet
        assert output['status'] in ('SAT_EXHAUSTED', 'SAT_COUNT_CAPPED', 'SAT_COUNT_UNKNOWN', 'UNKNOWN')
        assert output['classes_found'] == len(output['witnesses'])
        assert output['classes_found'] <= output['class_cap']
        if output['status'] == 'SAT_EXHAUSTED':
            assert output['count_exact'] and output['classes_found'] >= 1
        else:
            assert not output['count_exact']
        assert output['bits_relation'] == ('=' if output['count_exact'] else '>=')
        assert output['bits_left'] == (math.log2(output['classes_found']) if output['classes_found'] else None)
        signatures = [signature(packet, k) for k in output['witnesses']]
        assert len(signatures) == len(set(signatures))
        checks = []
        for key in output['witnesses']:
            assert inherited.audit(packet, key)
            checks.append(replay(packet, key))
        assert inherited.audit(packet, planted)
        replay(packet, planted)
        graded.append({**entry, **{k: v for k, v in output.items() if k != 'witnesses'},
                       'seed_replay': True, 'independent_replays': checks,
                       'exact_planted_keys': sum(k == planted for k in output['witnesses']),
                       'planted_class_present': signature(packet, planted) in signatures,
                       'physical_witnesses_checked': len(checks)})
    return graded


def sign_summary(rows, fraction):
    pairs = {}
    for row in rows:
        if row['fraction'] == fraction:
            pairs.setdefault(row['pair'], {})[row['mode']] = row
    wins = losses = ties = both_capped = 0
    fewer = more = count_ties = undetermined = 0
    either_easier = either_harder = 0
    details = []
    for pair, arms in sorted(pairs.items()):
        k, lf = arms['K0'], arms['LF4']
        kc, lc = k['classes_found'] == 0, lf['classes_found'] == 0
        if lc:
            direction = -1  # Prespecified conservative rule: LF caps lose, even if both cap.
            both_capped += int(kc)
        elif kc:
            direction = 1
        else:
            direction = (k['first_search_s'] > lf['first_search_s']) - (k['first_search_s'] < lf['first_search_s'])
        wins += direction == 1
        losses += direction == -1
        ties += direction == 0
        class_direction = 0
        known = False
        if lf['count_exact'] and k['count_exact']:
            class_direction = (k['classes_found'] > lf['classes_found']) - (k['classes_found'] < lf['classes_found'])
            known = True
        elif lf['count_exact'] and k['classes_found'] > lf['classes_found']:
            class_direction = 1
            known = True
        elif k['count_exact'] and lf['classes_found'] > k['classes_found']:
            class_direction = -1
            known = True
        fewer += class_direction == 1
        more += class_direction == -1
        count_ties += known and class_direction == 0
        undetermined += not known
        either_easier += direction == 1 or class_direction == 1
        either_harder += direction == -1 or class_direction == -1
        details.append({'pair': pair, 'time_direction_LF': direction,
                        'class_direction_LF': class_direction, 'class_comparison_known': known})
    n = wins + losses
    p_easy = sum(math.comb(n, i) for i in range(wins, n + 1)) / 2**n if n else 1
    p_hard = sum(math.comb(n, i) for i in range(losses, n + 1)) / 2**n if n else 1
    return {'pairs': len(pairs), 'LF_faster': wins, 'LF_slower': losses, 'time_ties': ties,
            'both_first_capped': both_capped, 'one_sided_p_LF_faster': p_easy,
            'one_sided_p_LF_slower': p_hard, 'LF_fewer_classes': fewer,
            'LF_more_classes': more, 'class_ties': count_ties, 'class_undetermined': undetermined,
            'LF_faster_or_fewer': either_easier, 'LF_slower_or_more': either_harder,
            'detail': details}


def summarize(rows):
    summary = {'fractions': {f: sign_summary(rows, f) for f in FRACTIONS}, 'cells': []}
    for n in sorted({r['n'] for r in rows}):
        for fraction in FRACTIONS:
            for mode in MODES:
                cell = [r for r in rows if r['n'] == n and r['fraction'] == fraction and r['mode'] == mode]
                if not cell:
                    continue
                times = [r['first_search_s'] if r['classes_found'] else 300 for r in cell]
                summary['cells'].append({'n': n, 'a': cell[0]['a'], 'mode': mode, 'fraction': fraction,
                    'lengths': cell[0]['lengths'], 'median_first_s': statistics.median(times),
                    'first_caps': sum(r['classes_found'] == 0 for r in cell),
                    'count_caps': sum(not r['count_exact'] for r in cell),
                    'classes': [r['classes_found'] for r in cell],
                    'relations': [r['bits_relation'] for r in cell],
                    'bits_left': [r['bits_left'] for r in cell]})
    # The requested 9/12 rule is descriptive, not the sign-test alpha=.05.
    full = summary['fractions']['full']
    easy, hard = full['LF_faster_or_fewer'] >= 9, full['LF_slower_or_more'] >= 9
    summary['verdict'] = 'NEUTRAL' if easy == hard else ('LF_EASIER' if easy else 'LF_HARDER')
    summary['conflicting_9_pair_rules'] = bool(easy and hard)
    summary['first_unique_grid'] = []
    for pair in sorted({r['pair'] for r in rows}):
        for mode in MODES:
            cell = [r for r in rows if r['pair'] == pair and r['mode'] == mode]
            unique = [r for r in cell if r['count_exact'] and r['classes_found'] == 1]
            first = min(unique, key=lambda r: sum(r['lengths'])) if unique else None
            summary['first_unique_grid'].append({'pair': pair, 'mode': mode,
                'first_tested_lengths': first['lengths'] if first else None,
                'fraction': first['fraction'] if first else None,
                'meaning': 'first among two tested prefix lengths; shorter lengths untested'})
    return summary


def report_text(summary, stage):
    lines = [f'# LF reader known-text rung — {stage}', '',
             'No readable text appeared or was sought; all inputs are anonymous synthetic symbols.', '',
             f"Verdict: **{summary['verdict']}**.", '',
             '| N/A | Lengths | Reader | Median first SAT s | Classes | Bits left | First/count caps |',
             '|---|---|---|---:|---|---|---|']
    for cell in summary['cells']:
        values = ','.join(rel + str(v) for rel, v in zip(cell['relations'], cell['classes']))
        bits = ','.join(rel + ('?' if v is None else f'{v:.3f}') for rel, v in zip(cell['relations'], cell['bits_left']))
        lines.append(f"|{cell['n']}/{cell['a']}|{cell['lengths']}|{cell['mode']}|{cell['median_first_s']:.6f}|{values}|{bits}|{cell['first_caps']}/{cell['count_caps']}|")
    for fraction, s in summary['fractions'].items():
        lines += ['', f"{fraction}: LF faster/slower/tied {s['LF_faster']}/{s['LF_slower']}/{s['time_ties']}; "
                  f"fewer/more/tied/unknown classes {s['LF_fewer_classes']}/{s['LF_more_classes']}/{s['class_ties']}/{s['class_undetermined']}; "
                  f"one-sided sign p faster={s['one_sided_p_LF_faster']:.9g}, slower={s['one_sided_p_LF_slower']:.9g}."]
    return '\n'.join(lines) + '\n'


def brute_fibre(packet):
    n = packet['n']
    tables = [inherited.actions(n, packet['reads'], a) for a in range(len(packet['reads']))]
    classes = set()
    raw_count = 0
    # Reject as soon as a checked physical emission disagrees.
    def agrees(deck, acts):
        fallback = next(x for x in range(n) if x not in packet['reads'])
        for word, ciphertext in zip(packet['words'], packet['cipher']):
            d = list(deck)
            history = []
            previous = None
            for a, c in zip(word, ciphertext):
                r = inherited.reader(packet, history, a)
                actual = fallback if previous is not None and d[r] == previous else r
                if d[actual] != c:
                    return False
                previous = c
                t = acts[a]
                d = [d[(t[x] + 1) % n] for x in range(n)]
                history = (history + [a])[-3:]
        return True
    for deck in itertools.permutations(range(n)):
        # Every nonempty body fixes its first output before any action.
        if any(deck[inherited.reader(packet, [], w[0])] != c[0]
               for w, c in zip(packet['words'], packet['cipher']) if w):
            continue
        for acts in itertools.product(*tables):
            if agrees(deck, acts):
                key = {'deck': list(deck), 'actions': list(acts)}
                raw_count += 1
                classes.add(signature(packet, key))
    return raw_count, classes


def prepare():
    clock('stage1 before correspondence')
    n, reads = 4, [0, 2]
    keys = [{'deck': list(d), 'actions': list(aa)} for d in itertools.permutations(range(n))
            for aa in itertools.product(*(inherited.actions(n, reads, a) for a in range(2)))]
    assert len(keys) == 600
    catalogue = [[[0, 0, 1, 0], [1, 1, 0]], [[0, 1], [1, 0]], [[1, 1, 1], [1, 1]], [[0], [1]]]
    projections = []
    tiny = []
    for mode in MODES:
        for words in catalogue:
            base = {'n': n, 'reads': reads, 'shuffle': [1, 2, 3, 0], 'words': words, 'mode': mode}
            fibres = {}
            for key in keys:
                ciphertext = inherited.gather(base, key)
                fibres.setdefault(tuple(map(tuple, ciphertext)), []).append(key)
            selected = dict.fromkeys((next(iter(fibres)), max(fibres, key=lambda c: len(fibres[c]))))
            for ciphertext in selected:
                packet = {**base, 'cipher': list(map(list, ciphertext))}
                # Enumerate the complete raw projection, not just existence.
                result = solve(packet, first_cap=10, query_cap=10, class_cap=601, whole_cap=60, raw=True)
                assert result['count_exact']
                observed = {signature(packet, k, raw=True) for k in result['witnesses']}
                truth = {signature(packet, k, raw=True) for k in fibres[ciphertext]}
                assert observed == truth
                for key in result['witnesses']:
                    replay(packet, key)
                projections.append({'mode': mode, 'words': words, 'raw_keys': len(truth),
                                    'complete_600_key_projection_equal': True, 'mismatches': 0})
            flat_empty = next(x for x in itertools.product(range(n), repeat=sum(map(len, words)))
                              if tuple(tuple(x[sum(map(len, words[:i])):sum(map(len, words[:i+1]))])
                                       for i in range(len(words))) not in fibres)
            offset = 0
            ciphertext = []
            for w in words:
                ciphertext.append(list(flat_empty[offset:offset + len(w)]))
                offset += len(w)
            assert solve({**base, 'cipher': ciphertext}, first_cap=10, whole_cap=30)['status'] == 'UNSAT_UNCERTIFIED'
        # Six independently brute-enumerated fibres per reader, N4 through N6.
        for size in (4, 5, 6):
            for variant in (0, 1):
                rng = random.Random(318010000 + size * 10 + variant)
                bank = [0, 2]
                key = {'deck': rng.sample(range(size), size),
                       'actions': [rng.choice(inherited.actions(size, bank, a)) for a in range(2)]}
                words = [[0]] if size == 4 and variant == 0 else (
                    [[0], [1]] if size == 4 else
                    [[rng.randrange(2) for _ in range(18)], [rng.randrange(2) for _ in range(14)]])
                packet = inherited.packet({'n': size, 'reads': bank,
                    'shuffle': [(i + 1) % size for i in range(size)], 'words': words}, key, mode)
                raw_count, truth = brute_fibre(packet)
                result = solve(packet, first_cap=20, query_cap=20, class_cap=2001, whole_cap=120)
                assert result['count_exact'] and result['classes_found'] == len(truth)
                assert {signature(packet, k) for k in result['witnesses']} == truth
                for witness in result['witnesses']:
                    replay(packet, witness)
                # A separate cap-path check uses the identical counter.
                if len(truth) > 16:
                    capped = solve(packet, first_cap=20, query_cap=20, class_cap=16, whole_cap=120)
                    assert capped['status'] == 'SAT_COUNT_CAPPED' and capped['classes_found'] == 16
                tiny.append({'mode': mode, 'n': size, 'variant': variant, 'raw_keys': raw_count,
                             'classes': len(truth), 'counter_exact': True,
                             'absent_cards': size - len(set(itertools.chain.from_iterable(packet['cipher']))),
                             'mismatches': 0})
    dump(HERE / 'CORRESPONDENCE.json', {'raw_projection_fibres': projections,
        'keys_per_catalogue': 600, 'catalogues_per_reader': 4, 'empty_fibres': 8,
        'tiny_class_fibres': tiny, 'mismatches': 0,
        'quotient': 'Unobserved ciphertext-card labels only; seen labels fixed, complete action choices retained. Fixed shift and reader 0 kill the position-rotation centralizer.'})
    clock('stage1 correspondence checkpoint')
    settings = {'first_cap': 40, 'query_cap': 15, 'class_cap': 16, 'whole_cap': 100}
    seal = run_pairs('rehearsal', [318020000, 318020001], [(8, 3), (8, 3)], settings)
    rows = grade(seal, 8)
    assert all(r['classes_found'] for r in rows)
    summary = summarize(rows)
    dump(G / 'rehearsal_aggregate.json', rows)
    dump(G / 'rehearsal_summary.json', summary)
    text = report_text(summary, 'throwaway rehearsal')
    (G / 'rehearsal_report.md').write_text(text)
    assert text == report_text(summarize(grade(seal, 8)), 'throwaway rehearsal')
    # Corrupt a scientifically meaningful output and recompute its seal hash:
    # the physical checker must reject it even after transport authentication.
    saved_seal = json.loads(seal.read_text())
    first = saved_seal['rows'][0]
    out_path = G / first['output']
    raw = out_path.read_bytes()
    corrupt = json.loads(raw)
    corrupt['witnesses'][0]['deck'][0] = corrupt['witnesses'][0]['deck'][1]
    dump(out_path, corrupt)
    altered_seal = json.loads(json.dumps(saved_seal))
    altered_seal['rows'][0]['output_hash'] = digest(out_path)
    corrupt_seal_path = G / 'corrupt_seal.json'
    dump(corrupt_seal_path, altered_seal)
    rejected = False
    try:
        grade(corrupt_seal_path, 8)
    except (AssertionError, ValueError, KeyError, TypeError):
        rejected = True
    finally:
        out_path.write_bytes(raw)
    assert rejected
    # Also reject missing/duplicate rows and an unmodified file with wrong hash.
    for changed in (saved_seal['rows'][:-1], saved_seal['rows'] + [saved_seal['rows'][0]]):
        dump(corrupt_seal_path, {**saved_seal, 'rows': changed})
        try:
            grade(corrupt_seal_path, 8)
        except AssertionError:
            pass
        else:
            raise AssertionError('bad row set accepted')
    assert len(grade(seal, 8)) == 8
    timeout_packet = json.loads((G / first['packet']).read_text())
    timeout = solve(timeout_packet, first_cap=0.000001, whole_cap=10)
    assert timeout['status'] == 'UNKNOWN'
    dump(HERE / 'REHEARSAL.json', {'passed': True, 'pairs': 2, 'outputs': 8,
        'seeds': [318020000, 318020001], 'seal': digest(seal),
        'all_branches': ['generation', 'JSON serialization', 'seed replay', 'first solve',
            'blocking and uniqueness', 'cap-16 counter', 'planted key grading',
            'exact gather re-encryption', 'independent scatter/decode replay',
            'aggregate writer', 'report writer', 'corrupted witness with recomputed hash rejected',
            'missing and duplicate rows rejected', 'real first-query timeout'],
        'summary': summary, 'witnesses': sum(r['physical_witnesses_checked'] for r in rows)})
    clock('stage1 complete checkpoint')


def pilot():
    before = clock('stage2 before four-pair power pilot')
    assert json.loads((HERE / 'REHEARSAL.json').read_text())['passed']
    settings = {'first_cap': 300, 'query_cap': 30, 'class_cap': 16, 'whole_cap': 400}
    seal = run_pairs('pilot', list(range(318030000, 318030004)), [(12, 4)] * 4, settings)
    rows = grade(seal, 16)
    summary = summarize(rows)
    elapsed = clock('stage2 power-pilot solve checkpoint')['elapsed_s'] - before['elapsed_s']
    # Capability is prespecified before observing this throwaway pilot. A usable
    # finite log-time spread supports a nominal twofold alternative; count
    # differences need resolved comparisons rather than two censored lower bounds.
    exact_one_all = all(r['count_exact'] and r['classes_found'] == 1 for r in rows)
    every_pair_capped = all(any(r['classes_found'] == 0 for r in rows if r['pair'] == pair)
                            for pair in range(4))
    full = summary['fractions']['full']
    log_ratios = []
    for pair in range(4):
        arms = {r['mode']: r for r in rows if r['pair'] == pair and r['fraction'] == 'full'}
        if all(arms[m]['classes_found'] for m in MODES):
            log_ratios.append(math.log(arms['LF4']['first_search_s'] / arms['K0']['first_search_s']))
    # Exact normal-log-noise power of a one-sided 9/12 sign threshold for 2x
    # shift, using pilot sample SD. Capability threshold is 80%, descriptive
    # planning only (four pilot pairs do not estimate a population precisely).
    sigma = statistics.stdev(log_ratios) if len(log_ratios) >= 2 else None
    probability = None if sigma is None else (0.5 * (1 + math.erf(math.log(2) / (sigma * math.sqrt(2)))) if sigma else 1)
    power = None if probability is None else sum(math.comb(12, k) * probability**k * (1-probability)**(12-k) for k in range(9, 13))
    count_capable = any(summary['fractions'][f]['LF_fewer_classes'] + summary['fractions'][f]['LF_more_classes'] > 0 for f in FRACTIONS)
    time_capable = power is not None and power >= 0.8 and len(log_ratios) == 4
    within_30min = elapsed <= 1800
    stop = exact_one_all or every_pair_capped or not within_30min or not (time_capable or count_capable)
    reason = ('every pilot arm has exactly one class at both lengths' if exact_one_all else
              'every pilot pair has a capped first solve' if every_pair_capped else
              '30-minute pilot limit' if not within_30min else
              'neither twofold time capability nor resolved count difference demonstrated' if stop else 'capability passed')
    dump(G / 'pilot_aggregate.json', rows)
    dump(HERE / 'PILOT.json', {'passed': not stop, 'decision': 'TOO_WEAK_TO_TELL' if stop else 'CONTINUE',
        'reason': reason, 'elapsed_s': elapsed, 'all_exactly_one': exact_one_all,
        'every_pair_capped': every_pair_capped, 'log_time_ratios_full': log_ratios,
        'sample_log_ratio_sd': sigma, 'probability_sign_under_2x': probability,
        'power_9of12_under_2x': power, 'time_capable': time_capable,
        'count_difference_capable': count_capable, 'summary': summary,
        'output_seal': digest(seal), 'rows': rows})
    (G / 'pilot_report.md').write_text(report_text(summary, 'throwaway power pilot'))
    clock('stage2 complete checkpoint')


def code_hashes():
    return {name: digest(HERE / name) for name in ('experiment.py', 'cnf.py', 'encoding308.py', 'physical.py')}


def main():
    clock('stage3 before freeze')
    assert json.loads((HERE / 'REHEARSAL.json').read_text())['passed']
    pilot_data = json.loads((HERE / 'PILOT.json').read_text())
    assert pilot_data['passed'], 'pilot stops main'
    import pysat
    protocol = {'freeze_utc': datetime.datetime.now(datetime.timezone.utc).isoformat(),
        'code': code_hashes(), 'seeds': list(range(318000000, 318000012)),
        'shapes': [[12, 4]] * 4 + [[16, 5]] * 4 + [[20, 6]] * 4,
        'fractions': list(FRACTIONS), 'body_lengths': {'half': [20, 24, 28], 'full': [40, 48, 56]},
        'order': 'half then full; K0/LF4 for even pair, LF4/K0 for odd pair',
        'settings': {'first_cap': 300, 'query_cap': 30, 'class_cap': 16, 'whole_cap': 420},
        'pilot': digest(HERE / 'PILOT.json'), 'rehearsal': digest(HERE / 'REHEARSAL.json'),
        'correspondence': digest(HERE / 'CORRESPONDENCE.json'),
        'primary': '12 full-length paired first-search times, capped LF is loss, capped K0 with SAT LF is LF win, both capped conservative LF loss; exact one-sided sign test',
        'secondary': 'classes projected over observed card positions plus all action choices, cap16 or per-query timeout => lower bound; log2 bounds; first unique on two-length grid only',
        'verdict': 'Full-length LF faster OR provably fewer classes in >=9/12 => LF_EASIER, reverse => LF_HARDER; neither or both => NEUTRAL. Report timing and count directions separately.',
        'cap_interpretation': 'No raw UNSAT proof checked. Exact means solver-exhausted projected count, not a formally proof-checked main count.',
        'solver': 'single-worker CaDiCaL195, no planted-key hints', 'pysat': pysat.__version__,
        'global_deadline_utc': (START + datetime.timedelta(seconds=HARD_SECONDS)).isoformat(),
        'delivery_reserve_s': DELIVERY_RESERVE,
        'model': 'step308 identity/oriented-three-cycle prior and universal reader ejection; common reset deck and +1 shuffle; ephemeral exclusion; LF sum(last3)-input',
        'forecast_note': '48 queries * 300s worst-case exceeds total; main allowed only on passing observed-power/runtime pilot, with frozen global deadline and explicit unfinished rows if exhausted.'}
    dump(HERE / 'PROTOCOL.json', protocol)
    clock('stage3 freeze checkpoint')
    seal = run_pairs('main', protocol['seeds'], protocol['shapes'], protocol['settings'])
    dump(HERE / 'OUTPUT_SEAL.json', json.loads(seal.read_text()))
    clock('stage3 outputs closed before grading')
    assert code_hashes() == protocol['code']
    rows = grade(seal, 48)
    summary = summarize(rows)
    dump(G / 'main_aggregate.json', rows)
    dump(HERE / 'AUDIT.json', {'rows': rows, 'summary': summary, 'seal': digest(seal)})
    (G / 'main_report.md').write_text(report_text(summary, 'frozen main'))
    clock('stage3 graded checkpoint')


def manifest():
    dump(HERE / 'GENERATED_MANIFEST.json', {'files': [
        {'path': str(p.relative_to(HERE)), **digest(p)} for p in sorted(G.rglob('*')) if p.is_file()]})
    clock('manifest checkpoint')


if __name__ == '__main__':
    # The executor already inherits nice=10 on this Mac. Incrementing it again
    # is sandbox-denied, so leave an already-below-normal own priority alone.
    assert os.getpriority(os.PRIO_PROCESS, 0) >= 10
    command = sys.argv[1]
    if command == 'prepare':
        prepare()
    elif command == 'pilot':
        pilot()
    elif command == 'main':
        main()
    elif command == 'manifest':
        manifest()
    else:
        raise ValueError(command)
