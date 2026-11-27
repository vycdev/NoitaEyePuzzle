"""Frozen stages for the Noita opening-space schedule census."""

from collections import Counter
from hashlib import sha1, sha256
import json
import os
from pathlib import Path
import sys
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time
from types import ModuleType
import gc

from mk1961_practice import build_template
from nc1957_model import Frame, audit
from nc1957_run import NAMES, ROOT, digest, file_hash, git, on_origin, parse, read, utc, write
from os1967_cases import ARMS, CORPORA, KS, control, plant, prior, space_masks, words
from os1967_filter import Census, statistics
from os1967_toys import toy_checks


OUT = ROOT / 'results/opensched_1967_20261128'
GEN = OUT / 'generated'
SOURCE_RULE = 'results/markedcards_1961_20261128/RULE.json'
EYE_PIN = 'results/spacereset_1964_20261128/EYE_ACCESS.json'
OWN = tuple(f'scripts/os1967_{name}.py' for name in ('cases', 'filter', 'run', 'toys', 'handoff'))
PINS = (*OWN, 'results/opensched_1967_20261128/PROOF.md', SOURCE_RULE, EYE_PIN, *CORPORA.values(),
        *(f'scripts/{name}.py' for name in ('mk1961_practice', 'nc1957_decks', 'nc1957_geometry',
          'nc1957_model', 'nc1957_run', 'cz1759_model', 'el1774_model', 'fm1577_common',
          'nj1775_model', 'ra1941_model')))
INPUTS = GEN / 'practice.json'
HARD_SHEET = 120
HARD_EYE = 1800
ORIGINAL = '8b53924ef8a4a0b4c04adb7ae66f320b47079dda'


def awake():
    return clock_gettime(CLOCK_UPTIME_RAW) - read_clock['awake_anchor']


def tick():
    if awake() >= read_clock['hard_awake_seconds']:
        raise TimeoutError('Three-hour measured awake cap')


def receipt(name, **items):
    row = dict(utc=utc(), awake_seconds=round(awake(), 3),
               stage_process_cpu_seconds=round(process_time(), 6), **items)
    write(OUT / f'{name}.json', row)
    print(name, row.get('status'), row['awake_seconds'], flush=True)
    return row


def seed(label):
    return int.from_bytes(sha256(f'opensched-1967-v1/{label}'.encode()).digest()[:8], 'big')


def setup(frozen):
    geometry = frozen['geometry']
    return Frame(tuple(geometry['lengths']), tuple(map(tuple, geometry['forks'])),
                 tuple(map(tuple, geometry['windows'])))


