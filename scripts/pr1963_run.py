"""Freeze, rehearse and read one Noita protected-read test."""

from hashlib import sha1, sha256
from importlib.metadata import version
from math import comb, factorial, log2, sqrt
from secrets import randbits
from sys import argv, version_info
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time
from types import SimpleNamespace

from cz1759_model import prefix_lengths
from mk1961_practice import PROFILE_KEY_SEED, PROFILE_LAYOUT_SEED, SPACE, build_template
from nc1957_run import EYE, FRAME, ROOT, WINDOWS, digest, file_hash, frame, git, on_origin
from nc1957_run import parse, read, utc, write
from pr1963_checker import NAMES, VARIANT, describe, frozen_forks, intersections, reference
from pr1963_practice import ARMS, CONTROLS, PLANT, matched_source, panel, roundtrips

OUT = ROOT / 'results/protectedreads_1963_20261128'
PRIOR = 'results/markedcards_1961_20261128/STAGE0.json'
TRAILER = 'results/trailer_1960_20261128/'
FILES = tuple(f'scripts/pr1963_{name}.py' for name in ('checker', 'practice', 'run'))
PINS = (*FILES, FRAME, WINDOWS, PRIOR, TRAILER + 'SHORTLIST.md', TRAILER + 'EYE_FREEZE.json',
        'results/newclass_1957_20261127/EYE_ACCESS.json',
        *(f'scripts/{name}.py' for name in ('mk1961_practice', 'nc1957_run', 'nc1957_model',
          'nc1957_decks', 'nc1957_geometry', 'cz1759_model', 'ra1941_model', 'el1774_model',
          'nj1775_model', 'fm1577_common')))
START = read(OUT / 'START.json')
STAGE_NAMES = ('STAGE0', 'STAGE1', 'STAGE2', 'STAGE3')
PILOT_N = 50
GATE_N = 20
EXTRA_N = 200


def rel(name):
    return str((OUT / name).relative_to(ROOT))


def elapsed():
    return clock_gettime(CLOCK_UPTIME_RAW) - START['start_awake']


def prior_cpu():
    return sum(read(OUT / (stage + '.json'))['cpu_seconds'] for stage in STAGE_NAMES
               if (OUT / (stage + '.json')).exists())


CPU_BEFORE = prior_cpu()


def tick():
    if elapsed() >= START['hard_awake_seconds']:
        raise TimeoutError('7,200 awake second cap')
    if CPU_BEFORE + process_time() >= START['study_cpu_cap_seconds']:
        raise TimeoutError('1,500 aggregate research CPU second cap')


def checkpoint(name, **fields):
    tick()
    record = dict(utc=utc(), awake_seconds=round(elapsed(), 3),
                  cpu_seconds=round(process_time(), 6), **fields)
    write(OUT / (name + '.json'), record)
    print(name, record.get('status'), record['awake_seconds'], record['cpu_seconds'], flush=True)
    return record


def template_for(f):
    path = OUT / 'generated/template.json'
    if path.exists():
        source, readers, signatures = read(path)
        template = source, readers, list(map(tuple, signatures))
    else:
        template = build_template(f, tick)
        path.parent.mkdir(exist_ok=True)
        write(path, template)
    prior = read(ROOT / PRIOR)
    assert digest(template) == prior['synthetic_template_sha256']
    assert list(map(list, template[2])) == prior['local_equality_signatures']
    return template


def seed(label):
    return int.from_bytes(sha256(f'PR1963-v1/{label}'.encode()).digest()[:8], 'big')


def wilson(k, n):
    z = 1.959963984540054
    p = k / n
    mid = (p + z**2 / (2 * n)) / (1 + z**2 / n)
    radius = z * sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / (1 + z**2 / n)
    return [max(0.0, mid - radius), min(1.0, mid + radius)]


