"""One-worker synthetic pilot and gated ciphertext measurement for DIVOFF1782."""

import argparse
import csv
from functools import cache, partial
from hashlib import sha256
import json
from pathlib import Path
from random import Random
from resource import RUSAGE_CHILDREN, getrusage
import re
import subprocess
import sys
from time import process_time
from urllib.request import urlopen

from cz1759_model import prefix_lengths
from do1782_stats import CELLS, DRAWS, MENU, audit, counts, features, grade, label, percentile, select
from el1774_model import IDENTITY, N, Practice
from el1774_run import rows_digest, tag_title
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from nj1775_model import bank, practice_draw
from nj1775_run import parse_body
from pg1781_run import prior_identities
from pg1781_stats import mask_frame, permuted_exterior

OUT = ROOT / 'results/divoff_1782_20261125'
WORK = ROOT / 'generated/divoff_1782'
FRAME = 'results/commtrim_1761_20261125/PROTOCOL.json'
WINDOWS = 'results/commtrim_1761_20261125/STAGE3.json'
PRIOR_PG = 'results/pairgap_1781_20261125/PROTOCOL.json'
LEDGERS = ('notes/IDEAS.md', 'data/research-map.json', 'research-map.html', 'notes/EYE_FACTS.md')
PRIOR_IDS = ('POSTDIV1272', 'PDTIES1306', 'PDSHAPE1308', 'RESETRES1769', 'PAIRGAP1781')
RELATED = {
    'POSTDIV1272/PDTIES1306/PDSHAPE1308': 'Same-clock post-fork matches and derived tie/shape profiles.',
    'RESETRES1769': 'Unequal-clock returns modulo three across disjoint reset branches, with floor-layout references.',
    'PAIRGAP1781': 'Within-message gapped ordered pairs under the same non-adjacent/zero-double model.',
    'Step 760 CROSS_BODY_SURFACE': 'Unequal-clock fork-lag bins with collapsed opening nodes and plug-in flatness correction; earlier machine and source arms.',
    'Step 86 POST_DIVERGENCE_RETURNS': 'Same-clock post-fork recovery and source-sensitivity tests.',
}
SOURCE_PRIORS = (
    'results/eyelike_1774_20261125/PROTOCOL.json',
    'results/noadj_1775_20261125/PROTOCOL.json',
    'results/layoutread_1776_20261125/PROTOCOL.json',
    'results/hiddenw4_1772_20261125/OPEN_BOOKS.json',
    'results/hiddenw4_1772_20261125/SEALED_PROTOCOL.json',
    'results/jointlayout_1778_20261125/PILOT_PROTOCOL.json',
    'results/jointlayout_1778_20261125/DRAWS.json',
    PRIOR_PG,
)
BOOKS = {
    'en': ((2807, 'To Have and to Hold'), (1155, 'The Secret Adversary'),
           (289, 'The Wind in the Willows'), (102, "Pudd’nhead Wilson"),
           (1059, 'The World Set Free'), (161, 'Sense and Sensibility')),
    'fi': ((13663, 'Papin rouva'), (14386, 'Rahan orja'), (14950, 'Kirottua työtä'),
           (18393, 'Haapakoskelaiset'), (13850, 'Panu'), (13580, 'Helsinkiin'),
           (13338, 'Lapsia')),
}
CAP = 3000


@cache
def start():
    return read(OUT / 'START.json')


def base_commit():
    return start()['origin_main']


def clock(deadline):
    if awake() >= deadline:
        raise TimeoutError('DIVOFF1782 awake limit reached')


def git(deadline, *args):
    free_disk()
    clock(deadline)
    return subprocess.check_output(['git', '-c', 'pack.threads=1', *args], cwd=ROOT,
                                   timeout=min(45, deadline - awake()))


def committed(path, deadline):
    return git(deadline, 'show', f'{base_commit()}:{path}')


def cpu():
    children = getrusage(RUSAGE_CHILDREN)
    return process_time() + children.ru_utime + children.ru_stime


def checkpoint(name, status, **fields):
    path = OUT / f'{name}.json'
    if path.exists():
        raise FileExistsError(path)
    timing = dict(utc=utc(), awake_seconds=round(awake() - start()['start_awake'], 3),
                  cpu_seconds=round(cpu(), 3), free_bytes=free_disk())
    write(path, dict(status=status, **timing, **fields))
    print(name, status, timing['awake_seconds'], flush=True)


