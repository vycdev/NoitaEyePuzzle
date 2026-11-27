"""Freeze, validate, and run one Noita space-reset feasibility check."""

from collections import Counter
from hashlib import sha1, sha256
import json
from pathlib import Path
import sys
from time import CLOCK_UPTIME_RAW, clock_gettime, monotonic, process_time

from ortools import __version__ as ortools_version

from nc1957_model import audit
from nc1957_run import ROOT, digest, file_hash, frame, git, parse, read, utc, write
from sr1964_cases import ARMS, CORPORA, RULES, control, dictionary, load_template, plant
from sr1964_model import Encoding, enumerate_solutions, solve
from sr1964_toys import toys


OUT = ROOT / 'results/spacereset_1964_20261128'
GEN = OUT / 'generated'
START = OUT / 'START.json'
RULE = OUT / 'RULE.json'
CONTROL_DIR = ROOT / 'results/markedcards_1961_20261128'
SHORTLIST = ROOT / 'results/trailer_1960_20261128/SHORTLIST.md'
EYE_PIN = ROOT / 'results/trailer_1960_20261128/EYE_FREEZE.json'
OWN_SOURCES = tuple(f'scripts/sr1964_{name}.py' for name in ('run', 'model', 'cases', 'toys'))
PILOT = dict(cpu_budget=180, relax_budget=12, shortcut_budget=25)
EYE = dict(cpu_budget=1800, relax_budget=75, shortcut_budget=30)
ENUMERATION = 300
N = 8


def relative(path):
    return str(path.relative_to(ROOT))


def awake():
    return clock_gettime(CLOCK_UPTIME_RAW) - read(START)['measured_awake_anchor']


def remaining():
    return read(START)['hard_awake_seconds'] - awake()


def tick():
    if remaining() <= 0:
        raise TimeoutError('Three-hour awake cap reached')


def deadline():
    tick()
    return monotonic() + remaining()


def receipt(name, **details):
    row = dict(utc=utc(), awake_seconds=round(awake(), 3), process_cpu_seconds=round(process_time(), 6),
               **details)
    write(OUT / f'{name}.json', row)
    print(name, row.get('status', ''), row['awake_seconds'], flush=True)
    return row


def seed(label):
    return int.from_bytes(sha256(f'SPACERESET1964-v1/{label}'.encode()).digest()[:8], 'big')


