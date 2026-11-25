"""Run the frozen practice pilot and its gated public Eye layout measurement."""

from collections import Counter
from hashlib import sha256
import json
from math import comb, log2
import subprocess
import sys
from random import Random
from statistics import median
from time import process_time

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / 'results/readerset_1771_20261125'
WORK = ROOT / 'generated/readerset_1771'
REL = OUT.relative_to(ROOT)
SOLVE_SECONDS = 14
CENSUS_SECONDS = 600
PER_CELL = 10
HARD = 10_800


def elapsed():
    passed = awake() - read(OUT / 'START.json')['start_awake']
    if not 0 <= passed < HARD:
        raise TimeoutError(f'Task awake deadline reached at {passed:.3f}s')
    return passed


def record(name, **fields):
    path = OUT / f'{name}.json'
    if path.exists():
        raise FileExistsError(path)
    row = dict(utc=utc(), awake_seconds=round(elapsed(), 3),
               cpu_seconds=round(process_time(), 3), **fields)
    write(path, row)
    print(name, row.get('status', ''), row['awake_seconds'], flush=True)
    return row


def start(name, **fields):
    return record(name + '_START', status='RUNNING', free_bytes=free_disk(), **fields)


def git(*args):
    return subprocess.check_output(['git', *args], cwd=ROOT, timeout=45, text=True).strip()


def bits(frame):
    from rr1769_measure import geometry

    pairs = [tuple(x) for x in frame['opening_pairs']]
    levels = geometry(pairs, max(DEPTHS))
    layout = log2(comb(N - 1, READERS - 1))
    cost = log2(N / READERS)
    rows = {}
    for depth in DEPTHS:
        places = sum(map(len, levels[:depth]))
        distinct = N * (1 - (1 - 1 / N)**places)
        estimate = (places - distinct) * cost
        rows[str(depth)] = dict(trie_emissions=places, gross_bits=places * cost,
                                expected_distinct_glyphs=distinct, net_bits=estimate,
                                retain=estimate >= layout + 20)
    previous = read(ROOT / OLD_18)['counts']
    assert rows['18']['trie_emissions'] == previous['trie_emissions'] == 69
    return dict(layout_bits=layout, unit_vote_bits=cost, margin_bits=20, depths=rows,
                released=[int(d) for d, row in rows.items() if row['retain']],
                published_eye18={k: previous[k] for k in ('trie_emissions', 'restricted', 'empty')},
                basis='Real published trie node counts. Plug-in occupancy E[D]=83*(1-(82/83)^M) under uniform glyphs; charge one free translated first sighting per expected glyph. Optimistic per-repeat information log2(83/27), no adjustment for same-clock duplicates, dependent sightings or perturbations. Planning estimate, not a bit bound or a new Eye read.')


def tiny_checks():
    def row(n, count, index):
        rng = Random(1771 + index)
        bank = rng.sample(range(n), count)
        sites = rng.sample(range(n), 3)
        hits = Counter()
        for g, site in enumerate(sites):
            for s in rng.sample(bank, min(3, count)):
                hits[g, (site - s) % n] += 1 + rng.randrange(2)
        if index % 2:
            for t in rng.sample(range(n), count + 2):
                hits[0, t] += 1
        return Problem(n, count, hits)

    checks = []
    for i, (n, count) in enumerate(((11, 3), (11, 3), (13, 4), (13, 4),
                                   (17, 6), (17, 6))):
        elapsed()
        problem = row(n, count, i)
        minimum, layouts = exhaustive(problem)
        result = problem.solve(20)
        assert result['lower'] == result['upper'] == minimum
        found, complete = enumerate_layouts(problem, minimum, 70, result['bank'])
        assert complete and found == layouts
        checks.append(dict(cards=n, readers=count, optimum=minimum, layouts=len(found)))
    # Distinct prefix nodes may yield the same glyph and clock independently.
    assert sightings([[0, 1, 4], [0, 2, 4], [0, 1, 4]], 3) == Counter(
        {(0, 0): 1, (1, 1): 1, (2, 1): 1, (4, 2): 2})
    return checks


