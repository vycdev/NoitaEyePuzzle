"""Freeze, check on practice decks, and run the one Noita frame checksum pass."""

from collections import Counter
import csv
from hashlib import sha256
import json
import os
from pathlib import Path
from random import Random
import sys
from urllib.request import urlopen

os.environ.update({key: '1' for key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS',
                                        'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS')})

import numpy as np

from fs1831_frame import (FIRST, LENGTHS, N, NAMES, OUT, ROOT, WORK, begin, checkpoint,
                          digest, git, load_frames, pin, read, tick)
from fs1831_menu import (BARS, MAPS, ORDERS, TARGETS, bound, coordinates, evaluate, inventory,
                         menu, predict, target_rows)
from fs1831_verify import ASSIGNMENT_COUNT, brute_ranks, ranks, scalar, scalar_matches

NOADJ = 'results/noadj_1775_20261125/PROTOCOL.json'
FRAME = 'results/commtrim_1761_20261125/PROTOCOL.json'
NULL_CASES = 200
NULL_MAX = 1
POS_TARGETS = ('first', 'last', 'first')
POS_OPS = ('sum', 'weighted0', 'weighted1')
SCRIPTS = ('fs1831_frame.py', 'fs1831_menu.py', 'fs1831_run.py', 'fs1831_verify.py')


def seed(label):
    return int.from_bytes(sha256(f'framesum_1831/v1/{label}'.encode()).digest()[:8], 'big')


def formula_id(index):
    return f'F{index + 1:05}'


def positive_indices():
    sampling = Random(seed('positive-formulas'))
    operations = sampling.sample(POS_OPS, len(POS_OPS))
    indices = []
    for target, op in zip(POS_TARGETS, operations, strict=True):
        candidates = [i for i, f in enumerate(menu()) if f.plain and f.target == target and f.op == op
                      and f.kind == 'packed' and f.view == f.output == 0 and f.modulus == N]
        assert len(candidates) >= 1
        indices.append(sampling.choice(candidates))
    return indices