def measure(f, template, nodes, seeds, *, replay):
    rows = {arm: [] for arm in ARMS}
    expected = sorted((node['depth'], node['children']) for node in nodes)
    checker_agreement = 0
    for case_seed in seeds:
        tick()
        source = matched_source(f, template, case_seed, nodes)
        spaces = [body.count(SPACE) for body in source]
        fan_space_events = [
            [sum(source[i][node['depth'] + offset] == SPACE for i in node['members'])
             for offset in (0, 1)] for node in nodes]
        for arm in ARMS:
            bodies, detected_windows = panel(arm, f, template, source, case_seed, replay=replay)
            matches = intersections(bodies, nodes)
            independent_geometry, independent_matches = reference(bodies)
            checker_agreement += independent_geometry == expected and independent_matches == matches
            rows[arm].append(dict(sheet_sha256=digest(bodies), source_sha256=digest(source),
                                  spaces=spaces, fan_space_events=fan_space_events,
                                  detected_windows=detected_windows, witness_pairs=len(matches),
                                  violating_forks=len({(d, first) for d, first, *_ in matches})))
    summary = {}
    for arm, cases in rows.items():
        k = sum(row['witness_pairs'] > 0 for row in cases)
        n = len(cases)
        summary[arm] = dict(violations=k, n=n, rate=k/n, wilson_95=wilson(k, n),
                            max_witness_pairs=max(row['witness_pairs'] for row in cases))
    return rows, summary, checker_agreement


def verify(*names):
    tick()
    frozen = read(OUT / 'RULE.json')
    assert all(file_hash(path) == pin for path, pin in frozen['sources'].items())
    origin = on_origin(rel('START.json'), rel('RULE.json'), *FILES, *(rel(name) for name in names))
    return frozen, origin


def pilot():
    checkpoint('STAGE0_START', status='START', raw_eye_reads=0)
    prior = read(ROOT / (TRAILER + 'EYE_FREEZE.json'))['input']
    assert prior['path'] == EYE
    assert git('rev-parse', f"{prior['prior_commit']}:{EYE}") == prior['frozen_blob']
    f = frame()
    nodes = frozen_forks(f)
    seeds = [seed(f'pilot/{i}') for i in range(PILOT_N)]
    checkpoint(
        'RULE', status='FROZEN_BEFORE_PILOT', variant=VARIANT,
        sources={path: file_hash(path) for path in PINS}, eye=prior, raw_eye_reads=0,
        lengths=f.lengths, windows=f.windows, published_pair_depths=f.forks, fork_nodes=nodes,
        names=NAMES, pilot_seeds=seeds, synthetic_profile_seeds=[PROFILE_KEY_SEED, PROFILE_LAYOUT_SEED],
        totals={key: sum(n[key] for n in nodes)
                for key in ('cross_branch_pairs', 'all_descendant_pairs')},
        framing='Strip CSV index zero. Body clock zero is CSV index one. Keep every other glyph.',
        shape='At each branching prefix of length d, compare the whole descendant sets at clocks '
              'd and d+1, then d+1 and d+2. Cross-branch counts include both body orientations '
              'for both depth pairs. Whole-set checks also cover same-child and same-body pairs. '
              'On zero-double inputs, nonbranching shared prefixes are redundant: if the '
              'earlier layer has one glyph, a repeat would be an adjacent double in one body. '
              'If the second layer branches, its comparison with the third is the first pair '
              'at the child fork.',
        proof='With a common reset and deterministic bijective readers and updates, an identical '
              'glyph prefix determines a common state D. Read R, then use D_next[r]=D[1+P(r)] '
              'modulo 83 for a space, with identity P otherwise. Fixing R yields the second '
              'image D(R+1); fixing R and R+1 yields the third image D(R+2), even for two '
              'spaces. Consecutive images are disjoint because R has no adjacent sites.',
        looser_guard='Fixing R alone protects the first pair. In a second-pair witness the '
                     'late endpoint must be in the child that emitted space at the fork, since '
                     'an ordinary first update would give D(R+2) there. The looser guard '
                     'also fails if second-pair witnesses at one fork place late endpoints '
                     'in multiple children. Read this from the same witnesses.',
        matching='Replay the Step 1961 synthetic template and 18 equality signatures. Use one '
                 'identical source per three arms, with the 1961 common clock-one space and '
                 '20% late schedule. Add a 20% space opportunity per eligible child at fork '
                 'clock 2 (both children) and clock 5 (W2/W3), mutually exclusive at each '
                 'fork. At clock 6 add independent 20% opportunities in W2/W3. Those leaves '
                 'have no window and no window crosses the clock-2 fork. W4 reuses the 1961 '
                 'key builder. Separator16 arms use uniform width-16 support and derangement '
                 'conditional on no doubles, with the support restriction only in the plant.',
        gate='Pilot stops if a guarded sheet violates or if no control violates. '
             'After the pilot push, draw 20 fresh paired '
             'seeds and a fresh extra-round-trip seed. First round-trip 200 fresh guarded '
             'messages, then require guarded 20/20 and checker agreement on all 60 sheets. '
             'Control rates and Wilson 95% intervals are descriptive.',
        verdict='Any Eye overlap is EXCLUDED exactly. A clean Eye is CONSISTENT, EXPLORATORY '
                'under rule 5 and earns one powered follow-up if unguarded Separator16 '
                'violates on at least 25/50 pilot sheets. Otherwise a clean Eye is UNRESOLVED.',
        runtime=dict(python=list(version_info[:3]), ortools=version('ortools'), workers=1))
    template = template_for(f)
    rows, summary, agree = measure(f, template, nodes, seeds, replay=False)
    passed = (summary[PLANT]['violations'] == 0 and
              any(summary[arm]['violations'] for arm in CONTROLS))
    checkpoint('STAGE0', status='PASS' if passed else 'FAIL', raw_eye_reads=0,
               summaries=summary, cases=rows, checker_agreement=agree, checker_sheets=len(ARMS)*PILOT_N,
               synthetic_template_sha256=digest(template), rule_sha256=file_hash(rel('RULE.json')),
               local_equality_signatures=template[2],
               clean_eye_verdict=('CONSISTENT, EXPLORATORY' if summary['Separator16']['violations'] >= 25
                                  else 'UNRESOLVED'))