def check():
    start('STAGE0', eye_reads=0, calibration_draws=0)
    setup = Practice(book_specs(), elapsed)
    controls = []
    for language in LANGUAGES:
        for i in range(2):
            label = f'control/{language}/{i}'
            text, src = setup.source('calibration', language, i, label, rr1769_run.seed)
            for law in (*LAWS, 'pure', 'pure-generic'):
                tag = f'{label}/{law}'
                cipher, key = setup.draw(law, text, tag, rr1769_run.seed)
                if law in (*LAWS[:4], 'pure'):
                    assert setup.generator.plant(law, text, tag) == (cipher, key['q'])
                stats = setup.inspect(cipher)
                true_bank = set(key['readers'])
                zero_proofs = []
                if law.startswith('pure'):
                    places = {g: s for s, g in enumerate(key['q'])}
                    for body, tokens in zip(cipher, text, strict=True):
                        for t, (g, letter) in enumerate(zip(body, tokens, strict=True)):
                            assert places[g] == (key['readers'][letter] + t) % N
                    for depth in (18, 36, 72):
                        problem = Problem(N, READERS, sightings(cipher, depth))
                        shift = min(true_bank)
                        bank = {(s - shift) % N for s in true_bank}
                        sites = {g: (places[g] - shift) % N for g in problem.glyphs}
                        assert problem.value(bank, sites) == problem.fixed(bank)[0] == 0
                        if depth == 18:
                            # CP-SAT must also accept the planted bank itself.
                            model, reader, _ = problem.model((0, bank, sites), target=0)
                            for s, x in enumerate(reader):
                                model.add(x == (s in bank))
                            from ortools.sat.python import cp_model
                            solver = cp_model.CpSolver()
                            solver.parameters.num_workers = 1
                            solver.parameters.max_time_in_seconds = 10
                            assert solver.solve(model) == cp_model.OPTIMAL
                        zero_proofs.append(depth)
                controls.append(dict(tag=tag, book=src['book'], stats=stats,
                                     ciphertext_sha256=rows_digest(cipher),
                                     known_R_optimal_depths=zero_proofs, round_trip_cells=1027))

    budget = bits(setup.frame)
    exact = tiny_checks()
    assert elapsed() < read(OUT / 'START.json')['stage0_awake_seconds']
    record('STAGE0', status='PASS', eye_reads=0, calibration_draws=0,
           ledger=dict(commit=git('rev-parse', 'HEAD'), exact_repeat=False,
                       sources=['notes/IDEAS.md', 'data/research-map.json', 'notes/EYE_FACTS.md'],
                       nearby={
                           'clocked-83-cycle-small-codebook': 'Hard all-clock lower bound on four selected glyphs from eight bodies. Same shift-membership equation; no early soft miss count or practice-calibrated arbitrary-bank fit.',
                           '1273 TCSYNC': 'Exact formulation with supplied plaintext and freely assigned letter offsets on synthetic data; measured consensus bounds, not the near-reset ciphertext-only objective.',
                           '1323 READERSTEP and SHORTGAP': 'Return depletion for fixed regular layouts, no min-violation fit.',
                           '1580, 1585': 'Supplied-letter W4 refuters across a specified bank family.',
                           '1626': 'Supplied reader-bank shift intersections for touch cuts.',
                           '1769, 1770': 'Cross-branch residue test, then strict intersection on the fixed floor bank.'}),
           opening_split_lengths=[2, 5, 9, 20, 24], bits=budget, tiny=exact,
           supplied_key_round_trips=len(controls), controls=controls)


