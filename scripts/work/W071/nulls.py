"""Matched label and suffix nulls for the W071 two-class feasibility screen."""

import argparse
from collections import Counter
from fractions import Fraction
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random
import time

from screen import RESULT, build_constraints, load_bodies, solve, trie
from verify import check_certificate

OUTPUT = Path(RESULT).with_name('nulls.json')
TRIALS = 399
AUDIT_INDICES = {0, 99, 199, 299, 398}
ARMS = {'label': 710101, 'suffix': 710501}


def lcp(left, right):
    return next((i for i, (a, b) in enumerate(zip(left, right)) if a != b), min(len(left), len(right)))


def no_double(word):
    return all(a != b for a, b in zip(word, word[1:]))


def lcp_profile(bodies):
    return [lcp(left, right) for left, right in combinations(bodies, 2)]


def draw(arm, seed, original, cuts):
    rng = random.Random(seed)
    if arm == 'label':
        names = list(range(83))
        rng.shuffle(names)
        return [[names[c] for c in word] for word in original], []
    packet = []
    attempts = []
    for word, cut in zip(original, cuts):
        pre, suffix = word[:cut], word[cut:]
        for attempt in range(1, 4097):
            rng.shuffle(suffix)
            if no_double(pre[-1:] + suffix):
                break
        else:
            return None, [*attempts, 4096]
        packet.append(pre + suffix)
        attempts.append(attempt)
    return packet, attempts


def run_packet(bodies, nodes, deadline, audit):
    min_lo, min_hi = None, None
    statuses = Counter()
    audited = Counter()
    for bias in range(101):
        if time.monotonic() >= deadline:
            statuses['UNKNOWN'] += 101 - bias
            break
        residues, conflicts, implications, split = build_constraints(nodes, bias, 101)
        outcome = solve(len(nodes), conflicts, implications, deadline)
        status = outcome['status']
        statuses[status] += 1
        if status == 'SAT':
            lo = len(set(residues)) + split
            hi = len(set(zip(residues, outcome['bits'])))
            min_lo = lo if min_lo is None else min(min_lo, lo)
            min_hi = hi if min_hi is None else min(min_hi, hi)
        if audit and status != 'UNKNOWN':
            check_certificate(bodies, bias, 101, outcome)
            audited[status] += 1
    assert sum(statuses.values()) == 101
    return {'statuses': dict(statuses), 'min_bounds': [min_lo, min_hi], 'audited': dict(audited)}


def summarize(rows, eye_sat, eye_min):
    scores = {}
    for arm, packets in rows.items():
        sat_tail = min_tail = exact_min = 0
        for row in packets:
            statuses = row.get('statuses', {})
            uncertain = not statuses or statuses.get('UNKNOWN', 0) > 0
            sat_tail += not statuses or statuses.get('SAT', 0) + statuses.get('UNKNOWN', 0) >= eye_sat
            lo, hi = row.get('min_bounds', (None, None))
            min_tail += uncertain or (lo is not None and lo <= eye_min)
            exact_min += not uncertain and lo == hi
        scores[arm] = {'sat_tail': sat_tail, 'min_tail': min_tail, 'exact_min_packets': exact_min,
                       'adjusted_p_sat': min(1.0, 4 * (1 + sat_tail) / (TRIALS + 1)),
                       'adjusted_p_min': min(1.0, 4 * (1 + min_tail) / (TRIALS + 1))}
    return scores