def begin(stage, limit=None):
    began = awake()
    deadline = start()['start_awake'] + start()['hard_awake_seconds']
    if limit is not None:
        stage_start = start()['start_awake'] if stage == 0 else began
        deadline = min(deadline, stage_start + limit)
    clock(deadline)
    name = f'STAGE{stage}_START'
    if stage == 0 and (OUT / f'{name}.json').exists():
        assert read(OUT / f'{name}.json')['deadline_awake'] == deadline
        assert not (OUT / 'STAGE0.json').exists()
    else:
        checkpoint(name, 'RUNNING', deadline_awake=deadline)
    return deadline


def seed(label):
    return int.from_bytes(sha256(f'DIVOFF1782/{label}'.encode()).digest()[:8], 'big')


def ledger(deadline):
    pattern = (r'(?i)post.diverg|post.fork|unequal.clock|cross.(?:message|body).{0,32}'
               r'(?:coinciden|offset|return|surface)|RESETRES|PDTIES|PDSHAPE|PAIRGAP|DIVOFF')
    result = {}
    for path in LEDGERS:
        contents = committed(path, deadline).decode()
        result[path] = dict(
            required_id_lines={term: [i for i, line in enumerate(contents.splitlines(), 1)
                                     if term in line.upper()] for term in PRIOR_IDS},
            related_lines=[i for i, line in enumerate(contents.splitlines(), 1)
                           if re.search(pattern, line)],
        )
    return dict(previous_exact_test_found=False, scope_comparison=RELATED,
                search_pattern=pattern, pinned_ledgers=result)


def fetch_book(number, title, lang, deadline):
    file = WORK / 'sources' / f'pg{number}.txt'
    mirror = f'{"/".join(str(number)[:-1])}/{number}/{number}'
    catalog = f'https://www.gutenberg.org/ebooks/{number}'
    mirrors = ('https://mirrors.xmission.com/gutenberg', 'https://gutenberg.pglaf.org')
    options = [(f'{host}/{mirror}{suffix}', encoding)
               for suffix, encoding in (('-0.txt', 'utf-8-sig'), ('-8.txt', 'iso-8859-1'))
               for host in mirrors]
    options.append((f'https://www.gutenberg.org/cache/epub/{number}/pg{number}.txt', 'utf-8-sig'))
    errors = []
    for url, encoding in options:
        try:
            clock(deadline)
            with urlopen(url, timeout=min(12, deadline - awake())) as response:
                payload = response.read(4_000_001)
            assert 1000 < len(payload) <= 4_000_000
            raw = payload.decode(encoding)
            header, plain = parse_body(raw)
            assert tag_title(title) in tag_title(raw[:5000])
            language = re.search(r'^Language:\s*(\w+)', header, re.I | re.M)
            if language:
                assert language[1].lower() == {'en': 'english', 'fi': 'finnish'}[lang]
            assert len(plain) >= 25_000
        except (OSError, UnicodeError, ValueError, AssertionError) as error:
            errors.append(f'{url}: {type(error).__name__}: {error}')
            continue
        file.write_bytes(payload)
        spec = dict(id=number, title=title, lang=lang, catalog=catalog, url=url, encoding=encoding, raw=pin(file),
                    normalized_chars=len(plain), normalized_sha256=sha256(plain.encode()).hexdigest())
        return spec, plain
    raise ValueError('; '.join(errors))


def corpus(deadline):
    excluded = set()
    for prior in SOURCE_PRIORS:
        excluded.update(prior_identities(json.loads(committed(prior, deadline))))
    books, bodies, rejected = {}, {}, []
    for lang, candidates in BOOKS.items():
        selected = []
        for number, title in candidates:
            if len(selected) == 4:
                break
            keys = {str(number), tag_title(title)}
            if not keys.isdisjoint(excluded):
                rejected.append(dict(id=number, reason='Prior catalog ID or title'))
                continue
            try:
                spec, plain = fetch_book(number, title, lang, deadline)
            except ValueError as error:
                rejected.append(dict(id=number, reason=str(error)))
                continue
            keys.update((spec['raw']['sha256'], spec['normalized_sha256']))
            if not keys.isdisjoint(excluded):
                rejected.append(dict(id=number, reason='Prior raw or normalized text digest'))
                continue
            excluded.update(keys)
            selected.append(spec)
            bodies[number] = plain
        assert len(selected) == 4, (lang, rejected)
        books[f'calibration/{lang}'] = selected[:2]
        books[f'holdout/{lang}'] = selected[2:]
    return books, bodies, rejected


