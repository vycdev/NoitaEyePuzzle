"""Fresh constructor -> independent observer -> report -> parser -> consumer."""
import copy
import json
from collections import Counter, defaultdict
from pathlib import Path
from hashlib import sha256
from law846 import (configs_a, configs_b, words_a, words_b, encode_a, encode_b,
                    inverse_a, inverse_b, status, choices)
from recipes846 import recipes
from report846 import canonical, render, parse_entire
from consumer846 import consume
import consumer846
import law846
from functools import lru_cache

SETUP_COORDINATES = 0


@lru_cache(None)
def observer_positions(order):
    global SETUP_COORDINATES
    SETUP_COORDINATES += len(order)
    return {label:index for index,label in enumerate(order)}


def ident(kind, c, *parts):
    return canonical([kind, [c['N'], c['A'], c['F'], c['order'], c['reset']], *parts])


def transported(c):
    n = c['N']
    return dict(c, F=sorted(n-1-x for x in c['F']), order=[n-1-x for x in c['order']],
                reset=None if c['reset'] is None else n-1-c['reset'])


def intended(c, source, entering=None):
    circle = c['order']
    index = observer_positions(tuple(circle))[c['reset'] if entering is None else entering]
    states = [circle[index]]
    for letter in source:
        index = (index+letter+1) % len(circle)
        states.append(circle[index])
    return states[1:], states


def observe_trace(c, source, wire, states, inverse, replay):
    correct, correct_states = intended(c, source)
    flags = dict(forbidden=0, doubles=0, law=int(wire != correct or states != correct_states),
                 inverse=int(source != inverse), replay=int(wire != replay),
                 unaffected=int(wire == correct and states == correct_states))
    previous = c['reset']
    for y in wire:
        flags['forbidden'] += y in c['F']
        flags['doubles'] += y == previous
        previous = y
    return flags


def observe_copy(r, row, inverse):
    c, block, pair = r['config'], r['block'], r['entering']
    circle = c['order']
    shift = (circle.index(pair[1])-circle.index(pair[0])) % len(circle)
    rotated = circle[shift:]+circle[:shift]
    perm = list(range(c['N']))
    for x, y in zip(circle, rotated):
        perm[x] = y
    left, right = row['left'], row['right']
    pairs = [(i, j) for i in range(len(block)) for j in range(i)]
    law = int(left != intended(c, block, pair[0])[0] or right != intended(c, block, pair[1])[0])
    return dict(permutation=perm, pair_checks=len(pairs),
                pair_errors=sum((left[i] == left[j]) != (right[i] == right[j]) for i, j in pairs),
                covariance_errors=sum(perm[x] != y for x, y in zip(left, right)),
                prefix_errors=int(row['left_extended'][:-1] != left or row['right_extended'][:-1] != right),
                inverse_errors=sum(inverse(c, w, p) != block for w, p in zip((left, right), pair)),
                law_errors=law, shared_opening_errors=int(pair[0] == pair[1] and left != right),
                unaffected=int(not law))


def finish(obj):
    s = dict(tags=len(obj['tags']), traces=len(obj['traces']), copies=len(obj['copies']),
             feasible=0, impossible=0, no_reset=0, epsilon=0, labels=0,
             forbidden=0, doubles=0, law=0, inverse=0, replay=0, unaffected=0,
             copy_law=0, copy_inverse=0, copy_covariance=0, copy_pairs=0,
             copy_prefix=0, copy_opening=0, copy_unaffected=0,
             copy_pair_checks=0, permutation_incidences=0,
             mask_empty_traces=0, mask_empty_unaffected=0)
    for r in obj['tags']:
        key = 'feasible' if r['status'] == 'FEASIBLE' else ('impossible' if r['status'] == 'IMPOSSIBLE' else 'no_reset')
        s[key] += 1
    for r in obj['traces']:
        s['epsilon'] += len(r['source']) == 0
        s['labels'] += len(r['wire'])
        for k, v in r['flags'].items():
            s[k] += v
        if not r['config']['F']:
            s['mask_empty_traces'] += 1
            s['mask_empty_unaffected'] += r['flags']['unaffected']
    mapping = dict(law_errors='copy_law', inverse_errors='copy_inverse',
                   covariance_errors='copy_covariance', pair_errors='copy_pairs',
                   prefix_errors='copy_prefix', shared_opening_errors='copy_opening',
                   unaffected='copy_unaffected', pair_checks='copy_pair_checks')
    for r in obj['copies']:
        for k, dest in mapping.items():
            s[dest] += r['flags'][k]
        s['permutation_incidences'] += len(r['flags']['permutation'])
    obj['summary'] = s
    if obj['contract']['capped']:
        obj['decision'] = 'INCOMPLETE'
    elif not obj['tags'] and not obj['traces'] and not obj['copies']:
        obj['decision'] = 'EMPTY_COLLECTION'
    else:
        bad = sum(s[k] for k in ('forbidden','doubles','law','inverse','replay','copy_law',
                                  'copy_inverse','copy_covariance','copy_pairs','copy_prefix','copy_opening'))
        obj['decision'] = 'LAW_VIOLATIONS' if bad else 'SHARP_FIXED_MASK_CAPACITY'


