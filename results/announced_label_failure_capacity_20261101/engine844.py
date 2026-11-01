print('ENTRY844 engine', flush=True)
import os
import signal
signal.alarm(0)
for _key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS',
             'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'):
    os.environ[_key] = '1'
from pathlib import Path
ROOT = Path(__file__).resolve().parent
os.environ.update(TMPDIR=str(ROOT/'generated/tmp'), XDG_CACHE_HOME=str(ROOT/'generated/cache'))
import sys
sys.path.insert(0, str(ROOT))
import faulthandler
faulthandler.enable()
import hashlib
import itertools
import json
import math
import time
from datetime import datetime, timezone
from report844 import STREAMS, dump, render, parse

START = '2026-11-01T17:25:07Z'
CUTOFF = '2026-11-01T19:55:07Z'
METERS = dict(observations=0, labels=0, transitions=0, pairs=0, incidences=0,
              graph=0, parser_consumer=0, bytes=0)
RANKS, SLOTS = {}, {}


def utc():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def charge(**kw):
    for k, v in kw.items():
        METERS[k] += v


def checkpoint(stage):
    assert utc() < CUTOFF, 'Science time reserve reached'
    print(dump(dict(checkpoint=stage, utc=utc(), meters=METERS)), flush=True)


def cfg(n, forbidden, a, p, naming='identity', native=False):
    original = sorted(set(range(n))-set(forbidden))
    pi = (lambda x: n-1-x) if naming == 'reverse' else (lambda x: x)
    order = [pi(x) for x in original]
    f = sorted(pi(x) for x in forbidden)
    m = len(order)
    status = 'NO_RESET' if m == 0 else ('FEASIBLE' if a <= m-1 else 'IMPOSSIBLE')
    mask = sum(1 << x for x in forbidden)
    return dict(id=f'{n}:{mask}:{a}:{p}', N=n, F=f, order=order, A=a,
                p=None if p is None else pi(p), M=m, status=status, native=native,
                available=max(m-1, 0), nonempty=status == 'FEASIBLE',
                epsilon='NO_CONFIGURED_RESET' if m == 0 else 'UNIQUE_EMPTY',
                branch_certificate=[a, max(m-1, 0)], zero_available=(m <= 1))


def configurations(route, scope, naming):
    if scope == 'empty':
        return []
    if scope == 'micro':
        return [cfg(3, [0], 1, 1, naming), cfg(3, [], 2, 0, naming),
                cfg(3, [0], 2, 1, naming), cfg(3, [0, 1, 2], 1, None, naming),
                cfg(3, [0, 1], 1, 2, naming)]
    out = []
    for n in (3, 4, 5):
        # A lists subsets by combinations; B enumerates binary masks.
        if route == 'A':
            subsets = (list(x) for k in range(n+1) for x in itertools.combinations(range(n), k))
        else:
            subsets = ([x for x in range(n) if (mask >> x) & 1] for mask in range(1 << n))
        for f in subsets:
            allowed = [x for x in range(n) if x not in f]
            for a in range(1, n):
                for p in allowed or [None]:
                    out.append(cfg(n, f, a, p, naming))
    for a in (27, 30):
        for size in (0, 83-a-1, 83-a):
            f = list(range(size))
            out.append(cfg(83, f, a, size, naming, native=True))
    return sorted(out, key=lambda x: x['id'])


def words(a, maxlen, route):
    for length in range(maxlen+1):
        if route == 'A':
            yield from (list(w) for w in itertools.product(range(a), repeat=length))
        else:
            for code in range(a**length):
                w, value = [0]*length, code
                for k in range(length-1, -1, -1):
                    w[k], value = value % a, value // a
                yield w


def encode(c, source, route, physical='normal', fault=''):
    circle, a = c['order'], c['A']
    m = len(circle)
    rank = ranks(circle)
    i = rank[c['p']]
    if fault == 'wrong_reset':
        i = (i+1) % m
    if fault == 'wrong_order':
        circle = circle[::-1]
        rank = ranks(circle)
        i = rank[c['p']]
    states, wire = [i], []
    for symbol in source:
        charge(labels=3, transitions=1)
        if route == 'A':
            # Literal safe slots exclude current, in cyclic order.
            y = safe_slots(circle)[i][symbol]
            j = rank[y]
        else:
            j = (i+1+symbol) % m
            y = circle[j]
        if physical == 'skip':
            j = (i+symbol) % m
            y = circle[j]
        elif physical == 'mask' and c['F'] and j == 0:
            y = min(c['F'])
        wire.append(y)
        states.append(j)
        i = j
    return states, wire


