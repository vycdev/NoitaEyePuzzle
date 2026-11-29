"""Freeze and run the fresh synthetic move-size and alternative-cipher calibration."""

import argparse
from math import exp, log, pi, sqrt
from pathlib import Path
from statistics import median, quantiles

from oc2052_practice import CORE, SIZES, Practice, book_pins, menu
from oc2052_runtime import (CAL_DEADLINE, OLD, OUT, WORK, check, checkpoint, digest,
                            frozen_scorer, pin, read, save, score, utc, verify)

CAL_FREEZE = OUT / 'CAL_FREEZE.json'
METHOD = ('scripts/oc2052_calibration.py', 'scripts/oc2052_practice.py',
          'scripts/oc2052_runtime.py', 'scripts/oc2052_families.cjs',
          'scripts/tz2034_model.py', 'scripts/el1774_model.py', 'scripts/os2049_practice.py',
          'scripts/cz1760_packets.py', 'scripts/eg1279_generator.py',
          'scripts/family_discrimination_20261027.cjs', 'scripts/related_text_models_20261025.cjs',
          'scripts/near_class_hybrid_20261025.cjs', 'scripts/anomaly_scan_20261025.cjs',
          'scripts/marathon7_encoders_20261029.cjs', 'scripts/marathon8b_encoders_20261029.cjs',
          'scripts/marathon8b_context_20261029.cjs', 'scripts/marathon8b_deckkeys_20261029.cjs',
          'results/marathon7_20261029/ENCODERS.json',
          'results/marathon30_nondeck_machines_20261030/encoders.cjs',
          'results/marathon30_nondeck_machines_20261030/machines523.cjs',
          'results/marathon30_nondeck_machines_20261030/tc109.cjs',
          'results/marathon30_nondeck_machines_20261030/core.cjs',
          'results/marathon30_nondeck_machines_20261030/k0.cjs',
          'results/marathon30_nondeck_machines_20261030/PROTOTYPES.json')


def freeze():
    check(CAL_DEADLINE)
    assert read(OUT/'STAGE0.json')['status'] == 'COMPLETE'
    assert read(OLD/'STAGE3.json')['score'] == 9339
    arms = menu()
    plan = dict(
        status='FROZEN_BEFORE_DRAWS', utc=utc(), scorer=frozen_scorer(), bandwidth=500,
        score_at=9339, cutoff=8879, arms=list(arms), arm_names=arms,
        likelihood='Univariate normal density with common fixed sigma 500 score units, equally weighted across all 20 values. Report the ratio to SEP8.',
        consistent='Inclusive empirical central 90%, linear interpolation at (n-1)*p.',
        fresh='Gutenberg 1342 and 11940. First half of the normalized 27-token public text. Twenty independent prose draws, the same 10 EN + 10 FI across arms, with independent keyed encoder draws per arm.',
        source='1988/2049 source tree with copied plaintext windows, reset independently for each body.',
        copies='The scored mask is unchanged. Deck arms reproduce all copy-window equality patterns; other codecs report realized patterns without conditioning on them.',
        alternatives='Primary unrelated state laws and portable committed codec suites listed here. Key draws use 128 deterministic attempts for observed zero doubles, exact opening forks and exact supplied-key roundtrip. No score-based eligibility.',
        prior_facts='Archived target number, lengths, opening and copy geometry, and the frozen score recipe. No raw Eye read.',
        source_pins=book_pins(), code=[pin(Path(p)) for p in METHOD],
        draw_labels='oc2052-v1/calibration/prose/{en,fi}/{0..9}; independent calibration/{arm}/{language}/{index} keys',
    )
    receipt = save(CAL_FREEZE, plan, pretty=True)
    checkpoint('1', 'frozen', arms=len(arms), freeze_sha256=receipt['sha256'])


def summarize(values, plan):
    low, high = quantiles(values, n=20, method='inclusive')[0::18]
    h = plan['bandwidth']
    exponents = [-0.5 * ((value-plan['score_at'])/h)**2 for value in values]
    peak = max(exponents)
    log_density = peak + log(sum(exp(v-peak) for v in exponents)) - log(len(values)*h*sqrt(2*pi))
    return dict(n=len(values), minimum=min(values), median=median(values), maximum=max(values),
                cutoff_hits=sum(v >= plan['cutoff'] for v in values),
                eye_level_hits=sum(v >= plan['score_at'] for v in values),
                central90=[low, high], consistent=low <= plan['score_at'] <= high,
                log_density=log_density, density=exp(log_density))


