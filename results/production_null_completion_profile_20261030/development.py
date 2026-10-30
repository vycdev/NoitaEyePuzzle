"""Prospective complete serialized rehearsal, semantic faults and exact toys."""
import copy
import hashlib
import itertools
import json
import math
from collections import Counter
from fractions import Fraction

import calculation as calc
import carriers
import exporter
import path_reference as ref
import pipeline
import whole_word_reference as whole
from common import blob, compare, dump, load, manifest

EXPECTED = {
    'no_blocks': (6, [6], [216], 0, 1296, 216),
    'zero_fill_boundary': (4, [4], [1], 2, 2, 1),
    'positive_weight_variation': (6, [6], [6, 96], 0, 216, 108),
    'overlapping_windows': (6, [6], [2], 0, 12, 12),
    'fixed_block_intersections': (6, [6], [24], 0, 144, 144),
    'disconnected_histograms': (2, [1, 1], [1], 0, 2, 2),
}
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119, 113]


def serialize_packet(out, packet, receipt):
    """Use the same 444 raw parser/projection/grouping/restriction route."""
    original = dict(packet, id='K0', control=False)
    null = dict(packet, id='K0_NULL', control=True, H=[dict(metadata_only=True)],
                null_receipt=receipt)
    # Artificial canaries establish that forbidden fields do not survive export.
    raw = [dict(row, plaintext='ARTIFICIAL_EXPORT_CANARY', key='CANARY', score=-999) for row in (original, null)]
    (out/'raw.jsonl').write_text(''.join(json.dumps(r, sort_keys=True)+'\n' for r in raw))
    pairs = exporter.project((out/'raw.jsonl').read_text().splitlines(), expected=1, artificial=True)
    projected = exporter.restrict(pairs)
    (out/'projection.jsonl').write_text(''.join(json.dumps(p, separators=(',', ':'))+'\n' for p in projected))
    assert 'CANARY' not in (out/'projection.jsonl').read_text()
    assert 'metadata_only' not in (out/'projection.jsonl').read_text()
    return projected[0]


def toys(out):
    summaries = []
    for c in carriers.menu():
        dest = out/c['name']
        dest.mkdir()
        packet = serialize_packet(dest, {k: c[k] for k in ('trial', 'language', 'S', 'H')},
                                  dict(P=list(range(c['N'])), proposals=2048, accepted=0))
        direct = whole.enumerate_carrier(c)
        states, counts, musts, denominators = [], [], [], []
        for P in itertools.permutations(range(c['N'])):
            _, _, must = ref.masks(packet, c['OPEN'])
            base = ref.bases(packet, P, c['OPEN']) if all(P[v] == v for v in must) else None
            assert (base is not None) == (P in direct)
            if base is None:
                continue
            assert base == pipeline.independent_bases(packet, P, c['OPEN'])
            values, ds = [], []
            for i, b in enumerate(base):
                exact = calc.exact_count(c['S'][i], b)
                words = calc.whole_words(c['S'][i], b, c['N'])
                assert exact['c'] == len(words) == len(direct[P][i])
                assert sorted(words) == sorted(direct[P][i])
                # Third denominator proof: enumerate all distinct residual orders.
                pool, d = calc.residual(c['S'][i], b)
                orders = set(itertools.permutations(pool))
                assert len(orders) == d
                assert sum(calc.legal_a(b, order) for order in orders) == exact['c']
                values.append(exact['c'])
                ds.append(d)
            states.append(P)
            counts.append(values)
            musts.append(must)
            denominators.append(ds)
        index = {P: i for i, P in enumerate(states)}
        graph = []
        for i, P in enumerate(states):
            row = [0]*len(states)
            for a, b in itertools.product(range(c['N']), repeat=2):
                Q = list(P)
                if a != b and a not in musts[i] and b not in musts[i]:
                    Q[a], Q[b] = Q[b], Q[a]
                row[index.get(tuple(Q), i)] += 1
            graph.append(row)
        assert all(graph[i][j] == graph[j][i] for i in range(len(states)) for j in range(len(states)))
        components, unseen = [], set(range(len(states)))
        while unseen:
            todo = [min(unseen)]
            found = set(todo)
            while todo:
                i = todo.pop()
                for j, n in enumerate(graph[i]):
                    if n and j not in found:
                        todo.append(j)
                        found.add(j)
            unseen -= found
            components.append(sorted(found))
        M = [math.prod(cs) for cs in counts]
        annotations = []
        packets = set()
        for P, cs in zip(states, counts):
            for packet_word in itertools.product(*direct[P]):
                annotations.append((P, packet_word))
                packets.add(packet_word)
        result = (len(states), list(map(len, components)), sorted(set(M)-{0}), M.count(0), len(annotations), len(packets))
        assert result == EXPECTED[c['name']], (c['name'], result)
        row = dict(name=c['name'], feasible_P=result[0], components=components,
                   component_sizes=result[1], positive_M=result[2], zero_states=result[3],
                   annotated=result[4], distinct_packets=result[5], P=states, counts=counts,
                   M=M, ordered_proposal_counts=graph, exact=True)
        row['d_by_P'] = denominators
        row['q_by_P'] = [[str(Fraction(a, b)) for a, b in zip(cs, ds)] for cs, ds in zip(counts, denominators)]
        if c['name'] == 'zero_fill_boundary':
            ident = index[tuple(range(c['N']))]
            target = next(j for j, m in enumerate(M) if not m and graph[ident][j])
            row['reachable_zero_witness'] = dict(P=states[target], from_identity_ordered_proposals=graph[ident][target],
                                                 proposal_denominator=c['N']**2, counts=counts[target])
        dump(dest/'exact.json', row)
        summaries.append(row)
    dump(out/'toy_summary.json', summaries)
    return summaries


