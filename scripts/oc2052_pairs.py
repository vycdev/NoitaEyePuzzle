"""Use exact adjacent-pair surrogates to test the frozen Noita order statistic."""

import argparse
from hashlib import sha256
from pathlib import Path
from statistics import median
from subprocess import check_output

from cz1759_model import prefix_lengths
from os2049_practice import ARCHIVE, EYE, geometry
from oc2052_calibration import CAL_FREEZE
from oc2052_euler import OpeningTrails, toy_checks
from oc2052_practice import Practice, book_pins
from oc2052_runtime import (OUT, WORK, OLD, OLD_PLAN, PAIR_DEADLINE, DEADLINE, check,
                            checkpoint, digest, frozen_scorer, pin, read, save, score,
                            utc, verify)

FREEZE = OUT/'PAIR_FREEZE.json'
NAMES = ('SEP8', 'SEP16', 'surrogate', 'W4', 'C0nd')
FORKS = list(map(tuple, geometry()['frame']['opening_pairs']))


def seed(label):
    return int.from_bytes(sha256(f'oc2052-v1/euler/{label}'.encode()).digest()[:16], 'big')


def freeze():
    check(PAIR_DEADLINE)
    assert read(OUT/'STAGE0.json')['status'] == 'COMPLETE'
    calibration = read(OUT/'STAGE1.json')
    assert calibration['raw_eye_reads'] == 0
    archive = read(ARCHIVE)['framing']
    assert archive['body_sha256'] == geometry()['body_sha256']
    plan = dict(
        status='FROZEN_BEFORE_PAIR_PILOT_DRAWS', utc=utc(), scorer=frozen_scorer(),
        K=10, statistic='D = original fitted score minus median of 10 fitted surrogate scores.',
        cutoff=500, detection='D >= 500 score points.',
        cutoff_basis='2049 exceeded its cutoff by 460. Use a predeclared rounded 500-point minimum effect; pilot can veto with false alarms or insufficient detection.',
        gate='At least 14 detections of the 20 pooled SEP8/SEP16 practice sheets, with <=2 detections separately in each of the three control groups. Report power at each size.',
        arms={'SEP8':10, 'SEP16':10, 'surrogate':20, 'W4':10, 'C0nd':10},
        balance='Each arm half EN half FI. Surrogate parents per size are five EN and five FI.',
        cohort='New parent draws in the second halves of the two normalized public books; disjoint from calibration source spans.',
        surrogate='Uniform labeled Euler trails on each residual directed pair multigraph; fix each body up to its deepest shared prefix and resample jointly until all 36 prefix lengths match. The fork inequalities are conditioned without fixing post-prefix glyphs.',
        null_control='One independently seeded surrogate of a fresh practice parent at each of 20 slots supplies a pseudo-original. Compare it with 10 new surrogates under the same constraints.',
        pair_checks='All full-body directed pair counts, glyph marginals, fixed prefix and exact forks validated for every accepted surrogate. Copy windows are not conditioned. The original 666-cell clock mask is reused unchanged.',
        seeds='SHA-256 oc2052-v1/euler/{label}/reference/{0..9}; null base suffix /base; Eye label eye.',
        source_pins=book_pins(), calibration=pin(OUT/'STAGE1.json'), calibration_freeze=pin(CAL_FREEZE),
        code=[pin(Path(f'scripts/{p}')) for p in ('oc2052_pairs.py', 'oc2052_euler.py',
              'oc2052_runtime.py', 'oc2052_practice.py', 'os2049_run.py', 'sv1998_eye.py')],
        eye=dict(path=str(EYE), blob=OLD_PLAN['eye']['prior_blob'],
                 archive=pin(ARCHIVE), expected_body_sha256=archive['body_sha256'],
                 prior_all_nine='Archived score 9339 and cutoff 8879; published lengths, exact opening tree, mask from copy geometry, zero doubles, body digest and blob identity.',
                 prediction='Excess of one fitted glyph-order score beyond exact per-body directed consecutive-pair counts and the exact shared openings.',
                 access='At most one raw read, only after Gate C; recompute the original score and 10 surrogate scores. Keep scalar receipts and discard all fitted orders and Eye glyph sequences.'),
    )
    spec = save(FREEZE, plan, pretty=True)
    checkpoint('2', 'frozen', cutoff=plan['cutoff'], freeze_sha256=spec['sha256'])


