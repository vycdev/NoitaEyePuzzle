"""Choose a raw query that separates all fitted cubic tables for a word."""

import argparse
from collections import Counter
import signal
from time import process_time

from protocol import BULK, FIT, HELD, P, RESULTS, charts, pin, positions, read_json, relabel, write_json
from algebra import evaluate_table
from audit import audit_case, exact_prefix_dependencies, first_repeat
from independent_replay import direct_table
from solver import CpuCap, Stencil, hit_cap, solve_dose

CAP = 600
USED = set(FIT[:9])
UNUSED = tuple((x, y) for x in range(P) for y in range(P) if (x, y) not in USED)
FIXED = ((10, pow(10, -1, P)), (1, 2))


def make_packets():
    path = BULK / 'aliases_all.json'
    source = read_json(path, read_json(RESULTS / 'aliases.json')['pair_seal'])
    groups = {}
    for first, second, faults in source:
        a, b = [tuple(evaluate_table(coefficients, x, y, P) for x, y in FIT[:9])
                for coefficients in (first, second)]
        sample = relabel(a, faults[0])
        assert relabel(b, faults[1]) == sample
        groups.setdefault(sample, []).append((first, second, faults))
    ordered = sorted(groups)
    answers = [groups[word] for word in ordered]
    answer_hash = write_json(BULK / 'directed_answers.json', answers)
    digest = write_json(BULK / 'directed_fitted.json', {'words': ordered, 'answer_hash': answer_hash})
    print(f'directed public {digest}  {len(ordered)} distinct words')


def build_domains(legal):
    menu = charts(P)
    records = []
    for entry in legal:
        domains = [0] * P
        corrections = [index for index, _ in entry['chart_forecasts']]
        for i in corrections:
            swap = menu[i]
            for z in range(P):
                target = z
                if swap:
                    a, b = swap
                    target = b if z == a else a if z == b else z
                domains[z] |= 1 << target
        records.append((entry['table'], tuple(domains)))
    return records


def query_plan(legal):
    records = build_domains(legal)
    assert len(records) > 1

    def check(cell):
        x, y = cell
        used = 0
        for table, domain in records:
            observed = domain[table[x][y]]
            if used & observed:
                return False
            used |= observed
        return True

    good = [cell for cell in UNUSED if check(cell)]
    selected = good[0] if good else None
    forecasts = []
    if selected is not None:
        x, y = selected
        forecasts = [tuple(z for z in range(P) if domain[table[x][y]] >> z & 1)
                     for table, domain in records]
    return selected, len(good), tuple(check(cell) for cell in FIXED), forecasts


def choose(public):
    stencil = Stencil(FIT[:9], P)
    selected = []
    for word in public['words']:
        fit = solve_dose(stencil, word, HELD)
        cell, good, fixed, forecasts = query_plan(fit['survivors'])
        selected.append({'fit': fit, 'query': cell, 'separating_cells': good,
                         'fixed_separates': fixed, 'raw_domains': forecasts})
    return selected