def invert(c, wire, route):
    circle, a = c['order'], c['A']
    rank = ranks(circle)
    m, old = len(circle), rank[c['p']]
    source, flags = [], []
    for y in wire:
        charge(labels=3, transitions=1)
        if route == 'A':
            lookup = safe_slots(circle, inverse=True)[old]
            candidate = lookup.get(y)
            symbol = candidate if candidate is not None and candidate < a else None
        else:
            delta = (rank[y]-old) % m if y in rank else 0
            symbol = delta-1 if 1 <= delta <= a else None
        flags.append(symbol is not None)
        source.append(symbol)
        if y in rank:
            old = rank[y]
    accepted = all(flags)
    reencryption = encode(c, source, route)[1] if accepted else None
    return dict(source=source, step_valid=flags, accepted=accepted, reencryption=reencryption)


def observe(c, source, wire, inv):
    charge(labels=4*len(wire), transitions=len(wire))
    previous = [c['p']] + wire[:-1]
    allowed = [x in ranks(c['order']) for x in wire]
    different = [x != y for x, y in zip(wire, previous)]
    return dict(allowed=allowed, different=different, forbidden_count=allowed.count(False),
                double_count=different.count(False), source_exact=inv['source'] == source,
                reencrypt_exact=inv['reencryption'] == wire,
                no_change=True, empty=(not source))


def ranks(circle):
    key = tuple(circle)
    if key not in RANKS:
        RANKS[key] = {x: j for j, x in enumerate(circle)}
        charge(labels=2*len(circle), incidences=len(circle))
    return RANKS[key]


def safe_slots(circle, inverse=False):
    key = tuple(circle)
    if key not in SLOTS:
        forward = [circle[i+1:]+circle[:i] for i in range(len(circle))]
        backward = [{y: a for a, y in enumerate(row)} for row in forward]
        SLOTS[key] = forward, backward
        charge(labels=3*len(circle)*(len(circle)-1),
               transitions=len(circle)*(len(circle)-1))
    return SLOTS[key][int(inverse)]


def costs(c):
    m, n = c['M'], c['N']
    charge(labels=2*m+len(c['F']), incidences=m)
    return dict(id=c['id'], public_mask_selection=1,
                hypothetical_secret_masks=math.comb(n, len(c['F'])),
                hypothetical_linear_orders=math.factorial(m),
                hypothetical_global_names=math.factorial(n),
                hypothetical_source_names=math.factorial(c['A']),
                reset_choices=m, state_coordinates=m,
                state_storage_bits=(m-1).bit_length() if m else 0,
                fixed_order='SUPPLIED_PUBLIC_TRANSPORTED', reset='SUPPLIED_PUBLIC',
                framing='EXTERNAL_BODY_LENGTH_AND_RESET', output_per_input=1,
                schedule='FIXED_WHOLE_BODY', secret_schedule_free=False,
                universal_full_N_coverage=False, unknown_error_correction=False)


def partition(xs):
    keys = []
    result = []
    for x in xs:
        if x not in keys:
            keys.append(x)
        result.append(keys.index(x))
    return result