def freeze():
    import ortools
    import numpy
    import scipy

    check0 = read(OUT / 'STAGE0.json')
    assert check0['status'] == 'PASS' and check0['ledger']['exact_repeat'] is False
    start('STAGE1', eye_reads=0, calibration_draws=0)
    paths = [*rn1770_run.DEPENDENCIES, BOOKS, OLD_18, *ARCHIVE_FOLDS]
    paths.extend(f'scripts/rs1771_{word}.py' for word in ('model', 'practice', 'run'))
    previous = rr1769_run
    record('PROTOCOL', status='FROZEN', task='READERSET_1771', workers=1,
           budget=dict(hard_awake_seconds=HARD, per_call_awake_seconds=SOLVE_SECONDS,
                       maximum_practice_calls=2 * len(LANGUAGES) * len(LAWS) * PER_CELL *
                       len(check0['bits']['released']), eye_layout_census_awake_seconds=CENSUS_SECONDS),
           runtime=dict(python=sys.version.split()[0], ortools=ortools.__version__,
                        numpy=numpy.__version__, scipy=scipy.__version__),
           input_pins=[pin(ROOT / path) for path in sorted(set(paths))],
           setup=pin(OUT / 'STAGE0.json'), start=pin(OUT / 'START.json'),
           depth_menu=list(DEPTHS), depths=check0['bits']['released'],
           model='One Boolean per reader, sum 27, require R[0]. One-hot injective c_g per seen glyph, extendable freely to unseen glyphs. Minimize one missed membership (c_g-t) mod83 per distinct prefix-trie node. Identical (g,t) nodes share a Boolean with integer multiplicity. All nonzero advances and either convention rescale to +1 mod83. Canonicalize over all anchored rotations; R[0] alone retains 27 representatives per orbit.',
           solver='Single worker deterministic CP-SAT seed 1771. Same ciphertext-only alternating assignment/bank hint for every plant and Eye. Independent objective replay for every returned witness. Feasible zero gives exact minimum by nonnegativity. Otherwise preserve certified integer lower and feasible upper bounds, including the heuristic if better. Inclusive awake cap covers initial hint, model and search.',
           books=book_specs(), languages=LANGUAGES, positives=POSITIVE, nulls=NULL,
           plant_count_each_fold_per_law_language=PER_CELL,
           generator='Archived 1766/1769/1770 tree, nine lengths and 18 planted copy-window source scaffold. Five independent key laws per source draw, same book and prose across that ordinal. GENERIC keeps the archived conditioned random ordered bank and L1249 rows. GENERIC-free uses that same ordered bank with independent C0nd no-double free rows. C0nd uses floor readers. Each fold alternates its two books per language; the holdout books are disjoint from calibration and the 1770 books. They are local public editions previously used in step 1759.',
           seeds='First unsigned 64 bits of SHA-256(READERSET_1771/<fold>/<language>/<ordinal>/text) with key label <fold>/<language>/<ordinal>/<law>/key; generic bank uses the GENERIC/readers suffix. Distinct keys, sources and cipher digests checked against 1766 and new cohorts. No score-selected redraws.',
           calibration='For each depth pool no cells: take the minimum of the four second-smallest null scores, minus one, as a single maximum integer cutoff for both languages. With intervals compute this order statistic separately on lower and upper endpoints. Use the lower endpoint, the largest provably safe cutoff, and record the whole cutoff interval.',
           holdout='Keep only depths with at least 8/10 definitely accepted positives per law/language (upper<=cutoff) and at most 1/10 possibly accepted nulls per law/language (lower<=cutoff). Smallest passing depth. Report accepted count intervals for all cells. Stop with no layout verdict if no depth passes.',
           recheck='At 18 positions on these same holdouts, strict count of empty domains <=5. Assess the original 1770 floor rule as >=8/10 in each floor positive cell and <=1/10 in each GENERIC and C0nd cell. Report added GENERIC-free separately.',
           identifiability='For each incumbent record max overlap over all 83 translations with the actual planted bank; give separate exact optimum vs capped counts. Check planted bank membership in global optima when its independent exact fixed-bank score equals the global lower bound, rule it out if above a feasible upper bound, otherwise unresolved.',
           eye=dict(path=previous.EYE_PATH, sha256=previous.EYE_SHA,
                    framed_sha256=previous.FRAMED_SHA, names=previous.EYE_NAMES, max_reads=1,
                    prior='Known marker framing, nine lengths, opening tree, step 1770 count 69/15/9 at depth 18, and earlier full-clock exclusions. Unexamined: exact minimum violation count of an arbitrary size-27 bank at the selected depth, its optima and floor reference.',
                    band='Per law/language range guaranteed by intervals is [min upper,max lower]; outer range is [min lower,max upper]. An exact Eye value <= cutoff within at least one guaranteed positive band is A; exact value > cutoff within at least one guaranteed null band is B, conditional evidence against a static near-rotation explanation at this depth under these controls. C otherwise, including unresolved Eye minima. Report all cell-band placements.',
                    census='On an exact minimum, enumerate canonical layout orbits with projection no-goods, same one worker and at most 600 awake seconds inclusive. Report an exact count only when exhausted, else a certified lower bound. Give list up to 50 known canonical layouts and their floor overlap. Compute exact fixed-floor reference separately by assignment. Only A exports retractable EYE_LAYOUTS.json with practice null counts and the census coverage. Retain no Eye placements, deck, move key or decoded text.'))


def mark():
    remote = git('rev-parse', 'origin/main')
    commit = git('log', '-1', '--format=%H', remote, '--', str(REL / 'PROTOCOL.json'))
    assert commit and git('show', f'{commit}:{REL}/PROTOCOL.json') == (OUT / 'PROTOCOL.json').read_text().strip()
    record('STAGE1', status='PUSH_VERIFIED', freeze_commit=commit, remote_main=remote,
           protocol=pin(OUT / 'PROTOCOL.json'), eye_reads=0, calibration_draws=0)


