"""Separate semantic final consumer. Never imports producer/observer functions."""
import json
from collections import Counter, defaultdict
from math import comb, factorial
from functools import lru_cache
from law846 import configs_b
from recipes846 import recipes
from report846 import canonical

CONTRACT = dict(model='fixed_public_mask', hidden_mask=False, mask_selection_charge=0,
                supplied_order=True, supplied_reset=True, supplied_names=True,
                framing='external_start_length', free_schedule=False,
                full_N_range=False, unknown_error_correction=False)
SETUP_COORDINATES = 0


@lru_cache(None)
def ranks(order):
    global SETUP_COORDINATES
    SETUP_COORDINATES += len(order)
    return {label:index for index,label in enumerate(order)}


def config_key(c):
    return [c['N'], c['A'], c['F'], c['order'], c['reset']]


def identity(kind, c, *parts):
    return canonical([kind, config_key(c), *parts])


def copy_identity(recipe):
    # Recipe has no nonsemantic discriminator: all six blocks and three pairs
    # are distinct in each context. Full public rule + block + label pair suffice.
    return identity('copy', recipe['config'], recipe['block'], recipe['entering'])


def cost_oracle(c):
    n, a, m = c['N'], c['A'], len(c['order'])
    bits = 0
    while 2**bits < m:
        bits += 1
    return dict(mask=comb(n, len(c['F'])), order=factorial(m),
                output_names=factorial(n), source_names=factorial(a), reset=m,
                state_bits=bits if m else None, capacity=m-1 if m else None)


def tag_oracle(c):
    m = len(c['order'])
    state = 'NO_RESET' if c['reset'] is None else ('FEASIBLE' if c['A']+1 <= m else 'IMPOSSIBLE')
    return dict(id=identity('tag', c), config=c, status=state,
                epsilon_only=state == 'IMPOSSIBLE', branch_count=max(0, m-1),
                costs=cost_oracle(c), zero_transitions=state != 'FEASIBLE')


def wire_oracle(c, source, entering=None):
    """Closed prefix-sum coordinates, not either encoder's state update."""
    order = c['order']
    start = ranks(tuple(order))[c['reset'] if entering is None else entering]
    cumulative, states = 0, [order[start]]
    for a in source:
        cumulative += a+1
        states.append(order[(start+cumulative) % len(order)])
    return states[1:], states


def decode_oracle(c, wire, entering=None):
    order = c['order']
    previous = c['reset'] if entering is None else entering
    result = []
    for y in wire:
        # Index subtraction with an explicit positive wrap, no modular decoder.
        positions = ranks(tuple(order))
        if y not in positions:
            return None
        d = positions[y]-positions[previous]
        if d <= 0:
            d += len(order)
        if d > c['A']:
            return None
        result.append(d-1)
        previous = y
    return result


def mutant_oracle(c, source, mode, entering=None):
    """Prescribed full physical mutation, independently from producer tables."""
    order = c['order']
    start = ranks(tuple(order))[c['reset'] if entering is None else entering]
    total = 0
    states, wire = [order[start]], []
    for x in source:
        total += x if mode == 'current' else x+1
        coordinate = (start+total) % len(order)
        states.append(order[coordinate])
        wire.append(c['F'][0] if mode == 'forbidden' and c['F'] and coordinate == 0 else order[coordinate])
    return wire, states


def trace_flags(c, source, wire, states, inverse, replay):
    expected_wire, expected_states = wire_oracle(c, source)
    return dict(forbidden=sum(y in c['F'] for y in wire),
                doubles=sum(x == y for x, y in zip([c['reset']]+wire, wire)),
                law=int(wire != expected_wire or states != expected_states),
                inverse=int(inverse != source), replay=int(replay != wire),
                unaffected=int(wire == expected_wire and states == expected_states))