def freeze():
    tick('STAGE1')
    stage0 = read('STAGE0')
    assert stage0['status'] == 'PASS' and stage0['prior_exact_repeat']
    archive = json.loads((ROOT / NOADJ).read_text())
    frozen_support = [spec['path'] for spec in archive['dependencies'] if spec['path'].startswith('scripts/')]
    dependencies = [*frozen_support, FRAME, NOADJ, 'scripts/corpus.py',
                    *(f'scripts/{name}' for name in SCRIPTS),
                    *(str((OUT / f'{name}.json').relative_to(ROOT))
                      for name in ('START', 'STAGE0', 'STAGE0_START', 'STAGE1_START'))]
    counts = inventory()
    checkpoint('PROTOCOL', status='FROZEN', python=sys.version.split()[0], numpy=np.__version__, workers=1,
               dependencies=[pin(path) for path in sorted(set(dependencies))],
               input=dict(path=stage0['trigrams'], sha256=stage0['sha256'], phase='Stage 2 after passing both controls'),
               labels=dict(raw='0..82, base-5 archive order', radix=5, digit_maps=len(MAPS), digit_orders=len(ORDERS),
                           single_digits='Separate streams feed a full glyph prediction. No partial digit match.'),
               framing=dict(order=NAMES, lengths=LENGTHS,
                            first='Target c0. Full predictor c1..cL, optional omit cL.',
                            last='Target cL. Full predictor c1..c(L-1), optional omit c(L-1).'),
               menu=counts, operation_notes=dict(
                   packed='Use all 5! direction bijections and all 3! position orders, including archive identity. '
                          'Compare the packed checksum to the raw target or to the target in the same packed view. '
                          'A target outside the modulus has no match.',
                   quinary_sum='Sum each remapped eye position modulo 5, then pack under the chosen digit order.',
                   alternating='Signs +,-,+,- from the left. Weighted variants use 0- and 1-based positions.',
                   first_differences='Sum signed adjacent differences, telescoping to last minus first.',
                   luhn='Fixed width. Start doubling second from the right, fold 2d in its own radix. '
                        'Base 5 for each single eye or flattened eye triplet, base 10 for raw labels.',
                   counts='Counts are exact integers in the plain tier and shifted modulo 83 in the shared tier.',
                   lookups='Copy the first, second or final glyph of the selected predictor stream.',
                   index='Zero-based published interleave or E1..E5 then W1..W4. Base-5 digit encodings across the maps and orders.',
                   scope_aliases='Identical head/second lookups on the trimmed stream are omitted. '
                                 'Other transformation aliases are charged as listed.'),
               historical_skip=stage0['exact_repeat'], thresholds=BARS,
               analytic=dict(null='Given bodies, nine uniform distinct targets, independent of predictors. '
                                  'For an iid uniform-label comparison the bound is smaller. Neither model sets the conditional permutation rank.',
                             plain='C(9,k)/(83)_k', shared='m*C(9,k)/(83)_k for modulus m',
                             total='Sum expected counts over all eligible rows, including both endpoints.',
                             offsets='All residues modulo 83 or 125 in encoded output coordinates, including zero.'),
               controls=dict(seed_rule='first 64 bits of SHA-256 of framesum_1831/v1/{label}',
                             positive_population='Three different operations sampled from raw sum and two weighted sums mod 83. '
                                                 'Targets are first, last, first; eligible trims are sampled. One independent nine-body set per plant.',
                             positive_ids=[formula_id(i) for i in positive_indices()],
                             positive_pass='Each planted formula matches all nine in both tiers at offset zero. '
                                           'Every other catalog row must stay below the respective bar, over both endpoints.',
                             null_cases=NULL_CASES, null_max_joint_hits=NULL_MAX,
                             null_design='50 per English/Finnish by L1249/W4. Two archived public books per language, alternating. '
                                         'Cases use the raw step 1775 no-adjacent bank generator and the frozen practice source scaffold. '
                                         'No cases discarded. Independent ordered samples without replacement for first and last labels. '
                                         'The first-target body uses the full practice output. Last-target predictors exclude its final output slot.',
                             null_books=archive['books']),
               permutation=dict(assignments=ASSIGNMENT_COUNT, null='Hold all predictors fixed and permute nine target positions.',
                                shared='Re-select the best offset on every assignment.',
                                ranks='Report interval 1 + number strictly greater through the number at least as large.',
                                threshold_to_report=3, best='Highest match count then smallest exact tail, then smallest analytic bound then lowest ID. '
                                                           'For a best below 3, use the lowest ID.'))


def frozen(commit):
    protocol_file = str((OUT / 'PROTOCOL.json').relative_to(ROOT))
    assert git('merge-base', '--is-ancestor', commit, 'origin/main') == ''
    locally = git('hash-object', protocol_file)
    assert git('rev-parse', f'{commit}:{protocol_file}') == locally
    protocol = read('PROTOCOL')
    assert protocol['menu'] == json.loads(json.dumps(inventory()))
    assert [formula_id(i) for i in positive_indices()] == protocol['controls']['positive_ids']
    for spec in protocol['dependencies']:
        assert pin(spec['path']) == spec, spec['path']
    return protocol


def summarize(scores):
    return {target: {tier: int(values[target_rows(target)].max()) for tier, values in scores.items()}
            for target in TARGETS}


def exact_hits(scores):
    return {tier: [formula_id(i) for i in np.flatnonzero(scores[tier] >= bar)] for tier, bar in BARS.items()}


def positive_controls():
    controls = []
    for number, index in enumerate(positive_indices()):
        f = menu()[index]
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
        hits = exact_hits(scores)
        passed = all(ids == [formula_id(index)] for ids in hits.values()) and np.all(shifts[index] == 0)
        controls.append(dict(formula=formula_id(index), definition=f.metadata(),
                             scores={tier: int(values[index]) for tier, values in scores.items()},
                             planted_labels=labels, hits=hits, passed=bool(passed)))
    return controls


