"""Independently replay the step 2052 synthetic receipts, with no Eye input path."""

import argparse
from collections import Counter
from itertools import pairwise
from math import isclose
from pathlib import Path
from statistics import median

from cz1759_model import prefix_lengths
from oc2052_calibration import CAL_FREEZE, summarize
from oc2052_euler import OpeningTrails
from oc2052_pairs import FORKS, FREEZE, case_rows, gate, seed
from oc2052_practice import CORE, Practice
from oc2052_runtime import (DEADLINE, OUT, check, checkpoint, digest, frozen_scorer, now,
                            pin, read, save, score, verify)


def restored(path, payload, receipt):
    if not path.exists():
        save(path, payload)
    verify([receipt])


def calibration_inputs(report, deadline, restore):
    plan = read(CAL_FREEZE)
    verify([*plan['code'], *plan['source_pins'].values(), report['scores'], report['inputs'], report['freeze']])
    rows = read(Path(report['scores']['path']))
    manifest = read(Path(report['inputs']['path']))
    prose = Path(manifest['prose']['path'])
    if restore:
        factory = Practice('calibration', lambda: check(deadline))
        parents = [factory.plaintext(lang, i) for lang in ('en', 'fi') for i in range(10)]
        restored(prose, parents, manifest['prose'])
        for arm, pinning in manifest['sheets'].items():
            path = Path(pinning['path'])
            if not path.exists():
                sheets = ([factory.deck(arm, p) for p in parents] if arm in CORE
                          else factory.alternative(arm, parents))
                restored(path, sheets, pinning)
    verify([manifest['prose'], *manifest['sheets'].values()])
    total = 0
    replays = {}
    chosen = {'SEP4', 'SEP8', 'SEP16', 'SEP32', 'FREE16', 'W4', 'C0nd', 'historical/cycle83',
              'register/TAB83'}
    for arm, block in rows.items():
        check(deadline)
        sheet = read(Path(manifest['sheets'][arm]['path']))
        stats = summarize([r['score'] for r in block], plan)
        archived = report['stats'][arm]
        assert all(v == archived[k] for k,v in stats.items())
        assert isclose(archived['ratio_to_sep8'], stats['density']/report['stats']['SEP8']['density'],
                       rel_tol=1e-12)
        for raw, row in zip(sheet, block, strict=True):
            assert raw['label'] == row['label'] and digest(raw['glyphs']) == row['glyph_sha256']
            assert prefix_lengths(raw['glyphs']) == FORKS
            assert all(a != b for body in raw['glyphs'] for a, b in pairwise(body))
            total += 1
            if arm in chosen and arm not in replays:
                replay = score(raw['glyphs'], deadline, row['proposals'])
                assert all(replay[k] == row[k] for k in ('score', 'proposals', 'starts'))
                replays[arm] = dict(label=row['label'], **replay)
    assert total == report['scored']
    return dict(manifest_sheets_checked=total, exact_proposal_replays=replays)


