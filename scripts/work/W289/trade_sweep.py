"""Exact shift census of the W130 trade under the W289 correction menu."""

import argparse
from collections import Counter
import signal
from time import process_time

from protocol import BULK, CPU_CAP, DOSES, FIT, HELD, P, RESULTS, ROOT, charts, read_json, relabel, write_json
from audit import curve_coefficients, exact_prefix_dependencies, first_repeat, legal_first_curve, prefix_witness
from independent_replay import direct_table
from solver import CpuCap, Stencil, hit_cap, solve_word

FAULT = (0, 82)
TOTAL_CAP = 420


def translated_words(changes):
    original = {(x, y): z for x, y, z in changes}
    assert len(original) == 40
    incidence = Counter()
    for (x, y), z in original.items():
        parent = (x + y) % P
        assert parent != z
        incidence.update(((0, x, z), (1, y, z)))
        incidence.subtract(((0, x, parent), (1, y, parent)))
    assert not any(incidence.values())

    # Spread the differences to the affected translation at each sampled cell.
    cells = FIT + HELD
    direct = [[(x + y) % P for x, y in cells] for _ in range(P**2)]
    for i, (x, y) in enumerate(cells):
        for (u, v), z in original.items():
            a, b = (x - u) % P, (y - v) % P
            direct[a * P + b][i] = (z + a + b) % P
    # Inverse lookup for an independent per-translation reconstruction.
    for a in range(P):
        for b in range(P):
            reverse = []
            for x, y in cells:
                u, v = (x - a) % P, (y - b) % P
                reverse.append((original.get((u, v), u + v) + a + b) % P)
            assert direct[a * P + b] == reverse
    return direct