def available_books(specs):
    """Verify archived public books, restoring a missing copy only to owned scratch."""
    from nj1775_run import parse_body
    result = {}
    for spec in specs.values():
        pinned = spec['raw']
        source = ROOT / pinned['path']
        if not source.is_file():
            source = WORK / Path(pinned['path']).name
            if not source.is_file():
                with urlopen(spec['fetch_url'], timeout=20) as response:
                    payload = response.read(pinned['bytes'] + 1)
                assert len(payload) == pinned['bytes'] and digest(payload) == pinned['sha256']
                source.write_bytes(payload)
        payload = source.read_bytes()
        assert len(payload) == pinned['bytes'] and digest(payload) == pinned['sha256']
        _, plain = parse_body(payload.decode('utf-8-sig'))
        assert len(plain) == spec['normalized_chars'] and digest(plain.encode()) == spec['normalized_sha256']
        result[spec['id']] = plain
    return result


def null_controls(protocol):
    from el1774_model import Practice
    from nj1775_model import bank, practice_draw, separated

    specs = protocol['controls']['null_books']
    WORK.mkdir(exist_ok=True)
    practice = Practice(json.loads((ROOT / FRAME).read_text())['framing'], available_books(specs))
    distributions = {target: {tier: Counter() for tier in BARS} for target in TARGETS}
    cases_with_hits = []
    doubs = Counter()
    stream = sha256()
    for ordinal in range(NULL_CASES):
        tick('STAGE1')
        language = ('en', 'fi')[ordinal % 2]
        law = ('L1249', 'W4')[ordinal // 2 % 2]
        book = specs[f'{language}{ordinal // 4 % 2}']
        label = f'null/{ordinal}'
        text, _ = practice.source(book, seed(f'{label}/source'))
        readers = bank('no-adjacent', seed(f'{label}/bank'))
        assert len(readers) == 27 and separated(readers, N)
        stats, cipher = practice_draw(practice, text, law, readers, seed(f'{label}/key'), audit=True)
        doubs[law, language] += stats['doubles']
        first, last = [Random(seed(f'{label}/{target}')).sample(range(N), len(NAMES)) for target in TARGETS]
        scores, _ = evaluate(predict(cipher), first, last)
        for target, by_tier in summarize(scores).items():
            for tier, count in by_tier.items():
                distributions[target][tier][count] += 1
        hits = exact_hits(scores)
        if any(hits.values()):
            cases_with_hits.append(dict(case=ordinal, law=law, book=book['id'], hits=hits))
        stream.update(bytes(first) + bytes(last) + b''.join(map(bytes, cipher)))
    return dict(cases=NULL_CASES, sets_with_hits=len(cases_with_hits), max_allowed=NULL_MAX,
                rate=len(cases_with_hits) / NULL_CASES, passed=len(cases_with_hits) <= NULL_MAX,
                hits=cases_with_hits, per_target_max_histograms=distributions,
                body_doubles={f'{law}/{lang}': n for (law, lang), n in sorted(doubs.items())},
                ciphertext_and_frames_sha256=stream.hexdigest(), known_key_replay_characters=NULL_CASES * sum(LENGTHS))


def self_checks():
    rng = Random(seed('self-check'))
    bodies = [rng.choices(range(N), k=n) for n in LENGTHS]
    predictions = predict(bodies)
    coverage = {}
    for index, f in enumerate(menu()):
        coverage.setdefault((f.target, f.trim, f.op, f.kind, f.modulus, f.output != 0), index)
    compare = set(coverage.values()) | set(rng.sample(range(len(menu())), 600))
    for index in compare:
        assert list(predictions[index]) == scalar(menu()[index], bodies), index
    checks = [(tuple(range(9)), tuple(range(9)), N, 3),
              ((3, 4, 5, 10, 20, 30, 110, 120, 124), (2, 3, 4, 7, 19, 20, 20, 33, 42), 125, 3),
              (tuple(range(9)), (0, 1, 2, 40, 50, 90, 91, 92, 120), N, 2)]
    for values, targets, modulus, k in checks:
        for tier in BARS:
            assert ranks(values, targets, modulus, k, tier) == brute_ranks(values, targets, modulus, k, tier)
    return dict(scalar_formula_replays=len(compare), full_permutation_replays=len(checks)*len(BARS))


def controls(commit):
    protocol = frozen(commit)
    tick('STAGE1')
    checkpoint('CONTROLS_START', status='RUNNING', freeze_commit=commit, origin_main=git('rev-parse', 'origin/main'))
    checked = self_checks()
    positives = positive_controls()
    nulls = null_controls(protocol)
    tick('STAGE1')
    passed = all(case['passed'] for case in positives) and nulls['passed']
    checkpoint('STAGE1', status='PASS' if passed else 'FAIL', freeze_commit=commit,
               positive=positives, null=nulls, implementation_checks=checked)


def grade_row(index, tier, k, predicted, shifts, actual):
    f = menu()[index]
    values = tuple(map(int, predicted[index]))
    _, _, packed, _ = coordinates()
    frames = tuple(map(int, packed[f.output, np.array(actual[f.target])]))
    gt, ge = ranks(values, frames, f.modulus, k, tier)
    assert 0 <= gt < ge <= ASSIGNMENT_COUNT
    offsets = [None]
    if tier == 'shared':
        counts = Counter(int(x) for x in shifts[index] if x >= 0)
        offsets = [shift for shift, count in sorted(counts.items()) if count == k]
    winners = [(offset, scalar_matches(f, values, actual[f.target], offset)) for offset in offsets]
    assert all(len(matched) == k for _, matched in winners)
    return dict(formula=formula_id(index), **f.metadata(), tier=tier, k=k,
                matches={str(offset) if offset is not None else 'literal': matched for offset, matched in winners},
                chance_bound=bound(k, tier, f.modulus), rank_start=gt + 1, rank_end=ge,
                permutation_tail=ge / ASSIGNMENT_COUNT)


def eye(commit):
    protocol = frozen(commit)
    assert read('STAGE1')['status'] == 'PASS' and read('STAGE1')['freeze_commit'] == commit
    begin('STAGE2')  # Exclusive checkpoint prevents an inadvertent second pass.
    body, last, source_hash = load_frames()
    assert source_hash == protocol['input']['sha256']
    stage0 = read('STAGE0')
    assert list(last) == stage0['last'] and [digest(bytes(line)) for line in body] == stage0['body_sha256']
    actual = dict(first=FIRST, last=last)
    predicted = predict(body)
    scores, shifts = evaluate(predicted, FIRST, last)
    results, best, histograms, files = [], {}, {}, []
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
            best[target][tier] = min(rows, key=lambda row: (-row['k'], row['rank_end'], row['chance_bound'], row['formula']))
            if highest >= 3:
                dest = OUT / f'{target}_{tier}_at_least_3.csv'
                with dest.open('x', newline='') as stream:
                    writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
                    writer.writeheader()
                    for row in rows:
                        writer.writerow({**row, 'matches': json.dumps(row['matches'], separators=(',', ':'))})
                files.append(dict(**pin(dest), formula_rows=len(rows)))
            results.extend(row for row in rows if row['k'] >= bar)
    tick('STAGE2')
    checkpoint('STAGE2', status='HIT' if results else 'NOTHING', freeze_commit=commit,
               csv_reads_this_stage=1, source_sha256=source_hash, permutation_assignments_per_target=ASSIGNMENT_COUNT,
               analytic_alphabet=N, menu=protocol['menu'], best=best, hit_count=len(results), hits=results,
               score_histograms=histograms, qualifying_formula_tables=files)


def replay_hit(commit):
    frozen(commit)
    evidence = read('STAGE2')
    assert evidence['status'] == 'HIT'
    begin('STAGE3')
    bodies, last, source_hash = load_frames()
    assert source_hash == evidence['source_sha256']
    frames = dict(first=FIRST, last=last)
    replays = []
    for row in evidence['hits']:
        f = menu()[int(row['formula'][1:]) - 1]
        values = scalar(f, bodies)
        matches = {offset: scalar_matches(f, values, frames[f.target], int(offset) if offset != 'literal' else None)
                   for offset in row['matches']}
        assert matches == row['matches']
        replays.append(dict(formula=row['formula'], tier=row['tier'], predictions=values, matches=matches))
    tick('STAGE3')
    checkpoint('STAGE3', status='PASS', replayed=replays)


if __name__ == '__main__':
    commands = dict(freeze=freeze, controls=controls, eye=eye, replay_hit=replay_hit)
    commands[sys.argv[1]](*sys.argv[2:])