def freeze():
    from ortools import __version__ as ortools_version

    tick()
    receipt('STAGE0_START', status='START', raw_eye_reads=0)
    corpora = {lang: words(ROOT / path) for lang, path in CORPORA.items()}
    table = {arm: prior(corpora[arm[:2]], int(arm[2:])) for arm in ARMS}
    eye = read(ROOT / EYE_PIN)['input']
    assert eye['path'] == 'data/derived/trigrams.csv'
    assert git('rev-parse', f"{eye['prior_commit']}:{eye['path']}") == eye['frozen_blob']
    old = read(ROOT / SOURCE_RULE)
    receipt('RULE', status='FROZEN_BEFORE_SYNTHETIC_AND_EYE', raw_eye_reads=0,
            law='Fixed reset and injective fixed readers, cyclically nonadjacent in 83 slots. '
                'Read then advance left once; only space then applies a fixed 16-slot derangement.',
            filter='Exact necessary tests: word caps and no empty words; identical glyph-prefix '
                   'nodes share the space bit. Bodies with identical previous space clocks '
                   'form an anchor. At each clock the space subset is empty or exactly one '
                   'entire observed glyph class. Within that anchor (including reads that '
                   'leave it), a glyph cannot occur at neighboring ages, and cannot be named '
                   'space at two different ages. No constraints between anchor coordinates '
                   'or common hidden move are fitted. After a space, its descendant anchor '
                   'starts fresh for purposes of this relaxation.',
            framing='Drop one frame per body. Start at first body letter with zero completed '
                    'letters. Include k cells; allow last word to be cut at k. Report offsets zero-based.',
            k=KS, arms=ARMS, prior=table,
            prior_rule='Public Kalevala EN/FI within Gutenberg markers, lowercase NFKD, remove '
                       'combining marks, use maximal ASCII letter tokens. Add one per admitted '
                       'length. Truncate to the arm before computing age-conditional stop/stay. '
                       'Convert hazards to nearest integer base-0.8 log costs. Count costs once '
                       'per distinct glyph-prefix node. Normalize to the word-constrained prefix '
                       'tree with no extra glyph constraints; present count and prior-mass ratios.',
            count='Exact DFS on the space-history tree with memoized independent child factors '
                  'and prefix-only baseline. Pack score-bin counts as arbitrary-precision '
                  'polynomials with carry-free digits. Rank by increasing cost, then DFS edge '
                  'order (continue all first, then sorted glyph labels), then ascending compatible '
                  'first-child score, then Cartesian order with last child varying fastest. '
                  'Handoff glyph labels are canonicalized by one body-major scan before any ranking, '
                  'on practice and Eyes. Exact rational 50/90 thresholds.',
            equalities='Report same glyph at same clock under equal histories and every pair '
                       'whose reader offsets from space match because their glyphs are pinned '
                       'by a space elsewhere in their own anchor, including space itself.',
            caps=dict(awake_seconds=10800, workers=1, cpu_seconds_per_sheet_all_counts=HARD_SHEET,
                      cpu_seconds_for_entire_eye_stage=HARD_EYE,
                      fit_cpu_seconds_per_sheet_arm_clock=13.0,
                      eye_cpu_seconds_per_arm_clock=199.0),
            reading_rule='Zero complete schedules exactly excludes within the model and length '
                         'range regardless of control performance. Positive counts size a '
                         'portfolio; call exploratory support only if both control families '
                         'have at least six exact zeros among eight at that k. Capped is unknown '
                         'and never a zero. Report less than tenfold count or prior mass cuts.',
            cases=dict(toy_decks=36, toy_seed=seed('toys'), plants_per_language=4,
                       controls_per_family=8,
                       controls='W4 legacy step 1961 protected profile; L1249 uses independent '
                                'legal letter rows on the same generator’s synthetic source, '
                                'matching the opening tree, lengths and zero doubles. Measure '
                                'literal retention of synthetic window signatures. Legacy controls '
                                'are not sourced from the length prior.'),
            seeds={kind: [seed(f'{kind}/{i}') for i in range(n)] for kind, n in
                   (('EN', 4), ('FI', 4), ('W4', 8), ('L1249', 8))},
            runtime=dict(python=sys.version.split()[0], ortools=ortools_version),
            eye=eye, geometry=old['geometry'],
            prior_eye_exposure='Published opening tree, lengths, windows and facts through 155; '
                               'the new schedule census is unexamined. This is a structural '
                               'necessary-condition screen without letter guesses or Eye key fitting.',
            owned=['scripts/os1967_*.py', 'results/opensched_1967_20261128/',
                   'notes/OPENSCHED_20261128.md', 'notes/EYE_FACTS.md fact 156',
                   'notes/pending/step1967_IDEAS_ROWS.md'],
            pins={path: file_hash(path) for path in PINS})
    receipt('STAGE0', status='FROZEN_NEEDS_ORIGIN', raw_eye_reads=0,
            rule_sha256=file_hash(OUT.relative_to(ROOT) / 'RULE.json'))


def refreeze():
    tick()
    receipt('REFREEZE', status='IMPLEMENTATION_ONLY_FROZEN_BEFORE_EYE', raw_eye_reads=0,
            original_commit=ORIGINAL,
            original_rule_sha256=file_hash(OUT.relative_to(ROOT) / 'RULE.json'),
            original_pilot=dict(status='INTERRUPTED_BY_EXECUTOR_BEFORE_EYE', complete_sheets=3,
                                sheets_cpu=[43.227, 43.436, 48.986],
                                cause='Long runs of empty score bins and distinguishable but '
                                      'equivalent history states hit the per-count CPU caps.'),
            changes='Move the adjacent-age check to the incoming arc. Forget previously used '
                    'space glyphs absent from all remaining reads of this anchor. Index the '
                    'lowest occupied degree separately and cache repeat exact products. '
                    'Use one carry-free digit per coefficient sized to exceed 2 to the '
                    'number of prefix nodes. No prefix node can belong to two subtrees '
                    'because identical glyph prefixes have identical space histories. '
                    'Rules, prior, seeds, tie order and official caps are unchanged. '
                    'Repeat correctness and replay the same practice packets to verify agreement.',
            pins={path: file_hash(path) for path in OWN})