def solve_group(stencil, case, solve, good, dependencies):
    menu = charts(P)
    nonlatin = {}
    alternatives = {}
    decoded_cache = {}
    for swap in menu:
        a, b = swap if swap else (-1, -1)
        decoded = tuple(b if z == a else a if z == b else z for z in case)
        if decoded not in decoded_cache:
            if solve:
                status, result = solve_word(stencil, decoded, good)
                decoded_cache[decoded] = result if status == 'accepted' else None
                if status == 'illegal_table':
                    nonlatin[decoded] = result
            else:
                if prefix_witness(dependencies, decoded, P):
                    decoded_cache[decoded] = None
                    continue
                coeff, restricted = curve_coefficients(decoded, len(case) // 9)
                if stencil.rank != 16:
                    coeff = legal_first_curve(restricted, decoded)
                if coeff is None:
                    decoded_cache[decoded] = None
                    continue
                if coeff not in good:
                    table = direct_table(coeff, P)
                    good[coeff] = table, first_repeat(table)
                table, repeat = good[coeff]
                if repeat:
                    nonlatin[decoded] = (coeff, repeat)
                decoded_cache[decoded] = coeff if not repeat and all(
                    table[x][y] == z for (x, y), z in zip(stencil.cells, decoded)) else None
        fit = decoded_cache[decoded]
        if fit is not None:
            table = good[fit][0]
            alternatives.setdefault(fit, []).append(swap)
            assert len(table) == P
    return alternatives, len(nonlatin)


def result_for_group(stencil, case, solve, good, dependencies):
    alternatives, nonlatin = solve_group(stencil, case, solve, good, dependencies)
    physical = {relabel(tuple(good[coeff][0][x][y] for x, y in HELD), swap)
                for coeff, corrections in alternatives.items() for swap in corrections}
    return {'table_coefficients': sorted(alternatives),
            'charts': sum(map(len, alternatives.values())), 'physical': sorted(physical),
            'nonlatin_words': nonlatin}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('fit', 'replay'))
    parser.add_argument('seal_hash', nargs='?')
    args = parser.parse_args()
    primary = args.stage == 'fit'
    start = process_time()
    changes = read_json(ROOT / 'results/work/W130/trade_cover.json')['trade']
    words = translated_words(changes)
    parent = tuple((x + y) % P for x, y in FIT + HELD)
    sealed = read_json(BULK / 'trade_seal.json', args.seal_hash) if not primary else {}
    output = {}
    summary = {}
    all_primary = {}
    original = signal.signal(signal.SIGPROF, hit_cap)
    try:
        for dose in DOSES:
            width = 9 * dose
            stencil = Stencil(FIT[:width], P)
            rank, dependencies = exact_prefix_dependencies(stencil.cells, P)
            assert rank == stencil.rank
            samples = [relabel(word[:width], FAULT) for word in words]
            counts = Counter(samples)
            positive = relabel(parent[:width], FAULT)
            counts.setdefault(positive, 0)
            good = {}
            found = {}
            unknown = []
            dose_key = str(dose)
            for word in sorted(counts):
                label = bytes(word).hex()
                remaining = TOTAL_CAP - (process_time() - start)
                if remaining <= 0:
                    unknown.append(label)
                    continue
                signal.setitimer(signal.ITIMER_PROF, min(remaining, CPU_CAP))
                try:
                    record = result_for_group(stencil, word, primary, good, dependencies)
                    if primary:
                        found[label] = record
                    elif label in sealed[dose_key]['fitted']:
                        expected = sealed[dose_key]['fitted'][label]
                        actual = {'table_coefficients': [list(row) for row in record['table_coefficients']],
                                  'charts': record['charts'], 'physical': [list(row) for row in record['physical']],
                                  'nonlatin_words': record['nonlatin_words']}
                        assert actual == expected
                        found[label] = record
                except CpuCap:
                    unknown.append(label)
                finally:
                    signal.setitimer(signal.ITIMER_PROF, 0)
            all_primary[dose_key] = {'fitted': found, 'unknown': unknown}
            if primary:
                continue
            assert not set(found) - sealed[dose_key]['fitted'].keys()
            positive_case = found[bytes(positive).hex()]
            assert positive_case['table_coefficients'] == [(0, 1, 0, 0, 1, *(0,) * 11)]
            assert relabel(parent[36:], FAULT) in positive_case['physical']
            tally = Counter()
            examples = {}
            for i, (sample, full) in enumerate(zip(samples, words)):
                fit_hits = sum(a != b for a, b in zip(full[:width], parent[:width]))
                held_hits = sum(a != b for a, b in zip(full[36:], parent[36:]))
                tally['fit_visible'] += bool(fit_hits)
                tally['held_visible'] += bool(held_hits)
                tally['visible_somewhere'] += bool(fit_hits or held_hits)
                record = found.get(bytes(sample).hex())
                if record is None:
                    tally['unknown'] += 1
                    continue
                accept = bool(record['charts'])
                forecast = relabel(full[36:], FAULT) in record['physical']
                tally['fit_accepted'] += accept
                tally['fit_visible_accepted'] += accept and bool(fit_hits)
                tally['fit_and_forecast'] += forecast
                tally['visible_fit_and_forecast'] += forecast and bool(fit_hits or held_hits)
                tally['fit_visible_and_forecast'] += forecast and bool(fit_hits)
                tally['held_visible_and_forecast'] += forecast and bool(held_hits)
                if (fit_hits or held_hits) and forecast:
                    kind = 'fit_contact' if fit_hits else 'held_only'
                    examples.setdefault(kind, {'shift': divmod(i, P), 'fit_hits': fit_hits, 'held_hits': held_hits,
                                               'charts': record['charts'], 'fit': sample,
                                               'held': relabel(full[36:], FAULT)})
                if not fit_hits and not held_hits:
                    assert accept and forecast
            summary[dose] = {'distinct_fitted_words': len(counts), 'charts': len(counts) * len(charts(P)),
                             'positive_chart_count': positive_case['charts'],
                             'counts': tally, 'examples': examples}
    finally:
        signal.signal(signal.SIGPROF, original)
    if primary:
        digest = write_json(BULK / 'trade_seal.json', all_primary)
        print(f'trade seal {digest}  {sum(len(s["fitted"]) for s in all_primary.values())} distinct words')
    else:
        receipt = {'seal_hash': args.seal_hash, 'translations': P**2, 'cells_cross_checked': P**2 * 48,
                   'true_fault': FAULT, 'doses': summary, 'replay_cpu_seconds': round(process_time() - start, 6)}
        digest = write_json(RESULTS / 'trade_sweep.json', receipt)
        print(f'trade replay {digest}  {summary}')


if __name__ == '__main__':
    main()
