"""Freeze the repaired menu, run synthetic controls, and score the Eyes once."""

from collections import Counter
import csv
from hashlib import sha256
import json
import os
from random import Random
import sys

os.environ.update(dict.fromkeys(('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS',
                                 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS'), '1'))

import numpy as np

from fs1833_frame import (FIRST, LENGTHS, N, NAMES, OUT, ROOT, begin, checkpoint,
                          digest, git, load_frames, pin, read, tick)
from fs1833_menu import (BARS, CANDIDATES, TARGETS, bindings, bound, evaluate, inventory,
                         menu_record, predict, predict_candidates, target_rows)
from fs1833_practice import FRAME, NOADJ, OLD, SEED_RULE, practice_factory, seed
from fs1833_verify import ASSIGNMENT_COUNT, brute_ranks, ranks, scalar, scalar_matches

NULL_CASES = 200
NULL_MAX = 1
SCRIPTS = ('fs1833_frame.py', 'fs1833_menu.py', 'fs1833_practice.py', 'fs1833_run.py', 'fs1833_verify.py')
SEED_PARTS = ('source', 'bank', 'key', *TARGETS)


def positive_indices():
    sampling = Random(seed('positive-formulas'))
    operations = sampling.sample(('sum', 'weighted0', 'weighted1'), 3)
    indices = []
    for target, op in zip(('first', 'last', 'first'), operations, strict=True):
        candidates = [i for i, b in enumerate(bindings()) if b.formula.plain and b.formula.target == target
                      and b.formula.op == op and b.formula.kind == 'packed' and b.formula.modulus == N]
        indices.append(sampling.choice(candidates))
    return indices


def seed_manifest():
    labels = [f'null/{i}/{part}' for i in range(NULL_CASES) for part in SEED_PARTS]
    fresh = [seed(label) for label in labels]
    legacy = [seed(label, legacy=True) for label in labels]
    assert len(set(fresh)) == len(fresh) and not set(fresh).intersection(legacy)
    return dict(count=len(fresh), sha256_be_uint64=digest(b''.join(s.to_bytes(8, 'big') for s in fresh)),
                order='null/0 through null/199, parts source, bank, key, first, last; no legacy collisions')


def freeze():
    tick('STAGE1')
    stage0 = read('STAGE0')
    assert stage0['status'] == 'PASS'
    old_protocol = json.loads((OLD / 'PROTOCOL.json').read_text())
    archive = json.loads((ROOT / NOADJ).read_text())
    books = archive['books']
    assert books == old_protocol['controls']['null_books']
    assert not {book['id'] for book in books.values()} & set(archive['excluded_book_ids'])
    support = [spec['path'] for spec in old_protocol['dependencies'] if spec['path'].startswith('scripts/')]
    old_receipts = ('STAGE0', 'STAGE1', 'STAGE2', 'CLOSEOUT', 'PROTOCOL')
    dependencies = [
        *support, FRAME, NOADJ, *(f'scripts/{name}' for name in SCRIPTS),
        *(OLD / f'{name}.json' for name in old_receipts),
        *(OUT / f'{name}.json' for name in ('START', 'STAGE0', 'STAGE0_START', 'STAGE1_START')),
        old_protocol['historical_skip']['source']['path'],
    ]
    # Validate against the original catalog; every old identity view appears
    # once before the vector merge, with the same plain-tier eligibility.
    from fs1831_menu import menu as legacy_menu

    all_old = ((f.metadata(), f.plain) for f in legacy_menu())
    identity = [dict(**m, plain=plain) for m, plain in all_old if m['map'] == '01234'
                and (m['input'] == 'digit' or m['order'] == '012') and m['output'] == 'raw']
    record = menu_record(seed('alias-bank'))
    assert [dict(**f.metadata(), plain=f.plain) for f in CANDIDATES] == identity == record['raw_definitions']
    with (OUT / 'MENU.json').open('x') as stream:
        json.dump(record, stream, separators=(',', ':'), allow_nan=False)
        stream.write('\n')
    tick('STAGE1')
    dependencies.append(OUT / 'MENU.json')
    pins = [pin(path) for path in sorted(set(map(str, dependencies)))]
    checkpoint(
        'PROTOCOL', status='FROZEN', python=sys.version.split()[0], numpy=np.__version__, workers=1,
        dependencies=pins, input=stage0['source'], menu=inventory(),
        labels='Corpus direction map and base-5 digit order only. Match the whole raw glyph in 0..82.',
        framing=old_protocol['framing'], thresholds=BARS,
        aliases=dict(seed_rule=SEED_RULE, bank=pin(OUT / 'MENU.json'),
                     comparison_count='M counts output vectors globally, one calculation per vector. '
                     'Vectors used at both endpoints incur separate comparisons for the expected false bound.'),
        historical_skip=old_protocol['historical_skip'], analytic=old_protocol['analytic'],
        controls=dict(seed_rule=SEED_RULE, fresh_seed_commitment=seed_manifest(),
                      alias_seed=seed('alias-bank'), positive_rule=old_protocol['controls']['positive_population'],
                      positive_pass=old_protocol['controls']['positive_pass'],
                      positive_ids=[bindings()[i].name for i in positive_indices()],
                      fresh_null_cases=NULL_CASES, null_max_joint_hits=NULL_MAX,
                      legacy_null_cases=NULL_CASES, legacy_null_gates=False,
                      null_design=old_protocol['controls']['null_design'], null_books=books,
                      book_audit='Four step 1775 held-out public books. Raw and normalized hashes checked; '
                      'independent endpoint labels have no planted checksum.'),
        permutation=old_protocol['permutation'],
    )


def frozen(commit):
    protocol_path = str((OUT / 'PROTOCOL.json').relative_to(ROOT))
    git('merge-base', '--is-ancestor', commit, 'origin/main')
    assert git('rev-parse', f'{commit}:{protocol_path}') == git('hash-object', protocol_path)
    protocol = read('PROTOCOL')
    for spec in protocol['dependencies']:
        assert pin(spec['path']) == spec, spec['path']
    assert protocol['menu'] == json.loads(json.dumps(inventory()))
    assert protocol['controls']['positive_ids'] == [bindings()[i].name for i in positive_indices()]
    assert protocol['controls']['fresh_seed_commitment'] == seed_manifest()
    return protocol


def summarize(scores):
    return {target: {tier: int(values[target_rows(target)].max()) for tier, values in scores.items()}
            for target in TARGETS}


def exact_hits(scores):
    return {tier: [bindings()[i].name for i in np.flatnonzero(scores[tier] >= bar)]
            for tier, bar in BARS.items()}


def positive_controls():
    controls = []
    for number, index in enumerate(positive_indices()):
        b = bindings()[index]
        f = b.formula
        rng = Random(seed(f'positive/{number}/body'))
        bodies = [rng.choices(range(N), k=length) for length in LENGTHS]
        labels = scalar(f, bodies)
        first = Random(seed(f'positive/{number}/first')).sample(range(N), len(NAMES))
        if f.target == 'first':
            first = labels
        else:
            for body, label in zip(bodies, labels, strict=True):
                body[-1] = label
        scores, shifts = evaluate(predict(bodies), first, [body[-1] for body in bodies])
        passed = all(ids == [b.name] for ids in exact_hits(scores).values()) and np.all(shifts[index] == 0)
        controls.append(dict(formula=b.name, definition=f.metadata(),
                             scores={tier: int(values[index]) for tier, values in scores.items()},
                             planted_labels=labels, hits=exact_hits(scores), passed=bool(passed)))
    return controls


def null_controls(factory, legacy=False):
    distributions = {target: {tier: Counter() for tier in BARS} for target in TARGETS}
    cases_with_hits, old_hit_cases = [], []
    old_hits = {case['case']: case for case in read('STAGE0')['old_false_hits']} if legacy else {}
    doubles, allocation = Counter(), Counter()
    stream = sha256()
    for i in range(NULL_CASES):
        tick('STAGE1')
        draw = factory(i, legacy=legacy)
        cell = f'{draw.law}/{draw.language}'
        doubles[cell] += draw.doubles
        allocation[cell] += 1
        scores, _ = evaluate(predict(draw.bodies), draw.first, draw.last)
        maxima = summarize(scores)
        for target, tiers in maxima.items():
            for tier, count in tiers.items():
                distributions[target][tier][count] += 1
        hits = exact_hits(scores)
        if any(hits.values()):
            cases_with_hits.append(dict(case=i, law=draw.law, book=draw.book, hits=hits))
        if i in old_hits:
            assert digest(draw.packet()) == old_hits[i]['packet_sha256']
            old_hit_cases.append(dict(case=i, hits=hits, maxima=maxima))
        stream.update(draw.packet())
    assert set(allocation.values()) == {50} and len(allocation) == 4
    return dict(cases=NULL_CASES, sets_with_hits=len(cases_with_hits), allocation=allocation,
                hits=cases_with_hits, per_target_max_histograms=distributions, body_doubles=doubles,
                legacy_hit_cases_repaired=old_hit_cases, ciphertext_and_frames_sha256=stream.hexdigest(),
                known_key_replay_characters=NULL_CASES * sum(LENGTHS))


def self_checks():
    rng = Random(seed('self-check'))
    bodies = [rng.choices(range(N), k=n) for n in LENGTHS]
    direct = predict_candidates(bodies, CANDIDATES)
    merged = predict(bodies)
    for b in bindings():
        assert direct[b.candidate].tolist() == scalar(b.formula, bodies) == merged[b.predictor].tolist()
    checks = [(tuple(range(9)), tuple(range(9)), N, 3),
              ((3, 4, 5, 10, 20, 30, 110, 120, 124), (2, 3, 4, 7, 19, 20, 20, 33, 42), 125, 3),
              (tuple(range(9)), (0, 1, 2, 40, 50, 90, 91, 92, 120), N, 2)]
    for values, targets, modulus, k in checks:
        for tier in BARS:
            assert ranks(values, targets, modulus, k, tier) == brute_ranks(values, targets, modulus, k, tier)
    return dict(scalar_formula_replays=len(bindings()), full_permutation_replays=len(checks) * len(BARS))


def controls(commit):
    tick('STAGE1')
    protocol = frozen(commit)
    checkpoint('CONTROLS_START', status='RUNNING', freeze_commit=commit, origin_main=git('rev-parse', 'origin/main'))
    checked = self_checks()
    factory = practice_factory(protocol['controls']['null_books'])
    positives = positive_controls()
    fresh = null_controls(factory)
    legacy = null_controls(factory, legacy=True)
    old = json.loads((OLD / 'STAGE1.json').read_text())['null']
    assert legacy['ciphertext_and_frames_sha256'] == old['ciphertext_and_frames_sha256']
    assert legacy['body_doubles'] == old['body_doubles']
    assert len(legacy['legacy_hit_cases_repaired']) == old['sets_with_hits']
    tick('STAGE1')
    passed = all(case['passed'] for case in positives) and fresh['sets_with_hits'] <= NULL_MAX
    checkpoint('STAGE1', status='PASS' if passed else 'FAIL', freeze_commit=commit,
               positive=positives, fresh=fresh, max_fresh_joint_hits=NULL_MAX, legacy=legacy,
               legacy_all_packets_hash_agrees=True, implementation_checks=checked)
    if not passed:
        checkpoint('STAGE2', status='SKIPPED_CONTROL_FAILURE', eye_menu_runs=0, eye_formula_scores=0,
                   permutation_ranks_computed=False, frame_checksum_line='CLOSED')
        checkpoint('STAGE3', status='SKIPPED_NO_EYE_HIT')


def grade_row(index, tier, k, predicted, shifts, actual):
    b = bindings()[index]
    f = b.formula
    values = tuple(map(int, predicted[b.predictor]))
    frames = tuple(actual[f.target])
    gt, ge = ranks(values, frames, f.modulus, k, tier)
    assert 0 <= gt < ge <= ASSIGNMENT_COUNT
    offsets = [None]
    if tier == 'shared':
        counts = Counter(int(x) for x in shifts[index] if x >= 0)
        offsets = [offset for offset, count in sorted(counts.items()) if count == k]
    matches = {str(offset) if offset is not None else 'literal': scalar_matches(f, values, frames, offset)
               for offset in offsets}
    assert all(len(matched) == k for matched in matches.values())
    return dict(formula=b.name, **f.metadata(), tier=tier, k=k, matches=matches,
                chance_bound=bound(k, tier, f.modulus), rank_start=gt + 1, rank_end=ge,
                permutation_tail=ge / ASSIGNMENT_COUNT)


def eye(commit):
    tick()
    protocol = frozen(commit)
    controls = read('STAGE1')
    assert controls['status'] == 'PASS' and controls['freeze_commit'] == commit
    begin('STAGE2')  # Exclusive checkpoint prevents a second Eye pass.
    bodies, last, source_hash = load_frames()
    assert source_hash == protocol['input']['sha256']
    stage0 = read('STAGE0')
    assert list(last) == stage0['last'] and [digest(bytes(line)) for line in bodies] == stage0['body_sha256']
    actual = dict(first=FIRST, last=last)
    predicted = predict(bodies)
    scores, shifts = evaluate(predicted, FIRST, last)
    results, best, histograms, tables = [], {}, {}, []
    for target in TARGETS:
        best[target], histograms[target] = {}, {}
        eligible = target_rows(target)
        for tier, bar in BARS.items():
            counts = scores[tier][eligible]
            histogram = Counter(int(k) for k in counts if k >= 0)
            histograms[target][tier] = histogram
            highest = max(histogram)
            qualifying = eligible[counts >= 3] if highest >= 3 else eligible[counts == highest][:1]
            rows = []
            for index in qualifying:
                tick('STAGE2')
                rows.append(grade_row(index, tier, int(scores[tier][index]), predicted, shifts, actual))
            best[target][tier] = min(rows, key=lambda row: (-row['k'], row['rank_end'],
                                                           row['chance_bound'], row['formula']))
            if highest >= 3:
                dest = OUT / f'{target}_{tier}_at_least_3.csv'
                with dest.open('x', newline='') as stream:
                    writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
                    writer.writeheader()
                    for row in rows:
                        writer.writerow({**row, 'matches': json.dumps(row['matches'], separators=(',', ':'))})
                tables.append(dict(**pin(dest), formula_rows=len(rows)))
            results.extend(row for row in rows if row['k'] >= bar)
    tick('STAGE2')
    checkpoint('STAGE2', status='HIT' if results else 'NOTHING', freeze_commit=commit, eye_menu_runs=1,
               csv_reads_this_stage=1, source_sha256=source_hash, permutation_assignments_per_predictor=ASSIGNMENT_COUNT,
               menu=protocol['menu'], best=best, hit_count=len(results), hits=results,
               score_histograms=histograms, qualifying_formula_tables=tables)
    if not results:
        checkpoint('STAGE3', status='SKIPPED_NO_HIT')


def replay_hit(commit):
    tick()
    frozen(commit)
    evidence = read('STAGE2')
    assert evidence['status'] == 'HIT' and evidence['freeze_commit'] == commit
    begin('STAGE3')
    bodies, last, source_hash = load_frames()
    assert source_hash == evidence['source_sha256']
    actual = dict(first=FIRST, last=last)
    by_name = {b.name: b.formula for b in bindings()}
    replays = []
    for row in evidence['hits']:
        f = by_name[row['formula']]
        values = scalar(f, bodies)
        offsets = [None] if row['tier'] == 'plain' else range(f.modulus)
        matches = {str(offset) if offset is not None else 'literal': scalar_matches(f, values, actual[f.target], offset)
                   for offset in offsets}
        highest = max(map(len, matches.values()))
        assert highest == row['k'] and {k: v for k, v in matches.items() if len(v) == highest} == row['matches']
        assert brute_ranks(values, actual[f.target], f.modulus, highest, row['tier']) == (row['rank_start'] - 1, row['rank_end'])
        replays.append(dict(formula=row['formula'], tier=row['tier'], predictions=values, matches=row['matches']))
        tick('STAGE3')
    checkpoint('STAGE3', status='PASS', freeze_commit=commit, replayed=replays)


if __name__ == '__main__':
    commands = dict(freeze=freeze, controls=controls, eye=eye, replay_hit=replay_hit)
    commands[sys.argv[1]](*sys.argv[2:])