def freeze():
    tick()
    receipt('STAGE0_START', status='START', raw_eye_reads=0)
    old_rule = read(CONTROL_DIR / 'RULE.json')
    old_pilot = read(CONTROL_DIR / 'STAGE0.json')
    eye = read(EYE_PIN)['input']
    assert eye['path'] == 'data/derived/trigrams.csv'
    assert git('rev-parse', f"{eye['prior_commit']}:{eye['path']}") == eye['frozen_blob']
    f = frame()
    assert dict(lengths=list(f.lengths), forks=list(map(list, f.forks)),
                windows=list(map(list, f.windows))) == old_rule['geometry']
    bindings = sorted(set(OWN_SOURCES) | set(CORPORA.values()) | set(old_rule['sources']) |
                      {relative(START), relative(SHORTLIST), relative(EYE_PIN),
                       relative(CONTROL_DIR / 'RULE.json'), relative(CONTROL_DIR / 'STAGE0.json')})
    receipt('RULE', status='FROZEN_BEFORE_ANY_SOLVE', raw_eye_reads=0,
            model=dict(cards=83, readers=27, space_coordinate=0, nonadjacent_cyclic_readers=True,
                       ages='Strip CSV index zero, begin age zero at the first body glyph, and retain all '
                            'other cells. At age a the glyph coordinate minus a mod 83 is the reader.',
                       words='1–12 letters, no initial, consecutive, or terminal spaces. A body may end '
                             'after any 1–12 letters of its last word, complete or cut off. The space '
                             'reads its own site before resetting. Shift gauge fixes the space site at zero.',
                       unknowns='Bijection for all 83 glyphs, exactly 27 distinct fixed reader sites, '
                                'and the reset ages. The opening and window facts do not add constraints '
                                'beyond the visible prefix equality used for equivalent state sharing.'),
            solver=dict(backend='OR-Tools CP-SAT', version=ortools_version,
                        python=list(sys.version_info[:3]), search_workers=1, stop_monitors=1, random_seed=1964,
                        linearization_level=0, hint_conflict_limit=1000,
                        method='Space-only projection, then short full-model search under repeat-frequency '
                               'assumptions, then unrestricted full model with the same ciphertext-only hints. '
                               'A projected UNSAT is exact. Only SAT from the shortcut counts.',
                        accounting='Aggregate process CPU, including model builds and verification, measured '
                                   'with process_time. One sleeping monitor stops CP-SAT with 0.20 CPU s margin.',
                        enumeration_cpu_budget=ENUMERATION, pilot=PILOT, eye=EYE),
            decision=dict(toys='At least 24 exact matches including SAT and UNSAT, and every planted witness valid.',
                          pilot='At least 7 of 8 reset plants SAT. Controls do not gate the Eye input.',
                          eye_unsat='EXCLUDED exactly even if any controls cap.',
                          eye_sat='EXPLORATORY if at least 6 of 8 proved UNSAT in each control arm and '
                                  'every compared case resolves. Otherwise UNRESOLVED.',
                          caps='A capped Eye or a capped comparison remains UNRESOLVED unless Eye UNSAT is proved.',
                          alternatives='Only if EXPLORATORY. Enumerate complete legal assignments with s=0, '
                                       'ignore permutation of unused letter names, and write one rank transcript '
                                       'per class. Record simple unlabeled word and rank counts only.'),
            control_matching='Step 1961 Separator16 and W4 generator. Use its pinned template, check both '
                             'sides of all 18 windows against the prior synthetic signatures, preserve lengths, '
                             'exact prefix tree and zero doubles. Keep the first draw with no final space '
                             'in any body. The inherited space schedule can contain consecutive spaces '
                             'or long words. Those source properties are recorded separately.',
            plant_matching='Four EN/FI folded-to-ASCII word samples each. Seeded word draws, with three-letter '
                           'words used for the common prefix and literal copied window blocks. Greedily '
                           'try every window under the padded four-cell block layout. Fill remaining '
                           'cells with sampled words in range and allow a cut-off final word. '
                           'Draw legal decks until zero doubles. Record every kept location and pattern separately.',
            side_remark='For each published window report actual longest consecutive unequal run. '
                        'Only if the aligned source includes the same letters and spaces does the first '
                        'shared space force equality at every later cell. It is never a solver constraint.',
            access=dict(input=eye, prior_published=old_rule['geometry'],
                        prediction='Unexamined full reset feasibility for every body cell. No recovery run or named letters.'),
            seeds=dict(toys=seed('toys'), cases={arm:[seed(f'{arm}/{i}') for i in range(N)] for arm in ARMS}),
            template_sha256=old_pilot['synthetic_template_sha256'],
            pins={path:file_hash(path) for path in bindings})
    receipt('STAGE0', status='FROZEN', raw_eye_reads=0, rule_sha256=file_hash(relative(RULE)))


def verified():
    tick()
    frozen = read(RULE)
    assert all(file_hash(path) == expected for path, expected in frozen['pins'].items())
    assert read(OUT / 'STAGE0.json')['rule_sha256'] == file_hash(relative(RULE))
    return frozen


def stage1():
    frozen = verified()
    receipt('STAGE1_START', status='START', raw_eye_reads=0)
    rows = toys(frozen['seeds']['toys'], deadline(), tick)
    counts = dict(Counter(row['verdict'] for row in rows))
    assert len(rows) >= 24 and counts['SAT'] and counts['UNSAT']
    receipt('STAGE1', status='PASS', raw_eye_reads=0, counts=counts,
            supplied_known_key=sum(row['known_key'] for row in rows), rows=rows)


def word_profile(ranks, space):
    lengths = Counter()
    for row in ranks:
        age = 0
        for rank in row:
            if rank == space:
                lengths[age] += 1
                age = 0
            else:
                age += 1
        lengths[age] += 1
    return dict(word_lengths=dict(sorted(lengths.items())),
                empty_words=lengths[0], long_words=sum(v for l, v in lengths.items() if l > 12))