def fixtures(route, scope, naming, physical):
    if scope == 'empty':
        return []
    specs = [(3, [], 2), (4, [1], 2), (5, [0], 3),
             (83, list(range(55)), 27), (83, list(range(52)), 30)]
    out = []
    for n, f, a in specs:
        c = cfg(n, f, a, min(set(range(n))-set(f)), naming)
        m, order = c['M'], c['order']
        blocks = [[], [0], [0, 0, 0], [0, 1, 0, 1], list(range(min(a, 3))), [1, 0, 1, 1]]
        for bi, b in enumerate(blocks):
            for ei, (i, k) in enumerate(((0, 0), (0, m-1), (m-1, 1))):
                left, right = dict(c, p=order[i]), dict(c, p=order[k % m])
                x = encode(left, b, route, physical)[1]
                y = encode(right, b, route, physical)[1]
                extension = encode(left, b+[0], route, physical)[1]
                shift = (k-i) % m
                perm = list(range(n))
                for j, q in enumerate(order):
                    perm[q] = order[(j+shift) % m]
                pairs = [[u, v, x[u] == x[v], y[u] == y[v]]
                         for u in range(len(b)) for v in range(u+1, len(b))]
                charge(observations=1, labels=30*len(b)+2*n,
                       pairs=len(pairs), incidences=n, transitions=len(b))
                out.append(dict(id=f'copy:{n}:{bi}:{ei}', N=n, F=c['F'], order=order,
                                A=a, source=b, entering=[i, k % m], left=x, right=y,
                                extension=extension, permutation=perm, pairs=pairs,
                                partitions=[partition(x), partition(y)],
                                covariance=[perm[q] for q in x] == y,
                                partition_equal=partition(x) == partition(y),
                                opening_equal=extension[:len(b)] == x))
                if scope == 'micro' and len(out) == 6:
                    return out
    return out[:6] if scope == 'micro' else out


def decision(obj):
    bad = 0
    for r in obj['wire']:
        o = r['checks']
        bad += o['forbidden_count'] + o['double_count']
        bad += int(not o['source_exact']) + int(not o['reencrypt_exact'])
    for r in obj['copy']:
        bad += int(not r['covariance']) + int(not r['partition_equal']) + int(not r['opening_equal'])
    counts = dict(configurations=len(obj['capacity']), traces=len(obj['wire']),
                  epsilon=sum(r['checks']['empty'] for r in obj['wire']),
                  impossible=sum(r['status'] == 'IMPOSSIBLE' for r in obj['capacity']),
                  no_reset=sum(r['status'] == 'NO_RESET' for r in obj['capacity']),
                  copies=len(obj['copy']), semantic_failures=bad)
    verdict = ('INCOMPLETE' if obj['metadata']['capped'] else
               'EMPTY' if obj['metadata']['scope'] == 'empty' else
               'REJECTED_PHYSICAL' if bad else
               'SHARP_FIXED_MASK_CAPACITY' if obj['metadata']['scope'] == 'full' else 'CHECKED_MICRO')
    return dict(verdict=verdict, counts=counts, proof='PROOF.md',
                fixed_mask_only=True, family_credit=False, recovery_credit=False)


def construct(route='A', scope='full', naming='identity', physical='normal', fault='', capped=False):
    obj = {k: [] for k in STREAMS}
    obj['metadata'] = dict(schema=844, scope=scope, naming=naming, capped=capped,
                           trace_cap=1 if capped else None)
    configs = configurations(route, scope, naming)
    for c in configs:
        charge(observations=1)
        obj['capacity'].append(c)
        obj['cost'].append(costs(c))
        if c['status'] != 'FEASIBLE':
            continue
        maxlen = 2 if c['native'] or scope == 'micro' else 3
        for w in words(c['A'], maxlen, route):
            if capped and len(obj['wire']) >= 1:
                continue
            ident = c['id'] + '/' + (','.join(map(str, w)) if w else 'epsilon')
            states, wire = encode(c, w, route, physical, fault)
            inv = invert(c, wire, route)
            if fault == 'wrong_inverse' and w:
                inv['source'][0] = (inv['source'][0]+1) % c['A']
            checks = observe(c, w, wire, inv)
            charge(observations=1)
            obj['state'].append(dict(id=ident, config=c['id'], source=w, coordinates=states))
            obj['wire'].append(dict(id=ident, config=c['id'], body=wire, checks=checks))
            obj['inverse'].append(dict(id=ident, **inv))
    obj['copy'] = [] if capped else fixtures(route, scope, naming, physical)
    # Faults remain valid serializable reports; none relies on an exception or hash.
    if fault == 'capacity_plus_one':
        obj['capacity'][2]['status'] = 'FEASIBLE'
        obj['capacity'][2]['available'] += 1
    elif fault in ('drop_impossible', 'drop_empty'):
        target = 'IMPOSSIBLE' if fault == 'drop_impossible' else 'NO_RESET'
        obj['capacity'] = [r for r in obj['capacity'] if r['status'] != target]
    elif fault in ('drop_epsilon', 'drop_no_change'):
        victim = next(r['id'] for r in obj['wire'] if (r['checks']['empty'] if fault == 'drop_epsilon' else not r['checks']['empty']))
        for section in ('state', 'wire', 'inverse'):
            obj[section] = [r for r in obj[section] if r['id'] != victim]
    elif fault == 'drop_zero':
        obj['wire'][1]['checks']['forbidden_count'] = 1
    elif fault == 'free_schedule_cost':
        obj['cost'][0]['hypothetical_secret_masks'] = 1
        obj['cost'][0]['secret_schedule_free'] = True
    elif fault == 'false_full_range':
        obj['cost'][0]['universal_full_N_coverage'] = True
    elif fault == 'false_error_correction':
        obj['cost'][0]['unknown_error_correction'] = True
    for section in STREAMS:
        obj[section].sort(key=lambda r: r['id'])
    obj['decision'] = decision(obj)
    if fault == 'false_verdict':
        obj['decision']['verdict'] = 'SHARP_FIXED_MASK_CAPACITY'
    elif fault == 'cap_as_exact':
        obj['decision']['verdict'] = 'SHARP_FIXED_MASK_CAPACITY'
    return obj


