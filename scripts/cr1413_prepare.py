"""Freeze and generate the paired S3 practice packets for COPYRUNG."""
import argparse
from collections import Counter
import itertools

from cr1413_common import (
    A, DEV_CASES, EYE, FAST, FLAGS, FRACTIONS, FRESH, GUARD, HARD, N, OUT, ROOT, WORK,
    asset, begin, checkpoint, classes_match, closure, elapsed, geometry, load, opening,
    physical, pin, prefix_lengths, recipe, replay, revealed, setup, sha, state_trace,
    trajectory_graph, verify, write,
)
import random
import subprocess
import unicodedata
import re


def line(values):
    return ' '.join(map(str, values))


def run(command, stem, max_seconds):
    with (WORK / f'{stem}.log').open('wb') as stream:
        subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, check=True,
                       timeout=min(max_seconds, HARD - elapsed() - 10))


def build():
    fast = load(FAST / 'BUILD_fast.json')
    base = WORK / 'base.cpp'
    run(['patch', '-s', '-o', base, 'scripts/fg1386_refill.cpp',
         '-i', ROOT / 'scripts/nc1393_fast.patch'], 'base_patch', 10)
    verify(fast['source'], base)
    source = WORK / 'ties.cpp'
    run(['patch', '-s', '-o', source, base, '-i', ROOT / 'scripts/cr1413_ties.patch'],
        'copy_patch', 10)
    binary = WORK / 'refill_ties'
    run(['clang++', *FLAGS, '-I', 'scripts', source, '-o', binary], 'build', 120)
    return {'source': pin(source), 'binary': pin(binary), 'flags': FLAGS}


def selected_classes(g, env):
    branch = g['S3']
    assert g['selected_branch'] == 'S3' and len(branch['windows']) == 18
    holes = {tuple(cell) for cell in branch['edit_cells']}
    copies = []
    protected = set()
    for w in branch['windows']:
        for k in range(w['n']):
            left, right = (w['i'], w['s']+k), (w['j'], w['t']+k)
            protected.update((left, right))
            if left not in holes and right not in holes:
                copies.append([list(left), list(right)])
    assert {tuple(tuple(cell) for cell in edge) for edge in copies} == {
        tuple(tuple(cell) for cell in edge) for edge in branch['retained_copy_equalities']}
    groups = env['partition'](g['lengths'], branch['fixed_background'] + copies)
    assert groups == branch['classes'] and len(groups) == 651
    ties = [group for group in groups if len(group) > 1]
    assert len(ties) == 153 and sum(map(len, ties)) == 529
    protected.update(tuple(cell) for group in ties for cell in group)
    return groups, ties, protected


def encode_ties(path, groups):
    path.write_text(f'{len(groups)}\n' + ''.join(
        line([len(group), *itertools.chain.from_iterable(group)]) + '\n' for group in groups))