def audit_margins():
    started = time.monotonic()
    saved = json.loads(OUTPUT.read_text())
    eye = load_bodies()
    cuts = saved['cut_lengths']
    true_lcp = lcp_profile(eye)
    checked = {}
    for arm, base in ARMS.items():
        rows = saved['rows'][arm]
        assert len(rows) == TRIALS
        sat, states = [], []
        selected = {}
        p_sat = p_min = 0
        tight = 0
        for i, row in enumerate(rows):
            assert row['seed'] == base + i
            counts = row.get('statuses', {})
            n_sat, n_unknown = counts.get('SAT', 0), counts.get('UNKNOWN', 0)
            lo, hi = row.get('min_bounds', [None, None])
            p_sat += n_sat + n_unknown >= saved['eye_sat'] or not counts
            p_min += not counts or n_unknown > 0 or (lo is not None and lo <= saved['eye_min'])
            tight += bool(counts) and n_unknown == 0 and lo == hi
            if 'body_sha256' not in row:
                continue
            words, attempts = draw(arm, row['seed'], eye, cuts)
            assert words is not None and all(map(no_double, words))
            assert lcp_profile(words) == true_lcp and attempts == row['attempts']
            if arm == 'suffix':
                assert all(sorted(word) == sorted(orig) for word, orig in zip(words, eye))
            assert hashlib.sha256(json.dumps(words, separators=(',', ':')).encode()).hexdigest() == row['body_sha256']
            if len(sat) < 5 and n_sat >= saved['eye_sat']:
                sat.append(i)
                selected[i] = words
            if len(states) < 5 and hi is not None and hi <= saved['eye_min']:
                states.append(i)
                selected[i] = words
        assert [p_sat, p_min, tight] == [saved['scores'][arm][k] for k in ('sat_tail', 'min_tail', 'exact_min_packets')]
        checked[arm] = {'favorable_sat': sat, 'favorable_min_states': states, 'complete_replay': {}}
        for i, words in sorted(selected.items()):
            replay = run_packet(words, trie(words), float('inf'), audit=True)
            assert replay['statuses'] == rows[i]['statuses']
            assert replay['min_bounds'] == rows[i]['min_bounds']
            checked[arm]['complete_replay'][i] = replay['audited']
        assert float(min(1, Fraction(4 * (1 + p_sat), TRIALS + 1))) == saved['scores'][arm]['adjusted_p_sat']
        assert float(min(1, Fraction(4 * (1 + p_min), TRIALS + 1))) == saved['scores'][arm]['adjusted_p_min']
    with OUTPUT.with_name('null_audit.json').open('x') as out:
        out.write(json.dumps({'seconds': time.monotonic() - started, 'checks': checked}, separators=(',', ':')) + '\n')
    print(checked, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--audit', action='store_true', help='replay the null seeds and decisive tail members')
    if parser.parse_args().audit:
        audit_margins()
        return
    primary = json.loads(RESULT.read_text())
    eye = load_bodies()
    original_nodes = trie(eye)
    original_tree_sum = sum(node['incoming'] for node in original_nodes[1:])
    original_lcps = lcp_profile(eye)
    cuts = [min(len(word), 1 + max(lcp(word, other) for j, other in enumerate(eye) if j != i))
            for i, word in enumerate(eye)]
    compatible = [row for row in primary['biases'] if row['status'] == 'SAT']
    eye_sat = len(compatible)
    eye_min = min(row['states'] for row in compatible)
    assert eye_min == min(row['occupied_residues'] + row['split_residues'] for row in compatible)
    started = time.monotonic()
    deadline = started + 2100
    rows = {arm: [] for arm in ARMS}
    for i in range(TRIALS):
        for arm, base in ARMS.items():
            seed = base + i
            if time.monotonic() >= deadline:
                rows[arm].append({'seed': seed, 'unknown': 'total_cap'})
                continue
            bodies, attempts = draw(arm, seed, eye, cuts)
            if bodies is None:
                rows[arm].append({'seed': seed, 'unknown': 'suffix_rejection_cap', 'attempts': attempts})
                continue
            assert list(map(len, bodies)) == list(map(len, eye))
            assert all(map(no_double, bodies))
            assert lcp_profile(bodies) == original_lcps
            nodes = trie(bodies)
            assert len(nodes) == len(original_nodes)
            if arm == 'suffix':
                for word, original, cut in zip(bodies, eye, cuts):
                    assert word[:cut] == original[:cut] and Counter(word) == Counter(original)
                assert sum(node['incoming'] for node in nodes[1:]) == original_tree_sum
            result = run_packet(bodies, nodes, deadline, i in AUDIT_INDICES)
            digest = hashlib.sha256(json.dumps(bodies, separators=(',', ':')).encode()).hexdigest()
            rows[arm].append(dict(result, seed=seed, body_sha256=digest, attempts=attempts))
        if (i + 1) % 50 == 0:
            print(f'Completed {i + 1} of {TRIALS} label/suffix pairs in {time.monotonic() - started:.1f}s', flush=True)
    scores = summarize(rows, eye_sat, eye_min)
    result = {'eye_sat': eye_sat, 'eye_min': eye_min, 'cut_lengths': cuts, 'audit_indices': sorted(AUDIT_INDICES),
              'seconds': time.monotonic() - started, 'scores': scores, 'rows': rows}
    with OUTPUT.open('x') as out:
        out.write(json.dumps(result, separators=(',', ':')) + '\n')
    print(json.dumps(scores), flush=True)


if __name__ == '__main__':
    main()