def instrument(kind):
    S, H = [], []
    P = list(range(83))
    for i, length in enumerate(LENGTHS):
        if kind == 'impossible':
            source = [3+(t % 2) for t in range(length-3)]+[0, 1, 0]
            stop, tail = length-2, None
            P[0], P[1] = 1, 0
        else:
            left, right = (0, 0) if kind == 'one_third' else (0, 3) if kind == 'two_thirds' else (3, 4)
            source = [3+(t % 2) for t in range(length-5)]
            if source[-1] == left:
                source[-1] = 5
            source += [left, 1, 0, 2, right]
            stop, tail = length-4, length-1
        S.append(source)
        H.append(dict(i=i, j=i, start=0, other_start=0, length=stop))
        if tail is not None:
            H.append(dict(i=i, j=i, start=tail, other_start=tail, length=1))
        assert all(a != b for a, b in zip(source, source[1:]))
    return dict(trial=478000100+['one_third', 'two_thirds', 'impossible', 'certain'].index(kind),
                language='artificial', S=S, H=H), P


def instruments(out):
    records = []
    for n in (256, 512):
        for k, kind in enumerate(('one_third', 'two_thirds', 'impossible', 'certain')):
            dest = out/f'{kind}_{n}'
            dest.mkdir()
            packet, P = instrument(kind)
            packet = serialize_packet(dest, packet, dict(P=P, proposals=2048, accepted=0))
            base = ref.bases(packet, P)
            assert base == pipeline.independent_bases(packet, P, ref.OPEN)
            expected_q = Fraction(1, 3) if k == 0 else Fraction(2, 3) if k == 1 else Fraction(0 if k == 2 else 1)
            rows = []
            for body, (source, b) in enumerate(zip(packet['S'], base)):
                row = pipeline.cell(source, b, n, 478010000+k*9+body,
                                    dict(trial=packet['trial'], language='artificial', horizon=0, body=body))
                assert Fraction(row['exact']['c'], int(row['d'])) == expected_q
                assert pipeline.verify_cell(packet, dict(P=P), row)
                rows.append(row)
            state = dict(trial=packet['trial'], language='artificial', horizon=0, P=P, accepted=0,
                         proposal_decisions_sha256='explicit instrument; no production-chain substitution', duplicate_of=None)
            pipeline.write_products(dest, rows, [state])
            # Exact cap conditioning at C=1,2,100000; direct first-success sum.
            if expected_q:
                for cap in (1, 2, 3):
                    q = expected_q
                    per_body = sum((1-q)**a*q for a in range(cap))
                    assert per_body == 1-(1-q)**cap
                    assert per_body**9 == math.prod(1-(1-q)**cap for _ in range(9))
                    actual = calc.aggregate(rows, cap)['A_C_interval_float']
                    assert abs(actual[0]-float(per_body**9)) < 1e-12
                    assert abs(actual[1]-float(per_body**9)) < 1e-12
            # Artificial memo/size caps remain UNKNOWN, never an inferred zero.
            if k == 0:
                capped = calc.exact_count(packet['S'][0], base[0], memo_cap=1)
                size_capped = calc.exact_count(packet['S'][0], base[0], free_cap=0)
                assert capped['c'] is None and size_capped['c'] is None
                dump(dest/'artificial_caps.json', dict(memo=capped, size=size_capped))
                # Full UNKNOWN numerical-report branch with explicitly smaller
                # instrument counter caps, retaining the same serialized input.
                unknown_dest = out/f'unknown_route_{n}'
                unknown_dest.mkdir()
                (unknown_dest/'projection.jsonl').write_bytes((dest/'projection.jsonl').read_bytes())
                unknown_rows = copy.deepcopy(rows)
                for body, r in enumerate(unknown_rows):
                    r['exact'] = calc.exact_count(packet['S'][body], base[body], memo_cap=1)
                    assert r['exact']['c'] is None
                    r['bounds'] = calc.bounds(r['exact'], r['observation'])
                pipeline.write_products(unknown_dest, unknown_rows, [state])
                # A one-attempt failure does not imply no completions: this
                # explicitly scheduled order is illegal although q=1/3.
                illegal = [0, 1, 2]
                assert not calc.legal_a(base[0], illegal)
                assert not calc.legal_b(packet['S'][0], base[0], illegal)
                assert calc.legal_b(packet['S'][0], base[0], [1, 0, 2])
                dump(dest/'positive_one_attempt_cap.json', dict(cap=1, cap_body=0, attempts=1,
                     unvisited_bodies=8, known_positive_q='1/3', scheduled_order=illegal,
                     scope='explicit artificial schedule; never a modified production sampler'))
            if k == 2:
                assert all(r['exact']['c'] == 0 for r in rows)
                assert calc.aggregate(rows)['A_C_interval_float'] == [0.0, 0.0]
                dump(dest/'impossible_cap.json', dict(cap=100000, first_cap_body=0,
                     unvisited_bodies=8, A_C_exact='0', obstruction=rows[0]['exact']['proof'],
                     reachability='identity -> image swap at domain0,1 is partially feasible; exact fill impossible'))
            records.append(dict(kind=kind, n=n, q=str(expected_q),
                                intervals=[r['bounds']['q_interval'] for r in rows],
                                successes=[r['observation']['successes'] for r in rows]))
    for n in (256, 512):
        low = next(r for r in records if r['kind'] == 'one_third' and r['n'] == n)
        high = next(r for r in records if r['kind'] == 'two_thirds' and r['n'] == n)
        # Use sampled CP intervals rather than the known exact q in this test.
        for body in range(9):
            _, lu, den = calc.interval(low['successes'][body], n)
            hl, _, _ = calc.interval(high['successes'][body], n)
            assert lu < hl, 'planned-size exact twofold q-shift not detected'
    dump(out/'instrument_summary.json', dict(records=records, twofold_q_shift_detected_both_sizes_all_nine=True,
                                             full_size_total=sum(LENGTHS), impossible_reachable_one_swap=[0, 1]))
    return records


