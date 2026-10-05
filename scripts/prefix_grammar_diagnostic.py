"""Retrospective grammar-selection calibration; no language/key fitting."""
import argparse
from collections import Counter
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
import re
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
SETTINGS = {
    'menu': 'All 25 ordered quinary escape pairs, each forward and whole-digit-stream reversed; start/end at a codeword boundary.',
    'primary_statistic': 'Number of the 50 settings that consume all eight bodies and jointly use all 29 leaves.',
    'secondary_statistic': 'Number consuming all eight bodies, irrespective of pooled leaf coverage (the historical parse selection criterion).',
    'null': 'Independently permute each body exact canonical-trigram multiset, conditional on no adjacent equal trigrams; rejection sampling independently per body.',
    'replicates': 1999, 'seed': 2026100542, 'max_draws_per_body': 1000,
    'soft_wall_seconds': 50,
    'suffix_diagnostic': 'For each actual parse survivor and body, shortest digit suffix whose DFA transition map sends all four states to boundary B; no fitted short-tail cutoff.',
    'decision': 'Retrospective family-specific diagnostic, not a cipher probability, independent validation set, language test or exclusion. Any runtime/rejection cap is UNKNOWN; no inferential summary for a partial null sample.',
    'limitations': 'Null preserves lengths, exact per-body label counts, canonical digits and no adjacent equal labels. It does not preserve cross-body motifs, endpoints or longer serial dependence. The first eight have been extensively reused; markers and ninth omitted.'
}
CONTROL_MENU = {'enumerate_word_lengths': list(range(5)), 'alphabet': list(range(5)),
                'all_escapes': 25, 'all_dfa_starts': 4, 'suffix_random_cases': 120,
                'seed': 2026100541, 'conditional_permutation_body': [0, 0, 1, 2]}