def verify():
    tick()
    rule = OUT.relative_to(ROOT) / 'RULE.json'
    amendment = OUT.relative_to(ROOT) / 'REFREEZE.json'
    origin = on_origin(str(rule), str(amendment), *OWN)
    frozen = read(OUT / 'RULE.json')
    revised = read(ROOT / amendment)
    assert revised['original_commit'] == ORIGINAL
    assert file_hash(rule) == revised['original_rule_sha256']
    pins = {**frozen['pins'], **revised['pins']}
    assert all(file_hash(p) == sha for p, sha in pins.items())
    return origin, frozen


def opening_labels(body):
    labels = {}
    return [[labels.setdefault(g, len(labels)) for g in row[:max(KS)]] for row in body]


def stage1():
    origin, frozen = verify()
    receipt('STAGE1_OPT_START', status='START', frozen_on_origin=origin, raw_eye_reads=0)
    toys = toy_checks(frozen['cases']['toy_seed'], tick)
    f = setup(frozen)
    template = build_template(f, tick)
    corpora = {lang: words(ROOT / path) for lang, path in CORPORA.items()}
    packets = []
    sound = []
    for kind, seeds in frozen['seeds'].items():
        for i, draw in enumerate(seeds):
            tick()
            is_plant = kind in corpora
            cipher, ranks, info = (plant(f, corpora[kind], draw, tick) if is_plant
                                   else control(f, kind, template, draw, tick))
            visible = opening_labels(cipher)
            tag = f'{kind}-{i + 1}'
            packet = dict(tag=tag, kind=kind, glyphs=visible, info=info, source_masks=space_masks(ranks, max(KS)),
                          cipher_sha256=digest(cipher), opening_sha256=digest(visible))
            packets.append(packet)
            if is_plant:
                for k in KS:
                    glyphs = [row[:k] for row in visible]
                    masks = space_masks(ranks, k)
                    for arm in ARMS:
                        census = Census(glyphs, frozen['prior'][arm]['costs'], tick)
                        passed = census.contains(masks)
                        census.clear()
                        sound.append(dict(tag=tag, k=k, arm=arm, admitted=passed))
                        if not passed:
                            receipt('STAGE1_OPT', status='STOP_PRUNED_PLANT', checks=sound, toys=toys)
                            raise RuntimeError(f'Pruned true schedule on {tag} {k} {arm}')
    assert packets == read(INPUTS)
    comparisons = compare_original(packets, frozen)
    receipt('STAGE1_OPT', status='PASS', raw_eye_reads=0, toy_decks=len(toys),
            toy_survivor_sets=toys, planted_membership=sound, exact_original_matches=comparisons,
            practice_sha256=file_hash(INPUTS.relative_to(ROOT)),
            cases=[{key: packet[key] for key in ('tag', 'cipher_sha256', 'opening_sha256', 'info')}
                   for packet in packets])


def compare_original(packets, frozen):
    original = ModuleType('os1967_filter_original')
    exec(compile(git('show', f'{ORIGINAL}:scripts/os1967_filter.py'), 'original', 'exec'),
         original.__dict__)
    compared = []
    for packet in (packets[0], packets[4], packets[8], packets[16]):
        k = 12
        glyphs = [row[:k] for row in packet['glyphs']]
        masks = [m & ((1 << k) - 1) for m in packet['source_masks']]
        for arm in ARMS:
            costs = frozen['prior'][arm]['costs']
            pair = [make(glyphs, costs, tick) for make in (Census, original.Census)]
            first, old = pair
            assert first.coefficients(first.roots) == old.coefficients(old.roots)
            assert first.rank(masks) == old.rank(masks)
            for c in pair:
                c.clear()
            compared.append(dict(tag=packet['tag'], k=k, arm=arm, coefficients_and_rank=True))
    return compared


def solve(glyphs, costs, cap, masks=None):
    started = process_time()

    def check():
        tick()
        if process_time() >= cap:
            raise TimeoutError('CPU cap')

    census = Census(glyphs, costs, check)
    baseline = Census(glyphs, costs, check, filtered=False)
    try:
        result = statistics(census, baseline)
        if masks is not None:
            result['true_rank'] = census.rank(masks)
            result['true_cost'] = census.score(masks)
            assert result['true_rank'] is not None
            result['source_valid_word_prefix'] = True
        result['status'] = 'DONE'
    except TimeoutError:
        result = dict(status='CAPPED')
    finally:
        census.clear()
        baseline.clear()
        gc.collect()
    return dict(result, cpu_seconds=round(process_time() - started, 6))