def write_native(path, packet, budget, *, n=N, a=A, names=None, nodes=0, beam=20000):
    ct, crib = packet['ciphertext'], packet['crib']
    readers = [n * x // a for x in range(a)]
    reps, edges, obs = trajectory_graph(ct, crib, readers)
    unknown = [-1] * n
    lines = [line([n, a, 4, budget, 0, 1413, 0]), line(unknown if names is None else names),
             *([line(unknown)] * a), line([len(reps), len(edges), len(obs)]),
             *(line(row) for row in edges), *(line(row) for row in obs), '0', str(len(ct))]
    for body, known in zip(ct, crib, strict=True):
        lines.extend([str(len(body)), line(body), line(known)])
    language = packet['language']
    lines.extend([str(asset(f'lm_{language}.bin').relative_to(ROOT)), '0', '-',
                  str(asset(f'S_{language}.bin').relative_to(ROOT)), str(beam),
                  f'- {nodes} frequent'])
    path.write_text('\n'.join(lines) + '\n')
    return reps


def source_corpus(book):
    body = (ROOT / verify(book['body'])['path']).read_text()
    body = unicodedata.normalize('NFKD', body.lower())
    body = ''.join(c for c in body if not unicodedata.combining(c))
    body = re.sub('[^a-z]+', ' ', body).strip()
    assert len(body) > 5000
    return [26 if c == ' ' else ord(c) - 97 for c in body]


def freeze(build_pin):
    source_file = EYE / 'SOURCES.json'
    books = sorted(load(source_file)['books'], key=lambda book: book['language'])
    assert [book['language'] for book in books] == ['en', 'en', 'fi', 'fi']
    stage0 = load(OUT / 'STAGE0.json')
    g = geometry()
    prefixes = {f: prefix_lengths(g['lengths'], f) for f in FRACTIONS}
    writer = pin(ROOT / 'scripts/cr1413_prepare.py')
    scripts = [ROOT / 'scripts' / f'cr1413_{file}' for file in
               ('common.py', 'ties.h', 'ties.patch', 'check.py', 'run.py')]
    protocol = checkpoint(
        'PROTOCOL', task='COPYRUNG', stage0=pin(OUT / 'STAGE0.json'),
        n=N, alphabet=A, readers=[N*x//A for x in range(A)], names_supplied=False,
        law='L1249: uniform even defect <= 2 per row; identity row 0; no-double',
        source_model='1279 P independent prose branches, full selected S3 projection, two edits',
        source_metadata=pin(source_file), books=[
            {key: book[key] for key in ('id', 'title', 'language', 'body', 'url')} for book in books],
        seed_plan={tag: {'text': 14130000000+i, 'key': 14130100000+i}
                   for i, tag in enumerate(DEV_CASES)},
        null_seeds={fraction: 14130200000+i for i, fraction in enumerate(FRACTIONS)},
        geometry=stage0['geometry'], native_build=build_pin, writer=writer,
        code=[pin(p) for p in scripts],
        prefixes=prefixes, lengths=g['lengths'], pilot=dict(case='en0', seconds=600),
        plant_seconds=900, null_seconds=900,
        pilot_advance=('Tie R2 legal >=1007/1027 or deeper expanded planted path; '
                       'otherwise >=1s earlier to the no-tie deepest non-root expanded depth'),
        decision=('Report guarded R0 and R2 separately; a rung wins if either rule, applied '
                  'identically to both arms, returns legally at >=1007/1027 on >=2/4 tie cases '
                  'and <=1/4 no-tie cases with both null rules abstaining and zero certificates '
                  'at the frozen readability floor. Use the effective crib mask for scoring.'),
        scores={'r0_margin': .00533242767891994, 'floor': -2.46, 'r2_k': 20,
                'r2_agreement': .98, 'worst_message_guard': stage0['guard']},
        quota=('One native worker. Reserve 900s for the required null and 120s for closeout. '
               'Drop 1/4 Finnish before 3/8 no-tie Finnish. 1/4 no-tie cases are required only '
               'if at least two paired tie-arm candidates clear the same rule. A 1/4 win '
               'requires the comparator bound even if the awake limit prevents extras.'),
        null_recipe=('For each possible null rung drawn from en0, independently shuffle each '
                     'body outside all known cells, protected openings, fixed background and '
                     'full S3 windows including edits; preserve eligible multisets and reject '
                     'unchanged rows or adjacent repeated cards. Run only the lowest fraction '
                     'with any plant return including pilot.'),
        search='1393 frequent, 20,000 / 256 MiB beam, no row bank; pilot observer reads concrete '
               'synthetic states but cannot choose an expansion or branch',
    )
    return protocol


def matched_null(ciphertext, effective, protected, seed):
    rng = random.Random(seed)
    output, receipt = [], []
    for b, (row, known) in enumerate(zip(ciphertext, effective, strict=True)):
        eligible = [t for t, letter in enumerate(known) if letter < 0 and (b, t) not in protected]
        source = [row[t] for t in eligible]
        shuffled = source[:]
        for trial in range(1, 100001):
            rng.shuffle(shuffled)
            if shuffled == source:
                continue
            candidate = row[:]
            for t, card in zip(eligible, shuffled, strict=True):
                candidate[t] = card
            if all(x != y for x, y in zip(candidate, candidate[1:])):
                break
        else:
            raise RuntimeError(f'Matched suffix shuffle failed for body {b}')
        mask = set(eligible)
        assert Counter(shuffled) == Counter(source)
        assert all(candidate[t] == card for t, card in enumerate(row) if t not in mask)
        output.append(candidate)
        receipt.append(dict(eligible=len(eligible), changed=sum(x != y for x, y in zip(source, shuffled)),
                            attempts=trial))
    return output, receipt


def prepare():
    begin('STAGE1_BEGIN')
    build_pin = build()
    protocol = freeze(build_pin)
    env = recipe()
    g = geometry()
    groups, ties, protected = selected_classes(g, env)
    lengths = protocol['lengths']
    write(OUT / 'TIES.json', {'branch': 'S3', 'lengths': lengths, 'class_count': len(groups),
                             'nonsingleton_classes': ties})
    encode_ties(WORK / 'ties.txt', ties)
    encode_ties(WORK / 'empty.txt', [])
    inputs = WORK / 'inputs'
    inputs.mkdir(exist_ok=True)
    answers = WORK / 'answers'
    answers.mkdir(exist_ok=True)
    cases = {}
    nulls = {}
    counts = {}
    for tag, book in zip(DEV_CASES, protocol['books'], strict=True):
        seeds = protocol['seed_plan'][tag]
        text, provenance = env['source'](source_corpus(book), seeds['text'], 'P')
        key = env['uniform_key'](seeds['key'], N, A)
        assert env['legal'](key['T'], N, A) and env['readers'](N, A) == protocol['readers']
        witness = dict(q=key['q'], T=key['T'], plaintext=text)
        ciphertext = physical(text, witness)
        assert classes_match(text, ties) and opening(ciphertext, g['opening_pairs'], env['lcp'])
        assert all(x != y for row in ciphertext for x, y in zip(row, row[1:]))
        answer = answers / f'{tag}.json'
        write(answer, dict(witness, source=book['id'], provenance=provenance,
                           row_rejections=key['rejection_attempts']))
        traces = state_trace(text, witness)
        subcases = {}
        for fraction, keep in protocol['prefixes'].items():
            base = [[x if t < keep[b] else -1 for t, x in enumerate(row)] for b, row in enumerate(text)]
            expanded = closure(lengths, ties, base)
            known_classes = sum(any(base[b][t] >= 0 for b, t in group) for group in groups)
            known_positions = sum(x >= 0 for row in expanded for x in row)
            counts[fraction] = dict(base_positions=sum(keep), tied_positions=known_positions,
                                    tied_classes=known_classes, total_classes=len(groups),
                                    added_positions=known_positions-sum(keep), prefixes=keep)
            for tied, known in ((False, base), (True, expanded)):
                if fraction == '7_16' and tag != 'en0':
                    continue
                label = f'{tag}_{fraction}_{"ties" if tied else "base"}'
                packet = dict(ciphertext=ciphertext, crib=known, language=book['language'])
                assert len(replay(witness, packet, ties if tied else [])) == 1027
                packet_path, native = (inputs / f'{label}.{ext}' for ext in ('json', 'txt'))
                write(packet_path, packet)
                reps = write_native(native, packet, 600 if fraction == '7_16' else 900)
                observer = None
                if fraction == '7_16':
                    observer_path = answers / f'{label}_observe.txt'
                    rows = [[(v+1) % N for v in row] for row in key['T']]
                    rows += [traces[b][t] for b, t in reps]
                    observer_path.write_text('\n'.join(map(line, rows)) + '\n')
                    observer = pin(observer_path)
                subcases[f'{fraction}_{"ties" if tied else "base"}'] = dict(
                    packet=pin(packet_path), native=pin(native), observer=observer,
                    states=len(reps), known_positions=sum(x >= 0 for row in known for x in row),
                    known_classes=known_classes if tied else sum(keep))
            if tag == 'en0':
                shuffled, receipt = matched_null(ciphertext, expanded, protected,
                                                 protocol['null_seeds'][fraction])
                assert opening(shuffled, g['opening_pairs'], env['lcp'])
                packet = dict(ciphertext=shuffled, crib=expanded, language='en')
                packet_path, native = (inputs / f'null_{fraction}.{ext}' for ext in ('json', 'txt'))
                write(packet_path, packet)
                write_native(native, packet, 900)
                nulls[fraction] = dict(packet=pin(packet_path), native=pin(native), shuffle=receipt,
                                       known_positions=known_positions, known_classes=known_classes)
        cases[tag] = dict(arms=subcases, answer=pin(answer), planted_replay_messages=9)
    checkpoint('INPUTS', status='FROZEN_CANDIDATE', protocol=pin(OUT / 'PROTOCOL.json'),
               ties=pin(OUT / 'TIES.json'), native_ties=pin(WORK / 'ties.txt'),
               empty_ties=pin(WORK / 'empty.txt'), cases=cases, nulls=nulls, known_counts=counts,
               revealed_control=pin(ROOT / revealed()[0]['path']), total_plant_messages=36)


if __name__ == '__main__':
    setup()
    prepare()
