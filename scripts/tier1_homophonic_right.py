#!/usr/bin/env python3
"""64: known LEFT, arbitrary repeated RIGHT faces, exact first-match constraints.

No key completion or coloring search. Partial output is conditional on existence
of an unproved complete RIGHT face assignment.
"""
import argparse
import ast
from collections import Counter, deque
from datetime import datetime, timezone
import gzip
import hashlib
import json
from pathlib import Path
import random
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'results/tier1_homophonic_right_20261016'
LIB = 'scripts/tier1_small_chaocipher.py'
PACK = 'results/tier1_tablet_affine_20261016/generated/MODELS.json'
WIRE = 'data/derived/messages.json'
PINS = {LIB: 'f8dde816c5b7026fdbe747d0dd6655c85fdd489bec768832f1828fa4276afb63',
        PACK: 'd6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86',
        WIRE: 'b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08'}
ALPHABETS = {'EN27': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ ', 'FI30': 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ',
             'EN31': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ .,!?', 'FI34': 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ .,!?'}
WORDS = ('LUMIKKI', 'KOLMISILMÄ', 'NOITA', 'SAMPO', 'KALEVALA', 'VÄINÄMÖINEN', 'ILMARINEN', 'LOUHI')
NAMES = ('east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5')
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
MASK = (98, 24, 24, 15, 15, 15, 15, 20, 20)
DEADLINE = datetime(2026, 10, 16, 12, 20, tzinfo=timezone.utc)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def save(path, value):
    assert not path.exists(), path
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes((json.dumps(value, ensure_ascii=False, indent=2) + '\n').encode())


def load(path, inputs):
    raw = (ROOT / path).read_bytes(); assert sha(raw) == PINS[path], path
    inputs.append({'path': path, 'bytes': len(raw), 'SHA256': sha(raw)})
    return raw


def library(inputs):
    tree = ast.parse(load(LIB, inputs).decode('utf-8-sig'))
    selected = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'standard_update']
    assert len(selected) == 1
    env = {'MID': 41}
    exec(compile(ast.fix_missing_locations(ast.Module(body=selected, type_ignores=[])), LIB + ':pure64', 'exec'), env)
    return env['standard_update']


def oracle(left, right, j):
    def move(values, rotation, removed):
        slots = [i for i in range(83) if i != removed]
        return [values[(i + rotation) % 83] for i in slots[:41] + [removed] + slots[41:]]
    return move(left, j, 1), move(right, (j + 1) % 83, 2)


def pin(values, reserved):
    result = list(values); at = result.index(reserved)
    result[0], result[at] = result[at], result[0]
    return result


def base(word):
    return list(dict.fromkeys([ord(ch) % 83 for ch in word] + list(range(83))))


def rotate(values, rho):
    return values[rho:] + values[:rho]


def canonical_left(book):
    return rotate(book, (book.index(66) - 1) % 83)


def canonical_faces(faces, j):
    assert faces[0] is None and j > 0
    uj = pin(oracle(list(range(83)), list(range(83)), j)[1], 0)
    u1 = pin(oracle(list(range(83)), list(range(83)), 1)[1], 0)
    answer = [None] * 83
    for i in range(83):
        answer[u1[i]] = faces[uj[i]]
    assert answer[0] is None and answer[1] == faces[j] and Counter(answer) == Counter(faces)
    return answer


def encode(text, left, faces, update):
    left, faces = list(left), list(faces)
    wire, states = [], []
    for ch in text:
        faces = pin(faces, None); j = faces.index(ch); assert j > 0
        wire.append(left[j]); left, faces = update(left, faces, j)
        states.append((left, faces))
    return wire, states


def compile_graph(wires, left0, update):
    graph, witnesses, routes = {t: set() for t in range(1, 83)}, {}, {}
    for name, wire in wires.items():
        left, right, tokens = list(left0), list(range(83)), []
        for at, c in enumerate(wire, 1):
            right = pin(right, 0); j = left.index(c); assert j > 0
            token = right[j]; assert token > 0; tokens.append(token)
            for other in right[1:j]:
                assert other != token and other != 0
                graph[token].add(other); graph[other].add(token)
                witnesses.setdefault(tuple(sorted((token, other))), {'message': name, 'at_c': at, 'j': j})
            left, right = update(left, right, j)
        routes[name] = tokens
    return graph, witnesses, routes