def frozen():
    receipt = read(OUT / 'STAGE1.json')
    assert receipt['status'] == 'PUSH_VERIFIED'
    verify(receipt['protocol'])
    protocol = read(OUT / 'PROTOCOL.json')
    assert protocol['budget']['per_call_awake_seconds'] == SOLVE_SECONDS
    for spec in [protocol['start'], protocol['setup'], *protocol['input_pins'],
                 *(b['raw'] for books in protocol['books'].values() for b in books.values())]:
        verify(spec)
    return protocol, receipt['freeze_commit']


def cell_rows(rows, language, law):
    return [row for row in rows if (row['language'], row['law']) == (language, law)]


def cutoffs(rows, depths):
    thresholds = {}
    for d in map(str, depths):
        def cutoff(endpoint):
            return min(sorted(row['scores'][d][endpoint] for row in cell_rows(rows, lang, law))[1]
                       for lang in LANGUAGES for law in NULL) - 1
        thresholds[d] = [cutoff('lower'), cutoff('upper')]
    return thresholds


def grade(rows, depths, thresholds):
    grades = {}
    for d in map(str, depths):
        cutoff, _ = thresholds[d]
        cells, passing = {}, True
        for language in LANGUAGES:
            for law in LAWS:
                scores = [row['scores'][d] for row in cell_rows(rows, language, law)]
                assert len(scores) == PER_CELL
                lo = sum(row['upper'] <= cutoff for row in scores)
                hi = sum(row['lower'] <= cutoff for row in scores)
                match = lo >= 8 if law in POSITIVE else hi <= 1
                passing &= match
                lower = [r['lower'] for r in scores]
                upper = [r['upper'] for r in scores]
                overlaps = [r['overlap'] for r in scores]
                exact = sum(l == u for l, u in zip(lower, upper, strict=True))
                cells[f'{language}/{law}'] = dict(
                    definitely_at_or_below=lo, possibly_at_or_below=hi, passes=match,
                    exact=exact, open=PER_CELL - exact, guaranteed_band=[min(upper), max(lower)],
                    outer_band=[min(lower), max(upper)],
                    overlap_histogram={str(k): v for k, v in sorted(Counter(overlaps).items())},
                    overlap_min=min(overlaps), overlap_median=median(overlaps), overlap_max=max(overlaps),
                    planted_bank_selected=sum(r['overlap'] == READERS for r in scores),
                    planted_among_optima=dict(sorted(Counter(r['planted_among_optima'] for r in scores).items())))
        grades[d] = dict(cutoff=cutoff, true_cutoff_interval=thresholds[d], cells=cells, passes=passing)
    return grades


def recheck(rows):
    cells = {}
    for language in LANGUAGES:
        for law in LAWS:
            stats = [row['trie']['18'] for row in cell_rows(rows, language, law)]
            accepted = sum(row['empty'] <= 5 for row in stats)
            cells[f'{language}/{law}'] = dict(accepted=accepted, counts=[row['empty'] for row in stats],
                                              restricted_range=[min(row['restricted_glyphs'] for row in stats),
                                                                max(row['restricted_glyphs'] for row in stats)])
    passed = all(row['accepted'] >= 8 if cell.split('/')[1] in ('L1249', 'W4') else row['accepted'] <= 1
                 for cell, row in cells.items() if not cell.endswith('/GENERIC-free'))
    return dict(cutoff=5, passes_original_rule=passed, cells=cells)