def frame_parts(frame):
    openings, _ = mask_frame(frame)
    _, copy_mask = mask_frame(dict(frame, opening_pairs=[]))
    return openings, copy_mask


def mechanism(practice, plain, frame, copy_mask, deadline):
    output = {}
    empty = [set() for _ in plain]
    for layout in ('no-adjacent', 'random'):
        full, masked = [], []
        for index in range(50):
            clock(deadline)
            key = seed(f'mechanism/{layout}/{index}/key')
            readers = bank(layout, seed(f'mechanism/{layout}/{index}/bank'))
            reset = Random(key).sample(range(N), N)
            _, encrypted = practice_draw(practice, plain, 'identity', readers, key)
            assert encrypted == [[reset[(readers[letter] + t) % N]
                                  for t, letter in enumerate(body)] for body in plain]
            forks = prefix_lengths(encrypted)
            assert forks == list(map(tuple, frame['opening_pairs']))
            # This window exceeds the longest body and includes every tested
            # one-clock cell around and after every shared-opening fork.
            kwargs = dict(horizons=(max(frame['lengths']),), offsets=(-1, 1))
            for mask, rows in ((empty, full), (copy_mask, masked)):
                result = counts(encrypted, forks, mask, **kwargs)
                if index == 0:
                    audit(encrypted, forks, mask, result)
                rows.append([sum(tally[0] for tally in result.values()),
                             sum(tally[1] for tally in result.values())])
        output[layout] = dict(all_postfork=full, copy_masked=masked,
                              full_positive_decks=sum(hits > 0 for hits, _ in full),
                              masked_positive_decks=sum(hits > 0 for hits, _ in masked))
    return output


def stage0():
    deadline = begin(0, start()['stage0_awake_seconds'])
    ledger_check = ledger(deadline)
    frame = json.loads(committed(FRAME, deadline))['framing']
    archived = json.loads(committed(WINDOWS, deadline))['maximal']
    previous = json.loads(committed(PRIOR_PG, deadline))
    eye = previous['eye']
    assert eye['path'] == 'data/derived/messages.json'
    assert list(sorted(map(tuple, frame['planted_windows']))) == list(sorted(map(tuple, archived)))
    assert frame == previous['frame']
    assert [depth for depth, _ in frame['opening_tree']] == [2, 5, 9, 20, 24]
    openings, copy_mask = frame_parts(frame)
    books, bodies, excluded = corpus(deadline)
    practice = Practice(frame, bodies)
    plain, _ = practice.source(books['calibration/en'][0], seed('control/text'))
    physical = {}
    for law in ('L1249', 'W4', 'C0nd'):
        clock(deadline)
        sites = bank('no-adjacent', seed(f'control/{law}/bank'))
        stats, cipher = practice_draw(practice, plain, law, sites, seed(f'control/{law}/key'), audit=True)
        physical[law] = dict(ciphertext_sha256=rows_digest(cipher), characters=sum(map(len, cipher)),
                             messages=len(cipher), adjacent_doubles=stats['doubles'])
    checks = mechanism(practice, plain, frame, copy_mask, deadline)
    passed = (checks['no-adjacent']['full_positive_decks'] == 0
              and checks['random']['full_positive_decks'] > 0 and checks['random']['masked_positive_decks'] > 0)
    checkpoint('STAGE0', 'PASS' if passed else 'MECHANISM_FAILED', base_commit=base_commit(),
               ledger=ledger_check, framing_source=FRAME, prior_window_replay=WINDOWS, eye_reads=0,
               shared_depths=[2, 5, 9, 20, 24], longest_openings=openings, windows=len(archived),
               masked_positions=[len(cells) for cells in copy_mask], source_rejections=excluded,
               roundtrips=physical, mechanism=checks)
    if not passed:
        return
    dependencies = [pin(path) for path in sorted({Path(module.__file__).resolve()
                    for module in tuple(sys.modules.values()) if getattr(module, '__file__', None)
                    and Path(module.__file__).resolve().parent == ROOT / 'scripts'})]
    checkpoint('PROTOCOL', 'PRE_PILOT', frame=frame, eye=eye, books=books, source_priors=SOURCE_PRIORS,
               dependencies=dependencies, calibration_per_cell=DRAWS, holdout_per_cell=DRAWS,
               proposals_per_law_language_cap=CAP, menu=[label(*item) for item in MENU],
               statistic='For every unordered pair, locate its first differing ciphertext clock L. Count a '
                         'distinct cell of the given signed clock offset once if either endpoint is in '
                         '[L,L+J), both endpoints are in bounds, and neither endpoint is in any of the '
                         '18 copy windows. This includes eligible fork-straddling cells. Combine both '
                         'offset signs. The same-clock count at the selected J is secondary only.',
               draws='One stream per law/language/fold, alternating two reserved books by accepted index. '
                     'Resample the source, bank and key on any rejection. Take only natural zero-double '
                     'draws across all nine bodies. The two folds and all cells have distinct seed domains.',
               null='One paired null per deck. Keep each message through its longest shared opening, '
                    'then independently apply a uniform 83-glyph permutation conditional on the one '
                    'prefix/suffix boundary having no double. Recompute all pair forks and report any '
                    'incidental extensions. Use the same copy mask despite changing its ciphertext.',
               selection='Small means at or below the integer cutoff. Rank calibration rules by weakest '
                         'practice cell, then total correct, then lowest worst and total null false '
                         'positives, then earlier menu order and lower cutoff. Seal before holdout.',
               gate='At least 32 correct out of 40 in each of six holdout cells and no more than 8 nulls '
                    'called small in each of six matched 40-deck holdout cells.',
               eye_placement='Use holdout midrank percentiles. Inside both means central 90% inclusive '
                             'midrank in any small-law and any free-law language reference. Otherwise '
                             'choose the nearest reference to 50%, with the cutoff resolving ties.')