def audit_checker():
    examples = [
        ([[1, 3, 5], [2, 4, 6]], 0, False),
        ([[1, 3, 5], [2, 5, 7]], 1, False),
        ([[1, 3, 4], [2, 4, 3]], 2, True),
        ([[1, 3, 5], [2, 1, 7]], 1, True),
    ]
    toy = SimpleNamespace(lengths=(3, 3), forks=((0, 1, 0),))
    nodes = frozen_forks(toy)
    for bodies, expected_count, looser_excluded in examples:
        matches = intersections(bodies, nodes)
        assert matches == reference(bodies)[1] and len(matches) == expected_count
        assert any(x['excludes_outside_R_only'] for x in describe(nodes, matches)) == looser_excluded
    return len(examples)


def gate():
    frozen, origin = verify('STAGE0.json')
    calibration = read(OUT / 'STAGE0.json')
    assert calibration['status'] == 'PASS'
    assert calibration['rule_sha256'] == file_hash(rel('RULE.json'))
    seeds = [randbits(64) for _ in range(GATE_N)]
    extra_seed = randbits(64)
    assert len(set(seeds + [extra_seed] + frozen['pilot_seeds'])) == GATE_N + 1 + PILOT_N
    checkpoint('STAGE1_START', status='AFTER_PILOT_PUSH', origin=origin, raw_eye_reads=0,
               seeds=seeds, roundtrip_seed=extra_seed)
    f = frame()
    fixtures = audit_checker()
    extra = roundtrips(f, extra_seed, EXTRA_N, tick)
    template = template_for(f)
    assert digest(template) == calibration['synthetic_template_sha256']
    rows, summary, agree = measure(f, template, frozen['fork_nodes'], seeds, replay=True)
    passed = summary[PLANT]['violations'] == 0 and agree == len(ARMS)*GATE_N
    checkpoint('STAGE1', status='PASS' if passed else 'FAIL', raw_eye_reads=0,
               summaries=summary, cases=rows, checker_agreement=agree, checker_sheets=len(ARMS)*GATE_N,
               checker_toy_cases=fixtures, extra_roundtrips=extra,
               sheet_roundtrips={arm: len(f.lengths)*GATE_N for arm in ARMS},
               bindings={name: file_hash(rel(name)) for name in
                         ('RULE.json', 'STAGE0.json', 'STAGE1_START.json')})