def draw_fold(fold, protocol, setup, seen):
    rows = []
    path = WORK / f'{fold}.jsonl'
    with path.open('x') as journal:
        for language in LANGUAGES:
            for ordinal in range(PER_CELL):
                label = f'{fold}/{language}/{ordinal}'
                text, source = setup.source(fold, language, ordinal, label)
                for field in ('text_sha256', 'source_seed'):
                    assert source[field] not in seen[field]
                    seen[field].add(source[field])
                for law in LAWS:
                    tag = f'{label}/{law}'
                    cipher, key = setup.draw(law, text, tag)
                    digest, ks = rows_digest(cipher), seed(tag + '/key')
                    assert digest not in seen['ciphertext_sha256'] and ks not in seen['key_seed']
                    seen['ciphertext_sha256'].add(digest)
                    seen['key_seed'].add(ks)
                    trie = setup.inspect(cipher)
                    scores = {}
                    for depth in protocol['depths']:
                        elapsed()
                        problem = Problem(N, READERS, sightings(cipher, depth))
                        before = process_time()
                        result = problem.solve(SOLVE_SECONDS, hint_floor=FLOOR)
                        result.update(cpu_seconds=round(process_time() - before, 5),
                                      seconds=round(result['seconds'], 5))
                        # The solver sees only ciphertext and the fixed generic hint rule.
                        planted = set(key['readers'])
                        fixed, _ = problem.fixed(planted)
                        result['overlap'] = overlap(result.pop('bank'), planted, N)
                        result['planted_fixed_V'] = fixed
                        result['planted_among_optima'] = (
                            'yes' if fixed == result['lower'] else
                            'no' if fixed > result['upper'] else 'unknown')
                        scores[str(depth)] = result
                    row = dict(tag=tag, law=law, language=language, **source, key_seed=ks,
                               ciphertext_sha256=digest, trie=trie, scores=scores)
                    rows.append(row)
                    journal.write(json.dumps(row, sort_keys=True) + '\n')
                    journal.flush()
                print(label, 'completed at', round(elapsed(), 1), 'awake seconds', flush=True)
    return rows


def pilot():
    protocol, commit = frozen()
    start('STAGE2', freeze_commit=commit, eye_reads=0)
    setup = Practice(protocol['books'], elapsed)
    seen = archived_digests()
    cal = draw_fold('calibration', protocol, setup, seen)
    write(OUT / 'CALIBRATION.json', cal)
    thresholds = cutoffs(cal, protocol['depths'])
    record('CALIBRATION_SEAL', status='COMPLETE', freeze_commit=commit, cutoffs=thresholds,
           draw_count=len(cal), call_count=len(cal) * len(protocol['depths']),
           scores=pin(OUT / 'CALIBRATION.json'), eye_reads=0)
    hold = draw_fold('holdout', protocol, setup, seen)
    write(OUT / 'HOLDOUT.json', hold)
    grades = grade(hold, protocol['depths'], thresholds)
    selected = next((d for d in protocol['depths'] if grades[str(d)]['passes']), None)
    record('STAGE2', status='ADMIT_EYE' if selected is not None else 'NO_LAYOUT_VERDICT',
           freeze_commit=commit, depth=selected, grades=grades,
           take_cutoff=thresholds[str(selected)][0] if selected is not None else None,
           calibration=pin(OUT / 'CALIBRATION.json'), holdout=pin(OUT / 'HOLDOUT.json'),
           recheck_1770=recheck(hold), total_plants=len(cal) + len(hold),
           setup_and_solver_cpu=round(sum(row['cpu_seconds'] for case in cal + hold
                                          for row in case['scores'].values()), 3),
           eye_reads=0)