def bind(text, tokens, graph, witnesses):
    assigned, origins = {}, {}
    for at, (ch, token) in enumerate(zip(text, tokens, strict=True), 1):
        if token in assigned and assigned[token] != ch:
            return None, {'kind': 'ONE_TOKEN_TWO_FACES', 'token': token,
                          'source_positions': [origins[token], at], 'faces': [assigned[token], ch]}
        for other in sorted(graph[token]):
            if assigned.get(other) == ch:
                edge = tuple(sorted((token, other)))
                return None, {'kind': 'EQUAL_ASSIGNED_FACES_ON_EDGE', 'tokens': list(edge), 'face': ch,
                              'source_positions': [origins[other], at], 'edge_witness': witnesses[edge]}
        assigned[token] = ch; origins.setdefault(token, at)
    return assigned, None


def propagate(assigned, graph, alphabet):
    domains = {t: {assigned[t]} if t in assigned else set(alphabet) for t in graph}
    pending = deque(sorted(assigned)); processed = set()
    while pending:
        t = pending.popleft()
        if t in processed:
            continue
        assert len(domains[t]) == 1
        processed.add(t); ch = next(iter(domains[t]))
        for neighbor in sorted(graph[t]):
            if ch in domains[neighbor]:
                domains[neighbor].remove(ch)
                if not domains[neighbor]:
                    return domains, {'kind': 'EMPTY_FACE_DOMAIN', 'token': neighbor}
                if len(domains[neighbor]) == 1:
                    pending.append(neighbor)
    if set(alphabet) - set().union(*domains.values()):
        return domains, {'kind': 'AN_INVENTORY_FACE_HAS_NO_POSSIBLE_CARD'}
    return domains, None


def project(tokens, domains, mask):
    chars = [next(iter(domains[t])) if len(domains[t]) == 1 else None for t in tokens]
    spans, start = [], None
    for i in range(mask, len(chars) + 1):
        ch = chars[i] if i < len(chars) else None
        if ch is not None and start is None:
            start = i
        if ch is None and start is not None:
            spans.append({'start_c': start + 1, 'end_c': i, 'text': ''.join(chars[start:i])})
            start = None
    return chars, spans