def pipeline(dest, route='A', scope='full', naming='identity', physical='normal', fault='', capped=False):
    assert not dest.exists(), 'Output storage must be absent'
    dest.mkdir(parents=True)
    RANKS.clear()
    SLOTS.clear()
    obj = construct(route, scope, naming, physical, fault, capped)
    text = render(obj)
    if fault == 'report_body':
        replacement = json.loads(dump(obj['wire'][1]))
        replacement['body'] = [0] * len(replacement['body'])
        text = text.replace(dump(obj['wire'][1]), dump(replacement), 1)
    # Entire report parsed before importing/invoking the separate semantic consumer.
    parsed = parse(text)
    charge(bytes=len(text.encode())*2,
           parser_consumer=sum(len(parsed[k]) for k in STREAMS))
    from consumer844 import consume
    consumed = consume(parsed, charge)
    files = {}
    for name in STREAMS + ('decision',):
        content = (''.join(dump(r)+'\n' for r in obj[name]) if name in STREAMS else dump(obj[name])+'\n').encode()
        (dest/(name+'.jsonl')).write_bytes(content)
        charge(bytes=len(content)*2)
        files[name] = dict(bytes=len(content), sha256=hashlib.sha256(content).hexdigest())
    for name, content in (('report', text.encode()), ('consumer', (dump(consumed)+'\n').encode())):
        (dest/(name+('.md' if name == 'report' else '.json'))).write_bytes(content)
        charge(bytes=len(content)*2)
        files[name] = dict(bytes=len(content), sha256=hashlib.sha256(content).hexdigest())
    seal = dict(files=files, utc=utc(), consumer=consumed, decision=obj['decision'])
    (dest/'SEALED.json').write_text(dump(seal)+'\n')
    return seal


FAULTS = ('capacity_plus_one', 'wrong_reset', 'wrong_order', 'wrong_inverse',
          'drop_impossible', 'drop_empty', 'drop_epsilon', 'drop_zero', 'drop_no_change',
          'free_schedule_cost', 'false_full_range', 'false_error_correction',
          'report_body', 'false_verdict', 'cap_as_exact')


def counts_precheck():
    first, second = {}, {}
    for n in (3, 4, 5):
        first[n] = sum(math.comb(n, m)*m*sum(sum(a**l for l in range(4)) for a in range(1, m)) for m in range(2, n+1))
        second[n] = n*sum(sum(math.comb(n-1, k) for k in range(a, n))*sum(a**l for l in range(4)) for a in range(1, n))
    native = 2*sum(sum(a**l for l in range(3)) for a in (27, 30))
    assert list(first.values()) == [81, 512, 2550] and first == second
    assert native == 3376 and sum(first.values())+native == 6519
    return dict(derivation_by_M=first, derivation_by_A=second, native=native,
                feasible=6519, epsilon=224, six_catalogues=39114)


