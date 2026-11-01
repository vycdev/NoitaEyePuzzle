"""Frozen serial scientific worker; only received labels enter the decoders."""
print('ENTRY843', flush=True)
import faulthandler
faulthandler.enable()
import signal
signal.alarm(0)
import os
import sys
import json
import hashlib
import itertools
import time
import resource
from pathlib import Path
from collections import Counter

D = Path(__file__).resolve().parent
G = D / 'generated'
for key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
            'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'):
    os.environ[key] = '1'
os.environ.update(TMPDIR=str(G/'tmp'), XDG_CACHE_HOME=str(G/'cache'),
                  PYTHONDONTWRITEBYTECODE='1', UV_THREADPOOL_SIZE='1')
resource.setrlimit(resource.RLIMIT_CPU, (60, 65))
M = Counter()
CAPS = dict(rows=100000, labels=6000000, transitions=2000000,
            pairs=200000, graph=0, parser=2000000, bytes=300000000)
STREAMS = ['wires.json', 'errors.json', 'decoded.json', 'states.json',
           'cost.json', 'decision.json', 'FULL_REPORT.md', 'consumer.json']

def charge(key, n=1):
    M[key] += n
    if M[key] > CAPS[key]:
        raise RuntimeError('OPERATION_CAP ' + key)

def dump(obj):
    return json.dumps(obj, sort_keys=True, separators=(',', ':')) + '\n'

def save(path, obj):
    raw = dump(obj).encode()
    charge('bytes', len(raw))
    path.write_bytes(raw)

def digest(path):
    raw = path.read_bytes()
    charge('bytes', len(raw))
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def names(xs, N, name):
    # Identity list/storage copies are bytes, not a second coordinate transform.
    if name != 'id': charge('labels', len(xs))
    return list(xs) if name == 'id' else [N-1-x for x in xs]

def distance(x, y):
    charge('labels', min(len(x), len(y)))
    return sum(a != b for a, b in zip(x, y)) if len(x) == len(y) else None

def valid(y, reset):
    charge('labels', len(y))
    return all(a != b for a, b in zip([reset] + list(y), y))

def source_domain(scope):
    if scope in ('limitations', 'reject', 'cellwise'):
        if scope == 'limitations': return [(3, 2, (0,)), (4, 3, (0,))]
        if scope == 'reject': return [(4, 3, (0,))]
        return [(4, 3, (0, 2, 0))]
    if scope == 'small':
        return [(3, 2, w) for l in range(3)
                for w in itertools.product(range(2), repeat=l)]
    return [(N, A, w) for N, A in ((3, 2), (4, 3))
            for l in range(4) for w in itertools.product(range(A), repeat=l)] + [
                (83, A, w) for A in (27, 30)
                for w in ((), (0,), (0, A-1), (0, A-1, 0, A-1))]

def encode_a(source, N, A):
    p = 0
    wire = []
    for a in source:
        cell = [(p+1+a+j*A) % N for j in range(3)]
        charge('labels', 3)
        charge('transitions')
        wire.extend(cell)
        p = cell[-1]
    return wire

def encode_b(source, N, A):
    # No chronological encoder state: p_k is a modular prefix sum.
    prefix = list(itertools.accumulate([0] + [1+a+2*A for a in source]))
    charge('transitions', len(source))
    result = [(prefix[k]+1+a+j*A) % N
              for k, a in enumerate(source) for j in range(3)]
    charge('labels', len(result))
    return result