def case_rows():
    for arm in NAMES:
        for lang in ('en', 'fi'):
            for i in range(10 if arm == 'surrogate' else 5):
                yield arm, lang, i


def contrast(glyphs, label, plan, deadline):
    tick = lambda: check(deadline)
    factory = OpeningTrails(glyphs, FORKS)
    references = []
    rows = []
    for i in range(plan['K']):
        bits = seed(f'{label}/reference/{i}')
        surrogate, retries = factory.draw(bits, tick)
        changed = sum(a != b for left, right in zip(glyphs, surrogate, strict=True)
                      for a,b in zip(left, right, strict=True))
        rows.append(surrogate)
        references.append(dict(seed_hex=f'{bits:032x}', retries=retries, changed_cells=changed,
                               glyph_sha256=digest(surrogate)))
    original_fit = score(glyphs, deadline)
    for reference, surrogate in zip(references, rows, strict=True):
        reference.update(score(surrogate, deadline))
    center = median(r['score'] for r in references)
    difference = original_fit['score'] - center
    report = dict(label=label, glyph_sha256=digest(glyphs), original=original_fit,
                  references=references, surrogate_median=center, D=difference,
                  detected=difference >= plan['cutoff'], prefix_lengths=factory.depths,
                  audited_body_pair_multisets=len(rows)*len(glyphs),
                  native_cpu_s=round(original_fit['cpu_s'] + sum(r['cpu_s'] for r in references), 6))
    return report, rows


def gate(rows, plan):
    summary = {}
    for arm in NAMES:
        block = [r for r in rows if r['arm'] == arm]
        assert len(block) == plan['arms'][arm]
        assert all(r['original']['score'] - median(p['score'] for p in r['references']) == r['D']
                   and r['detected'] == (r['D'] >= plan['cutoff']) for r in block)
        values = [r['D'] for r in block]
        summary[arm] = dict(n=len(block), detected=sum(r['detected'] for r in block),
                            min_D=min(values), med_D=median(values), max_D=max(values),
                            by_language={lang: sum(r['detected'] for r in block if r['language'] == lang)
                                         for lang in ('en','fi')})
    detections = summary['SEP8']['detected'] + summary['SEP16']['detected']
    control_caps = all(summary[k]['detected'] <= 2 for k in NAMES[2:])
    return dict(summary=summary, pooled_plants_detected=detections,
                control_caps_met=control_caps, passed=control_caps and detections >= 14)