def pilot_bodies(protocol, deadline):
    books = {}
    for specs in protocol['books'].values():
        for spec in specs:
            clock(deadline)
            verify(spec['raw'])
            raw = (ROOT / spec['raw']['path']).read_text(encoding=spec['encoding'])
            plain = parse_body(raw)[1]
            assert sha256(plain.encode()).hexdigest() == spec['normalized_sha256']
            books[spec['id']] = plain
    return books


def pilot_fold(protocol, fold, drawn, deadline):
    frame = protocol['frame']
    practice = Practice(frame, pilot_bodies(protocol, deadline))
    openings, masked = frame_parts(frame)
    null_prefixes = [set(range(depth)) for depth in openings]
    data = {}
    for law, lang in CELLS:
        cell = f'{law}/{lang}'
        books = protocol['books'][f'{fold}/{lang}']
        rows = data[cell] = []
        while len(rows) < DRAWS and drawn[cell] < CAP:
            clock(deadline)
            book = books[len(rows) % len(books)]
            drawn[cell] += 1
            draw_id = f'{fold}/{cell}/{drawn[cell]}'
            text, _ = practice.source(book, seed(f'{draw_id}/text'))
            sites = bank('no-adjacent', seed(f'{draw_id}/bank'))
            key = seed(f'{draw_id}/key')
            stats, cipher = practice_draw(practice, text, law, sites, key)
            if stats['doubles']:
                continue
            if len(rows) in (0, 1, DRAWS - 2, DRAWS - 1):
                checked_stats, checked_cipher = practice_draw(practice, text, law, sites, key, audit=True)
                assert checked_stats == stats and checked_cipher == cipher
            null = permuted_exterior(cipher, null_prefixes,
                                     [seed(f'{draw_id}/null/{i}') for i in range(len(cipher))],
                                     partial(clock, deadline))
            assert all(line[:depth] == new[:depth] for line, new, depth in zip(cipher, null, openings))
            pairs, null_pairs = prefix_lengths(cipher), prefix_lengths(null)
            assert pairs == list(map(tuple, frame['opening_pairs']))
            changes = [new[2] - parent[2] for parent, new in zip(pairs, null_pairs, strict=True)]
            assert min(changes) >= 0
            observed, scrambled = counts(cipher, pairs, masked), counts(null, null_pairs, masked)
            audit(cipher, pairs, masked, observed)
            audit(null, null_pairs, masked, scrambled)
            rows.append(dict(book=book['id'], proposal=drawn[cell], values=features(observed),
                             null_values=features(scrambled), null_extended_forks=sum(x > 0 for x in changes),
                             max_null_extension=max(changes),
                             counts=[observed[h, d] for h in (6, 12) for d in range(-2, 3)],
                             null_counts=[scrambled[h, d] for h in (6, 12) for d in range(-2, 3)]))
        print(f'{fold} {cell} accepted {len(rows)}/{drawn[cell]} cumulative proposals', flush=True)
    return data