def save(path, value):
    with path.open('x', encoding='utf-8', newline='\n') as f:
        json.dump(value, f, indent=2)
        f.write('\n')


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digits(label):
    return (label // 25, (label // 5) % 5, label % 5)


def step(state, digit, a, b):
    # B=0, A=1 (pending first digit a), O=2 (other first), E=3 (escape third).
    if state == 0:
        return 1 if digit == a else 2
    if state == 1:
        return 3 if digit == b else 0
    return 0


def stream_for(body, reverse):
    stream = [d for label in body for d in digits(label)]
    return stream[::-1] if reverse else stream


def literal_parse(stream, escape):
    """Independent codeword reader; None means incomplete framing."""
    at = 0
    leaves = []
    while at < len(stream):
        if at + 1 >= len(stream):
            return None
        pair = tuple(stream[at:at + 2])
        at += 2
        if pair == escape:
            if at == len(stream):
                return None
            leaves.append(('E', stream[at]))
            at += 1
        else:
            leaves.append(('P', *pair))
    return leaves


def literal_end_state(stream, escape, initial):
    a, b = escape
    prefixes = ([], [a], [(a + 1) % 5], [a, b])
    word = prefixes[initial] + list(stream)
    at = 0
    while at < len(word):
        if at + 1 == len(word):
            return 1 if word[at] == a else 2
        pair = tuple(word[at:at + 2])
        at += 2
        if pair == escape:
            if at == len(word):
                return 3
            at += 1
    return 0


def make_tables():
    tables = []
    for a, b in itertools.product(range(5), repeat=2):
        for reverse in (False, True):
            transitions = []
            for label in range(125):
                ds = digits(label)[::-1] if reverse else digits(label)
                outcomes = []
                for initial in range(4):
                    state = initial
                    for d in ds:
                        state = step(state, d, a, b)
                    outcomes.append(state)
                transitions.append(outcomes)
            tables.append(((a, b), reverse, transitions))
    return tables


def evaluate(bodies, tables, details=False):
    survivors = []
    full_coverage = 0
    for escape, reverse, transitions in tables:
        for body in bodies:
            state = 0
            for label in (reversed(body) if reverse else body):
                state = transitions[label][state]
            if state:
                break
        else:
            parsed = [literal_parse(stream_for(body, reverse), escape) for body in bodies]
            if any(x is None for x in parsed):
                raise ValueError('DFA and literal parser disagree')
            coverage = len({x for body in parsed for x in body})
            full_coverage += coverage == 29
            row = {'escape': list(escape), 'reverse': reverse, 'pooled_leaves': coverage}
            if details:
                row['token_lengths'] = [len(x) for x in parsed]
            survivors.append(row)
    return {'parse_count': len(survivors), 'full_coverage_count': full_coverage,
            **({'survivors': survivors} if details else {})}


def shortest_boundary_suffix(stream, escape):
    a, b = escape
    composed = list(range(4))
    for length, digit in enumerate(reversed(stream), 1):
        composed = [composed[step(s, digit, a, b)] for s in range(4)]
        if composed == [0, 0, 0, 0]:
            return length
    return None


def no_adjacent_equal(body):
    return all(a != b for a, b in zip(body, body[1:]))


def conditional_shuffle(body, rng):
    for draws in range(1, SETTINGS['max_draws_per_body'] + 1):
        candidate = list(body)
        rng.shuffle(candidate)
        if no_adjacent_equal(candidate):
            if Counter(candidate) != Counter(body):
                raise ValueError('shuffle changed composition')
            return candidate, draws
    return None, SETTINGS['max_draws_per_body']


def controls(out, source_sha):
    tables = make_tables()
    checks = 0
    for length in CONTROL_MENU['enumerate_word_lengths']:
        for word in itertools.product(range(5), repeat=length):
            for a, b in itertools.product(range(5), repeat=2):
                for initial in range(4):
                    state = initial
                    for d in word:
                        state = step(state, d, a, b)
                    if state != literal_end_state(word, (a, b), initial):
                        raise ValueError('literal DFA control mismatch')
                    checks += 1
    block_checks = 0
    for escape, reverse, transitions in tables:
        for label in range(125):
            ds = list(digits(label)[::-1] if reverse else digits(label))
            for initial in range(4):
                if transitions[label][initial] != literal_end_state(ds, escape, initial):
                    raise ValueError('block direction mismatch')
                block_checks += 1
    rng = random.Random(CONTROL_MENU['seed'])
    suffix_checks = 0
    for _ in range(CONTROL_MENU['suffix_random_cases']):
        word = [rng.randrange(5) for _ in range(rng.randrange(1, 40))]
        escape = (rng.randrange(5), rng.randrange(5))
        expected = next((n for n in range(1, len(word) + 1)
                         if all(literal_end_state(word[-n:], escape, s) == 0
                                for s in range(4))), None)
        if shortest_boundary_suffix(word, escape) != expected:
            raise ValueError('suffix minimality mismatch')
        if expected:
            for prefix_length in (0, 1, 9):
                prefix = [rng.randrange(5) for _ in range(prefix_length)]
                if literal_parse(prefix + word[-expected:], escape) is None:
                    raise ValueError('sync suffix failed arbitrary prefix')
        suffix_checks += 1
    tiny = [0, 0, 1, 2]
    permutations = sorted(set(itertools.permutations(tiny)))
    admissible = [p for p in permutations if no_adjacent_equal(p)]
    menu_checks = 0
    for perm in admissible:
        bodies = [list(perm), [3, 4, 3]]
        actual = evaluate(bodies, tables)
        complete, full = 0, 0
        for escape, reverse, _ in tables:
            parsed = [literal_parse(stream_for(body, reverse), escape) for body in bodies]
            if all(p is not None for p in parsed):
                complete += 1
                full += len({leaf for p in parsed for leaf in p}) == 29
        if (actual['parse_count'], actual['full_coverage_count']) != (complete, full):
            raise ValueError('full-menu statistic mismatch')
        menu_checks += 1
    for _ in range(100):
        sample, _ = conditional_shuffle(tiny, rng)
        if sample is None or tuple(sample) not in admissible:
            raise ValueError('conditional permutation control')
    result = {'status': 'PASS', 'source_sha256': source_sha,
              'dfa_literal_checks': checks, 'block_literal_checks': block_checks,
              'suffix_minimality_checks': suffix_checks, 'menu_checks': menu_checks,
              'conditional_shuffle_checks': 100,
              'uniformity_argument': 'Uniform labeled-index permutations assign equal multiplicity to every distinct multiset order. Rejection on a per-body event therefore gives the uniform admissible order; independent per-body rejection gives the product conditional null.',
              'scope': 'Synthetic only; no actual input opened.'}
    save(out / 'result.json', result)
    save(out / 'COMPLETION.json', {'status': 'PASS', 'source_sha256': source_sha,
                                   'result_sha256': sha((out / 'result.json').read_bytes())})
    print(json.dumps(result))


def tail_summary(values, observed):
    n = len(values)
    exceed = sum(x >= observed for x in values)
    proportion = exceed / n
    z = 1.959963984540054
    denominator = 1 + z * z / n
    center = (proportion + z * z / (2 * n)) / denominator
    radius = z * math.sqrt(proportion * (1 - proportion) / n + z * z / (4 * n * n)) / denominator
    return {'observed': observed, 'null_histogram': dict(sorted(Counter(values).items())),
            'at_least_observed': exceed, 'replicates': n,
            'plus_one_upper_tail_fraction': (exceed + 1) / (n + 1),
            'wilson_95_interval_for_null_exceedance_probability': [center - radius, center + radius]}


def actual(out, marker):
    began = time.monotonic()
    blob = (ROOT / 'scratch/luna_first_eight_input_v1.json').read_bytes()
    if sha(blob) != marker['input_expected_sha256']:
        raise ValueError('input digest mismatch')
    rows = json.loads(blob)['body_rows']
    bodies = [body for _, body in rows]
    if len(rows) != 8 or sum(map(len, bodies)) != 914:
        raise ValueError('input shape mismatch')
    if any(type(c) is not int or not 0 <= c <= 82 for body in bodies for c in body):
        raise ValueError('input alphabet mismatch')
    if not all(no_adjacent_equal(body) for body in bodies):
        raise ValueError('declared conditioning event absent in actual input')
    tables = make_tables()
    observed = evaluate(bodies, tables, details=True)
    for setting in observed['survivors']:
        setting['boundary_suffixes'] = []
        for name, body in rows:
            stream = stream_for(body, setting['reverse'])
            size = shortest_boundary_suffix(stream, tuple(setting['escape']))
            setting['boundary_suffixes'].append({'body': name, 'stream_digits': len(stream),
                'shortest_digits': size, 'covering_original_trigrams': math.ceil(size / 3) if size else None,
                'location_in_original': 'prefix' if setting['reverse'] else 'suffix'})
    save(out / 'observed.json', observed)
    rng = random.Random(SETTINGS['seed'])
    records = []
    status = 'COMPLETE'
    failure = None
    for index in range(SETTINGS['replicates']):
        if time.monotonic() - began >= SETTINGS['soft_wall_seconds']:
            status = 'UNKNOWN_TIME_CAP'
            break
        shuffled, attempts = [], []
        for body_index, body in enumerate(bodies):
            sample, draws = conditional_shuffle(body, rng)
            attempts.append(draws)
            if sample is None:
                status = 'UNKNOWN_REJECTION_CAP'
                failure = {'replicate': index, 'body_index': body_index, 'draws': draws}
                break
            shuffled.append(sample)
        if status != 'COMPLETE':
            break
        score = evaluate(shuffled, tables)
        records.append({'index': index, **score, 'draws_per_body': attempts})
    save(out / 'null_records.json', records)
    result = {'status': status, 'input_sha256': sha(blob), 'completed_replicates': len(records),
              'rejection_failure': failure, 'elapsed_seconds': time.monotonic() - began,
              'observed_parse_count': observed['parse_count'],
              'observed_full_coverage_count': observed['full_coverage_count'],
              'inference': None, 'scope': SETTINGS['limitations']}
    if status == 'COMPLETE':
        result['inference'] = {field: tail_summary([r[field] for r in records], observed[field])
                               for field in ('parse_count', 'full_coverage_count')}
    save(out / 'result.json', result)
    save(out / 'COMPLETION.json', {'status': status, 'source_sha256': marker['source_sha256'],
        'result_sha256': sha((out / 'result.json').read_bytes()),
        'observed_sha256': sha((out / 'observed.json').read_bytes()),
        'null_records_sha256': sha((out / 'null_records.json').read_bytes()),
        'goal': 'ACTIVE_UNSOLVED'})
    print(json.dumps(result))


def main():
    if sys.flags.optimize:
        raise ValueError('optimized Python mode forbidden')
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode', choices=('controls', 'actual'), required=True)
    parser.add_argument('--output', required=True)
    parser.add_argument('--controls', default='results/prefix_grammar_diagnostic_controls_v1')
    args = parser.parse_args()
    out = (ROOT / args.output).resolve()
    out.relative_to(ROOT)
    source_sha = sha(Path(__file__).read_bytes())
    marker = {'mode': args.mode, 'source_sha256': source_sha, 'settings': SETTINGS,
              'control_menu': CONTROL_MENU}
    if args.mode == 'actual':
        gate = ROOT / args.controls / 'COMPLETION.json'
        receipt = json.loads(gate.read_text(encoding='utf-8-sig'))
        control_result = gate.parent / 'result.json'
        if receipt['status'] != 'PASS' or receipt['source_sha256'] != source_sha or receipt['result_sha256'] != sha(control_result.read_bytes()):
            raise ValueError('control gate mismatch')
        brief = (ROOT / 'scratch/luna_breadth_brief_v3.md').read_text(encoding='utf-8-sig')
        marker['input_expected_sha256'] = re.search(r'^SHA256: ([0-9a-f]{64})$', brief, re.M).group(1)
        marker['control_receipt_sha256'] = sha(gate.read_bytes())
    out.mkdir(parents=True, exist_ok=False)
    save(out / 'STARTED.json', marker)
    if args.mode == 'controls':
        controls(out, source_sha)
    else:
        actual(out, marker)


if __name__ == '__main__':
    main()