def eye():
    protocol, commit = frozen()
    seal = read(OUT / 'STAGE2.json')
    assert seal['freeze_commit'] == commit
    for spec in [seal['calibration'], seal['holdout']]:
        verify(spec)
    cal = read(OUT / 'CALIBRATION.json')
    hold = read(OUT / 'HOLDOUT.json')
    thresholds = cutoffs(cal, protocol['depths'])
    grades = grade(hold, protocol['depths'], thresholds)
    assert grades == seal['grades'] and recheck(hold) == seal['recheck_1770']
    depth = next((d for d in protocol['depths'] if grades[str(d)]['passes']), None)
    assert depth == seal['depth']
    start('STAGE3', depth=depth, freeze_commit=commit, eye_reads=0)
    if depth is None:
        record('STAGE3', status='NO_LAYOUT_VERDICT', eye_reads=0, outcome=None,
               value=None, layouts=None, floor_V=None, readable_eye_text=False)
        return

    from cz1759_model import prefix_lengths

    frame = framing()
    spec = protocol['eye']
    data = (ROOT / spec['path']).read_bytes()
    assert sha256(data).hexdigest() == spec['sha256']
    messages = json.loads(data)['messages']
    cipher = [messages[name]['values'][1:] for name in spec['names']]
    framed = (json.dumps(dict(ciphertext=cipher), sort_keys=True, indent=2) + '\n').encode()
    assert sha256(framed).hexdigest() == spec['framed_sha256']
    assert list(map(len, cipher)) == frame['lengths']
    assert prefix_lengths(cipher) == [tuple(x) for x in frame['opening_pairs']]
    problem = Problem(N, READERS, sightings(cipher, depth))
    assert problem.total == read(OUT / 'STAGE0.json')['bits']['depths'][str(depth)]['trie_emissions']
    result = problem.solve(SOLVE_SECONDS, hint_floor=FLOOR)
    floor, _ = problem.fixed(FLOOR)
    assert result['lower'] <= floor
    cutoff, _ = thresholds[str(depth)]
    value = result['upper'] if result['lower'] == result['upper'] else None
    cells = grades[str(depth)]['cells']
    placement = {}
    for cell, row in cells.items():
        lo, hi = row['guaranteed_band']
        law_language = cell.split('/')
        scores = [r['scores'][str(depth)] for r in cell_rows(hold, *law_language)]
        placement[cell] = dict(guaranteed_band=[lo, hi], outer_band=row['outer_band'],
                               inside=value is not None and lo <= value <= hi,
                               certainly_below=sum(r['upper'] < result['lower'] for r in scores),
                               certainly_above=sum(r['lower'] > result['upper'] for r in scores))
    in_positive = any(row['inside'] and cell.split('/')[1] in POSITIVE for cell, row in placement.items())
    in_null = any(row['inside'] and cell.split('/')[1] in NULL for cell, row in placement.items())
    outcome = 'C'
    if value is not None and value <= cutoff and in_positive:
        outcome = 'A'
    elif value is not None and value > cutoff and in_null:
        outcome = 'B'

    layouts = None
    if value is not None:
        census_budget = min(CENSUS_SECONDS, max(0, HARD - elapsed() - 120))
        banks, complete = enumerate_layouts(problem, value, census_budget, result['bank'])
        if floor == value:
            banks.add(canonical(FLOOR, N))
        best = tuple(sorted(banks))
        layouts = dict(count=len(banks), count_status='EXACT' if complete else 'LOWER_BOUND',
                       floor_is_optimal=floor == value,
                       floor_overlap_histogram=dict(sorted(Counter(overlap(b, set(FLOOR), N)
                                                                   for b in banks).items())),
                       canonical=[dict(readers=b, floor_overlap=overlap(b, set(FLOOR), N))
                                  for b in best] if len(banks) <= 50 else None)
    if outcome == 'A':
        record('EYE_LAYOUTS', status='RETRACTABLE_PROPOSALS', depth=depth, value=value, cutoff=cutoff,
               layouts=layouts,
               practice_false_fit={cell: [row['definitely_at_or_below'], row['possibly_at_or_below'], PER_CELL]
                                   for cell, row in cells.items() if cell.split('/')[1] in NULL})
    record('STAGE3', status='MEASURED', depth=depth, eye_reads=1, outcome=outcome, value=value,
           bounds=[result['lower'], result['upper']], solver_status=result['status'], placement=placement,
           cutoff=cutoff, floor_V=floor, layouts=layouts, readable_eye_text=False)


def closeout():
    start('CLOSEOUT')
    stages = [read(OUT / f'{name}.json') for name in ('STAGE0', 'PROTOCOL', 'STAGE1', 'STAGE2', 'STAGE3')]
    for name in ('calibration', 'holdout'):
        (WORK / f'{name}.jsonl').unlink()
    files = [p for p in WORK.rglob('*') if p.is_file()]
    assert sum(p.stat().st_size for p in files) < 1 << 30
    record('CLOSEOUT', status='COMPLETE', stage_cpu_seconds=round(sum(r['cpu_seconds'] for r in stages), 3),
           eye_reads=stages[-1]['eye_reads'], scratch_bytes=sum(p.stat().st_size for p in files),
           retained='Compact protocol, proof and score receipts, source pins and deterministic seeds. No practice key or plaintext bulk was written.',
           historical_gate_credit=0)


if __name__ == '__main__':
    environment(WORK / 'cache')
    elapsed()
    from rs1771_model import (FLOOR, N, READERS, Problem, canonical, enumerate_layouts, exhaustive,
                              overlap, sightings)
    from rs1771_practice import (ARCHIVE_FOLDS, BOOKS, DEPTHS, LANGUAGES, LAWS, NULL, OLD_18,
                                 POSITIVE, Practice, archived_digests, book_specs, framing,
                                 rows_digest, seed)
    import rn1770_run
    import rr1769_run

    actions = dict(check=check, freeze=freeze, mark=mark, pilot=pilot, eye=eye, closeout=closeout)
    actions[sys.argv[1]]()