def prepare():
    assert datetime.now(timezone.utc) < DEADLINE
    inputs = []; update = library(inputs); models = json.loads(load(PACK, inputs))
    records, alias_checks, events = [], 0, 0
    for seed, (aid, alphabet), source, word in zip(range(64300, 64304), ALPHABETS.items(), models[:4],
                                                 (WORDS[1], WORDS[5], WORDS[0], WORDS[6]), strict=True):
        rng = random.Random(seed); crib = source['text']; assert len(crib) == 98 and set(crib) <= set(alphabet)
        ordinary = list((alphabet * 4)[:82]); rng.shuffle(ordinary); original = [None] + ordinary
        first_p = crib[0]; j = original.index(first_p); b = base(word)
        original_left = rotate(b, (b.index(66) - j) % 83)
        left, faces = canonical_left(b), canonical_faces(original, j)
        messages = {}
        for i, (name, length) in enumerate(zip(NAMES, LENGTHS, strict=True)):
            content = (crib[24:] + alphabet) * 5
            offset = (i * 17) % len(crib)
            text = first_p + content[offset:offset + length - 1]
            if i in (0, 1, 2):
                text = crib[:24] + text[24:]
            if i in (6, 7, 8):
                text = first_p + alphabet[::-1][:19] + text[20:]
            if i == 0:
                text = crib
            assert len(text) == length
            messages[name] = text
        wires = {}
        for name, text in messages.items():
            wire, states = encode(text, left, faces, update)
            assert (wire, states) == encode(text, left, faces, oracle)
            a, original_states = encode(text, original_left, original, update)
            assert a == wire and wire[0] == 66 and all(x != y for x, y in zip(wire, wire[1:]))
            for original_state, state in zip(original_states, states, strict=True):
                assert original_state[0] == state[0] and pin(original_state[1], None) == pin(state[1], None)
            wires[name] = wire
        # Every feasible first occurrence rank for this exact repeated multiset.
        copies = ordinary.count(first_p); nonfirst = [ch for ch in ordinary if ch != first_p]
        for first_j in range(1, 84 - copies):
            other = [None] * 83
            for k in range(first_j, first_j + copies):
                other[k] = first_p
            free = (k for k in range(1, 83) if other[k] is None)
            for k, ch in zip(free, nonfirst, strict=True):
                other[k] = ch
            assert other.index(first_p) == first_j and Counter(other) == Counter(original)
            other_left = rotate(b, (b.index(66) - first_j) % 83)
            other_canonical = canonical_faces(other, first_j)
            for name in NAMES[:2]:
                a, states_a = encode(messages[name], other_left, other, update)
                c, states_c = encode(messages[name], left, other_canonical, update)
                assert a == c and a[0] == 66
                for sa, sc in zip(states_a, states_c, strict=True):
                    assert sa[0] == sc[0] and pin(sa[1], None) == pin(sc[1], None)
            alias_checks += 1
        graph, witnesses, routes = compile_graph(wires, left, update)
        assert (graph, witnesses, routes) == compile_graph(wires, left, oracle)
        assert all(faces[a] != faces[b] for a, neighbors in graph.items() for b in neighbors)
        assigned, conflict = bind(crib, routes['east1'], graph, witnesses); assert conflict is None
        domains, conflict = propagate(assigned, graph, alphabet); assert conflict is None
        assert all(faces[t] in domain for t, domain in domains.items())
        novel_chars, longest, known_total = 0, 0, 0
        for name, mask in zip(NAMES, MASK, strict=True):
            chars, spans = project(routes[name], domains, mask)
            assert all(ch is None or ch == expected for ch, expected in zip(chars, messages[name], strict=True))
            novel_chars += sum(len(s['text']) for s in spans)
            longest = max(longest, max((len(s['text']) for s in spans), default=0))
            known_total += sum(ch is not None for ch in chars)
        useful = novel_chars >= 24 and longest >= 12
        events += sum(map(len, messages.values()))
        records.append({'seed': seed, 'inventory': aid, 'word': word, 'source': source['id'], 'status': 'PASS_CORRECTNESS',
                        'assigned_by_crib': len(assigned), 'singleton_faces': sum(len(d) == 1 for d in domains.values()),
                        'unknown_faces': sum(len(d) != 1 for d in domains.values()),
                        'known_plaintext_characters': known_total, 'uncribbed_known_characters': novel_chars,
                        'longest_uncribbed_span': longest, 'usefulness_pass': useful,
                        'admissible_first_rank_checks': 83 - copies, 'infeasible_first_ranks_skipped': copies - 1,
                        'given_key_full_fitted_gate_credit': 0})
    useful_count = sum(r['usefulness_pass'] for r in records)
    status = 'PASS' if useful_count >= 3 else 'FAIL_USEFULNESS_DO_NOT_RUN_EYE'
    cases = {}
    for word in WORDS:
        cases.setdefault(tuple(canonical_left(base(word))), []).append(word)
    save(OUT / 'CONTROL.json', {'status': status, 'timestamp': now(), 'inputs': inputs, 'correctness_passes': 4,
                              'usefulness_passes': useful_count, 'events_independently_checked': events,
                              'admissible_first_rank_aliases': alias_checks, 'controls': records,
                              'full_or_blind_fitted_key_gate_credit': 0})
    save(OUT / 'PREPARE.json', {'status': status, 'timestamp': now(), 'source_SHA256': sha(Path(__file__).read_bytes()),
                              'cases': [{'id': f'L{i:02d}', 'words': words, 'left': list(book)}
                                        for i, (book, words) in enumerate(cases.items(), 1)],
                              'framing': 'c0metadata/c1text/header15carry/commonreset', 'actual_cap_seconds': 300})
    print((OUT / 'CONTROL.json').read_text(encoding='utf-8'))