def pair():
    check(PAIR_DEADLINE)
    plan = read(FREEZE)
    verify([*plan['code'], *plan['source_pins'].values(), plan['calibration'], plan['scorer']['binary']])
    checkpoint('2', 'start', raw_eye_reads=0, cores=1)
    factory = Practice('pair-pilot', lambda: check(PAIR_DEADLINE))
    proof = toy_checks(factory.check)
    toy_pin = save(OUT/'EULER_TOYS.json', proof, pretty=True, exclusive=False)
    checkpoints = []
    fresh = {lang: 0 for lang in ('en', 'fi')}
    for arm, lang, index in case_rows():
        factory.check()
        source = factory.plaintext(lang, fresh[lang])
        fresh[lang] += 1
        label = f'pair-pilot/{arm}/{lang}/{index}'
        path = WORK/'pair-pilot'/arm/f'{lang}-{index}.json'
        scored_file = path.with_suffix('.score.json')
        if scored_file.exists():
            saved = read(scored_file)
            verify([saved['sheet']])
            assert read(path)['source']['plaintext_sha256'] == source['plaintext_sha256']
        else:
            plant_arm = ('SEP8' if index < 5 else 'SEP16') if arm == 'surrogate' else arm
            parent = factory.deck(plant_arm, source)
            glyphs = parent['glyphs']
            base = None
            if arm == 'surrogate':
                bits = seed(f'{label}/base')
                glyphs, retries = OpeningTrails(glyphs, FORKS).draw(bits, factory.check)
                base = dict(seed_hex=f'{bits:032x}', retries=retries, sha256=digest(glyphs),
                            audited_body_pair_multisets=len(glyphs))
            report, surrogates = contrast(glyphs, label, plan, PAIR_DEADLINE)
            sheet = save(path, dict(source=source, parent=parent, original=glyphs, surrogates=surrogates),
                         exclusive=False)
            saved = dict(arm=arm, language=lang, index=index, sheet=sheet, base=base, **report)
            save(scored_file, saved)
        checkpoints.append(saved)
        checkpoint('2', 'sheet complete', arm=arm, label=label, D=saved['D'], detected=saved['detected'])
    result = gate(checkpoints, plan)
    samples = save(OUT/'PAIR_SCORES.json', checkpoints)
    pair_checks = sum(r['audited_body_pair_multisets'] +
                      (r['base'] or {}).get('audited_body_pair_multisets', 0) for r in checkpoints)
    changed = [ref['changed_cells'] for r in checkpoints for ref in r['references']]
    save(OUT/'STAGE2.json', dict(status='COMPLETE', **result, freeze=pin(FREEZE), scores=samples, toy=toy_pin,
                                 pair_multisets_checked=pair_checks, changed_cells=[min(changed), median(changed), max(changed)],
                                 native_cpu_s=round(sum(r['native_cpu_s'] for r in checkpoints), 6),
                                 raw_eye_reads=0), pretty=True)
    checkpoint('2', 'complete', passed=result['passed'], detections=result['pooled_plants_detected'],
               control_caps_met=result['control_caps_met'], pair_multisets_checked=pair_checks, raw_eye_reads=0)


def eye():
    check(PAIR_DEADLINE)
    plan = read(FREEZE)
    verify([*plan['code'], plan['scorer']['binary'], plan['eye']['archive']])
    receipt = read(OUT/'STAGE2.json')
    verify([receipt['freeze'], receipt['scores'], receipt['toy']])
    result = gate(read(Path(receipt['scores']['path'])), plan)
    assert result == {k: receipt[k] for k in result}
    checkpoint('3', 'start', gate_c_passed=result['passed'])
    if not result['passed']:
        save(OUT/'STAGE3.json', dict(status='GATED_UNPOWERED', reason='Gate C failed',
                                     gate=pin(OUT/'STAGE2.json'), raw_eye_reads=0, D=None,
                                     readable_text=False), pretty=True)
        checkpoint('3', 'gated', raw_eye_reads=0)
        return
    assert DEADLINE - 120 > PAIR_DEADLINE
    assert not (OUT/'EYE_ACCESS.json').exists() and not (OUT/'STAGE3.json').exists()
    identity = check_output(['git', 'rev-parse', f'HEAD:{EYE}'], timeout=15, text=True).strip()
    assert identity == plan['eye']['blob']
    access = save(OUT/'EYE_ACCESS.json', dict(maximum_reads=1, utc=utc(),
                  freeze=pin(FREEZE), gate=pin(OUT/'STAGE2.json'), **plan['eye']), pretty=True)
    from sv1998_eye import replay
    glyphs = replay(EYE.read_bytes(), identity, read(ARCHIVE)['framing'])
    assert digest(glyphs) == plan['eye']['expected_body_sha256']
    assert prefix_lengths(glyphs) == FORKS
    result, _ = contrast(glyphs, 'eye', plan, DEADLINE - 120)
    upper = 1 + sum(r['score'] >= result['original']['score'] for r in result['references'])
    save(OUT/'STAGE3.json', dict(status='CANDIDATE_EYE_FACT', **result, access=access,
                                 cutoff=plan['cutoff'], raw_eye_reads=1, raw_eye_fits=1,
                                 prior_score=9339, body_cells=sum(map(len,glyphs)),
                                 consistent_sizes=read(OUT/'STAGE1.json')['consistent_sizes'],
                                 empirical_upper_tail=[upper,plan['K']+1], readable_text=False), pretty=True)
    checkpoint('3', 'complete', raw_eye_reads=1, D=result['D'], detected=result['detected'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('freeze', 'run', 'eye'))
    {'freeze': freeze, 'run': pair, 'eye': eye}[parser.parse_args().action]()