def audit_plan(word, selection, hidden, dependencies):
    fit = selection['fit']
    audit_case({'labels': word}, 1, fit, dependencies)

    tables = [direct_table(entry['coefficients'], P) for entry in fit['survivors']]
    assert all(table == entry['table'] and first_repeat(table) is None for table, entry in zip(tables, fit['survivors']))
    menu = charts(P)
    names = []
    for entry in fit['survivors']:
        possible = [menu[i] for i, _ in entry['chart_forecasts']]
        names.append([set(dict(zip(correction, reversed(correction))).get(z, z) for correction in possible)
                      for z in range(P)])

    def test(cell):
        x, y = cell
        physical = [mappings[table[x][y]] for mappings, table in zip(names, tables)]
        return len(set().union(*physical)) == sum(map(len, physical)), physical

    candidates = [cell for cell in UNUSED if test(cell)[0]]
    assert len(candidates) == selection['separating_cells']
    assert [test(cell)[0] for cell in FIXED] == selection['fixed_separates']
    proposal = tuple(selection['query']) if selection['query'] else None
    assert proposal == (candidates[0] if candidates else None)
    if proposal is not None:
        _, domains = test(proposal)
        assert [sorted(domain) for domain in domains] == selection['raw_domains']
    for first, second, faults in hidden:
        for form, true_fault in zip((first, second), faults):
            table = direct_table(form, P)
            assert first_repeat(table) is None and relabel(positions(table, FIT[:9]), true_fault) == tuple(word)
            j = tables.index(table)
            assert menu.index(tuple(true_fault)) in dict(fit['survivors'][j]['chart_forecasts'])
            if proposal is not None:
                raw = relabel(positions(table, (proposal,)), true_fault)[0]
                assert raw in domains[j] and sum(raw in domain for domain in domains) == 1
    return {'table_count': len(tables), 'chart_count': sum(len(entry['chart_forecasts']) for entry in fit['survivors']),
            'separating_cells': len(candidates), 'pairs': len(hidden), 'chosen': proposal,
            'fixed_first_curve': test(FIXED[0])[0], 'fixed_second_curve': test(FIXED[1])[0]}


def verify(public, sealed):
    assert sealed['answer_hash'] == public['answer_hash']
    truth = read_json(BULK / 'directed_answers.json', public['answer_hash'])
    probes = sealed['probes']
    assert len(public['words']) == len(probes) == len(truth)
    dependencies = exact_prefix_dependencies(FIT[:9], P)
    records = [audit_plan(word, plan, cases, dependencies)
               for word, plan, cases in zip(public['words'], probes, truth)]
    assert sum(entry['pairs'] for entry in records) == 402
    return {'words': len(records), 'input_pairs': sum(entry['pairs'] for entry in records),
            'separated_words': sum(entry['chosen'] is not None for entry in records),
            'fixed_first_curve': sum(entry['fixed_first_curve'] for entry in records),
            'fixed_second_curve': sum(entry['fixed_second_curve'] for entry in records),
            'uniform_expected_words': sum(entry['separating_cells'] for entry in records) / len(UNUSED),
            'uniform_denominator': len(UNUSED),
            'separating_count_range': (min(entry['separating_cells'] for entry in records),
                                       max(entry['separating_cells'] for entry in records)),
            'table_count_distribution': dict(Counter(entry['table_count'] for entry in records)),
            'first_three': records[:3]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('prepare', 'fit', 'replay'))
    parser.add_argument('public_hash', nargs='?')
    parser.add_argument('seal_hash', nargs='?')
    args = parser.parse_args()
    start = process_time()
    if args.stage == 'prepare':
        make_packets()
        return
    public = read_json(BULK / 'directed_fitted.json', args.public_hash)
    original = signal.signal(signal.SIGPROF, hit_cap)
    signal.setitimer(signal.ITIMER_PROF, CAP)
    try:
        if args.stage == 'fit':
            probes = choose(public)
            output = {'fitted_hash': args.public_hash, 'answer_hash': public['answer_hash'], 'probes': probes,
                      'cpu_seconds': round(process_time() - start, 6)}
            digest = write_json(BULK / 'directed_seal.json', output)
            print(f'directed seal {digest}  {len(probes)} forecasts')
        else:
            sealed = read_json(BULK / 'directed_seal.json', args.seal_hash)
            assert sealed['fitted_hash'] == args.public_hash
            result = verify(public, sealed)
            result['cpu_seconds'] = round(process_time() - start, 6)
            result['pins'] = [pin(BULK / name) for name in ('directed_fitted.json', 'directed_answers.json',
                                                           'directed_seal.json')]
            digest = write_json(RESULTS / 'directed.json', result)
            print(f'directed replay {digest}  {result}')
    except CpuCap:
        write_json(RESULTS / 'directed_timeout.json', {'stage': args.stage, 'status': 'UNKNOWN'})
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, original)


if __name__ == '__main__':
    main()