def stage2():
    frozen = verified()
    assert read(OUT / 'STAGE1.json')['status'] == 'PASS'
    receipt('STAGE2_START', status='START', raw_eye_reads=0)
    f = frame()
    template = load_template(CONTROL_DIR / 'generated/template.json', frozen['template_sha256'], f, tick)
    words = {lang:dictionary(path) for lang, path in CORPORA.items()}
    input_packets = {}
    answers = {}
    for arm in ARMS:
        for i, case_seed in enumerate(frozen['seeds']['cases'][arm]):
            tick()
            case = f'{arm}-{i+1:02}'
            if arm == 'reset':
                lang = 'EN' if i % 2 == 0 else 'FI'
                cipher, known, meta = plant(f, words[lang], case_seed, tick)
                meta['language'] = lang
                meta['matches_step1961_pattern'] = [
                    k+1 for k, (a, s, b, t, n) in enumerate(f.windows)
                    if (len(cipher[a][s:s+n]) == len(cipher[b][t:t+n]) and
                        same_pattern(cipher[a][s:s+n], template[2][k]) and
                        same_pattern(cipher[b][t:t+n], template[2][k]))]
            else:
                cipher, known, meta = control(f, arm, template, case_seed, tick)
            input_packets[case] = cipher
            answers[case] = dict(known=known, meta=meta)
    write(GEN / 'inputs.json', input_packets)
    write(GEN / 'known.json', answers)
    receipt('PILOT_INPUTS', status='SEALED', raw_eye_reads=0, n=len(input_packets),
            packets={case:digest(cipher) for case, cipher in input_packets.items()},
            answer_sha256=file_hash(relative(GEN / 'known.json')))
    del answers, known, meta, words, template

    rows, witnesses = {}, {}
    for case, cipher in input_packets.items():
        tick()
        row, witness = solve(cipher, RULES, PILOT['cpu_budget'], deadline(),
                             relax_budget=PILOT['relax_budget'], shortcut_budget=PILOT['shortcut_budget'])
        rows[case] = row
        if witness:
            witnesses[case] = witness
        write(GEN / f'{case}.json', row)
        print(case, row, flush=True)
    write(GEN / 'solver_witnesses.json', witnesses)
    sealed = receipt('PILOT_SOLVE', status='SEALED_BEFORE_SCORING', raw_eye_reads=0, rows=rows,
                     witness_sha256=file_hash(relative(GEN / 'solver_witnesses.json')))

    assert file_hash(relative(GEN / 'known.json')) == read(OUT / 'PILOT_INPUTS.json')['answer_sha256']
    answers = read(GEN / 'known.json')
    counts = {}
    for arm in ARMS:
        by_arm = {case:row for case, row in rows.items() if case.startswith(f'{arm}-')}
        frequencies = Counter(row['verdict'] for row in by_arm.values())
        counts[arm] = {name:frequencies[name] for name in ('SAT', 'UNSAT', 'CAPPED')}
        counts[arm]['CPU_seconds'] = round(sum(row['cpu_seconds'] for row in by_arm.values()), 6)
    diagnostics = {}
    for case, answer in answers.items():
        tick()
        reset = case.startswith('reset-')
        known, meta = answer['known'], answer['meta']
        if reset:
            accepted = Encoding(input_packets[case], RULES, full=True).check_known(known['known'], deadline())
            assert accepted == 'SAT', (case, accepted)
            meta['supplied_witness_in_CP'] = accepted
        diagnostics[case] = dict(**meta, source_profile=word_profile(known['ranks'], 0 if reset else 26))
    receipt('STAGE2', status='PASS' if counts['reset']['SAT'] >= 7 else 'FAIL',
            raw_eye_reads=0, counts=counts, matches=diagnostics,
            solver_receipt_sha256=file_hash(relative(OUT / 'PILOT_SOLVE.json')),
            witness_sha256=sealed['witness_sha256'])


def same_pattern(items, pattern):
    seen = {}
    return all(seen.setdefault(glyph, i) == p for i, (glyph, p) in enumerate(zip(items, pattern, strict=True)))


def window_reads(bodies, windows):
    rows = []
    for k, (i, s, j, t, width) in enumerate(windows, 1):
        equal = [p for p in range(width) if bodies[i][s+p] == bodies[j][t+p]]
        boundaries = [-1, *equal, width]
        begin, length = max(((a + 1, b - a - 1) for a, b in zip(boundaries, boundaries[1:])),
                            key=lambda interval: (interval[1], -interval[0]))
        rows.append(dict(window=k, coordinates=[i, s, j, t, width], equal_offsets=equal,
                         longest_unequal=length, earliest_start_in_window=begin))
    return rows