def calibration():
    check(CAL_DEADLINE)
    plan = read(CAL_FREEZE)
    verify([*plan['code'], *plan['source_pins'].values(), plan['scorer']['binary']])
    checkpoint('1', 'start', raw_eye_reads=0, cores=1)
    factory = Practice('calibration', lambda: check(CAL_DEADLINE))
    parents = [factory.plaintext(lang, i) for lang in ('en', 'fi') for i in range(10)]
    assert len({p['plaintext_sha256'] for p in parents}) == 20
    prose = save(WORK/'calibration'/'prose.json', parents, exclusive=False)
    manifest, rows, excluded, summary = {}, {}, {}, {}
    status = 'COMPLETE'
    for arm in plan['arms']:
        directory = WORK / 'calibration' / arm
        sealed = directory / 'scores.json'
        try:
            check(CAL_DEADLINE)
            if sealed.exists():
                completed = read(sealed)
                verify([completed['sheets']])
            else:
                path = directory / 'sheets.json'
                if path.exists():
                    sheets = read(path)
                else:
                    sheets = ([factory.deck(arm, p) for p in parents] if arm in CORE
                              else factory.alternative(arm, parents))
                    save(path, sheets)
                failures = [p for p in sheets if p['status'] != 'READY']
                fits = []
                if not failures:
                    assert len({digest(p['glyphs']) for p in sheets}) == 20
                    for p in sheets:
                        fits.append(dict(label=p['label'], glyph_sha256=digest(p['glyphs']),
                                         **score(p['glyphs'], CAL_DEADLINE)))
                    assert len(fits) == 20
                completed = dict(sheets=pin(path), failures=failures, rows=fits)
                save(sealed, completed)
        except TimeoutError:
            status = 'TIME_LIMIT'
            break
        manifest[arm] = completed['sheets']
        if completed['failures']:
            excluded[arm] = completed['failures']
            assert arm not in CORE and arm != 'historical/cycle83', excluded[arm]
            checkpoint('1', 'arm unavailable', arm=arm, failed_sheets=len(excluded[arm]),
                       first_failure=excluded[arm][0]['reason'])
        else:
            rows[arm] = completed['rows']
            summary[arm] = summarize([p['score'] for p in rows[arm]], plan)
            plant = read(Path(completed['sheets']['path']))
            summary[arm]['copy_windows_median'] = median(p.get('copy_windows_passed', 18) for p in plant)
            checkpoint('1', 'arm complete', arm=arm, **summary[arm])

    if 'SEP8' in summary:
        denominator = summary['SEP8']['log_density']
        for result in summary.values():
            result['ratio_to_sep8'] = exp(result['log_density']-denominator)
    fit_count = sum(map(len, rows.values()))
    score_file = save(OUT/'CAL_SCORES.json', rows)
    inputs = save(OUT/'CAL_INPUTS.json', dict(prose=prose, sheets=manifest))
    save(OUT/'STAGE1.json', dict(status=status, freeze=pin(CAL_FREEZE), scores=score_file, inputs=inputs,
         arms_attempted=list(manifest), excluded=excluded,
         arms_not_finished=[a for a in plan['arms'] if a not in manifest],
         consistent_sizes=[m for m in SIZES if summary.get(f'SEP{m}', {}).get('consistent')],
         other_cutoff={arm: s['cutoff_hits'] for arm,s in summary.items() if not arm.startswith('SEP')},
         stats=summary, scored=fit_count,
         native_cpu_s=round(sum(p['cpu_s'] for fits in rows.values() for p in fits), 6),
         raw_eye_reads=0), pretty=True)
    checkpoint('1', 'complete', status=status, scored=fit_count, complete_arms=len(summary),
               excluded_arms=len(excluded), raw_eye_reads=0)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('freeze', 'run'))
    {'freeze': freeze, 'run': calibration}[parser.parse_args().action]()