def pair_inputs(report, deadline, restore):
    plan = read(FREEZE)
    verify([*plan['code'], report['scores'], report['toy'], report['freeze'],
            plan['calibration'], plan['calibration_freeze']])
    rows = read(Path(report['scores']['path']))
    result = gate(rows, plan)
    assert all(report[k] == v for k, v in result.items())
    if restore:
        factory = Practice('pair-pilot', lambda: check(deadline))
        next_source = dict(en=0, fi=0)
    count = 0
    replays = {}
    proofs = []
    for (arm, lang, index), row in zip(case_rows(), rows, strict=True):
        check(deadline)
        assert (row['arm'], row['language'], row['index']) == (arm, lang, index)
        pinning = row['sheet']
        path = Path(pinning['path'])
        if restore:
            source = factory.plaintext(lang, next_source[lang])
            next_source[lang] += 1
            if not path.exists():
                parent_arm = ('SEP8' if index < 5 else 'SEP16') if arm == 'surrogate' else arm
                parent = factory.deck(parent_arm, source)
                original = parent['glyphs']
                if row['base']:
                    original, _ = OpeningTrails(original, FORKS).draw(
                        seed(f"{row['label']}/base"), factory.check)
                sampler = OpeningTrails(original, FORKS)
                surrogates = [sampler.draw(seed(f"{row['label']}/reference/{i}"), factory.check)[0]
                              for i in range(plan['K'])]
                restored(path, dict(source=source, parent=parent, original=original,
                                    surrogates=surrogates), pinning)
        verify([pinning])
        sheet = read(path)
        original = sheet['original']
        assert digest(original) == row['glyph_sha256']
        assert row['D'] == row['original']['score'] - median(r['score'] for r in row['references'])
        if row['base']:
            assert row['base']['sha256'] == row['glyph_sha256']
            parent = sheet['parent']['glyphs']
            regenerated, retries = OpeningTrails(parent, FORKS).draw(
                seed(f"{row['label']}/base"), lambda: check(deadline))
            assert (regenerated, retries) == (original, row['base']['retries'])
            assert all(Counter(zip(a,a[1:])) == Counter(zip(b,b[1:]))
                       for a, b in zip(parent, original, strict=True))
            count += len(original)
        original_counts = [Counter(zip(body, body[1:])) for body in original]
        sampler = OpeningTrails(original, FORKS)
        for i, (reference, packet) in enumerate(zip(row['references'], sheet['surrogates'], strict=True)):
            bits = seed(f"{row['label']}/reference/{i}")
            assert reference['seed_hex'] == f'{bits:032x}'
            assert reference['glyph_sha256'] == digest(packet) and prefix_lengths(packet) == FORKS
            assert all(Counter(zip(body,body[1:])) == counts
                       for counts, body in zip(original_counts, packet, strict=True))
            assert all(old[:d] == new[:d] for d,old,new in zip(sampler.depths,original,packet,strict=True))
            if i == 0:
                regenerated, rejected = sampler.draw(bits, lambda: check(deadline))
                assert (regenerated, rejected) == (packet, reference['retries'])
                proofs.append(reference['glyph_sha256'])
            count += len(packet)
        if arm not in replays:
            ref = row['references'][0]
            replay = score(sheet['surrogates'][0], deadline, ref['proposals'])
            assert all(replay[k] == ref[k] for k in ('score', 'proposals', 'starts'))
            replays[arm] = dict(label=row['label'], **replay)
    assert count == report['pair_multisets_checked']
    return dict(exact_proposal_replays=replays, body_pair_multisets_recounted=count,
                seed_replays=len(proofs), seed_replay_receipt_sha256=digest(proofs))


def eye_receipt(ready):
    # Audit the aggregate output only. This verifier cannot replay the raw access.
    report = read(OUT/'STAGE3.json')
    if not ready:
        assert report['status'] == 'GATED_UNPOWERED' and report['raw_eye_reads'] == 0
        assert not (OUT/'EYE_ACCESS.json').exists()
    else:
        verify([report['access']])
        plan = read(FREEZE)
        assert report['raw_eye_reads'] == report['raw_eye_fits'] == 1
        assert report['glyph_sha256'] == plan['eye']['expected_body_sha256']
        assert len(report['references']) == plan['K']
        assert report['surrogate_median'] == median(p['score'] for p in report['references'])
        assert report['D'] == report['original']['score'] - report['surrogate_median']
        assert report['detected'] == (report['D'] >= plan['cutoff'])
        assert all('positions' not in row for row in [report['original'], *report['references']])
    return dict(status=report['status'], archived=pin(OUT/'STAGE3.json'), verifier_eye_reads=0)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reproduce', action='store_true', help='Use a fresh clock for later synthetic replay')
    parser.add_argument('--restore-sheets', action='store_true', help='Rebuild missing ignored synthetic sheets')
    args = parser.parse_args()
    deadline = now() + 2700 if args.reproduce else DEADLINE
    check(deadline)
    scorer = frozen_scorer()
    calibration = calibration_inputs(read(OUT/'STAGE1.json'), deadline, args.restore_sheets)
    pair_report = read(OUT/'STAGE2.json')
    pairs = pair_inputs(pair_report, deadline, args.restore_sheets)
    eye = eye_receipt(pair_report['passed'])
    result = dict(scorer=scorer, calibration=calibration, pair=pairs, eye=eye)
    if not args.reproduce:
        save(OUT/'VERIFY.json', result, pretty=True)
        checkpoint('verification', 'complete', raw_eye_reads=0, paired_checks=pairs['body_pair_multisets_recounted'])
    print(result)


if __name__ == '__main__':
    main()