def simple_counts(transcript):
    counts = Counter(rank for row in transcript for rank in row)
    lengths = word_profile(transcript, 0)['word_lengths']
    return dict(rank_counts=dict(sorted(counts.items())), word_length_counts=lengths,
                distinct_ranks=len(counts), one_letter_words=lengths.get(1, 0),
                number_of_words=sum(lengths.values()))


def stage3():
    frozen = verified()
    pilot = read(OUT / 'STAGE2.json')
    assert pilot['status'] == 'PASS' and pilot['raw_eye_reads'] == 0
    assert read(OUT / 'STAGE1.json')['status'] == 'PASS'
    assert pilot['solver_receipt_sha256'] == file_hash(relative(OUT / 'PILOT_SOLVE.json'))
    tick()
    assert not (OUT / 'EYE_ACCESS.json').exists()
    receipt('STAGE3_START', status='START', raw_eye_reads=0)
    eye = frozen['access']['input']
    f = frame()
    receipt('EYE_ACCESS', status='SINGLE_FROZEN_READ', input=eye,
            rule_sha256=file_hash(relative(RULE)), pilot_sha256=file_hash(relative(OUT / 'STAGE2.json')))
    payload = (ROOT / eye['path']).read_bytes()
    assert sha1(f'blob {len(payload)}\0'.encode() + payload).hexdigest() == eye['frozen_blob']
    bodies = parse(payload, f)
    audit(bodies, f, 'anchors')
    windows = window_reads(bodies, f.windows)
    receipt('WINDOWS', status='COUNTED_FROM_SINGLE_READ', raw_eye_reads=1, windows=windows,
            no_identical_cells=sum(not w['equal_offsets'] for w in windows),
            max_unequal=max(w['longest_unequal'] for w in windows))

    row, witness = solve(bodies, RULES, EYE['cpu_budget'], deadline(),
                         relax_budget=EYE['relax_budget'], shortcut_budget=EYE['shortcut_budget'])
    if row['verdict'] == 'UNSAT':
        outcome = 'EXCLUDED'
    elif (row['verdict'] == 'SAT' and all(pilot['counts'][a]['UNSAT'] >= 6 for a in ARMS[1:]) and
          all(pilot['counts'][a]['CAPPED'] == 0 for a in ARMS)):
        outcome = 'EXPLORATORY'
    else:
        outcome = 'UNRESOLVED'
    relaxation = next((p['verdict'] for p in row['phases'] if p['phase'] == 'space_only'), None)
    if outcome == 'EXPLORATORY':
        write(OUT / 'EYE_WITNESS.json', witness)
    receipt('STAGE3', status=outcome, raw_eye_reads=1, full_or_projection_result=row,
            space_only=relaxation, counts=pilot['counts'], readable_text=False,
            witness_saved=outcome == 'EXPLORATORY')
    if outcome == 'EXPLORATORY':
        stage4(bodies)
    else:
        tick()
        receipt('STAGE4', status='SKIPPED_BY_RULE', raw_eye_reads=1, reason=outcome)


def stage4(bodies):
    tick()
    receipt('STAGE4_START', status='START', raw_eye_reads=1)
    stream = GEN / 'eye_transcripts.jsonl'
    profiles = Counter()
    with stream.open('x') as output:
        def save(index, witness):
            counts = simple_counts(witness['transcript'])
            output.write(json.dumps(dict(index=index, **witness, counts=counts), separators=(',', ':')) + '\n')
            profiles[(counts['distinct_ranks'], counts['one_letter_words'], counts['number_of_words'])] += 1

        stats = enumerate_solutions(bodies, RULES, ENUMERATION, deadline(), save)
    assert stream.stat().st_size or stats['count'] == 0
    receipt('STAGE4', status='COMPLETE' if stats['complete'] else 'CAPPED', raw_eye_reads=1,
            enumeration=stats, file=relative(stream), bytes=stream.stat().st_size,
            sha256=file_hash(relative(stream)),
            ranges=[dict(distinct_ranks=k[0], one_letter_words=k[1], words=k[2], classes=v)
                    for k, v in sorted(profiles.items())])


if __name__ == '__main__':
    {'freeze':freeze, 'toys':stage1, 'pilot':stage2, 'eye':stage3}[sys.argv[1]]()