def compare_seals(a, b):
    # Invoked only after BOTH complete seal files exist.
    sa, sb = json.loads((a/'SEALED.json').read_text()), json.loads((b/'SEALED.json').read_text())
    assert sa['files'] == sb['files'], 'Complete sealed streams differ'
    total = 0
    for path in a.iterdir():
        if path.name == 'SEALED.json':
            continue
        left, right = path.read_bytes(), (b/path.name).read_bytes()
        charge(bytes=len(left)+len(right))
        assert left == right
        total += len(left)
    return dict(equal=True, streams=len(sa['files']), bytes=total)


def stage(stage_name):
    base = ROOT/'generated'/stage_name
    assert not base.exists()
    base.mkdir()
    before_cpu = time.process_time()
    checkpoint(stage_name+'_before')
    result = dict(stage=stage_name, start=utc(), precheck=counts_precheck())
    if stage_name == 'controls':
        rows = []
        for fault in FAULTS:
            s = pipeline(base/fault, scope='micro', fault=fault, capped=fault == 'cap_as_exact')
            assert not s['consumer']['accepted'], ('Undetected fault', fault)
            assert s['consumer']['semantic_complete']
            rows.append(dict(fault=fault, caught=True, consumer=s['consumer']))
        legal = []
        for name, options in [('baseline', {}), ('naming', {'naming': 'reverse'}),
                              ('empty', {'scope': 'empty'}), ('no_change', {}),
                              ('capped', {'capped': True})]:
            opts = dict(scope='micro')
            opts.update(options)
            s = pipeline(base/('legal_'+name), **opts)
            assert s['consumer']['accepted'], (name, s['consumer'])
            legal.append(dict(name=name, passed=True, decision=s['decision']))
        result.update(faults=rows, legal=legal)
    elif stage_name == 'pilot':
        a = pipeline(base/'A')
        b = pipeline(base/'B', route='B')
        assert a['consumer']['accepted'] and b['consumer']['accepted']
        result['comparison'] = compare_seals(base/'A', base/'B')
        mutants = []
        for mutant in ('mask', 'skip'):
            s = pipeline(base/mutant, physical=mutant)
            c = s['consumer']
            assert not c['accepted'] and c['semantic_complete']
            assert c['counts']['traces'] == 6519 and c['unchanged'] + c['law_mismatches'] == 6519
            assert c['law_mismatches'] == c['expected_effects'][mutant]
            assert c['forbidden_traces'] == c['expected_effects']['mask'] if mutant == 'mask' else c['double_traces'] > 0
            assert c['nonphysical_errors'] == 0, c
            mutants.append(dict(mutant=mutant, consumer=c, decision=s['decision']))
        result['mutants'] = mutants
        result['required_pilot_passed'] = True
    elif stage_name == 'main':
        a = pipeline(base/'A')
        b = pipeline(base/'B', route='B')
        assert a['consumer']['accepted'] and b['consumer']['accepted']
        result['comparison'] = compare_seals(base/'A', base/'B')
        result['decision'] = a['decision']
    else:
        raise ValueError(stage_name)
    result.update(finish=utc(), own_cpu=time.process_time()-before_cpu, meters=dict(METERS))
    # Frozen hard caps, deliberately more restrictive than the task-wide budget.
    assert METERS['observations'] <= 30000 and METERS['labels'] <= 2500000
    assert METERS['bytes'] <= 250*1024**2
    (base/'RESULT.json').write_text(dump(result)+'\n')
    checkpoint(stage_name+'_after')
    print(dump(dict(stage=stage_name, success=True, own_cpu=result['own_cpu'], meters=METERS)), flush=True)


if __name__ == '__main__':
    try:
        stage(sys.argv[1])
    except BaseException as exc:
        (ROOT/'generated'/('FAILED_'+sys.argv[1]+'.json')).write_text(dump(dict(
            utc=utc(), exception=type(exc).__name__, message=str(exc),
            meters=METERS, own_cpu=time.process_time()))+'\n')
        raise