def save_scores(fold, data):
    path = OUT / f'{fold.upper()}.csv'
    with path.open('x', newline='') as stream:
        csv_writer = csv.writer(stream)
        features_names = [label(*pair) for pair in MENU]
        tallies = [f'J{j}_d{d}' for j in (6, 12) for d in range(-2, 3)]
        csv_writer.writerow(['law', 'language', 'accepted_ordinal', 'public_book', 'cell_proposal',
                             *features_names, *(f'null_{key}' for key in features_names),
                             'null_extended_forks', 'max_null_extension',
                             *(f'{key}_{suffix}' for side in ('', 'null_') for name in tallies
                               for key in (side + name,) for suffix in ('hits', 'slots'))])
        for cell, rows in data.items():
            for ordinal, row in enumerate(rows, 1):
                csv_writer.writerow([*cell.split('/'), ordinal, row['book'], row['proposal'],
                                     *row['values'], *row['null_values'], row['null_extended_forks'],
                                     row['max_null_extension'],
                                     *(item for column in ('counts', 'null_counts')
                                       for tally in row[column] for item in tally)])
    return pin(path)


def stage1():
    assert read(OUT / 'STAGE0.json')['status'] == 'PASS'
    deadline = begin(1, start()['stage1_awake_seconds'])
    protocol = read(OUT / 'PROTOCOL.json')
    for entry in protocol['dependencies']:
        verify(entry)
    drawn = {f'{law}/{lang}': 0 for law, lang in CELLS}
    calibration = pilot_fold(protocol, 'calibration', drawn, deadline)
    calibration_scores = save_scores('calibration', calibration)
    calibration_draws = drawn.copy()
    if any(len(rows) != DRAWS for rows in calibration.values()):
        checkpoint('STAGE1', 'DRAW_CAP', calibration_draws=drawn, calibration_scores=calibration_scores,
                   accepts={cell: len(rows) for cell, rows in calibration.items()}, eye_reads=0)
        return
    rule, each_feature = select(calibration)
    checkpoint('CALIBRATION_RULE', 'SEALED_BEFORE_HOLDOUT', selected=rule, per_feature=each_feature,
               score_table=calibration_scores, proposals=calibration_draws)
    del calibration
    holdout = pilot_fold(protocol, 'holdout', drawn, deadline)
    holdout_scores = save_scores('holdout', holdout)
    rates = {cell: dict(accepted=DRAWS + len(holdout[cell]), proposals=size,
                        rate=(DRAWS + len(holdout[cell])) / size,
                        calibration_proposals=calibration_draws[cell],
                        holdout_proposals=size - calibration_draws[cell])
             for cell, size in drawn.items()}
    complete = all(len(rows) == DRAWS for rows in holdout.values())
    held = grade(holdout, rule) if all(holdout.values()) else None
    passed = complete and held['passed']
    clock(deadline)
    checkpoint('STAGE1', 'PASS' if passed else ('POWER_FAIL' if complete else 'DRAW_CAP'),
               selected=rule, draw_rates=rates, heldout=held, heldout_score_table=holdout_scores,
               null_extended_forks={cell: sum(row['null_extended_forks'] for row in rows)
                                    for cell, rows in holdout.items()},
               null_decks_with_extensions={cell: sum(row['null_extended_forks'] > 0 for row in rows)
                                           for cell, rows in holdout.items()},
               eye_reads=0)