def construct(route='A', scope='full', mode='lawful', fault='', renamed=False, capped=False):
    encode, inverse = (encode_a, inverse_a) if route == 'A' else (encode_b, inverse_b)
    configs = configs_a(scope) if route == 'A' else configs_b(scope)
    if renamed:
        configs = [transported(c) for c in configs]
    obj = dict(contract=dict(model='fixed_public_mask', hidden_mask=False, mask_selection_charge=0,
                            supplied_order=True, supplied_reset=True, supplied_names=True,
                            framing='external_start_length', free_schedule=False, full_N_range=False,
                            unknown_error_correction=False, scope=scope, physical=mode,
                            renamed=renamed, capped=capped), tags=[], traces=[], copies=[])
    for c in configs:
        state = status(c)
        tag = dict(id=ident('tag', c), config=c, status=state,
                   epsilon_only=state == 'IMPOSSIBLE', branch_count=max(0, len(c['order'])-1),
                   costs=choices(c), zero_transitions=state != 'FEASIBLE')
        obj['tags'].append(tag)
        if state != 'FEASIBLE':
            continue
        depth = 0 if capped else (2 if c['N'] == 83 else 3)
        iterator = words_a(c['A'], depth) if route == 'A' else words_b(c['A'], depth)
        for source in iterator:
            actual_c = c
            if fault == 'wrong_reset':
                actual_c = dict(c, reset=c['order'][(c['order'].index(c['reset'])+1) % len(c['order'])])
            if fault == 'wrong_order':
                actual_c = dict(c, order=list(reversed(c['order'])))
            wire, states = encode(actual_c, source, mode=mode)
            decoded = inverse(c, wire)
            if fault == 'wrong_inverse' and decoded:
                decoded = [(x+1) % c['A'] for x in decoded]
            replay = None if decoded is None else encode(c, decoded)[0]
            obj['traces'].append(dict(id=ident('trace', c, source), config=c, source=source,
                                     wire=wire, states=states, inverse=decoded, replay=replay,
                                     flags=observe_trace(c, source, wire, states, decoded, replay)))
    if scope in ('full', 'copyonly'):
        for r in recipes():
            if renamed:
                r = dict(r, config=transported(r['config']),
                         entering=[r['config']['N']-1-x for x in r['entering']])
            c, b, e = r['config'], r['block'], r['entering']
            row = dict(id=ident('copy', c, b, e), recipe=r,
                       left=encode(c, b, e[0], mode)[0], right=encode(c, b, e[1], mode)[0],
                       left_extended=encode(c, b+[0], e[0], mode)[0],
                       right_extended=encode(c, b+[0], e[1], mode)[0])
            row['flags'] = observe_copy(r, row, inverse)
            obj['copies'].append(row)
    for section in ('tags','traces','copies'):
        obj[section].sort(key=lambda r: r['id'])
    finish(obj)
    return obj


def accounting(obj):
    """Conservative coordinate/record charges, not CPU instruction counts.

    Bounds cover construction, inverse/replay, both observers, report/parser,
    final consumer, canonical streams and later A/B semantic comparison.
    """
    t, rows = obj['traces'], obj['tags']
    lengths = sum(len(r['source']) for r in t)
    block_lengths = sum(len(r['recipe']['block']) for r in obj['copies'])
    incidences = sum(r['recipe']['config']['N'] for r in obj['copies'])
    tag_coordinates = sum(r['config']['N']+len(r['config']['order']) for r in rows)
    return dict(source_traces=len(t), parameter_tags=len(rows), fixture_rows=len(obj['copies']),
                fixture_source_occurrences=4*len(obj['copies']),
                observations=len(t)+len(rows)+4*len(obj['copies']),
                emitted_labels=lengths+4*block_lengths+2*len(obj['copies']),
                label_charges=34*lengths+10*len(t)+120*block_lengths+120*len(obj['copies'])+6*tag_coordinates+4*incidences,
                transitions=20*lengths+40*block_lengths+20*len(obj['copies']),
                pairs=sum(r['flags']['pair_checks'] for r in obj['copies']),
                incidences=4*incidences, graphs=0,
                parser_consumer_records=6*(3+len(t)+len(rows)+len(obj['copies'])))