def eye():
    frozen, origin = verify('STAGE0.json', 'STAGE1_START.json', 'STAGE1.json')
    gate_result = read(OUT / 'STAGE1.json')
    assert gate_result['status'] == 'PASS'
    assert all(file_hash(rel(name)) == pin for name, pin in gate_result['bindings'].items())
    assert not (OUT / 'EYE_ACCESS.json').exists()
    checkpoint('STAGE2_START', status='AFTER_GATE_PUSH', origin=origin, raw_eye_reads=0)
    f = frame()
    checkpoint('EYE_ACCESS', status='SINGLE_FROZEN_READ', origin=origin, input=frozen['eye'])
    payload = (ROOT / EYE).read_bytes()
    assert sha1(f'blob {len(payload)}\0'.encode() + payload).hexdigest() == frozen['eye']['frozen_blob']
    bodies = parse(payload, f)
    assert prefix_lengths(bodies) == list(f.forks)
    assert all(a != b for body in bodies for a, b in zip(body, body[1:]))
    nodes = frozen['fork_nodes']
    matches = intersections(bodies, nodes)
    findings = describe(nodes, matches)
    calibration = read(OUT / 'STAGE0.json')
    checkpoint('STAGE2', status='EXCLUDED' if findings else calibration['clean_eye_verdict'],
               variant=VARIANT, origin=origin, raw_eye_reads=1, strings_decoded=0,
               fork_count=len(nodes), **frozen['totals'], violating_forks=findings,
               witness_pairs=len(matches),
               excludes_outside_R_only=any(n['excludes_outside_R_only'] for n in findings),
               matched_pilot=calibration['summaries'], matched_gate=gate_result['summaries'])


def handoff():
    checkpoint('STAGE3_START', status='START')
    observed = read(OUT / 'STAGE2.json') if (OUT / 'STAGE2.json').exists() else None
    if observed is None:
        status = 'GATED'
        solver = 'Keep both support guards open. The practice gate did not release the Eye reading.'
        details = {}
    elif observed['status'] == 'EXCLUDED':
        status = 'EXCLUDED'
        looser_excluded = observed['excludes_outside_R_only']
        solver = ('Exclude width-16 support outside R alone as well as outside R union (R+1).'
                  if looser_excluded else
                  'Exclude width-16 support outside R union (R+1). Support outside R alone remains open.')
        details = dict(excludes_outside_R_only=looser_excluded)
    else:
        status = observed['status']
        reader_choices = 83 * comb(55, 26) * factorial(26)
        derangements = sum((-1)**k * (factorial(16)//factorial(k)) for k in range(17))
        bits = log2(factorial(83) * reader_choices * comb(29, 16) * derangements)
        details = dict(guarded_key_bits=bits, saved_vs_652=652-bits,
                       exact_support_savings=log2(comb(83, 16) / comb(29, 16)))
        solver = (f'{status}. Optionally constrain the 16 space sites to avoid R and R+1, '
                  f'leaving C(29,16) choices and saving {652-bits:.2f} bits against 652.')
    checkpoint('STAGE3', status=status, solver=solver, research_cpu_seconds=round(
        CPU_BEFORE + process_time(), 6), **details)


if __name__ == '__main__':
    {'pilot': pilot, 'gate': gate, 'eye': eye, 'handoff': handoff}[argv[1]]()