def stage2():
    deadline = begin(2)
    stage = read(OUT / 'STAGE1.json')
    if stage['status'] != 'PASS':
        checkpoint('STAGE2', 'SKIPPED_POWER', eye_reads=0)
        return
    clock(deadline)
    checkpoint('FREEZE', 'READY_TO_PUSH_BEFORE_EYE', protocol=pin(OUT / 'PROTOCOL.json'),
               stage1=pin(OUT / 'STAGE1.json'), holdout=stage['heldout_score_table'],
               selected=stage['selected'], references=stage['heldout']['distributions'],
               pooled_null=stage['heldout']['pooled_null'])


def stage3(freeze_commit):
    deadline = begin(3)
    stage = read(OUT / 'STAGE1.json')
    if stage['status'] != 'PASS':
        checkpoint('STAGE3', 'SKIPPED_POWER', eye_reads=0, primary=None, d0=None,
                   percentiles=None, verdict=None)
        return
    if not freeze_commit:
        raise ValueError('Provide the pushed freeze commit before measuring the Eye')
    freeze = OUT / 'FREEZE.json'
    expected = git(deadline, 'show', f'{freeze_commit}:{freeze.relative_to(ROOT)}')
    assert expected == freeze.read_bytes()
    receipt = read(freeze)
    for name in ('protocol', 'stage1', 'holdout'):
        verify(receipt[name])
    git(deadline, 'fetch', 'origin', 'main')
    remote = git(deadline, 'rev-parse', 'FETCH_HEAD').decode().strip()
    git(deadline, 'merge-base', '--is-ancestor', freeze_commit, remote)
    protocol, rule = read(OUT / 'PROTOCOL.json'), receipt['selected']
    for entry in protocol['dependencies']:
        verify(entry)
    # This is the sole read of the public puzzle ciphertext.
    eye = protocol['eye']
    raw = committed(eye['path'], deadline)
    assert sha256(raw).hexdigest() == eye['sha256']
    messages = json.loads(raw)['messages']
    cipher = [messages[name]['values'][1:] for name in eye['names']]
    frame = protocol['frame']
    assert list(map(len, cipher)) == frame['lengths']
    assert all(a != b for line in cipher for a, b in zip(line, line[1:]))
    _, masked = frame_parts(frame)
    pairs = prefix_lengths(cipher)
    assert pairs == list(map(tuple, frame['opening_pairs']))
    horizon, radius = rule['horizon'], rule['radius']
    offsets = tuple(range(-radius, radius + 1))
    tallies = counts(cipher, pairs, masked, horizons=(horizon,), offsets=offsets)
    count = sum(tallies[horizon, d][0] for d in offsets if d)
    opportunities = sum(tallies[horizon, d][1] for d in offsets if d)
    ranks = {cell: percentile(count, entries['practice'])
             for cell, entries in receipt['references'].items()}
    small = [row['midrank_percent'] for cell, row in ranks.items() if not cell.startswith('C0nd/')]
    free = [row['midrank_percent'] for cell, row in ranks.items() if cell.startswith('C0nd/')]
    if any(5 <= p <= 95 for p in small) and any(5 <= p <= 95 for p in free):
        verdict = 'inside both'
    else:
        small_distance, free_distance = (min(abs(p - 50) for p in group) for group in (small, free))
        is_small = count <= rule['small_at_most'] if small_distance == free_distance else small_distance < free_distance
        verdict = 'closer to small moves' if is_small else 'closer to free moves'
    clock(deadline)
    checkpoint('STAGE3', 'MEASURED_ONCE', eye_reads=1, freeze_commit=freeze_commit,
               verified_remote_main=remote, rule=rule, primary=dict(hits=count, slots=opportunities),
               d0=dict(zip(('hits', 'slots'), tallies[horizon, 0], strict=True)),
               by_offset={d: tallies[horizon, d] for d in offsets}, percentiles=ranks,
               null_percentile=percentile(count, receipt['pooled_null']), verdict=verdict)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('0', '1', '2', '3'))
    parser.add_argument('--freeze-commit')
    args = parser.parse_args()
    environment(WORK)
    (WORK / 'sources').mkdir(exist_ok=True)
    free_disk()
    if args.stage == '3':
        stage3(args.freeze_commit)
    else:
        {'0': stage0, '1': stage1, '2': stage2}[args.stage]()


if __name__ == '__main__':
    main()