def mutate(obj, fault):
    # Every fault still reaches semantic observer/decision/whole renderer/parser.
    if fault == 'capacity_plus_one':
        for row in obj['tags']:
            if row['costs']['capacity'] is not None:
                row['costs']['capacity'] += 1
    elif fault.startswith('omit_'):
        kind = fault[5:]
        if kind in ('impossible', 'no_reset', 'zero'):
            key = 'IMPOSSIBLE' if kind == 'impossible' else 'NO_RESET'
            if kind == 'zero':
                obj['tags'][0]['zero_transitions'] = not obj['tags'][0]['zero_transitions']
            else:
                obj['tags'] = [r for r in obj['tags'] if r['status'] != key]
        elif kind == 'epsilon':
            obj['traces'] = [r for r in obj['traces'] if r['source']]
        elif kind == 'unchanged':
            obj['copies'] = [r for r in obj['copies'] if r['recipe']['block']]
    elif fault == 'free_mask':
        obj['contract']['hidden_mask'] = True
    elif fault == 'free_schedule':
        obj['contract']['free_schedule'] = True
    elif fault == 'false_full_range':
        obj['contract']['full_N_range'] = True
    elif fault == 'false_correction':
        obj['contract']['unknown_error_correction'] = True
    elif fault == 'old_id':
        # Historical entering selector is a recipe role, not its M-dependent
        # coordinate expansion. Deliberately omit A/F/order/reset here only.
        for row in obj['copies']:
            r, c = row['recipe'], row['recipe']['config']
            e = [c['order'].index(x) for x in r['entering']]
            role = 'first-first' if e == [0,0] else ('first-last' if e[0] == 0 else 'last-second')
            row['id'] = canonical(['copy', c['N'], r['block'], role])
    elif fault == 'permutation':
        for section in ('tags','traces','copies'):
            obj[section].reverse()
    finish(obj)
    if fault == 'alter_verdict' or fault == 'cap_as_exact':
        obj['decision'] = 'SHARP_FIXED_MASK_CAPACITY' if fault == 'cap_as_exact' else 'INCOMPLETE'


def pipeline(dest, route='A', scope='full', mode='lawful', fault='', renamed=False, capped=False):
    dest = Path(dest)
    if dest.exists():
        raise RuntimeError('route storage must be absent: '+str(dest))
    dest.mkdir(parents=True)
    setup_before = law846.SETUP_COORDINATES+consumer846.SETUP_COORDINATES+SETUP_COORDINATES
    obj = construct(route, scope, mode, fault, renamed, capped)
    # Charge construction BEFORE a deletion fault can remove its spent work.
    meters = accounting(obj)
    mutate(obj, fault)
    text = render(obj)
    if fault == 'alter_report':
        # Alter a numerical scientific summary in the COMPLETE rendered report.
        old = '"labels":'+str(obj['summary']['labels'])
        text = text.replace(old, '"labels":'+str(obj['summary']['labels']+1), 1)
    (dest/'REPORT.md').write_text(text)
    parsed = parse_entire(text)  # ENTIRE parse finishes before oracle comparison.
    result = consume(parsed)
    setup_after = law846.SETUP_COORDINATES+consumer846.SETUP_COORDINATES+SETUP_COORDINATES
    meters['setup_label_charges'] = setup_after-setup_before
    meters['label_charges'] += setup_after-setup_before
    streams = dict(contract=parsed['contract'], tags=parsed['tags'], traces=parsed['traces'],
                   copies=parsed['copies'], summary=parsed['summary'], decision=parsed['decision'],
                   consumer=result)
    for name, value in streams.items():
        (dest/(name+'.json')).write_text(canonical(value)+'\n')
    # Preserve all duplicate rows; canonical multimap/list comparison, no last wins.
    multimap = defaultdict(list)
    for row in parsed['copies']:
        multimap[row['id']].append(row)
    (dest/'COPY_MULTIMAP.json').write_text(canonical(sorted((k, v) for k, v in multimap.items()))+'\n')
    size = sum(p.stat().st_size for p in dest.iterdir())
    meters['bytes_touched'] = 8*size  # render/write/read/parse/streams/seal/compare allowance
    (dest/'METERS.json').write_text(canonical(meters)+'\n')
    files = {p.name: dict(bytes=p.stat().st_size, sha256=sha256(p.read_bytes()).hexdigest())
             for p in sorted(dest.iterdir())}
    seal = dict(route=route, files=files, records={k:len(parsed[k]) for k in ('tags','traces','copies')})
    (dest/'SEALED.json').write_text(canonical(seal)+'\n')
    return result, meters


def compare(a, b):
    """Only called after both complete streams, reports and consumers are sealed."""
    a, b = Path(a), Path(b)
    if not (a/'SEALED.json').exists() or not (b/'SEALED.json').exists():
        raise RuntimeError('unsealed comparison')
    checks, byte_count = {}, 0
    for name in ('contract','tags','traces','copies','summary','decision','consumer'):
        x = json.loads((a/(name+'.json')).read_text())
        y = json.loads((b/(name+'.json')).read_text())
        if name in ('tags','traces','copies'):
            equal = Counter(canonical(r) for r in x) == Counter(canonical(r) for r in y)
        else:
            equal = x == y
        checks[name] = equal
        byte_count += (a/(name+'.json')).stat().st_size+(b/(name+'.json')).stat().st_size
    # Full renderer equality is supplemental, after semantic multimap checks.
    checks['complete_report'] = (a/'REPORT.md').read_bytes() == (b/'REPORT.md').read_bytes()
    return dict(all_equal=all(checks.values()), checks=checks, bytes_compared=byte_count)