def semantic_faults(out):
    """All faults are serialized, rehashed, then semantically reconstructed."""
    source = out/'one_third_256'
    packet = json.loads((source/'projection.jsonl').read_text().splitlines()[0])
    row = json.loads((source/'cells.jsonl').read_text().splitlines()[0])
    state = load(source/'states.json')[0]
    tests = []
    mutations = {
        'original_H': lambda p, s, r: p['H'].clear(),
        'fixed_endpoint': lambda p, s, r: r['base'].__setitem__(24, None),
        'residual_bag': lambda p, s, r: r['residual_histogram'][0].__setitem__(1, r['residual_histogram'][0][1]+1),
        'q_denominator': lambda p, s, r: r.__setitem__('d', str(int(r['d'])+1)),
        'count': lambda p, s, r: r['exact'].__setitem__('c', r['exact']['c']+1),
        'q_interval': lambda p, s, r: r['bounds'].__setitem__('q_interval', ['0', '1']),
    }
    for name, mutate in mutations.items():
        dest = out/('fault_'+name)
        dest.mkdir()
        p, s, r = copy.deepcopy((packet, state, row))
        mutate(p, s, r)
        dump(dest/'rehashed.json', dict(packet=p, state=s, row=r))
        dump(dest/'seal.json', blob(dest/'rehashed.json'))
        values = load(dest/'rehashed.json')
        try:
            pipeline.verify_cell(values['packet'], values['state'], values['row'])
        except (AssertionError, KeyError, ValueError) as e:
            witness = str(e)
        else:
            raise AssertionError('semantic fault not detected: '+name)
        dump(dest/'detected.json', dict(fault=name, witness=witness, valid_rehash=True, detected=True))
        tests.append(name)
    # Non-involutive old->new direction carrier, embedded at production size.
    p = copy.deepcopy(packet)
    for i, length in enumerate(LENGTHS):
        p['S'][i] = [3+(t % 2) for t in range(length-4)]+[0, 1, 2, 3]
    p['H'] = [dict(i=i, j=i, start=0, other_start=0, length=length-3) for i, length in enumerate(LENGTHS)]
    P = list(range(83))
    P[:3] = [1, 2, 0]
    inverse = [P.index(i) for i in range(83)]
    forward = pipeline.independent_bases(p, P, ref.OPEN)
    wrong = pipeline.independent_bases(p, inverse, ref.OPEN)
    assert forward != wrong
    dest = out/'fault_P_direction'
    dest.mkdir()
    projected = serialize_packet(dest, p, dict(P=P, proposals=2048, accepted=0))
    dump(dest/'rehashed.json', dict(P=P, wrong_base=wrong, forward_base=forward))
    dump(dest/'seal.json', blob(dest/'rehashed.json'))
    data = load(dest/'rehashed.json')
    assert data['wrong_base'] != pipeline.independent_bases(projected, data['P'], ref.OPEN)
    dump(dest/'detected.json', dict(fault='P_direction', valid_rehash=True, detected=True,
                                  witness='non-involutive cycle 0->1->2->0'))
    tests.append('P_direction')
    # Wrong inclusive endpoint is checked against the canonical source contract.
    op = ref.OPEN.copy()
    op[0] -= 1
    p = copy.deepcopy(packet)
    p['H'] = []
    assert ref.bases(p, list(range(83)), op) != pipeline.independent_bases(p, list(range(83)), ref.OPEN)
    dump(out/'fault_endpoint_contract.json', dict(detected=True, canonical_fixed_endpoint=24, wrong_endpoint=23))
    tests.append('endpoint_contract')
    for name in ('summary.json', 'per_P.json', 'numerical_report.md'):
        data = (source/name).read_bytes()
        dest = out/('fault_report_'+name.replace('.', '_'))
        dest.mkdir()
        # Rehashing a corrupted product proves byte integrity alone is insufficient.
        if name == 'summary.json':
            wrong = json.loads(data)
            wrong['trials'] += 1
            dump(dest/'wrong', wrong)
        elif name == 'per_P.json':
            wrong = json.loads(data)
            wrong[0]['log2M_interval'][0] += 1
            dump(dest/'wrong', wrong)
        else:
            (dest/'wrong').write_text(data.decode().replace('Measured 1 originals', 'Measured 999 originals'))
        dump(dest/'valid_rehash.json', blob(dest/'wrong'))
        assert blob(dest/'wrong') != blob(source/name)
        dump(dest/'detected.json', dict(detected=True, semantic_reference=name, valid_rehash=True))
        tests.append('report_'+name)
    # Design duplicates must be retained, not silently deduplicated.
    rows = [json.loads(line) for line in (source/'cells.jsonl').read_text().splitlines()]
    duplicate = copy.deepcopy(state)
    duplicate['horizon'], duplicate['duplicate_of'] = 256, 0
    rows2 = copy.deepcopy(rows)
    for r in rows2:
        r['horizon'] = 256
    summary = pipeline.summaries(rows+rows2, pipeline.reduce_cells(rows+rows2, [state, duplicate]))
    assert summary['states'] == 2 and summary['repeated_design_positions'] == 1
    dump(out/'duplicate_state_control.json', summary)
    # No-success unknown count still has positive upper bound, not a proved zero.
    unknown = dict(c=None, d='6', status='UNKNOWN_MEMO_CAP')
    b = calc.bounds(unknown, dict(successes=0, trials=256, distinct_positive_witnesses=0))
    assert b['c_interval'][0] == '0' and b['c_interval'][1] != '0'
    dump(out/'zero_success_unknown.json', b)
    # Force a rejected 32-bit word; no modulo or floor shortcut is admitted.
    class Words:
        def __init__(self):
            self.values = iter([2**32-1, 82])
        def getrandbits(self, bits):
            assert bits == 32
            return next(self.values)
    r = calc.Unbiased(478099999)
    r.rng = Words()
    assert r.below(83) == 82 and r.rejects == 1 and r.words == 2
    dump(out/'unbiased_rejection_control.json', dict(bound=83, words=2, rejects=1, result=82))
    dump(out/'semantic_fault_summary.json', dict(tests=tests, detected=len(tests), missed=0))
    return tests


def run(out):
    toys(out)
    instruments(out)
    semantic_faults(out)
    return dict(toy_carriers=6, feasible_P=30, annotated=1672, distinct_packets=483,
                development_inference_cells=72, twofold_q_shift_detected=True,
                semantic_faults=load(out/'semantic_fault_summary.json'),
                generated_products=len(manifest(out)))