def copy_oracle(recipe, row):
    c, b, entering = recipe['config'], recipe['block'], recipe['entering']
    order = c['order']
    displacement = order.index(entering[1])-order.index(entering[0])
    permutation = list(range(c['N']))
    for i, label in enumerate(order):
        permutation[label] = order[(i+displacement) % len(order)]
    left, right = row['left'], row['right']
    pair_checks = sum(1 for i in range(len(b)) for j in range(i))
    pairs_bad = sum((left[i] == left[j]) != (right[i] == right[j])
                    for i in range(len(b)) for j in range(i))
    covariance_bad = sum(permutation[x] != y for x, y in zip(left, right))
    prefix_bad = int(row['left_extended'][:-1] != left or row['right_extended'][:-1] != right)
    inverse_bad = sum(decode_oracle(c, w, p) != b for w, p in zip((left, right), entering))
    expected_left = wire_oracle(c, b, entering[0])[0]
    expected_right = wire_oracle(c, b, entering[1])[0]
    law_bad = int(left != expected_left or right != expected_right)
    return dict(permutation=permutation, pair_checks=pair_checks, pair_errors=pairs_bad,
                covariance_errors=covariance_bad, prefix_errors=prefix_bad,
                inverse_errors=inverse_bad, law_errors=law_bad,
                shared_opening_errors=int(entering[0] == entering[1] and left != right),
                unaffected=int(not law_bad))


def recursive_words(a, length):
    if length == 0:
        yield []
    else:
        for prefix in recursive_words(a, length-1):
            for last in range(a):
                yield prefix+[last]


def aggregate(obj):
    out = dict(tags=len(obj['tags']), traces=len(obj['traces']), copies=len(obj['copies']),
               feasible=0, impossible=0, no_reset=0, epsilon=0, labels=0,
               forbidden=0, doubles=0, law=0, inverse=0, replay=0, unaffected=0,
               copy_law=0, copy_inverse=0, copy_covariance=0, copy_pairs=0,
               copy_prefix=0, copy_opening=0, copy_unaffected=0,
               copy_pair_checks=0, permutation_incidences=0,
               mask_empty_traces=0, mask_empty_unaffected=0)
    for row in obj['tags']:
        out[dict(FEASIBLE='feasible', IMPOSSIBLE='impossible', NO_RESET='no_reset')[row['status']]] += 1
    for row in obj['traces']:
        out['epsilon'] += not row['source']
        out['labels'] += len(row['wire'])
        for key in ('forbidden', 'doubles', 'law', 'inverse', 'replay', 'unaffected'):
            out[key] += row['flags'][key]
        if not row['config']['F']:
            out['mask_empty_traces'] += 1
            out['mask_empty_unaffected'] += row['flags']['unaffected']
    for row in obj['copies']:
        for dest, source in [('copy_law','law_errors'), ('copy_inverse','inverse_errors'),
                             ('copy_covariance','covariance_errors'), ('copy_pairs','pair_errors'),
                             ('copy_prefix','prefix_errors'), ('copy_opening','shared_opening_errors'),
                             ('copy_unaffected','unaffected'), ('copy_pair_checks','pair_checks')]:
            out[dest] += row['flags'][source]
        out['permutation_incidences'] += len(row['flags']['permutation'])
    return out


def expected_decision(summary, capped):
    if capped:
        return 'INCOMPLETE'
    if not summary['tags'] and not summary['copies'] and not summary['traces']:
        return 'EMPTY_COLLECTION'
    keys = ('forbidden','doubles','law','inverse','replay','copy_law','copy_inverse',
            'copy_covariance','copy_pairs','copy_prefix','copy_opening')
    return 'LAW_VIOLATIONS' if any(summary[k] for k in keys) else 'SHARP_FIXED_MASK_CAPACITY'


