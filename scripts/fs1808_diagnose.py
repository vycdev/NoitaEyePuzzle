"""Audit the two 1805 unanimous sites using separate practice-only oracle runs."""
from collections import Counter

from fs1795_run import inspect_grade
from fs1795_sites import grade as menu_grade
from fs1808_run import PRIOR, OUT, WORK, checked, checkpoint
from ft1578_runtime import pin, read, write

MISSES = ('open-en1', 'open-fi1')
MINIMUM = 1007


def qualified(grade):
    return (grade.get('correct') or 0) >= MINIMUM and grade.get('replays') == 9 and grade.get('ciphertext_equivalent', False)


def stage1(h, fit, old):
    assert read(OUT / 'STAGE0.json')['status'] == 'PASS'
    prior = read(PRIOR / 'STAGE1.json')['cases']
    coverage = read(PRIOR / 'COVERAGE.json')['cases']
    retained = read(PRIOR / 'RETENTION.json')['miss_inputs']
    path = OUT / 'STAGE1.json'
    cases = (read(path) or {}).get('cases', {})
    for tag in MISSES:
        if tag in cases:
            continue
        checkpoint('STAGE1_CASE', status='ORACLE', case=tag)
        h.require_time()
        data = checked(prior[tag]['source'])
        selection = checked(coverage[tag]['selection'])
        assert selection['menus'] == data['menus']
        ranked = checked(coverage[tag]['bank']['output'])
        archive = checked(retained[tag]['historical_answer'])
        truth, planted = archive['packet'], archive['key']
        from fs1795_checks import blind_packet
        assert blind_packet(truth, h.CUTS) == data['packet']
        wrong = menu_grade(selection, ranked, truth)['wrong_consensus']
        assert wrong == [retained[tag]['wrong_settled_letter']]
        sites = fit.rotated(truth, ranked['anchor'])
        corrected = [([sites[x]] if x in wrong else menu) for x, menu in enumerate(data['menus'])]
        decision = old.read_case(h, f'{tag}-site-oracle', data['packet'], {'menus': corrected},
                                 data['proposal'], 900)
        grade = inspect_grade(data['packet'], planted, decision)
        x, = wrong
        pos = ranked['used'].index(x)
        chosen, = data['menus'][x]
        counts = Counter(row[0][pos] for row in ranked['banks'])
        top = ranked['banks'][:selection['banks_considered']]
        support = Counter(row[0][pos] for row in top)
        target = [sites[y] for y in ranked['used']]
        from js1789_fit import Objective, packed
        with_score = Objective(fit.prefix(data['packet'], h.CUTS), fit.LIB)
        try:
            sample = packed([target, target[:pos] + [chosen] + target[pos+1:]])
            hard, soft = with_score.pair(sample)
            adj = with_score.path(sample)
        finally:
            with_score.close()
        cases[tag] = dict(oracle=decision, grade=grade, qualified=qualified(grade),
                          oracle_misses=[y for y, s in enumerate(sites) if s not in corrected[y]],
                          support=dict(letter=x, chosen=chosen, planted=sites[x], total_top=len(top),
                                       chosen_top=support[chosen], planted_top=support[sites[x]],
                                       chosen_all=counts[chosen], planted_all=counts[sites[x]],
                                       total_all=len(ranked['banks']),
                                       supplied_emissions=sum(body.count(x) for body in data['packet']['crib']),
                                       best_objective=ranked['banks'][0][3],
                                       planted_objective=float(soft[0]+adj[0]), planted_pair_violations=int(hard[0]),
                                       planted_with_wrong_site_objective=float(soft[1]+adj[1]),
                                       planted_with_wrong_site_pair_violations=int(hard[1]),
                                       wrong_site_adjacent_to_other_true=[y for y, s in enumerate(sites)
                                           if y != x and (chosen-s) % 83 in (0, 1, 82)]))
        checkpoint('STAGE1', status='RUNNING', cases=cases)

    for tag in MISSES:
        if 'forced' in cases[tag]:
            continue
        checkpoint('STAGE1_CASE', status='FORCED_SITE_CHECK', case=tag)
        h.require_time()
        data = checked(prior[tag]['source'])
        # Keep the 1805 domains and proposal. A cap leaves general feasibility open.
        row = old.read_case(h, f'{tag}-force-1805-settled', data['packet'],
                            {'menus': data['menus']}, data['proposal'], 80)
        cases[tag]['forced'] = row | dict(scope='1805 menus with every original singleton retained')
        checkpoint('STAGE1', status='RUNNING', cases=cases)

    return checkpoint('STAGE1', status='PASS' if any(r['qualified'] for r in cases.values()) else 'ORACLE_STOP',
                      cases=cases, reader_cpu_seconds=sum(r['oracle']['reader_cpu_seconds'] +
                      r['forced']['reader_cpu_seconds'] for r in cases.values()))


def rotated_witness(packet, archive, anchor):
    from fs1795_reader import certify
    from lr1776_data import rotate_key

    offset = archive['packet']['sites'][anchor]
    key = rotate_key(archive['key'], offset) | {
        'sites': [(s - offset) % packet['n'] for s in archive['packet']['sites']]}
    certify(packet, key)
    return key