def actual():
    assert datetime.now(timezone.utc) < DEADLINE
    start = time.monotonic(); inputs = []; update = library(inputs)
    prepared = json.loads((OUT / 'PREPARE.json').read_bytes())
    assert prepared['status'] == 'PASS' and prepared['source_SHA256'] == sha(Path(__file__).read_bytes())
    assert json.loads((OUT / 'CONTROL.json').read_bytes())['usefulness_passes'] >= 3
    payload = json.loads(load(WIRE, inputs))['messages']
    wires = {n: payload[n]['values'][1:] for n in NAMES}
    assert tuple(map(len, wires.values())) == LENGTHS and all(w[0] == 66 for w in wires.values())
    models = json.loads(load(PACK, inputs))
    trials, readings, bulk_graphs, class_rows = [], [], [], []
    for case in prepared['cases']:
        assert time.monotonic() - start < 300 and datetime.now(timezone.utc) < DEADLINE
        graph, witnesses, routes = compile_graph(wires, case['left'], update)
        assert (graph, witnesses, routes) == compile_graph(wires, case['left'], oracle)
        class_rows.append({'left': case['id'], 'words': case['words'], 'edges': len(witnesses),
                           'minimum_degree': min(map(len, graph.values())), 'maximum_degree': max(map(len, graph.values()))})
        bulk_graphs.append({'left': case['id'], 'routes': routes,
                            'edge_witnesses': [{'tokens': list(edge), **w} for edge, w in sorted(witnesses.items())]})
        for source in models:
            assigned, conflict = bind(source['text'], routes['east1'], graph, witnesses)
            aliases = [aid for aid, a in ALPHABETS.items() if set(source['text']) <= set(a)]
            assert len(aliases) == 4
            if conflict:
                trials.append({'left': case['id'], 'source': source['id'], 'memberships': aliases,
                               'status': 'EXACT_CRIB_CONTRADICTION', 'conflict': conflict})
                continue
            for aid in aliases:
                domains, conflict = propagate(assigned, graph, ALPHABETS[aid])
                row = {'left': case['id'], 'source': source['id'], 'memberships': [aid]}
                if conflict:
                    row.update(status='EXACT_DOMAIN_CONTRADICTION', conflict=conflict)
                else:
                    row.update(status='PARTIAL_RELAXATION_FEASIBILITY_UNPROVED',
                               singleton_faces=sum(len(d) == 1 for d in domains.values()),
                               remaining_domain_sizes=[len(domains[t]) for t in range(1, 83)])
                    decoded = {}
                    for name, mask in zip(NAMES, MASK, strict=True):
                        chars, spans = project(routes[name], domains, mask)
                        decoded[name] = chars
                        readings.append({'left': case['id'], 'source': source['id'], 'inventory': aid,
                                         'message': name, 'mask': mask, 'nullable_characters': chars, 'spans': spans})
                    if all(len(d) == 1 for d in domains.values()):
                        faces = [None] + [next(iter(domains[t])) for t in range(1, 83)]
                        assert set(faces[1:]) == set(ALPHABETS[aid])
                        for name in NAMES:
                            text = ''.join(decoded[name])
                            assert encode(text, case['left'], faces, update)[0] == wires[name]
                        row.update(status='COMPLETE_FACEBOOK_EXACT_FIRST_MATCH_REPLAY_NEEDS_READING', faces=faces)
                trials.append(row)
    save(OUT / 'TRIALS.json', trials)
    save(OUT / 'GRAPH_STATS.json', class_rows)
    bulk = OUT / 'generated/GRAPHS_READINGS.json.gz'; assert not bulk.exists(); bulk.parent.mkdir(parents=True, exist_ok=True)
    bulk.write_bytes(gzip.compress(json.dumps({'graphs': bulk_graphs, 'readings': readings}, ensure_ascii=False).encode(), mtime=0))
    distinct_spans = sorted({s['text'] for r in readings for s in r['spans']})
    save(OUT / 'READING_SPANS.json', distinct_spans)
    save(OUT / 'RESULT.json', {'timestamp': now(), 'elapsed_seconds': time.monotonic() - start, 'inputs': inputs,
                             'status': 'READING_PENDING' if readings else 'NOTHING_FOR_FIXED_SOURCES',
                             'left_classes': len(class_rows), 'source_models': len(models),
                             'logical_membership_cases': sum(len(t['memberships']) for t in trials),
                             'compressed_trial_rows': len(trials), 'statuses': dict(Counter(t['status'] for t in trials)),
                             'numeric_events_independently_checked': 8 * sum(LENGTHS),
                             'reading_arrays': len(readings), 'distinct_spans': len(distinct_spans),
                             'span_characters': sum(map(len, distinct_spans)),
                             'full_or_blind_fitted_key_gate_credit': 0, 'no_holdout_claim': True,
                             'bulk': {'path': str(bulk.relative_to(ROOT)).replace('\\', '/'), 'bytes': bulk.stat().st_size,
                                      'SHA256': sha(bulk.read_bytes())}})
    print((OUT / 'RESULT.json').read_text(encoding='utf-8'))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('mode', choices=('prepare', 'actual'))
    (prepare if parser.parse_args().mode == 'prepare' else actual)()
