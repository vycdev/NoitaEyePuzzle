#!/usr/bin/env python3
"""Independent read-only B2 gate collector: no job grader, encoder or scorer imports."""
import argparse
import collections
import functools
import itertools
import math
from pathlib import Path
import sys
from b2_repair941_collectsupport import (ROOT, R, JOB, GATE_DIR, D917, GATE_SHA, MANIFEST_SHA,
                           RULE_SHA, L, TREE, canon, digest, now, read, sha, write)


class Disagrees(Exception):
    pass


def require(test, field, actual=None, expected=None):
    if not test:
        raise Disagrees(dict(field=field, actual=actual, expected=expected))


def equal(actual, expected, field):
    require(actual == expected, field, actual, expected)


def legal(key):
    require(set(key) == {'A', 'w', 'mul', 'off'}, 'key.fields')
    require(key['A'] == 27 and len(key['w']) == 6 and
            all(type(x) is int and 0 <= x < 27 for x in key['w']) and
            type(key['mul']) is int and 1 <= key['mul'] <= 82 and
            type(key['off']) is int and 0 <= key['off'] < 83, 'key.legality')


def physical(packet, key, decode=False):
    """Face-to-site physical movement, independently derived from the B2 definition."""
    legal(key)
    word = key['w']
    readers = [i * 83 // 27 for i in range(27)]
    reader_index = {p: i for i, p in enumerate(readers)}
    supports = [readers[:14], [p for p in range(83) if p not in reader_index][:13]]
    reflections = []
    for letter in range(27):
        reflected = list(range(83))
        for support in supports:
            n = len(support)
            used = set()
            pair_count = 0
            for step in range(n):
                x = (word[(letter + 1) % 6] + step) % n
                y = (letter + word[letter % 6] - x) % n
                if x == y or x in used or y in used:
                    continue
                used.update((x, y))
                reflected[support[x]], reflected[support[y]] = support[y], support[x]
                pair_count += 1
                if pair_count == 3:
                    break
        reflections.append(reflected)
    columns = sorted(range(6), key=lambda col: (word[col], col))
    positions = [0] * 83
    site = 0
    for column in columns:
        for value in range(column, 83, 6):
            positions[(key['mul'] * value + key['off']) % 83] = site
            site += 1
    require([len(b) for b in packet] == L, 'packet.lengths')
    out = []
    for body in packet:
        pos = positions[:]
        text = []
        rendered = []
        for value in body:
            shift = sum(x + 1 for x in text[-3:])
            if decode:
                if type(value) is not int or not 0 <= value < 83 or pos[value] not in reader_index:
                    return None
                letter = (reader_index[pos[value]] - shift) % 27
                rendered.append(letter)
            else:
                require(type(value) is int and 0 <= value < 27, 'plaintext.symbol')
                letter = value
                rendered.append(pos.index(readers[(letter + shift) % 27]))
            # An old site s moves first to s-1, then through the delayed involution.
            delayed = text[-3] if len(text) >= 3 else None
            if delayed is None:
                pos = [(s - 1) % 83 for s in pos]
            else:
                reflect = reflections[delayed]
                pos = [reflect[(s - 1) % 83] for s in pos]
            text.append(letter)
        out.append(rendered)
    return out


class Readability:
    """All selected v3 terms reconstructed directly from the frozen T books/LM."""
    def __init__(self, root):
        import numpy as np
        folder = root / D917
        books = folder / 'generated/pins/books'
        texts = [(books / f'text{x}.txt').read_text().split() for x in (11, 84)]
        self.unigram = collections.Counter(w for words in texts for w in words)
        self.bigram = collections.Counter(pair for words in texts for pair in zip(words, words[1:]))
        self.N = sum(self.unigram.values())
        self.V = len(self.unigram)
        self.lp = np.load(books / 'lm27.npy')
        self.base = read(folder / 'generated/pins/904/CALIBRATION.json')['rules']['27']
        self.rule = read(folder / 'READABILITY_FREEZE.json')['rules']['27']

    def features(self, packet):
        equal([len(b) for b in packet], L, 'readability.lengths')
        grams, costs = [], []
        exact_score = 0.0
        exact_uni = 0.0
        oov = pairs = ascending = repeats = triplets = 0
        ratios = {str(a): [] for a in (1., 10., 100.)}
        abc = 'abcdefghijklmnopqrstuvwxyz '
        denominator = self.N + .1 * (self.V + 1)
        for body in packet:
            body_indices = []
            require(all(type(v) is int and 0 <= v < 27 for v in body), 'readability.alphabet')
            for j in range(len(body) - 3):
                index = 0
                for v in body[j:j + 4]:
                    index = 27 * index + v
                grams.append(float(self.lp[index]))
                body_indices.append(index)
            exact_score += float(self.lp[body_indices].sum())
            words = [w for w in ''.join(abc[v] for v in body).split(' ')[1:-1] if w]
            triples = list(zip(words, words[1:], words[2:]))
            triplets += len(triples)
            repeats += len(triples) - len(set(triples))
            for w in words:
                cost = math.log(denominator / (self.unigram[w] + .1))
                costs.append(cost)
                exact_uni += cost
                oov += len(w) if not self.unigram[w] else 0
            for u, v in zip(words, words[1:]):
                pairs += 1
                ascending += u <= v
                prob = (self.unigram[v] + .1) / denominator
                for alpha in (1., 10., 100.):
                    ratios[str(alpha)].append(math.log((self.bigram[u, v] + alpha * prob) /
                                                       (self.unigram[u] + alpha) / prob))
        return dict(score=exact_score, unigram_cost=exact_uni, oov_chars=oov,
                    pair_count=pairs, repeat_trigram_fraction=repeats / max(1, triplets),
                    ascending_pair_fraction=ascending / max(1, pairs),
                    llr={a: sum(values) / max(1, pairs) for a, values in ratios.items()})

    def accepts(self, features):
        f, b, r = features, self.base, self.rule
        return (f['score'] >= b['ngram_floor'] and
                f['unigram_cost'] + 2 * f['oov_chars'] <= b['word_ceiling'] and
                f['llr'][str(r['alpha'])] >= r['llr_floor'] and
                f['repeat_trigram_fraction'] <= r['repeat_ceiling'] and
                f['ascending_pair_fraction'] <= r['ascending_ceiling'])


ROUTES = list(itertools.permutations(range(6)))


@functools.lru_cache(None)
def completions(route_id, fixed):
    route = ROUTES[route_id]

    @functools.lru_cache(None)
    def count(depth, previous):
        if depth == 6:
            return 1
        col = route[depth]
        lower = previous + int(depth > 0 and route[depth - 1] > col)
        values = [fixed[col]] if fixed[col] >= 0 else range(lower, 27)
        return sum(count(depth + 1, value) for value in values if lower <= value < 27)
    return count(0, 0)


def check_best(best, cipher, scorer, field):
    equal(physical(best['plaintext'], best['key']), cipher, field + '.reencryption')
    equal(physical(cipher, best['key'], True), best['plaintext'], field + '.decryption')
    f = scorer.features(best['plaintext'])
    require(scorer.accepts(f), field + '.v3_recomputed', f)
    for name, value in f.items():
        if isinstance(value, dict):
            for alpha, ratio in value.items():
                require(abs(ratio - best['features'][name][alpha]) < 1e-7, field + '.' + name + '.' + alpha)
        else:
            require(abs(value - best['features'][name]) < 1e-7, field + '.' + name)
    return f


def collect(job_root=JOB, only=None, base_path=None):
    job_root = Path(job_root).resolve()
    base = job_root / (base_path or 'results/b2_a27_r2_gate/generated')
    freeze = read(job_root / GATE_DIR / 'PACKAGE_FREEZE.json')
    for name, expected in freeze['files'].items():
        equal(sha(job_root / name), expected, 'package.' + name)
    GATE_SHA = freeze['gate_sha256']
    equal(sha(job_root / GATE_DIR / 'GATE_B2_A27_R2.md'), GATE_SHA, 'gate.sha256')
    mp = base / 'MANIFEST.json'
    MANIFEST_SHA = sha(mp)
    manifest = read(mp)
    equal(manifest['gate_sha256'], GATE_SHA, 'MANIFEST.gate_sha256')
    equal(manifest['rule_sha256'], RULE_SHA, 'MANIFEST.rule_sha256')
    mode = manifest['mode']
    require(mode in ('gate', 'pilot'), 'MANIFEST.mode')
    pilot = mode == 'pilot'
    equal([r['kind'] for r in manifest['rows']],
          (['PLANT', 'NONE', 'PLANT', 'WORD_SALAD'] if pilot else ['PLANT', 'NONE', 'PLANT', 'WORD_SALAD', 'PLANT', 'NONE', 'PLANT', 'WORD_SALAD', 'I_ARC']),
          'MANIFEST.order')
    progress = read(base / 'PROGRESS.json')
    equal(progress['manifest_sha256'], MANIFEST_SHA, 'PROGRESS.manifest_sha256')
    equal(progress['gate_sha256'], GATE_SHA, 'PROGRESS.gate_sha256')
    scorer = Readability(job_root)
    records, pending, null_readability = [], [], {}
    for row in manifest['rows']:
        case = row['case']
        if only is not None and case not in only:
            continue
        grade_path = base / 'grades' / f'{case}.json'
        if not grade_path.exists():
            pending.append(case)
            continue  # Never open/hash an unfinished case's sealed truth.
        output_path = base / 'outputs' / f'{case}.json'
        seal_path = output_path.with_suffix('.seal.json')
        require(output_path.exists(), case + '.output.exists')
        require(seal_path.exists(), case + '.seal.exists')
        output, seal = read(output_path), read(seal_path)
        equal(sha(output_path), seal['output_sha256'], case + '.seal.output_sha256')
        equal(seal['input_sha256'], row['input_sha256'], case + '.seal.input_sha256')
        equal(sha(base / row['input']), row['input_sha256'], case + '.input_sha256')
        inp = read(base / row['input'])
        require((isinstance(inp['supplied'], list) and len(inp['supplied']) == 2) if pilot else inp['supplied'] is None, case + '.supplied')
        equal(output['complete'], True, case + '.complete')
        equal(output['chunks'], 1 if pilot else 729, case + '.chunks')
        chunks = []
        route_counts = collections.Counter(int(r) for r, m, o in inp['labels'])
        for index in range(1 if pilot else 729):
            chunk_path = base / 'chunks' / case / f'{index:04d}.json'
            require(chunk_path.exists(), case + f'.chunk{index}.exists')
            chunk = read(chunk_path)
            equal(chunk['chunk'], index, case + f'.chunk{index}.index')
            fixed = (inp['supplied'] if pilot else [index // 27, index % 27]) + [-1] * 4
            equal(chunk['fixed'], fixed, case + f'.chunk{index}.fixed')
            n = sum(mult * completions(route, tuple(fixed)) for route, mult in route_counts.items())
            equal(chunk['tested_words'], n, case + f'.chunk{index}.coverage')
            require(0 <= chunk['accepted_count'] <= chunk['base_survivors'] and bool(chunk['best']) == bool(chunk['accepted_count']),
                    case + f'.chunk{index}.accepted_count')
            if chunk['best']:
                equal(chunk['best']['key']['w'][:2], fixed[:2], case + f'.chunk{index}.key_partition')
                check_best(chunk['best'], inp['ciphertext'], scorer, case + f'.chunk{index}.best')
                if chunk['accepted_count'] == 1:
                    equal(chunk['accepted_hash'], digest([chunk['best']]), case + f'.chunk{index}.accepted_hash')
            else:
                equal(chunk['accepted_hash'], digest([]), case + f'.chunk{index}.empty_hash')
            chunks.append(chunk)
        equal(digest(chunks), output['chunk_hash'], case + '.chunk_hash')
        for name in ('tested_words', 'seconds', 'accepted_count', 'base_survivors'):
            equal(sum(c[name] for c in chunks), output[name], case + '.' + name)
        equal(output['tested_words'], row['total_words'], case + '.total_words')
        accepted = sorted([c['best'] for c in chunks if c['best']],
                          key=lambda b: (-b['score'], b['key']['w'], b['key']['mul'], b['key']['off']))
        equal(output['best'], accepted[0] if accepted else None, case + '.selected_best')
        # Only after a complete authenticated output and seal, open this truth.
        equal(sha(base / row['truth']), row['truth_sha256'], case + '.sealed_truth.sha256')
        truth = read(base / row['truth'])
        equal(truth['kind'], row['kind'], case + '.truth.kind')
        if row['kind'] != 'PLANT':
            source_features = scorer.features(truth['plaintext'])
            null_readability[case] = dict(source_features=source_features, source_accepted=scorer.accepts(source_features),
                candidate_chunk_bests_recomputed=sum(c['best'] is not None for c in chunks),
                note='Source readability is diagnostic only, especially for the out-of-family I_ARC null; null rejection requires full B2 enumeration with no accepted candidates.')
        best = output['best']
        reencrypt, correct, differences = False, 0, []
        if truth['kind'] != 'I_ARC':
            equal(physical(truth['plaintext'], truth['key']), inp['ciphertext'], case + '.planted_witness')
        if best:
            check_best(best, inp['ciphertext'], scorer, case + '.selected')
            reencrypt = True
            correct = sum(a == b for xs, ys in zip(truth['plaintext'], best['plaintext']) for a, b in zip(xs, ys))
            differences = [dict(body=b, position=t, planted=x, recovered=y)
                           for b, (xs, ys) in enumerate(zip(truth['plaintext'], best['plaintext']))
                           for t, (x, y) in enumerate(zip(xs, ys)) if x != y]
        passed = reencrypt and correct >= 1007 if row['kind'] == 'PLANT' else output['accepted_count'] == 0
        independently_graded = dict(case=case, kind=row['kind'], complete=True, pass_record=bool(passed),
                                    correct=correct, characters=1027, exact_plaintext=correct == 1027,
                                    accepted_count=output['accepted_count'], reencrypt=reencrypt,
                                    equivalence_certified=reencrypt and row['kind'] == 'PLANT',
                                    differences=differences, output_sha256=sha(output_path),
                                    seal_sha256=sha(seal_path), tested_words=output['tested_words'], seconds=output['seconds'])
        job_grade = read(grade_path)
        equal(set(job_grade), set(independently_graded), case + '.grade.fields')
        for name, expected in independently_graded.items():
            equal(job_grade[name], expected, case + '.grade.' + name)
        records.append(independently_graded)
    plants = [r for r in records if r['kind'] == 'PLANT']
    nulls = [r for r in records if r['kind'] != 'PLANT']
    full = only is None and len(records) == (4 if pilot else 9)
    ok = full and sum(r['pass_record'] for r in plants) >= (2 if pilot else 3) and all(r['pass_record'] for r in nulls)
    label = (('PILOT_PASS' if ok else 'PILOT_FAIL') if pilot else ('A27_GATE_PASS' if ok else 'A27_GATE_FAIL')) if full else 'INCOMPLETE'
    rp = base / 'RESULT.json'
    result_sha = None
    if rp.exists() and only is None:
        result = read(rp)
        expected_fields = dict(label=label, mode=mode, plant_passes=sum(r['pass_record'] for r in plants),
                               plant_count=len(plants), null_count=len(nulls), null_accepted=sum(r['accepted_count'] > 0 for r in nulls),
                               grades=records, gate_sha256=GATE_SHA, manifest_sha256=MANIFEST_SHA,
                               forecast_two_worker_hours=manifest['forecast_two_worker_hours'], eye_run_performed=False)
        equal(set(result), set(expected_fields), 'RESULT.fields')
        for field, expected in expected_fields.items():
            equal(result[field], expected, 'RESULT.' + field)
        result_sha = sha(rp)
    elif full:
        label = 'INCOMPLETE'  # Formal authorization also requires the durable final RESULT.
    return dict(label=label, agreement=True, utc=now(), gate_sha256=GATE_SHA,
                manifest_sha256=MANIFEST_SHA, result_sha256=result_sha, collector_sha256=sha(Path(__file__)),
                completed_cases=[r['case'] for r in records], pending_cases=pending,
                plant_passes=sum(r['pass_record'] for r in plants), plants=len(plants), nulls=len(nulls),
                grades=records, job_root=str(job_root), only=sorted(only) if only else None,
                null_readability=null_readability,
                scope='Independent physical/v3/grade recount and exact chunk coverage; absence of discarded candidates relies on the pinned exhaustive engine, not a second full search.')


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--job-root', type=Path, default=JOB)
    p.add_argument('--only', nargs='+')
    p.add_argument('--base', help='relative owned gate or pilot output directory')
    p.add_argument('--output', type=Path, default=R / 'COLLECTOR.json')
    args = p.parse_args()
    target = args.output.resolve()
    require(target.is_relative_to(ROOT), 'collector.output.local_only')
    try:
        receipt = collect(args.job_root, set(args.only) if args.only else None, args.base)
    except Disagrees as exc:
        receipt = dict(label='COLLECTOR_DISAGREES', disagreement=exc.args[0], utc=now())
    except (KeyError, OSError, ValueError, TypeError) as exc:
        receipt = dict(label='COLLECTOR_DISAGREES',
                       disagreement=dict(field=str(exc.args[0]) if exc.args else type(exc).__name__,
                                         exception=type(exc).__name__), utc=now())
    write(target, receipt)
    print(canon({k: v for k, v in receipt.items() if k != 'grades'}))
    return int(receipt['label'] == 'COLLECTOR_DISAGREES')


if __name__ == '__main__':
    sys.exit(main())