def stage2():
    origin, frozen = verify()
    correctness = read(OUT / 'STAGE1_OPT.json')
    assert correctness['status'] == 'PASS'
    assert file_hash(INPUTS.relative_to(ROOT)) == correctness['practice_sha256']
    receipt('STAGE2_OPT_START', status='START', frozen_on_origin=origin, raw_eye_reads=0)
    cap_per = frozen['caps']['fit_cpu_seconds_per_sheet_arm_clock']
    rows = []
    for packet in read(INPUTS):
        sheet_clock = process_time()
        kind = packet['kind']
        for k in KS:
            for arm in ARMS:
                tick()
                masks = [mask & ((1 << k) - 1) for mask in packet['source_masks']]
                glyphs = [row[:k] for row in packet['glyphs']]
                cap = min(process_time() + cap_per, sheet_clock + HARD_SHEET)
                result = solve(glyphs, frozen['prior'][arm]['costs'], cap,
                               masks if kind in CORPORA else None)
                if kind not in CORPORA:
                    reading = Census(glyphs, frozen['prior'][arm]['costs'], tick, filtered=False)
                    result['source_valid_word_prefix'] = reading.score(masks) is not None
                    reading.clear()
                rows.append(dict(tag=packet['tag'], kind=kind, k=k, arm=arm, **result))
        print(packet['tag'], round(process_time() - sheet_clock, 3), flush=True)
    controls = []
    for k in KS:
        for arm in ARMS:
            counts = Counter(r['kind'] for r in rows if r['k'] == k and r['arm'] == arm
                             and r['status'] == 'DONE' and r['survivors'] == 0)
            controls.append(dict(k=k, arm=arm, W4=counts['W4'], L1249=counts['L1249'],
                                 powered=all(counts[kind] >= 6 for kind in ('W4', 'L1249'))))
    receipt('STAGE2', status='SEALED', raw_eye_reads=0, control_zero_counts=controls,
            solve_cpu_seconds=round(sum(r['cpu_seconds'] for r in rows), 6), rows=rows)


def stage3():
    origin, frozen = verify()
    pilot = read(OUT / 'STAGE2.json')
    assert pilot['status'] == 'SEALED' and not pilot['raw_eye_reads']
    assert not (OUT / 'EYE_ACCESS.json').exists()
    spent = process_time()
    receipt('STAGE3_START', status='START', frozen_on_origin=origin, raw_eye_reads=0)
    receipt('EYE_ACCESS', status='SINGLE_FROZEN_READ', input=frozen['eye'],
            pilot_sha256=file_hash(OUT.relative_to(ROOT) / 'STAGE2.json'))
    payload = (ROOT / frozen['eye']['path']).read_bytes()
    assert sha1(f'blob {len(payload)}\0'.encode() + payload).hexdigest() == frozen['eye']['frozen_blob']
    f = setup(frozen)
    bodies = parse(payload, f)
    audit(bodies, f, False)
    visible = opening_labels(bodies)
    rows = []
    cap_per = frozen['caps']['eye_cpu_seconds_per_arm_clock']
    for k in KS:
        for arm in ARMS:
            tick()
            costs = frozen['prior'][arm]['costs']
            cap = min(process_time() + cap_per, spent + HARD_EYE)
            result = solve([b[:k] for b in visible], costs, cap)
            powered = next(r['powered'] for r in pilot['control_zero_counts']
                           if r['k'] == k and r['arm'] == arm)
            verdict = ('UNKNOWN_CAP' if result['status'] == 'CAPPED' else
                       'EXCLUDED_LENGTH_RANGE' if result['survivors'] == 0 else
                       'EXPLORATORY_SUPPORT' if powered else 'PORTFOLIO_ONLY')
            rows.append(dict(k=k, arm=arm, reading=verdict, **result))
            print(k, arm, result, flush=True)
    write(OUT / 'HANDOFF.json', dict(body_order=NAMES, cell_index='zero-based after frame',
                                     canonical_openings=visible,
                                     rankings={a: frozen['prior'][a]['costs'] for a in ARMS},
                                     census=rows))
    receipt('STAGE3', status='SEALED', raw_eye_reads=1, rows=rows,
            eye_cpu_seconds=round(process_time() - spent, 6), named_letters=0, readable_text=False)


read_clock = read(OUT / 'START.json')


if __name__ == '__main__':
    assert os.environ.get('OPENBLAS_NUM_THREADS') == '1' and os.environ.get('OMP_NUM_THREADS') == '1'
    {'freeze': freeze, 'refreeze': refreeze, 'correctness': stage1, 'pilot': stage2, 'eye': stage3}[sys.argv[1]]()