def consume(obj):
    """Exhaust all rows, then decide. Duplicate storage is a multimap of lists."""
    errors = Counter()
    scope = obj['contract']['scope']
    renamed = obj['contract']['renamed']
    def rename(c):
        if not renamed:
            return c
        n = c['N']
        return dict(c, F=sorted(n-1-y for y in c['F']), order=[n-1-y for y in c['order']],
                    reset=None if c['reset'] is None else n-1-c['reset'])
    for key, value in CONTRACT.items():
        errors['contract_'+key] += obj['contract'].get(key) != value
    expected_configs = [rename(c) for c in configs_b(scope)]
    expected_tags = Counter(canonical(tag_oracle(c)) for c in expected_configs)
    errors['tag_catalogue'] += sum((expected_tags-Counter(canonical(r) for r in obj['tags'])).values())
    errors['extra_tags'] += sum((Counter(canonical(r) for r in obj['tags'])-expected_tags).values())
    trace_ids = Counter()
    for row in obj['traces']:
        c, source = row['config'], row['source']
        trace_ids[row['id']] += 1
        errors['trace_id'] += row['id'] != identity('trace', c, source)
        flags = trace_flags(c, source, row['wire'], row['states'], row['inverse'], row['replay'])
        errors['trace_flags'] += flags != row['flags']
        errors['inverse_implementation'] += row['inverse'] != decode_oracle(c, row['wire'])
        expected_replay = None if row['inverse'] is None else wire_oracle(c, row['inverse'])[0]
        errors['replay_implementation'] += row['replay'] != expected_replay
        mode = obj['contract']['physical']
        if mode in ('forbidden','current'):
            mutant_wire, mutant_states = mutant_oracle(c, source, mode)
            errors['mutant_realization'] += row['wire'] != mutant_wire or row['states'] != mutant_states
    expected_trace_ids = Counter()
    for c in expected_configs:
        if c['reset'] is None or c['A'] >= len(c['order']):
            continue
        depth = 2 if c['N'] == 83 else 3
        for length in range(depth+1):
            for source in recursive_words(c['A'], length):
                expected_trace_ids[identity('trace', c, source)] += 1
    if obj['contract']['capped']:
        errors['capped_extra_traces'] += sum((trace_ids-expected_trace_ids).values())
    else:
        errors['trace_catalogue'] += sum((expected_trace_ids-trace_ids).values())
        errors['extra_traces'] += sum((trace_ids-expected_trace_ids).values())
    selected = recipes() if scope in ('full', 'copyonly') else []
    if renamed:
        selected = [dict(r, config=rename(r['config']), entering=[r['config']['N']-1-x for x in r['entering']]) for r in selected]
    expected_recipes = {copy_identity(r): r for r in selected}
    # Full canonical semantic tuple in the recipe is itself checked: no ordinal.
    actual_semantics = Counter(copy_identity(r['recipe']) for r in obj['copies'])
    errors['copy_catalogue'] += sum((Counter(expected_recipes.keys())-actual_semantics).values())
    errors['extra_copies'] += sum((actual_semantics-Counter(expected_recipes.keys())).values())
    buckets = defaultdict(list)
    for row in obj['copies']:
        buckets[row['id']].append(row)
        rid = copy_identity(row['recipe'])
        errors['copy_id'] += row['id'] != rid
        errors['copy_roundtrip'] += canonical(json.loads(rid)) != rid
        flags = copy_oracle(row['recipe'], row)
        errors['copy_flags'] += flags != row['flags']
        c, b, e = row['recipe']['config'], row['recipe']['block'], row['recipe']['entering']
        for field, p in (('left_extended',e[0]),('right_extended',e[1])):
            # Prefix law and full extended length are independently inspected.
            errors['copy_extended_length'] += len(row[field]) != len(b)+1
            if obj['contract']['physical'] == 'lawful':
                errors['copy_extended_law'] += row[field] != wire_oracle(c, b+[0], p)[0]
        if obj['contract']['physical'] in ('forbidden','current'):
            for field, source, p in (('left',b,e[0]),('right',b,e[1]),
                                     ('left_extended',b+[0],e[0]),('right_extended',b+[0],e[1])):
                errors['copy_mutant_realization'] += row[field] != mutant_oracle(c,source,obj['contract']['physical'],p)[0]
    collision_excess = sum(len(rows)-1 for rows in buckets.values())
    errors['duplicate_copy_id'] += collision_excess
    actual_summary = aggregate(obj)
    errors['summary'] += actual_summary != obj['summary']
    decision = expected_decision(actual_summary, obj['contract']['capped'])
    errors['decision'] += obj['decision'] != decision
    errors = {key: value for key, value in sorted(errors.items()) if value}
    return dict(integrity_ok=not errors, law_pass=decision in ('SHARP_FIXED_MASK_CAPACITY', 'EMPTY_COLLECTION'),
                incomplete=decision == 'INCOMPLETE', errors=errors,
                copy_rows=len(obj['copies']), unique_copy_ids=len(buckets),
                collision_excess=collision_excess,
                ambiguous_rows=sum(len(v) for v in buckets.values() if len(v)>1),
                summary=actual_summary, parsed_records=3+len(obj['tags'])+len(obj['traces'])+len(obj['copies']))
