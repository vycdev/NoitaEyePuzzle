"""Frozen all-offset Finnish first-trio necessary screen. No motif guesses."""
import base64
import hashlib
import importlib.util
import itertools
import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import gate

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[1]
POOL = ROOT / 'results/fixed_insertion_source_pool_v1'
BRIEF = ROOT / 'scratch/luna_breadth_brief_v3.md'
ACTUAL = ROOT / 'scratch/luna_first_eight_input_v1.json'
BOOK = ROOT / 'data/raw/gutenberg_45046_finnish.txt'
BOOK_SHA = 'b386d3d4aefce523a7e35f6401dce9441b0c4825234516b0d1bbeb3b2ab6bab2'
EXACT = ROOT / 'results/fixed_insertion_exact_v2/solver.py'
NAMES = ['east1', 'west1', 'east2']
LENGTHS = [98, 102, 117]


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def save(name, value):
    with (OUT / name).open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, separators=(',', ':'))
        f.write('\n')


def normalize(raw, policy):
    upper = raw.upper()
    accents = ''.join(map(chr, (197, 196, 214)))
    if policy.startswith('folded'):
        upper = upper.translate(str.maketrans(accents, 'AAO'))
        accents = ''
    return re.sub('[^A-Z' + accents + ']+', ' ' if policy.endswith('spaces') else '', upper).strip(' ')


def enumerate_sorted(text):
    # Independent of the producer's per-role dictionaries: one sorted prefix
    # index, then direct Cartesian products with role-specific endpoint checks.
    pairs = sorted((text[i:i+24], i) for i in range(len(text)-min(LENGTHS)+1))
    output = []
    for prefix, group in itertools.groupby(pairs, key=lambda item: item[0]):
        positions = [item[1] for item in group]
        if len({text[i+24] for i in positions}) < 3:
            continue
        domains = [[i for i in positions if i + length <= len(text)] for length in LENGTHS]
        for triple in itertools.product(*domains):
            if len({text[i+24] for i in triple}) == 3:
                output.append(triple)
    return sorted(output)