def decode(received, N, A, name, route, fault):
    # Deliberately no source, error location, clean wire, or constructor object.
    y = names(received, N, name)
    p = 0
    out, clean, states = [], [], []
    if len(y) % 3:
        return dict(a=out, x=clean, states=states, status='FRAMING', distance=None)
    for k in range(len(y)//3):
        cell = y[3*k:3*k+3]
        q = 0 if fault == 'omit_offset' else p
        r = [(cell[j]-q-1-(((j+1) % 3) if fault == 'wrong_phase' else j)*A) % N
             for j in range(3)]
        charge('labels', 3)
        charge('transitions')
        if route == 'A':
            counts = Counter(r)
            charge('labels', 3)
            candidates = [a for a, count in counts.items() if count >= 2 and a < A]
        else:
            # Algebraic candidate-codeword route. Every distance<=1 word
            # agrees at a pair of positions; no native source enumeration.
            options = set()
            for i, j in ((0, 1), (0, 2), (1, 2)):
                charge('pairs')
                charge('labels', 2)
                if r[i] == r[j] and r[i] < A:
                    options.add(r[i])
            candidates = []
            for a in sorted(options):
                code = [(q+1+a+j*A) % N for j in range(3)]
                charge('labels', 3)
                if distance(code, cell) <= 1:
                    candidates.append(a)
        if len(candidates) != 1:
            if fault == 'accept_ambiguity':
                a = 0
            else:
                return dict(a=out, x=names(clean, N, name), states=names(states, N, name),
                            status='REJECT', distance=None)
        else:
            a = candidates[0]
        corrected = [(q+1+a+j*A) % N for j in range(3)]
        charge('labels', 3)
        clean.extend(corrected)
        out.append(a)
        p = cell[-1] if fault == 'previous_received' else corrected[-1]
        states.append(p)
    x = names(clean, N, name)
    return dict(a=out, x=x, states=names(states, N, name), status='OK',
                distance=distance(x, received))

def constructor(scope, name, route, fault):
    wires, events = [], []
    count = 0
    for sid, (N, A, word) in enumerate(source_domain(scope)):
        source = list(word)
        clean = names((encode_a if route == 'A' else encode_b)(source, N, A), N, name)
        reset = 0 if name == 'id' else N-1
        wires.append(dict(sid=sid, N=N, A=A, source=source, clean=clean, reset=reset))
        if scope == 'limitations':
            other = names((encode_a if route == 'A' else encode_b)([1], N, A), N, name)
            edits = [[(0, other[0]), (1, other[1])]]
        elif scope == 'reject':
            edits = [[(1, 1), (2, 1)]]
        elif scope == 'cellwise':
            edits = [[(i, (clean[i]+1) % N) for i in (0, 5, 8)]]
        else:
            edits = [[]] + [[(i, a)] for i, c in enumerate(clean)
                             for a in range(N) if a != c]
        for ordinal, error in enumerate(edits):
            y = list(clean)
            charge('labels', len(y))
            for i, value in error:
                y[i] = value
                charge('transitions')
            eid = str(sid) + ':' + str(ordinal)
            row = dict(id=eid, sid=sid, edits=[list(e) for e in error], received=y,
                       valid=valid(y, reset))
            charge('rows')
            if fault == 'drop_empty' and not source: continue
            if fault == 'drop_nochange' and not error: continue
            if fault == 'drop_invalid' and not row['valid']: continue
            if fault == 'drop_final' and y:
                row['received'] = y[:-1]
                row['valid'] = valid(row['received'], reset)
            if fault in ('cap_honest', 'cap_as_exact') and count >= 2: continue
            events.append(row)
            count += 1
    return wires, events

def costs(fault):
    c = dict(labels_per_source=3, source_per_label='1/3', release_after=3,
             after_branch=2, framing='external phase3 and body boundary or length',
             naming='supplied entire coordinate chart; no fitting',
             encoder_states='N*(1+3*A)', decoder_states='N*(1+N+N*N)',
             bound_kind='schedule-relative necessity; construction sufficient',
             globally_optimal=False, epsilon_labels=0)
    if fault == 'false_rate': c['labels_per_source'] = 1
    if fault == 'false_delay': c['after_branch'] = 0
    if fault == 'bound_confusion':
        c['bound_kind'] = 'universal rate upper bound proved by construction'
        c['globally_optimal'] = True
    return c

def decide(events, decoded, complete):
    return dict(status='COMPLETE' if complete else 'INCOMPLETE', rows=len(events),
                decoded=sum(d['status'] == 'OK' for d in decoded),
                rejected=sum(d['status'] != 'OK' for d in decoded),
                nochange=sum(not e['edits'] for e in events),
                invalid=sum(not e['valid'] for e in events),
                distance_histogram=dict(sorted(Counter(str(d['distance']) for d in decoded).items())))

PREFIX = '# Framed causal correction stream\n\n```json\n'

def render(doc):
    return PREFIX + dump(doc) + '```\n\nVerdict: ' + doc['decision']['status'] + '\n'

def parse_entire(raw):
    # Parse every byte and every semantic row before oracle comparison.
    if not raw.startswith(PREFIX): raise ValueError('report prefix')
    body, end = raw[len(PREFIX):].rsplit('\n```\n\nVerdict: ', 1)
    doc = json.loads(body)
    if end != doc['decision']['status'] + '\n': raise ValueError('report suffix')
    if set(doc) != {'scope', 'name', 'wires', 'events', 'decoded', 'cost', 'decision'}:
        raise ValueError('report schema')
    charge('parser', len(doc['wires']) + len(doc['events']) + len(doc['decoded']) + 1)
    # Numeric wire interpretation through full parser is separately charged.
    charge('labels', sum(len(w['clean']) for w in doc['wires']) +
           sum(len(e['received']) for e in doc['events']) +
           sum(len(d['a']) + len(d['x']) + len(d['states']) for d in doc['decoded']))
    return doc

def consume(doc):
    """Separate C: oracle comparison only AFTER full parser/candidate seal.

    Uses direct prefix sums and explicit physical substitutions. Does not call
    either encoder or decoder, and checks every row even after finding faults.
    """
    errors = Counter()
    stats = Counter()
    witnesses = {}
    scope, name = doc['scope'], doc['name']
    domain = source_domain(scope)  # Shared definitions, not human independence.
    def fail(tag, witness=None):
        errors[tag] += 1
        if witness is not None and tag not in witnesses:
            witnesses[tag] = witness
    if doc['cost'] != costs('none'): fail('cost_contract')
    W = {w['sid']: w for w in doc['wires']}
    if len(W) != len(domain) or len(W) != len(doc['wires']): fail('source_coverage')
    oracle = {}
    expected = []
    for sid, (N, A, source) in enumerate(domain):
        p = [sum(1+v+2*A for v in source[:k]) % N for k in range(len(source)+1)]
        canonical = [(p[k]+1+a+j*A) % N
                     for k, a in enumerate(source) for j in range(3)]
        clean = canonical if name == 'id' else [N-1-v for v in canonical]
        reset = 0 if name == 'id' else N-1
        charge('labels', len(clean))
        charge('transitions', len(source))
        w = W.get(sid)
        want = dict(sid=sid, N=N, A=A, source=list(source), clean=clean, reset=reset)
        if w != want: fail('wire_law', sid)
        if not valid(clean, reset): fail('clean_double', sid)
        if scope == 'limitations':
            alt = [(2+j*A) % N for j in range(3)]
            if name != 'id': alt = [N-1-v for v in alt]
            editsets = [[(0, alt[0]), (1, alt[1])]]
        elif scope == 'reject': editsets = [[(1, 1), (2, 1)]]
        elif scope == 'cellwise': editsets = [[(i, (clean[i]+1) % N) for i in (0, 5, 8)]]
        else:
            editsets = [[]]
            for i in range(len(clean)):
                editsets.extend([[(i, v)] for v in range(N) if v != clean[i]])
        for ordinal, edits in enumerate(editsets):
            eid = str(sid) + ':' + str(ordinal)
            expected.append(eid)
            oracle[eid] = (N, A, source, clean, p, edits, reset)
    actual = {e['id']: e for e in doc['events']}
    honest_cap = doc['decision']['status'] == 'INCOMPLETE'
    target = expected[:2] if honest_cap else expected
    if list(actual) != target or len(actual) != len(doc['events']):
        fail('observation_coverage', dict(expected=len(target), actual=len(doc['events'])))
    DD = {d['id']: d for d in doc['decoded']}
    if list(DD) != list(actual) or len(DD) != len(doc['decoded']): fail('decoded_coverage')
    for eid, e in actual.items():
        charge('parser')
        if eid not in oracle:
            fail('unknown_observation', eid)
            continue
        N, A, source, clean, prefix, edits, reset = oracle[eid]
        y = list(clean)
        for i, v in edits:
            y[i] = v
            charge('transitions')
        charge('labels', len(y))
        if e['received'] != y or e['edits'] != [list(v) for v in edits]:
            fail('physical_error', eid)
        received_valid = valid(e['received'], reset)
        if e['valid'] != received_valid: fail('received_validity', eid)
        stats['rows'] += 1
        stats['nochange'] += not edits
        stats['empty'] += not source
        stats['invalid'] += not received_valid
        if edits:
            stats['first_output_errors'] += any(i == 0 for i, v in edits)
            stats['cell_end_errors'] += any(i % 3 == 2 for i, v in edits)
            stats['final_output_errors'] += any(i == len(clean)-1 for i, v in edits)
        d = DD.get(eid)
        if d is None:
            fail('missing_decoded', eid)
            continue
        a, x, states = d['a'], d['x'], d['states']
        expect_source = [1] if scope == 'limitations' else list(source)
        if scope == 'reject':
            if d['status'] != 'REJECT' or a or x or states or d['distance'] is not None:
                fail('ambiguity_accepted', eid)
            continue
        charge('labels', len(expect_source))
        source_ok = a == expect_source
        if d['status'] != 'OK' or not source_ok:
            fail('source_correction', eid)
        if any(type(v) is not int or not 0 <= v < A for v in a):
            fail('range', eid)
        # Check EVERY recovered prefix/state, even in faulty rows.
        cp = [sum(1+v+2*A for v in a[:k]) % N for k in range(len(a)+1)]
        cx = [(cp[k]+1+v+j*A) % N for k, v in enumerate(a) for j in range(3)]
        if name != 'id': cx = [N-1-v for v in cx]
        expected_states = cp[1:] if name == 'id' else [N-1-v for v in cp[1:]]
        charge('labels', len(cx) + len(x) + len(states))
        charge('transitions', len(a))
        reencrypted = x == cx
        if not reencrypted: fail('reencryption', eid)
        if states != expected_states: fail('corrected_state', eid)
        for k in range(len(source)):
            charge('parser')
            charge('labels', 2)
            if scope != 'limitations' and (k >= len(a) or a[k] != source[k]):
                fail('prefix_source', [eid, k])
            true_state = prefix[k+1] if name == 'id' else N-1-prefix[k+1]
            if scope != 'limitations' and (k >= len(states) or states[k] != true_state):
                fail('prefix_state', [eid, k])
        if not valid(x, reset): fail('reconstructed_double', eid)
        dist = distance(x, e['received'])
        if d['distance'] != dist: fail('received_distance', eid)
        if d['status'] == 'OK' and (dist is None or dist != len(edits) and scope != 'limitations'):
            fail('distance_contract', eid)
        if scope == 'limitations':
            if a == list(source) or dist != 1 or len(edits) != 2:
                fail('two_error_limitation', eid)
            stats['two_error_miscorrections'] += a == [1]
        else:
            # Source equality plus separately checked re-encryption proves
            # clean reconstruction without rescanning the same clean vector.
            if not (source_ok and reencrypted): fail('clean_reconstruction', eid)
            stats['corrected'] += d['status'] == 'OK' and source_ok and reencrypted
        if len(edits) == 1 and edits[0][0] % 3 == 2 and edits[0][0] < len(clean)-1:
            k = edits[0][0]//3
            stats['later_cell_observations'] += 1
            if len(a) < len(source) or a[k+1:] != list(source[k+1:]):
                stats['downstream_propagation'] += 1
                witnesses.setdefault('downstream_propagation', eid)
    expected_decision = decide(doc['events'], doc['decoded'], not honest_cap)
    if doc['decision'] != expected_decision: fail('decision')
    if honest_cap and len(actual) != 2: fail('cap_contract')
    return dict(accepted=not errors, complete=not honest_cap and not errors,
                errors=dict(sorted(errors.items())), statistics=dict(sorted(stats.items())),
                witnesses=witnesses, channel=scope)

def run(out, route, scope, name, fault):
    if out.exists(): raise RuntimeError('OUTPUT_STORAGE_NOT_ABSENT')
    out.mkdir(parents=True)
    begin = time.process_time()
    wires, events = constructor(scope, name, route, fault)
    byid = {w['sid']: (w['N'], w['A']) for w in wires}
    decoded = []
    # No planted data is passed into decode: only public N/A and received wire.
    for e in events:
        N, A = byid[e['sid']]
        d = decode(e['received'], N, A, name, route, fault)
        decoded.append(dict(id=e['id'], **d))
    cost = costs(fault)
    decision = decide(events, decoded, fault != 'cap_honest')
    save(out/'wires.json', wires)
    save(out/'errors.json', events)
    save(out/'decoded.json', decoded)
    save(out/'states.json', [dict(id=d['id'], states=d['states']) for d in decoded])
    save(out/'cost.json', cost)
    save(out/'decision.json', decision)
    # First seal: source oracle comparison has not occurred.
    save(out/'CANDIDATES_SEALED.json', {p: digest(out/p) for p in STREAMS[:6]})
    doc = dict(scope=scope, name=name, wires=wires, events=events, decoded=decoded,
               cost=cost, decision=decision)
    if fault == 'alter_report':
        doc = json.loads(dump(doc))
        e = next(e for e in doc['events'] if e['received'])
        N = byid[e['sid']][0]
        e['received'][0] = (e['received'][0]+1) % N
    if fault == 'alter_verdict':
        doc = json.loads(dump(doc))
        doc['decision']['status'] = 'EXACT_OPTIMAL'
    raw = render(doc)
    charge('bytes', len(raw.encode()))
    (out/'FULL_REPORT.md').write_text(raw)
    # Read the entire actual file, not an in-memory substitute.
    report_raw = (out/'FULL_REPORT.md').read_text()
    charge('bytes', len(report_raw.encode()))
    parsed = parse_entire(report_raw)
    result = consume(parsed)
    save(out/'consumer.json', result)
    save(out/'SEALED.json', {p: digest(out/p) for p in STREAMS})
    save(out/'meters.json', dict(counts=dict(M), cpu=time.process_time()-begin,
                                route=route, scope=scope, fault=fault))
    print(dump(dict(out=out.name, accepted=result['accepted'], counts=dict(M))), flush=True)

if __name__ == '__main__':
    if sys.argv[1] == 'probe':
        print('PROBE_READY843', flush=True)
        try: signal.pause()
        except KeyboardInterrupt:
            print('PROBE_COLLECT843', flush=True)
            raise SystemExit(130)
    else:
        try:
            run(Path(sys.argv[2]), *sys.argv[3:])
        except BaseException:
            if len(sys.argv) > 2:
                out = Path(sys.argv[2])
                if out.is_dir():
                    save(out/'FAILED_METERS.json', dict(counts=dict(M)))
            raise