def path_probe(h, tag, data, cap):
    source = WORK / 'inputs' / f'{tag}-short-paths.json'
    dest = WORK / 'workers' / f'{tag}-short-paths.json'
    dest.unlink(missing_ok=True)
    write(source, data)
    timing = h.simple_worker(tag + '-short-paths', 'short-paths', cap, source, dest,
                             h.ACTIVE, cap - 4, WORK / 'assets/deadline.dylib')
    return dict(result=read(dest) or {'status': timing['status']}, timing=timing, input=pin(source))


def short_paths(h, fit, old):
    """Test the wrong coordinate with the other sites released."""
    from js1789_diagnose import obstruction
    from sp1788_paths import pairs

    stage = read(OUT / 'STAGE1.json')
    assert stage['status'] in {'PASS', 'ORACLE_STOP'}
    frozen = read(PRIOR / 'STAGE1.json')['cases']
    coverage = read(PRIOR / 'COVERAGE.json')['cases']
    retained = read(PRIOR / 'RETENTION.json')['miss_inputs']
    previous = read(OUT / 'SHORT_PATHS.json') or {}
    checked_control = previous.get('known_key_control')
    records = previous.get('cases', {})
    if checked_control is None:
        control = read(WORK / 'inputs' / 'fs1808-known-key.json')
        source = control['packet']
        key = rotated_witness(source, {'packet': source | {'sites': control['key']['sites']},
                                        'key': control['key']}, 0)
        checkpoint('STAGE1_CASE', status='SHORT_PATH_KNOWN_KEY', case='fresh-known-key')
        h.require_time()
        checked_control = path_probe(h, 'fresh-known-key', dict(packet=source, known_key=key,
                                     supplied=fit.prefix(source, h.CUTS) | {'anchor': 0}, settled=[]), 45)
        assert checked_control['result']['status'] == 'RELAXATION_SAT', checked_control
        checkpoint('SHORT_PATHS', status='RUNNING', cases=records, known_key_control=checked_control)
    for tag, case in stage['cases'].items():
        if tag in records:
            continue
        checkpoint('STAGE1_CASE', status='OPEN_PEERS_FORCED_SITE', case=tag)
        h.require_time()
        support = case['support']
        data = checked(frozen[tag]['source'])
        ranked = checked(coverage[tag]['bank']['output'])
        packet = data['packet']
        supplied = fit.prefix(packet, h.CUTS) | {'anchor': ranked['anchor']}
        tested = path_probe(h, tag, dict(packet=packet, supplied=supplied,
                           settled=[[support['letter'], support['chosen']]]), 53)
        truth = rotated_witness(packet, checked(retained[tag]['historical_answer']), ranked['anchor'])
        oracle_input = checked(case['oracle']['source'])
        misses = [x for x, s in enumerate(truth['sites']) if s not in oracle_input['menus'][x]]
        # This check is retrospective, separate from the oracle search.
        moved = [x for x, row in enumerate(truth['T']) if row != data['proposal']['T'][x]]
        source_paths = tuple(pairs(supplied))
        assert obstruction(source_paths, truth['sites']) is None
        wrong_sites = truth['sites'].copy()
        wrong_sites[support['letter']] = support['chosen']
        selection = checked(coverage[tag]['selection'])
        settled = {int(x): site for x, site in selection['settled'].items()}
        settled_paths = [row for row in source_paths if row[0] in settled and row[1] in settled]
        pos = ranked['used'].index(support['letter'])
        records[tag] = tested | dict(
            first_bank_with_planted_coordinate=next((i for i, row in enumerate(ranked['banks'], 1)
                         if row[0][pos] == support['planted']), None),
            top_bank_one_row_obstruction=obstruction(source_paths, data['proposal']['sites']),
            wrong_coordinate_with_true_peers_obstruction=obstruction(source_paths, wrong_sites),
            original_settled_peers_obstruction=obstruction(settled_paths, settled),
            planted_key_meets_corrected_menus=not misses, corrected_menu_omissions=misses,
            proposal_move_rows_differ=moved,
            proposal_different_supplied_emissions=sum(body.count(x) for x in moved for body in supplied['crib']),
            proposed_reset_matches=sum(a == b for a, b in zip(truth['q'], data['proposal']['q'], strict=True)))
        if not case['qualified']:
            checkpoint('STAGE1_CASE', status='MOVE_ROW_ORACLE', case=tag)
            h.require_time()
            with_rows = packet | {'moves': list(enumerate(truth['T']))}
            row = old.read_case(h, f'{tag}-move-row-oracle', with_rows,
                                {'menus': oracle_input['menus']}, data['proposal'], 25)
            grade = inspect_grade(packet, truth, row)
            records[tag]['move_row_oracle'] = dict(decision=row, grade=grade,
                                                  qualified=qualified(grade))
        checkpoint('SHORT_PATHS', status='RUNNING', cases=records, known_key_control=checked_control)
    return checkpoint('SHORT_PATHS', status='COMPLETE', cases=records, known_key_control=checked_control)
