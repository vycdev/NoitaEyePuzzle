"""Resume the frozen Noita census from the pinned canonical glyph handoff."""

from nc1957_run import file_hash, on_origin, read, write
from op1975_model import ARMS, GEN, OUT, ROOT, build, disk, labels
from op1975_run import EYE, OLD, STEP, frozen, measure, tick, utc_receipt
from os1967_filter import Census, statistics

AMENDMENT = f'{STEP}/RULE_AMENDMENT.json'
SOURCE = f'{OLD}/HANDOFF.json'
THIS = 'scripts/op1975_eye_resume.py'


def resume():
    tick()
    origin, rule = frozen()
    amended_origin = on_origin(AMENDMENT, THIS)
    amendment = read(ROOT / AMENDMENT)
    assert amendment['resume_source_sha256'] == file_hash(THIS)
    assert amendment['canonical_handoff_sha256'] == file_hash(SOURCE) == rule['pins'][SOURCE]
    assert amendment['access_receipt_sha256'] == file_hash(f'{STEP}/EYE_ACCESS.json')
    assert read(OUT / 'EYE_ACCESS.json')['input'] == rule['eye']
    assert read(ROOT / OLD / 'EYE_ACCESS.json')['input'] == rule['eye']
    assert read(OUT / 'STAGE2.json')['status'] == 'PASS'
    assert not (OUT / 'STAGE3.json').exists()
    utc_receipt('STAGE3_RESUME_START', 'CANONICAL_HANDOFF_ONLY', frozen_on_origin=origin,
                amendment_on_origin=amended_origin, previous_raw_reads=1, new_raw_reads=0,
                free_bytes=disk())
    build()
    handoff = read(ROOT / SOURCE)
    glyphs = handoff['canonical_openings']
    assert handoff['body_order'] == rule['body_order']
    old = read(OUT / 'STAGE0.json')['rows']
    visible = labels(glyphs, 12)
    for arm in ARMS:
        costs = rule['priors'][arm]['costs']
        replay = statistics(Census(visible, costs, tick), Census(visible, costs, tick, filtered=False))
        assert replay == old[arm]
    rows = []
    for depth in (12, 11, 10, 9):
        if depth in (11, 10) and any(row['status'] == 'EXACT' for row in rows):
            continue
        row, _ = measure(f'eyes-k{depth}', labels(glyphs, depth), rule['priors'],
                         rule['portfolio']['timings'], depth, EYE[depth], make_pack=True)
        if depth == 12:
            row['ratios_to_1967'] = dict(survivors=row['surviving_patterns'] / old['EN12']['survivors'],
                                         arms={})
            for arm, result in row['arms'].items():
                key = 'guesses' if row['status'] == 'EXACT' else 'guesses_lower_bound'
                row['ratios_to_1967']['arms'][arm] = {
                    pct: n / old[arm]['guesses'][pct] for pct, n in result[key].items()}
        rows.append(row)
        write(GEN / f'eye-k{depth}.json', row)
    utc_receipt('STAGE3', 'SEALED', raw_eye_reads=1, new_raw_reads_on_resume=0, rows=rows,
                named_letters=0, readable_text=False, fitted_eye_keys=0)


if __name__ == '__main__':
    resume()