def load_pure(path):
    spec = importlib.util.spec_from_file_location('exact', path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def event_forms(exact, bodies, names):
    records = []
    common_labels = None
    for name, body in zip(names, bodies):
        labels, forms = exact.exprs(body, 83)
        if common_labels is None:
            common_labels = labels
        assert common_labels == labels
        for pos, form in enumerate(forms):
            if form is not None:
                a, coeff = form
                row = [coeff[label] for label in labels]
                assert 2*a + sum(row) == 82
                records.append({'body': name, 'position': pos, 'constant_L': a, 'coefficients': row})
    return common_labels, records


def constraints(pattern, packed, width=82):
    first = {}
    rows = []
    for char, vector in zip(pattern, packed):
        if char in first:
            rows.append(gate.add(vector, gate.neg(first[char]), (1 << width) - 1))
        else:
            first[char] = vector
    return rows


def main():
    # Parse the authorized expected hash from the brief, never from Eye bytes.
    brief = BRIEF.read_bytes()
    hashes = [m.group(1) for line in brief.decode('utf-8').splitlines() if (m := re.fullmatch(r'SHA256:\s*([a-f0-9]{64})', line))]
    assert len(hashes) == 1
    expected_actual = hashes[0]
    summary = json.loads((POOL / 'SUMMARY.json').read_text(encoding='utf-8'))
    paths = [Path(__file__), OUT / 'gate.py', OUT / 'calibrate.py', OUT / 'CALIBRATION_RESULT.json',
             EXACT, POOL / 'SUMMARY.json', ROOT / 'results/fixed_insertion_oracle_v2/VERDICTS.json',
             ROOT / 'results/fixed_insertion_exact_v2/RESULT.json',
             ROOT / 'results/fixed_insertion_recovery_v1/attempt6/RESULT.json']
    paths += [POOL / row['triples_file'] for row in summary['policies']]
    pins = {str(p.relative_to(ROOT)): sha(p.read_bytes()) for p in paths}
    save('STARTED.json', {
        'utc': datetime.now(timezone.utc).isoformat(), 'pins': pins, 'brief_sha256': sha(brief),
        'expected_actual_sha256': expected_actual, 'expected_book_sha256': BOOK_SHA,
        'hypothesis': 'Forward marker-omitted scalar bodies east1/west1/east2 are contiguous normalized excerpts of the whole pinned Finnish45046 archive, encrypted by one common-reset83card fixed-insertion deck and one injective stationary character-to-rank map.',
        'menu': {'policies': [p['policy'] for p in summary['policies']], 'lengths': LENGTHS,
                 'prefix': 24, 'divergence': 'three distinct chars at index24', 'offsets': 'ALL valid offsets, inclparatext and cross-boundary',
                 'modulus': 3, 'max_nullity': 17, 'first_occurrences': 'omit unknown initial-order ranks',
                 'character_equalities': 'only candidate-text identity; no guessed action motifs'},
        'decision': 'EXCLUDED only if homogeneous centered-rank equations have no all-nonzero mod3 solution. Surviving modular signs or >17freecoordinates UNKNOWN. Pool exclusion requires every offset triple EXCLUDED under that normalization.',
        'scope': 'First eight snapshot reused extensively; this screen uses only firstthree. No ninth access or blind-validation claim. No source text exported.'
    })
    save('EXECUTION.json', {'utc': datetime.now(timezone.utc).isoformat(), 'pins': pins})
    exact = load_pure(EXACT)
    assert json.loads((OUT / 'CALIBRATION_RESULT.json').read_text(encoding='utf-8'))['status'] == 'PASS'
    oracle = json.loads((ROOT / 'results/fixed_insertion_oracle_v2/VERDICTS.json').read_text(encoding='utf-8'))
    assert not oracle['false_matches'] and not oracle['false_exclusions'] and oracle['unknown_count'] == 0
    # Check equation construction on every saved N83 positive before Eye access.
    positives = json.loads((ROOT / 'results/fixed_insertion_recovery_v1/attempt6/RESULT.json').read_text(encoding='utf-8'))
    positive_checks = 0
    for case in positives['cases']:
        if case['N'] != 83:
            continue
        names = [str(i) for i in range(len(case['ciphertext_bodies']))]
        labels, events = event_forms(exact, case['ciphertext_bodies'], names)
        texts = dict(zip(names, case['plaintext_bodies']))
        w = case['witness']; deck = w['initial_deck'][:]; first_rank = w['rank_map'][texts[names[0]][0]]
        card = deck.pop(first_rank); deck.insert(w['insertion_rank'], card)
        signs = [1 if deck.index(label) < w['insertion_rank'] else -1 for label in labels]
        for event in events:
            rank = (82 + sum(a*b for a, b in zip(event['coefficients'], signs))) // 2
            assert rank == w['rank_map'][texts[event['body']][event['position']]]
        pattern = [texts[e['body']][e['position']] for e in events]
        verdict = gate.inspect(constraints(pattern, [gate.pack(e['coefficients']) for e in events]), 82)
        assert verdict['status'] == 'UNKNOWN', verdict
        positive_checks += 1
    raw = BOOK.read_bytes()
    assert sha(raw) == BOOK_SHA and len(raw) == 539923
    book = raw.decode('utf-8')
    pools = []
    for policy in summary['policies']:
        text = normalize(book, policy['policy'])
        assert len(text) == policy['normalized_length'] and sha(text.encode()) == policy['normalized_sha256']
        triples = enumerate_sorted(text)
        peer = json.loads((POOL / policy['triples_file']).read_text(encoding='utf-8'))
        if isinstance(peer, dict):
            peer = peer['triples']
        assert triples == sorted(map(tuple, peer))
        assert len(triples) == policy['candidate_triple_count'] and len(set(triples)) == len(triples)
        pools.append((policy, text, triples))
    save('SOURCE_VERIFICATION.json', {'status': 'PASS', 'positive_N83_equation_checks': positive_checks,
         'policies': [{'policy': p['policy'], 'triples': len(t)} for p, _, t in pools],
         'method': 'Independent regex normalization and sorted-prefix Cartesian enumeration; full sets compared.'})
    # This is the first actual-data read in this run, after the exclusive freeze.
    raw = ACTUAL.read_bytes()
    assert sha(raw) == expected_actual
    payload = json.loads(raw)
    body_rows = payload['body_rows']
    assert [r[0] for r in body_rows] == ['east1','west1','east2','west2','east3','west3','east4','west4']
    assert [len(r[1]) for r in body_rows] == [98,102,117,101,136,123,118,119]
    bodies = dict(body_rows)
    assert all(type(c) is int and 0 <= c < 83 for _, body in body_rows for c in body)
    assert bodies['east1'][:24] == bodies['west1'][:24] == bodies['east2'][:24]
    assert len({bodies[name][24] for name in NAMES}) == 3
    labels, events = event_forms(exact, [bodies[name] for name in NAMES], NAMES)
    save('EVENTS.json', {'labels': labels, 'events': events, 'dimension': 82, 'centered_constant': 41})
    packed = [gate.pack(e['coefficients']) for e in events]
    kernels, cache, reports = [], {}, []
    for policy, text, triples in pools:
        records = []
        counts, ranks = Counter(), Counter()
        for offsets in triples:
            starts = dict(zip(NAMES, offsets))
            chars = [text[starts[e['body']] + e['position']] for e in events]
            seen = {}
            pattern = bytes(seen.setdefault(ch, len(seen)) for ch in chars)
            if pattern not in cache:
                verdict = gate.inspect(constraints(pattern, packed), 82)
                index = len(kernels)
                cache[pattern] = index
                kernels.append({'id': index, 'pattern_base64': base64.b64encode(pattern).decode(), 'verdict': verdict})
            index = cache[pattern]
            verdict = kernels[index]['verdict']
            counts[verdict['status']] += 1
            ranks[verdict['rank']] += 1
            records.append([*offsets, index])
        save(policy['policy'] + '_verdicts.json', records)
        reports.append({'policy': policy['policy'], 'candidate_triples': len(triples), 'counts': dict(counts), 'rank_histogram': dict(ranks)})
        print(json.dumps(reports[-1]), flush=True)
    save('KERNELS.json', kernels)
    for p in paths:
        assert sha(p.read_bytes()) == pins[str(p.relative_to(ROOT))]
    save('RESULT.json', {'status': 'COMPLETE', 'goal': 'ACTIVE_UNSOLVED', 'actual_sha256': expected_actual,
         'body_scope': NAMES, 'policies': reports, 'eligible_rank_events': len(events), 'distinct_kernel_patterns': len(kernels),
         'total_candidates': sum(p['candidate_triples'] for p in reports),
         'limits': 'Finite source+normalization+forwardframing+commonreset+injectivecharacter model only. UNKNOWN is not a key or integer solution. No ninth accessed.'})


if __name__ == '__main__':
    main()
